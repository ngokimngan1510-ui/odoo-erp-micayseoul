{
    "name": "POS Payment Gateway",
    "version": "17.0.1.0.0",
    "summary": "POS QR Payment Gateway",
    "author": "Mi Cay Siêu Nhân",
    "category": "Point of Sale",

    "depends": [
        "base",
        "point_of_sale",
        "account",
        "mail",
        "bus",
    ],

    'data': [

        'security/ir.model.access.csv',
        "data/payment_sequence.xml",

        'views/payment_provider_views.xml',

        'views/payment_transaction_views.xml',

        'views/menu.xml',

    ],
    "assets": {

        "point_of_sale._assets_pos": [

            "pos_payment_gateway/static/src/js/payment_service.js",

            "pos_payment_gateway/static/src/js/payment_popup.js",

            "pos_payment_gateway/static/src/js/payment_screen_patch.js",
            "pos_payment_gateway/static/src/js/pos_bus_patch.js",

            "pos_payment_gateway/static/src/xml/payment_popup.xml",

            "pos_payment_gateway/static/src/xml/payment_screen.xml",

            "pos_payment_gateway/static/src/css/payment.css",

        ],

    },

    
    "installable": True,
    "application": False,
}