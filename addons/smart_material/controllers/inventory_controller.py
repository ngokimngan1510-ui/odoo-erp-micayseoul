from odoo import http
from odoo.http import request


class InventoryController(http.Controller):

    @http.route(
        "/smart_material/check_alert",
        type="json",
        auth="user",
    )
    def check_alert(self):

        alerts = request.env["material.alert"].sudo().search([
            ("state", "=", "new")
        ])

        return {
            "count": len(alerts),
        }