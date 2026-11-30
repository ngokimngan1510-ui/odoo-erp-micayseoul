from datetime import datetime, time, timedelta

import pytz

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SmartMaterialLoss(models.Model):
    _name = "smart.material.loss"
    _description = "Daily Inventory Loss Check"
    _order = "date desc, id desc"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
    )
    date = fields.Date(
        string="Inventory Date",
        required=True,
        default=fields.Date.context_today,
        index=True,
        readonly=True,
    )
    state = fields.Selection(
        [("draft", "Waiting for Actual Stock"), ("confirmed", "Confirmed")],
        string="Status",
        required=True,
        default="draft",
        copy=False,
    )
    line_ids = fields.One2many(
        "smart.material.loss.line",
        "loss_id",
        string="Ingredients",
        copy=False,
    )
    total_loss_qty = fields.Float(
        string="Total Loss",
        compute="_compute_total_loss",
        store=True,
    )
    total_surplus_qty = fields.Float(
        string="Total Surplus",
        compute="_compute_total_loss",
        store=True,
    )
    user_id = fields.Many2one(
        "res.users",
        string="Confirmed By",
        readonly=True,
        copy=False,
    )
    confirmed_at = fields.Datetime(
        string="Confirmed At",
        readonly=True,
        copy=False,
    )

    _sql_constraints = [
        (
            "unique_loss_date",
            "unique(date)",
            "Only one inventory sheet can exist for each day.",
        )
    ]

    @api.depends("line_ids.loss_qty", "line_ids.surplus_qty")
    def _compute_total_loss(self):
        for record in self:
            record.total_loss_qty = sum(record.line_ids.mapped("loss_qty"))
            record.total_surplus_qty = sum(record.line_ids.mapped("surplus_qty"))

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = sequence.next_by_code("smart.material.loss") or _("New")
        return super().create(vals_list)

    @api.model
    def _day_utc_range(self, selected_date):
        """Return local start/end of a date as naive UTC datetimes."""
        tz_name = self.env.user.tz or self.env.company.partner_id.tz or "UTC"
        tz = pytz.timezone(tz_name)
        local_start = tz.localize(datetime.combine(selected_date, time.min))
        local_end = tz.localize(datetime.combine(selected_date, time.max))
        return (
            local_start.astimezone(pytz.UTC).replace(tzinfo=None),
            local_end.astimezone(pytz.UTC).replace(tzinfo=None),
        )

    @api.model
    def _get_purchasable_products(self):
        return self.env["product.product"].search(
            [
                ("purchase_ok", "=", True),
                ("active", "=", True),
                ("type", "!=", "service"),
            ],
            order="name, default_code",
        )

    @api.model
    def _get_current_internal_qty(self, product):
        grouped = self.env["stock.quant"].read_group(
            domain=[
                ("product_id", "=", product.id),
                ("location_id.usage", "=", "internal"),
                ("company_id", "in", [False, self.env.company.id]),
            ],
            fields=["quantity:sum"],
            groupby=[],
        )
        return grouped[0].get("quantity", 0.0) if grouped else 0.0

    @api.model
    def _movement_net_change(self, product, start_utc, end_utc):
        """Net internal-stock change in [start_utc, end_utc]."""
        if end_utc < start_utc:
            return 0.0

        move_lines = self.env["stock.move.line"].search(
            [
                ("product_id", "=", product.id),
                ("state", "=", "done"),
                ("date", ">=", fields.Datetime.to_string(start_utc)),
                ("date", "<=", fields.Datetime.to_string(end_utc)),
                ("company_id", "=", self.env.company.id),
            ]
        )

        net_change = 0.0
        for move_line in move_lines:
            qty = move_line.quantity
            source_internal = move_line.location_id.usage == "internal"
            destination_internal = move_line.location_dest_id.usage == "internal"

            if not source_internal and destination_internal:
                net_change += qty
            elif source_internal and not destination_internal:
                net_change -= qty

        return net_change

    @api.model
    def _get_qty_at_datetime(self, product, cutoff_utc):
        """Rebuild internal stock at a historical UTC datetime."""
        current_qty = self._get_current_internal_qty(product)
        now_utc = fields.Datetime.now()
        if cutoff_utc >= now_utc:
            return current_qty

        after_cutoff = cutoff_utc + timedelta(microseconds=1)
        net_after = self._movement_net_change(product, after_cutoff, now_utc)
        return current_qty - net_after

    @api.model
    def _get_day_system_quantities(self, product, selected_date):
        start_utc, end_utc = self._day_utc_range(selected_date)
        now_utc = fields.Datetime.now()

        opening_cutoff = start_utc - timedelta(microseconds=1)
        opening_qty = self._get_qty_at_datetime(product, opening_cutoff)

        if end_utc >= now_utc:
            closing_qty = self._get_current_internal_qty(product)
        else:
            closing_qty = self._get_qty_at_datetime(product, end_utc)

        return opening_qty, closing_qty

    @api.model
    def _prepare_daily_lines(self, selected_date):
        commands = []
        for product in self._get_purchasable_products():
            opening_qty, closing_qty = self._get_day_system_quantities(
                product, selected_date
            )
            commands.append(
                fields.Command.create(
                    {
                        "product_id": product.id,
                        "uom_id": product.uom_id.id,
                        "opening_system_qty": opening_qty,
                        "closing_system_qty": closing_qty,
                        "actual_closing_qty": closing_qty,
                    }
                )
            )
        return commands

    @api.model
    def _ensure_sheet_for_date(self, selected_date=None):
        """Create/open one day's ledger and automatically populate all ingredients."""
        selected_date = selected_date or fields.Date.context_today(self)
        sheet = self.search([("date", "=", selected_date)], limit=1)

        if not sheet:
            sheet = self.create(
                {
                    "date": selected_date,
                    "line_ids": self._prepare_daily_lines(selected_date),
                }
            )
        elif sheet.state == "draft":
            # Also repairs old empty records created by the previous cron version.
            sheet._sync_product_lines()
            if selected_date == fields.Date.context_today(self):
                sheet._refresh_closing_stock()

        return sheet

    def _sync_product_lines(self):
        """Add missing purchasable products without deleting entered actual stock."""
        for sheet in self.filtered(lambda item: item.state == "draft"):
            existing_product_ids = set(sheet.line_ids.mapped("product_id").ids)
            commands = []
            for product in self._get_purchasable_products():
                if product.id in existing_product_ids:
                    continue
                opening_qty, closing_qty = sheet._get_day_system_quantities(
                    product, sheet.date
                )
                commands.append(
                    fields.Command.create(
                        {
                            "product_id": product.id,
                            "uom_id": product.uom_id.id,
                            "opening_system_qty": opening_qty,
                            "closing_system_qty": closing_qty,
                            "actual_closing_qty": closing_qty,
                        }
                    )
                )
            if commands:
                sheet.write({"line_ids": commands})

    def _refresh_closing_stock(self):
        today = fields.Date.context_today(self)

        for sheet in self.filtered(
            lambda item: item.state == "draft" and item.date == today
        ):
            for line in sheet.line_ids:
                old_system = line.closing_system_qty
                new_qty = sheet._get_current_internal_qty(
                    line.product_id
                )

                # Nếu actual vẫn bằng tồn máy cũ,
                # nghĩa là người dùng chưa chỉnh thủ công.
                user_has_not_changed_actual = (
                    line.actual_closing_qty == old_system
                )

                line.closing_system_qty = new_qty

                if user_has_not_changed_actual:
                    line.actual_closing_qty = new_qty

    def action_refresh_closing_stock(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("A confirmed inventory day cannot be refreshed."))
        if self.date != fields.Date.context_today(self):
            raise UserError(
                _("System ending stock can only be refreshed for today's inventory.")
            )
        self._sync_product_lines()
        self._refresh_closing_stock()
        return True

    def action_confirm(self):
        for sheet in self:
            if sheet.state != "draft":
                continue
            sheet._sync_product_lines()
            if sheet.date == fields.Date.context_today(self):
                sheet._refresh_closing_stock()

            sheet.write(
                {
                    "state": "confirmed",
                    "user_id": self.env.user.id,
                    "confirmed_at": fields.Datetime.now(),
                }
            )
        return True

    def action_reset_to_draft(self):
        for sheet in self.filtered(lambda item: item.state == "confirmed"):
            sheet.write(
                {
                    "state": "draft",
                    "user_id": False,
                    "confirmed_at": False,
                }
            )
        return True

    @api.model
    def action_open_today_sheet(self):
        sheet = self._ensure_sheet_for_date(fields.Date.context_today(self))
        return sheet._action_open_form()

    def _action_open_form(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Check - %s") % self.date,
            "res_model": "smart.material.loss",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model
    def _cron_ensure_daily_sheet(self):
        # Kept for compatibility. The user-facing ledger no longer depends on cron.
        self._ensure_sheet_for_date(fields.Date.context_today(self))
        return True


class SmartMaterialLossLine(models.Model):
    _name = "smart.material.loss.line"
    _description = "Daily Inventory Loss Line"
    _order = "product_id"

    loss_id = fields.Many2one(
        "smart.material.loss",
        string="Inventory Day",
        required=True,
        ondelete="cascade",
        index=True,
    )
    date = fields.Date(related="loss_id.date", string="Date", store=True, index=True)
    state = fields.Selection(related="loss_id.state", store=True)
    product_id = fields.Many2one(
        "product.product",
        string="Ingredient",
        required=True,
        readonly=True,
        index=True,
    )
    uom_id = fields.Many2one("uom.uom", string="Unit", required=True, readonly=True)
    opening_system_qty = fields.Float(
        string="System Stock - Start of Day",
        readonly=True,
        digits="Product Unit of Measure",
    )
    closing_system_qty = fields.Float(
        string="System Stock - End of Day",
        readonly=True,
        digits="Product Unit of Measure",
    )
    actual_closing_qty = fields.Float(
        string="Actual Stock - End of Day",
        digits="Product Unit of Measure",
    )
    
    difference_qty = fields.Float(
        string="Difference",
        compute="_compute_difference",
        store=True,
        digits="Product Unit of Measure",
    )
    loss_qty = fields.Float(
        string="Loss Quantity",
        compute="_compute_difference",
        store=True,
        digits="Product Unit of Measure",
    )
    surplus_qty = fields.Float(
        string="Surplus Quantity",
        compute="_compute_difference",
        store=True,
        digits="Product Unit of Measure",
    )

    _sql_constraints = [
        (
            "unique_product_per_sheet",
            "unique(loss_id, product_id)",
            "An ingredient can only appear once on an inventory day.",
        )
    ]

    @api.depends("closing_system_qty", "actual_closing_qty")
    def _compute_difference(self):
        for line in self:
            
            difference = line.closing_system_qty - line.actual_closing_qty
            line.difference_qty = difference
            line.loss_qty = max(difference, 0.0)
            line.surplus_qty = max(-difference, 0.0)


class SmartMaterialLossOpenWizard(models.TransientModel):
    _name = "smart.material.loss.open.wizard"
    _description = "Open Inventory Check by Date"

    date = fields.Date(
        string="Inventory Date",
        required=True,
        default=fields.Date.context_today,
    )

    def action_open_inventory_day(self):
        self.ensure_one()
        sheet = self.env["smart.material.loss"]._ensure_sheet_for_date(self.date)
        return sheet._action_open_form()
