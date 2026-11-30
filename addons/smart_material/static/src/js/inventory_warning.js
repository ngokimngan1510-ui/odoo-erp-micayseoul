/** @odoo-module **/

import { registry } from "@web/core/registry";

const inventoryWarning = {
    async start(env) {

        const response = await fetch(
            "/smart_material/check_alert",
            {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    jsonrpc: "2.0",
                    method: "call",
                    params: {},
                    id: 1,
                }),
            }
        );

        const result = await response.json();

        const count = result.result.count;

        if (!count) {
            return;
        }

        env.services.notification.add(

            `Có ${count} nguyên liệu dưới mức tồn kho.`,

            {

                title: "⚠ Low Stock Warning",

                type: "warning",

                sticky: true,

                buttons: [

                    {

                        name: "View Alerts",

                        primary: true,

                        onClick: () => {

                            env.services.action.doAction(

                                "smart_material.action_material_alert"

                            );

                        },

                    },

                ],

            }

        );

    },
};

registry.category("services").add(
    "inventory_warning",
    inventoryWarning
);