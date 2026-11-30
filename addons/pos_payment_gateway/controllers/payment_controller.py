from odoo import http, fields
from odoo.http import request
from odoo.exceptions import UserError
import json
import logging

_logger = logging.getLogger(__name__)


class PaymentController(http.Controller):

    @http.route(
        "/pos_payment/create_transaction",
        type="json",
        auth="user",
    )
    def create_transaction(self, order_name, amount):

        provider = request.env["pos.payment.provider"].sudo().search(
            [
                ("active", "=", True),
                ("bank_code", "!=", False),
                ("bank_account", "!=", False),
            ],
            order="id desc",
            limit=1,
        )

        if not provider:
            raise UserError("No active Payment Provider.")

        session = request.env["pos.session"].sudo().search(
            [
                ("state", "=", "opened"),
            ],
            limit=1,
        )

        if not session:
            raise UserError("No opened POS Session.")

        tx = request.env["pos.payment.transaction"].sudo().create({
            "provider_id": provider.id,
            "session_id": session.id,
            "amount": amount,
            "reference": order_name,
            "status": "draft",
        })

        tx.action_generate_qr()
        _logger.warning("CREATE TX ID = %s", tx.id)
        _logger.warning("CREATE TX CODE = %s", tx.transaction_code)
        return {
            "id": tx.id,
            "transaction_code": tx.transaction_code,
            "qr": tx.qr_content,
            "reference": tx.transaction_code,
            "amount": tx.amount,
        }

    @http.route(
        "/pos_payment/webhook",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
    )
    def webhook(self, **kwargs):

        body = request.httprequest.data

        _logger.warning("========== WEBHOOK ==========")
        _logger.warning(body)

        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            return request.make_response("INVALID JSON")

        _logger.warning(data)

        content = data.get("content") or ""

        transaction_code = ""

        for word in content.split():
            if word.startswith("HD"):
                transaction_code = word
                break

        _logger.warning("Transaction Code: %s", transaction_code)

        tx = request.env["pos.payment.transaction"].sudo().search(
            [
                ("transaction_code", "=", transaction_code),
                ("status", "=", "pending"),
            ],
            limit=1,
        )

        if not tx:
            _logger.warning("Transaction not found")
            return request.make_response("NOT FOUND")

        tx.action_mark_paid(
            provider_response=json.dumps(data, indent=4, ensure_ascii=False)
        )

        session = tx.session_id

        if session:

            _logger.warning("SEND BUS")

            request.env["bus.bus"]._sendone(
                f"pos_session-{session.id}-{session.access_token}",
                "payment_success",
                {
                    "transaction_id": tx.id,
                },
            )

        _logger.warning("Payment success : %s", tx.transaction_code)

        return request.make_response("OK")

    @http.route(
        "/pos_payment/check_status",
        type="json",
        auth="user",
    )
    def check_status(self, transaction_id):

        _logger.warning("========================")
        _logger.warning("CHECK ID = %s", transaction_id)

        tx = request.env["pos.payment.transaction"].sudo().browse(transaction_id)

        _logger.warning("DB ID = %s", tx.id)
        _logger.warning("CODE = %s", tx.transaction_code)
        _logger.warning("STATUS = %s", tx.status)
        _logger.warning("========================")

        return {
            "status": tx.status,
        }