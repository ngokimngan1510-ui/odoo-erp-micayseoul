{
    "name": "POS Receipt Custom",
    "version": "17.0.1.0",
    "depends": ["point_of_sale"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_receipt_custom/static/src/xml/order_receipt.xml",
            "pos_receipt_custom/static/src/css/receipt.css",
        ],
    },
    "installable": True,
}