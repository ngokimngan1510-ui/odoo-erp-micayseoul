from collections import defaultdict
import logging

from odoo import api, models
from odoo.exceptions import UserError


_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    # =====================================================
    # BOM
    # =====================================================

    def _find_product_bom(self, product):
        """Ưu tiên BOM của biến thể, sau đó dùng BOM chung của template."""
        return self.env["mrp.bom"].search(
            [
                ("product_tmpl_id", "=", product.product_tmpl_id.id),
                "|",
                ("product_id", "=", product.id),
                ("product_id", "=", False),
            ],
            order="product_id desc, sequence, id",
            limit=1,
        )

    def _explode_bom(self, product, qty, result):
        """Bung BOM nhiều tầng; sản phẩm không BOM là vật tư cuối."""
        if not product or qty <= 0:
            return

        bom = self._find_product_bom(product)

        if not bom:
            result[product] += qty
            return

        bom_base_qty = bom.product_qty or 1.0

        for line in bom.bom_line_ids:
            component_qty = qty * line.product_qty / bom_base_qty
            self._explode_bom(line.product_id, component_qty, result)

    # =====================================================
    # KIỂM TRA TỒN TRƯỚC KHI TẠO ĐƠN
    # =====================================================

    @api.model
    def _get_materials_from_ui_order(self, order_data):
        materials = defaultdict(float)
        data = order_data.get("data", order_data)

        for line_command in data.get("lines", []):
            if (
                isinstance(line_command, (list, tuple))
                and len(line_command) >= 3
                and isinstance(line_command[2], dict)
            ):
                line_data = line_command[2]
            elif isinstance(line_command, dict):
                line_data = line_command
            else:
                continue

            product_id = line_data.get("product_id")
            qty = line_data.get("qty", 0.0)

            if isinstance(product_id, (list, tuple)):
                product_id = product_id[0]

            if not product_id or qty <= 0:
                continue

            product = self.env["product.product"].browse(product_id).exists()
            if product:
                # Có BOM: kiểm tra nguyên liệu; không BOM: kiểm tra chính sản phẩm.
                self._explode_bom(product, qty, materials)

        return materials

    @api.model
    def create_from_ui(self, orders, draft=False):
        for order_data in orders:
            materials = self._get_materials_from_ui_order(order_data)
            self._check_material_stock(materials)

        return super().create_from_ui(orders, draft=draft)

    def _check_material_stock(self, materials):
        for product, required_qty in materials.items():
            if required_qty <= 0:
                continue

            product.invalidate_recordset(["qty_available"])
            stock = product.qty_available

            _logger.warning(
                "CHECK STOCK -> %s | Need=%s | Stock=%s",
                product.display_name,
                required_qty,
                stock,
            )

            if stock < required_qty:
                raise UserError(
                    "%s chỉ còn %.2f %s, không đủ để bán %.2f %s."
                    % (
                        product.display_name,
                        stock,
                        product.uom_id.name,
                        required_qty,
                        product.uom_id.name,
                    )
                )

        return True

    # =====================================================
    # NGUYÊN LIỆU CỦA ORDER ĐÃ TẠO
    # =====================================================

    def _get_materials(self):
        """
        Chỉ gom nguyên liệu của món có BOM.
        Sản phẩm không BOM do picking mặc định của POS trừ kho.
        """
        self.ensure_one()
        materials = defaultdict(float)

        for order_line in self.lines:
            product = order_line.product_id

            if not product or order_line.qty <= 0:
                continue

            bom = self._find_product_bom(product)
            if not bom:
                continue

            bom_base_qty = bom.product_qty or 1.0

            for bom_line in bom.bom_line_ids:
                component_qty = (
                    order_line.qty * bom_line.product_qty / bom_base_qty
                )
                self._explode_bom(
                    bom_line.product_id,
                    component_qty,
                    materials,
                )

        for product, qty in materials.items():
            _logger.warning(
                "BOM MATERIAL -> %s = %s %s",
                product.display_name,
                qty,
                product.uom_id.name,
            )

        return materials

    # =====================================================
    # TRỪ KHO NGUYÊN LIỆU BOM + HISTORY
    # =====================================================

    def _consume_materials(self, materials):
        self.ensure_one()

        if not materials:
            return True

        picking_type = self.session_id.config_id.picking_type_id
        if not picking_type:
            raise UserError("POS chưa được cấu hình loại hoạt động kho.")

        stock_location = (
            picking_type.default_location_src_id
            or self.env.ref("stock.stock_location_stock", raise_if_not_found=False)
        )
        customer_location = (
            picking_type.default_location_dest_id
            or self.env.ref(
                "stock.stock_location_customers",
                raise_if_not_found=False,
            )
        )

        if not stock_location or not customer_location:
            raise UserError("Không xác định được vị trí xuất kho của POS.")

        picking = self.env["stock.picking"].create({
            "picking_type_id": picking_type.id,
            "location_id": stock_location.id,
            "location_dest_id": customer_location.id,
            "origin": "%s - BOM Materials" % self.name,
        })

        for product, qty in materials.items():
            if qty <= 0:
                continue

            self.env["stock.move"].create({
                "name": product.display_name,
                "product_id": product.id,
                "product_uom_qty": qty,
                "product_uom": product.uom_id.id,
                "location_id": stock_location.id,
                "location_dest_id": customer_location.id,
                "picking_id": picking.id,
            })

        if not picking.move_ids:
            picking.unlink()
            return True

        picking.action_confirm()
        picking.action_assign()

        for move in picking.move_ids:
            if move.state in ("done", "cancel"):
                continue

            if move.move_line_ids:
                move.move_line_ids.write({"quantity": move.product_uom_qty})
            else:
                self.env["stock.move.line"].create({
                    "move_id": move.id,
                    "picking_id": picking.id,
                    "product_id": move.product_id.id,
                    "product_uom_id": move.product_uom.id,
                    "location_id": move.location_id.id,
                    "location_dest_id": move.location_dest_id.id,
                    "quantity": move.product_uom_qty,
                })

        result = picking.button_validate()

        if isinstance(result, dict):
            res_model = result.get("res_model")
            res_id = result.get("res_id")

            if res_model == "stock.immediate.transfer" and res_id:
                self.env["stock.immediate.transfer"].browse(res_id).process()
            elif res_model == "stock.backorder.confirmation" and res_id:
                wizard = self.env["stock.backorder.confirmation"].browse(res_id)
                if hasattr(wizard, "process_cancel_backorder"):
                    wizard.process_cancel_backorder()
                else:
                    wizard.process()

        # Chỉ ghi history sau khi phiếu nguyên liệu đã được xử lý.
        History = self.env["smart.material.history"]
        for product, qty in materials.items():
            History.create({
                "order_id": self.id,
                "product_id": False,
                "material_id": product.id,
                "quantity_used": qty,
                "uom_id": product.uom_id.id,
            })

        return True

    # =====================================================
    # LOW STOCK ALERT
    # =====================================================

    def _create_low_stock_alert(self, product):
        product.invalidate_recordset(["qty_available"])

        qty = product.qty_available
        # Cấu trúc module hiện tại có minimum_qty trên product.product
        # và đồng bộ từ product.template.
        minimum = product.minimum_qty or 0.0

        _logger.warning(
            "LOW STOCK -> %s | qty=%s | min=%s",
            product.display_name,
            qty,
            minimum,
        )

        if minimum <= 0:
            return False

        Alert = self.env["material.alert"]
        alert = Alert.search([
            ("product_id", "=", product.id),
            ("state", "=", "new"),
        ], limit=1)

        if qty < minimum:
            values = {
                "current_qty": qty,
                "minimum_qty": minimum,
            }

            if alert:
                alert.write(values)
            else:
                values.update({
                    "product_id": product.id,
                    "state": "new",
                })
                Alert.create(values)

            return True

        if alert:
            alert.write({
                "state": "done",
                "current_qty": qty,
                "minimum_qty": minimum,
            })

        return False

    def _check_all_low_stock(self):
        """Đồng bộ alert cho mọi biến thể có minimum_qty > 0."""
        products = self.env["product.product"].search([
            ("minimum_qty", ">", 0),
        ])

        for product in products:
            self._create_low_stock_alert(product)

        return True

    # =====================================================
    # HOOK SAU KHI POS TẠO ORDER
    # =====================================================

    def _process_order(self, order, draft, existing_order):
        order_id = super()._process_order(order, draft, existing_order)

        if not order_id:
            return order_id

        pos_order = self.browse(order_id).exists()
        if not pos_order or draft:
            return order_id

        # Không validate lại picking mặc định của POS.
        materials = pos_order._get_materials()
        pos_order._consume_materials(materials)

        # Phải gọi sau khi trừ kho để cả sản phẩm BOM và không BOM đều lên alert.
        pos_order._check_all_low_stock()

        return order_id
