
/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";

export class SmartBIDashboard extends Component {
    static template = "smart_bi_dashboard.BIDashboard";
}

registry.category("actions").add(
    "smart_bi_dashboard",
    SmartBIDashboard
);
