from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    minimum_qty = fields.Float(
        string="Minimum Stock",
    )

    @api.onchange("minimum_qty")
    def _onchange_minimum_qty(self):
        for template in self:
            template.product_variant_ids.write({
                "minimum_qty": template.minimum_qty
            })

    def write(self, vals):
        res = super().write(vals)

        if "minimum_qty" in vals:
            for template in self:
                template.product_variant_ids.write({
                    "minimum_qty": template.minimum_qty
                })

        return res