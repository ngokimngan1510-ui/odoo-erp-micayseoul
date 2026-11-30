import base64
import logging

from markupsafe import escape
from odoo import api, models

_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    def action_receipt_to_customer(self, name, client, ticket):
        """Chặn email biên lai mặc định; addon tự gửi hóa đơn PDF cho QR."""
        return True

    @api.model
    def _process_order(self, order, *args, **kwargs):
        """Tạo đơn/hóa đơn, liên kết giao dịch QR và gửi email đúng một lần."""
        data = order.get("data", {}) if isinstance(order, dict) else {}
        partner_id = data.get("partner_id")

        # Chỉ có khách hàng mới có thể xuất và gửi hóa đơn.
        if partner_id:
            data["to_invoice"] = True

        order_id = super()._process_order(order, *args, **kwargs)
        pos_order = self.browse(order_id).exists()
        if not pos_order:
            return order_id

        # reference được tạo từ order.name ở giao diện POS.
        references = list(filter(None, [
            data.get("name"),
            pos_order.pos_reference,
            pos_order.name,
        ]))

        transaction = self.env["pos.payment.transaction"].sudo().search([
            ("reference", "in", references),
            ("status", "=", "success"),
        ], order="id desc", limit=1)

        if transaction:
            transaction.write({
                "order_id": pos_order.id,
                "customer_id": pos_order.partner_id.id or False,
                "customer_email": pos_order.partner_id.email or False,
            })
            transaction._send_success_email()

        return order_id
