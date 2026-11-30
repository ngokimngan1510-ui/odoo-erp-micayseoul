from odoo import models, fields


class SmartMaterialHistory(models.Model):
    _name = "smart.material.history"
    _description = "Material Consumption History"
    _order = "consume_date desc"

    consume_date = fields.Datetime(
        default=fields.Datetime.now
    )

    order_id = fields.Many2one(
        "pos.order"
    )

    product_id = fields.Many2one(
        "product.product",
        string="POS Product"
    )

    material_id = fields.Many2one(
        "product.product",
        required=True
    )

    quantity_used = fields.Float()

    uom_id = fields.Many2one(
        "uom.uom"
    )

    user_id = fields.Many2one(
        "res.users",
        default=lambda self: self.env.user
    )