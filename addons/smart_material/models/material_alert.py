from odoo import api, fields, models
from odoo.exceptions import UserError

class MaterialAlert(models.Model):
    _name = "material.alert"
    _description = "Low Stock Alert"
    _order = "create_date desc"

    product_id = fields.Many2one(
        "product.product",
        string="Material",
        required=True,
    )
    purchase_id = fields.Many2one(
        "purchase.order",
        string="Purchase Order",
    )

    current_qty = fields.Float()

    minimum_qty = fields.Float()

    state = fields.Selection(
        [
            ("new", "New"),
            ("done", "Done"),
        ],
        default="new",
    )

    create_date = fields.Datetime(readonly=True)
    def action_create_purchase(self):

        self.ensure_one()

        seller = self.product_id.seller_ids[:1]

        if not seller:
            raise UserError("Please configure Vendor first.")

        vendor = seller.partner_id

        Purchase = self.env["purchase.order"]

        purchase = Purchase.search([
            ("partner_id", "=", vendor.id),
            ("state", "=", "draft"),
        ], limit=1)

        if not purchase:

            purchase = Purchase.create({
                "partner_id": vendor.id,
            })

        line = purchase.order_line.filtered(
            lambda l: l.product_id == self.product_id
        )

        qty = max(
            self.minimum_qty * 2,
            self.minimum_qty,
        )

        if line:

            line.product_qty += qty

        else:

            self.env["purchase.order.line"].create({

                "order_id": purchase.id,

                "product_id": self.product_id.id,

                "product_qty": qty,

                "product_uom": self.product_id.uom_po_id.id,

                "price_unit": seller.price or self.product_id.standard_price,

                "name": self.product_id.display_name,

                "date_planned": fields.Datetime.now(),

            })

        self.write({
            "state": "done",
            "purchase_id": purchase.id,
        })

        return {

            "type": "ir.actions.act_window",

            "res_model": "purchase.order",

            "view_mode": "form",

            "res_id": purchase.id,

        }
    @api.model
    def get_low_stock_count(self):
        return self.search_count([
            ("state", "=", "new")
        ])