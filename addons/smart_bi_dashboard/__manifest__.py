
{
    "name": "Smart BI Dashboard",
    "version": "17.0.1.0.0",
    "category": "Reporting",
    "summary": "Power BI dashboard embedded in Odoo",
    "depends": ["base", "web"],
    "data": [
        "views/bi_dashboard_menu.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "smart_bi_dashboard/static/src/js/bi_dashboard.js",
            "smart_bi_dashboard/static/src/xml/bi_dashboard.xml",
        ],
    },
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
