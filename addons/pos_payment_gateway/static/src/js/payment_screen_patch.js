/** @odoo-module **/

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { patch } from "@web/core/utils/patch";

import { createTransaction } from "./payment_service";
import { QRPaymentPopup } from "./payment_popup";

patch(PaymentScreen.prototype, {

    async createQRPayment() {

        const order = this.currentOrder;

        const tx = await createTransaction(
            order.name,
            order.get_total_with_tax()
        );
        console.log("TX =", tx);
        console.log("TX ID =", tx.id);
        const popupResult = await this.popup.add(QRPaymentPopup,{
            transactionId: tx.id,
            qr: tx.qr,
            reference: tx.reference,
            amount: tx.amount,
        });

        if (popupResult.confirmed){

            const paymentMethod =
                this.pos.payment_methods.find(
                    (m)=>m.name==="QR Payment"
                );

            order.add_paymentline(paymentMethod);

            order.selected_paymentline.set_amount(
                order.get_total_with_tax()
            );

            await this.validateOrder();

        }

    },

});