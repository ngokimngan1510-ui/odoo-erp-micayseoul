# Implementation Status and Evidence

## 1. Purpose

This matrix prevents the portfolio from describing planned functionality as fully implemented. Update it after reviewing the current code and running tests.

## 2. Component status

| Component | Known from project context | Must be verified before claiming completion |
|---|---|---|
| Odoo 17 Community | Current development environment uses Odoo 17 Community | Exact build/version and clean installation |
| Docker / PostgreSQL | Local Docker environment and PostgreSQL database are used | Clean setup from the public repository |
| `smart_material` | Add-on folder exists; intended for material management | Models, views, permissions, automatic triggers, stock integration, low-stock behavior |
| `pos_receipt_custom` | Add-on folder exists; intended to customize POS receipt | Assets load correctly and receipt output is correct |
| `pos_payment_gateway` | Add-on folder exists; related to SePay/VietQR scope | Real/sandbox callback, signature validation, payment states, idempotency, failure handling |
| `smart_bi_dashboard` | Add-on folder exists; intended to embed Power BI in Odoo | Menu/action works and report access is secured |
| Power BI data refresh | Power BI report exists and is used in the project | Source connector, refresh schedule, gateway/credentials, date coverage, reconciliation |
| Business analysis documents | Academic report includes business analysis and process design | Public-safe versions, no personal/team data without permission |
| Automated tests | Not established by folder existence alone | Actual test suite and passing results |

## 3. Evidence required

For each feature, keep evidence such as:

- Relevant source file path and commit.
- Screenshot of the feature running.
- Test ID and test result.
- Logs or sanitized sample output where useful.
- Known limitations and reproduction steps.

## 4. Recommended status vocabulary

- **Implemented & tested:** source exists and a reproducible test passed.
- **Implemented, not fully tested:** source exists but full validation is incomplete.
- **Prototype / partial:** basic behavior exists, but important scenarios remain.
- **Designed / proposed:** documented in analysis or design, not implemented.
- **Blocked:** cannot be tested because a dependency or credential is unavailable.
- **Not implemented:** no current implementation.

## 5. Portfolio wording examples

Prefer precise statements:

- “Analyzed AS-IS and TO-BE workflows for POS, purchasing, inventory, stocktaking, and payment.”
- “Developed custom Odoo add-ons for material management, receipt customization, payment workflow, and dashboard access.” Use this only to the extent supported by the actual code.
- “Embedded a Power BI report entry point in Odoo; dataset refresh and access depend on Power BI configuration.” Use if verified.
- “Designed test scenarios for payment status, duplicate callbacks, stock variance, and reporting reconciliation.”

Avoid claims such as “fully automated real-time inventory,” “production-ready payment gateway,” or “real-time Power BI” unless supported by end-to-end test evidence.
