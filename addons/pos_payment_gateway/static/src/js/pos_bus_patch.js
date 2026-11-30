/** @odoo-module **/

import { PosBus } from "@point_of_sale/app/bus/pos_bus_service";
import { patch } from "@web/core/utils/patch";

patch(PosBus.prototype, {

    dispatch(message) {
        console.log("BUS MESSAGE", message);
        if (message.type === "payment_success") {

            window.dispatchEvent(
                new CustomEvent("payment_success", {
                    detail: message.payload,
                })
            );

        }

    },

});