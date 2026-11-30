{
    'name': 'Material Management',
    'version': '17.0.2.0.0',
    'summary': 'Material Management for POS',

    'description': """
Material Management
=========================

Features:
- Material Consumption
- Inventory Loss
- Low Stock Alert
- Dashboard
    """,

    'author': 'Kim Ngan',
    'website': '',

    'category': 'Inventory',

    'license': 'LGPL-3',

    'depends': [
        'base',
        'stock',
        'mrp',
        'point_of_sale',
        'purchase'
    ],

    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'data/cron.xml',

        'views/material_history_views.xml',
        'views/material_loss_views.xml',
        'views/material_alert_views.xml',
        'views/menu.xml',
        'views/product_views.xml',
        
    ],
    'assets': {

        'web.assets_backend': [

            'smart_material/static/src/js/inventory_warning.js',

        ],

    },

    'installable': True,
    'application': True,
}