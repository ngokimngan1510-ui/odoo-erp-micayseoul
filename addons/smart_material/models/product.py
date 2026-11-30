from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = "product.product"

    minimum_qty = fields.Float(
        string="Minimum Stock",
    )