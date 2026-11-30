import base64
import logging

from markupsafe import escape
from odoo import api, fields, models
from odoo.exceptions import UserError

from ..services.vietqr_service import VietQRService

_logger = logging.getLogger(__name__)


class PosPaymentTransaction(models.Model):
    _name = "pos.payment.transaction"
    _description = "POS Payment Transaction"
    _order = "id desc"

    transaction_code = fields.Char(default="New", readonly=True, copy=False)
    session_id = fields.Many2one("pos.session", string="POS Session")
    provider_id = fields.Many2one("pos.payment.provider", required=True)
    order_id = fields.Many2one("pos.order")
    customer_id = fields.Many2one("res.partner")
    customer_email = fields.Char()
    amount = fields.Float(required=True)
    reference = fields.Char(index=True)
    qr_content = fields.Text()
    qr_image = fields.Binary()
    provider_response = fields.Text()
    paid_time = fields.Datetime()
    email_sent = fields.Boolean(default=False, readonly=True, copy=False)
    email_sent_time = fields.Datetime(readonly=True, copy=False)
    email_error = fields.Text(readonly=True, copy=False)

    status = fields.Selection([
        ("draft", "Draft"),
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("cancel", "Cancelled"),
    ], default="draft")

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("transaction_code", "New") == "New":
                vals["transaction_code"] = seq.next_by_code(
                    "pos.payment.transaction"
                ) or "New"
        return super().create(vals_list)

    def action_generate_qr(self):
        self.ensure_one()
        if not self.provider_id:
            raise UserError("No Payment Provider.")

        qr_url = VietQRService.generate(
            self.provider_id.bank_code,
            self.provider_id.bank_account,
            self.provider_id.account_name,
            self.amount,
            self.transaction_code,
        )
        self.write({"qr_content": qr_url, "status": "pending"})

    def action_mark_paid(self, provider_response=False):
        for transaction in self:
            values = {
                "status": "success",
                "paid_time": fields.Datetime.now(),
            }
            if provider_response:
                values["provider_response"] = provider_response
            transaction.write(values)

            # Trường hợp đơn đã được liên kết từ trước.
            if transaction.order_id:
                transaction._send_success_email()

    def _send_success_email(self):
        """Gửi hóa đơn PDF một lần sau khi QR thành công và đơn POS đã tồn tại."""
        for transaction in self:
            if transaction.email_sent or transaction.status != "success":
                continue

            order = transaction.order_id
            partner = order.partner_id if order else transaction.customer_id
            email_to = transaction.customer_email or partner.email

            if not order:
                transaction.email_error = "Chưa liên kết được giao dịch với đơn POS."
                continue
            if not email_to:
                transaction.email_error = "Khách hàng chưa có địa chỉ email."
                continue
            if not order.account_move:
                transaction.email_error = "Đơn POS chưa tạo được hóa đơn kế toán."
                continue

            try:
                report = self.env.ref("account.account_invoices")
                pdf_content, _ = report.sudo()._render_qweb_pdf(
                    report.report_name,
                    [order.account_move.id],
                )

                invoice_name = (order.account_move.name or order.name or "invoice").replace("/", "_")
                attachment = self.env["ir.attachment"].sudo().create({
                    "name": f"Hoa_don_thanh_toan_{invoice_name}.pdf",
                    "type": "binary",
                    "datas": base64.b64encode(pdf_content),
                    "res_model": "account.move",
                    "res_id": order.account_move.id,
                    "mimetype": "application/pdf",
                })

                customer_name = escape(partner.name or "Quý khách")
                reference = escape(order.pos_reference or order.name or transaction.transaction_code)

                mail = self.env["mail.mail"].sudo().create({
                    "subject": f"Hóa đơn thanh toán - {order.pos_reference or order.name}",
                    "email_to": email_to,
                    "email_from": order.company_id.email_formatted or self.env.user.email_formatted,
                    "body_html": f"""
                        <div style="font-family:Arial,sans-serif;color:#333;line-height:1.6">
                            <h2 style="color:#198754">Thanh toán QR thành công</h2>
                            <p>Kính gửi <strong>{customer_name}</strong>,</p>
                            <p>Đơn hàng <strong>{reference}</strong> đã được thanh toán thành công.</p>
                            <p>Hóa đơn điện tử dạng PDF được đính kèm trong email này.</p>
                            <p style="color:#d9534f"><strong>Cảm ơn quý khách đã dùng bữa tại Mì Cay Siêu Nhân!</strong></p>
                            <p>Hotline: 0373101181<br/>Email: Micaysiunhan@gmail.com</p>
                            <p>Chúc quý khách một ngày vui vẻ!</p>
                        </div>
                    """,
                    "attachment_ids": [(6, 0, [attachment.id])],
                    "auto_delete": False,
                })
                mail.send(raise_exception=True)
                transaction.write({
                    "email_sent": True,
                    "email_sent_time": fields.Datetime.now(),
                    "email_error": False,
                    "customer_id": partner.id,
                    "customer_email": email_to,
                })
            except Exception as error:
                _logger.exception(
                    "Không thể gửi hóa đơn cho giao dịch %s",
                    transaction.transaction_code,
                )
                transaction.email_error = str(error)

    def action_send_email_again(self):
        for transaction in self:
            transaction.write({"email_sent": False, "email_error": False})
            transaction._send_success_email()

    def action_cancel(self):
        self.write({"status": "cancel"})

    def action_reset(self):
        self.write({
            "status": "draft",
            "paid_time": False,
            "qr_content": False,
            "qr_image": False,
            "provider_response": False,
            "email_sent": False,
            "email_sent_time": False,
            "email_error": False,
        })
