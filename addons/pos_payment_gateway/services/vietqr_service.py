import urllib.parse
import qrcode
import io
import base64


class VietQRService:

    @staticmethod
    def generate(
        bank_code,
        account_number,
        account_name,
        amount,
        content,
    ):

        bank_code = str(bank_code or "")
        account_number = str(account_number or "")
        account_name = str(account_name or "")
        content = str(content or "")

        account_name = urllib.parse.quote(account_name)
        content = urllib.parse.quote(content)

        qr_url = (
            f"https://img.vietqr.io/image/"
            f"{bank_code}-{account_number}-compact2.png"
            f"?amount={int(amount)}"
            f"&addInfo={content}"
            f"&accountName={account_name}"
        )

    

        return qr_url