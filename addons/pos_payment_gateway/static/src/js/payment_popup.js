/** @odoo-module **/

import { AbstractAwaitablePopup } from "@point_of_sale/app/popup/abstract_awaitable_popup";
import { checkStatus } from "./payment_service";

export class QRPaymentPopup extends AbstractAwaitablePopup {

    static template = "pos_payment_gateway.QRPaymentPopup";

    setup() {

        super.setup();

        console.log("POPUP PROPS =", this.props);

        console.log(
            "Transaction ID =",
            this.props.transactionId
        );

        this.timer = setInterval(async () => {
            console.log(this.props.transactionId);
            const status = await checkStatus(this.props.transactionId);
            console.log("STATUS =", status);
            console.log(
                "Checking transaction =",
                this.props.transactionId
            );

            if (status === "success") {

                clearInterval(this.timer);

                this.confirm();

            }

        }, 1000);

    }

    willUnmount() {

        clearInterval(this.timer);

        super.willUnmount();

    }

}

export default QRPaymentPopup;