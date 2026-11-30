from odoo import fields, models


class PosPaymentProvider(models.Model):
    _name = "pos.payment.provider"
    _description = "POS Payment Provider"

    name = fields.Char(
        string="Provider Name",
        required=True,
    )

    active = fields.Boolean(
        default=True,
    )

    provider_type = fields.Selection(
        [
            ("sepay", "SePay"),
        ],
        default="sepay",
        required=True,
    )

    api_key = fields.Char(
        string="API Key",
        required=True,
    )

    webhook_secret = fields.Char(
        string="Webhook Secret",
    )

    bank_code = fields.Char(
        string="Bank Code",
        required=True,
        help="Ví dụ: TPB",
    )

    bank_account = fields.Char(
        string="Bank Account",
        required=True,
    )

    account_name = fields.Char(
        string="Account Name",
        required=True,
    )