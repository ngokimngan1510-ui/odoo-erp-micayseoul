# Solution Design — Odoo 17 Community

## 1. Design principles

- Keep custom business logic in separate Odoo add-ons.
- Prefer standard Odoo configuration when it satisfies the business requirement.
- Keep credentials and environment-specific values outside source control.
- Document integration boundaries and failure scenarios.
- Separate **designed**, **implemented**, and **tested** functionality.

## 2. High-level architecture

```mermaid
flowchart TB
    U[Cashier / Inventory Staff / Manager] --> O[Odoo 17 Community]
    O --> STD[Standard Odoo Apps: POS, Inventory, Purchase, Manufacturing]
    O --> SM[smart_material]
    O --> RC[pos_receipt_custom]
    O --> PG[pos_payment_gateway]
    O --> BI[smart_bi_dashboard]
    O --> DB[(PostgreSQL)]
    DB --> ETL[Configured connection / data preparation]
    ETL --> PBI[Power BI dataset and report]
    BI --> PBI
```

The diagram is conceptual. Verify the actual module dependencies and data path in the repository and Docker configuration.

## 3. Custom add-on inventory

| Add-on | Business purpose | Technical areas to inspect |
|---|---|---|
| `smart_material` | Material consumption, history, loss/variance, and stock monitoring | Python models, access CSV, XML views, business methods, dependencies |
| `pos_receipt_custom` | Adapt POS receipt presentation | XML templates, JavaScript assets, manifest, asset bundles |
| `pos_payment_gateway` | Custom payment workflow related to SePay/VietQR scope | Controllers, models, callback validation, configuration, logs, error handling |
| `smart_bi_dashboard` | Provide an Odoo menu/action to open a Power BI report | XML menu/action, client action, iframe/report URL handling, access controls |

The table describes the role of each add-on based on the project scope. Actual behavior should be confirmed by inspecting the source files and running test cases.

## 4. Suggested add-on structure

Typical Odoo add-on structure:

```text
addon_name/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── ...
├── views/
│   └── ...
├── security/
│   └── ir.model.access.csv
├── static/
│   └── src/
│       ├── js/
│       ├── xml/
│       └── ...
└── data/
    └── ...
```

Not every add-on needs every folder. Preserve the real module structure; do not create empty folders solely to match this example.

## 5. Core data concepts

Potential business entities include:

- Product / menu item
- Ingredient / material
- Unit of measure
- Bill of Materials (BOM) or recipe definition
- POS order and order lines
- Inventory movement / stock quantity
- Material usage history
- Stock loss or variance record
- Payment transaction reference and status
- Power BI dataset/report

These are conceptual entities. Use the actual Odoo model names and custom model names from source code in the final technical documentation.

## 6. Data and integration boundaries

### Odoo ↔ PostgreSQL

Odoo reads and writes operational data through its ORM and configured database connection. Avoid making direct production database edits for normal business operations.

### Payment service ↔ Odoo

If the payment module receives callbacks, verify the callback source and transaction details before changing payment status. Keep secrets in environment variables or a local configuration excluded from Git.

### PostgreSQL / data connection ↔ Power BI

Document which connector or extraction mechanism is actually used, which tables/views are read, refresh frequency, and how credentials are stored. Do not describe the data path as real-time unless tested and demonstrated.

### Odoo ↔ embedded Power BI report

The Odoo menu/action may open a report inside the UI. Report authorization and data permissions still depend on Power BI settings. Do not use public embedding for confidential business data.

## 7. Security checklist

- [ ] No passwords, API keys, access tokens, or webhook secrets committed.
- [ ] No database dump or production data committed.
- [ ] No customer personal data or confidential restaurant records committed.
- [ ] Payment callbacks are authenticated/validated if applicable.
- [ ] User groups and model access rules are reviewed.
- [ ] Power BI report permissions are checked.
- [ ] Public repository does not contain a sensitive report URL or tenant details.
- [ ] Odoo core files are not modified to implement custom behavior.

## 8. Deployment notes

The described local setup uses Windows, Docker, Odoo 17 Community, PostgreSQL, and an extra-addons mount. Exact container names, ports, passwords, database names, and host paths should be documented in a private local `.env` or deployment note, not hard-coded in public documentation.
