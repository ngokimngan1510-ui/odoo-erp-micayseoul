# Power BI Integration Notes

## 1. Purpose

The project includes a `smart_bi_dashboard` add-on intended to provide an entry point to a Power BI report from within Odoo. This document separates report embedding from data extraction and refresh.

## 2. Logical data flow

```mermaid
flowchart LR
    A[Odoo operational records] --> B[Configured data source / connector]
    B --> C[Power BI semantic model / dataset]
    C --> D[Power BI report]
    E[Odoo smart_bi_dashboard action] --> D
    F[Authorized manager] --> E
```

Confirm the exact connector, dataset, and refresh configuration before using this diagram as a description of the live environment.

## 3. Two separate integration concerns

### A. Data connection and refresh

This determines how Odoo data becomes available to Power BI.

Document the actual implementation:

- Data source: PostgreSQL, export file, API, or another connector.
- Source tables/views or API endpoints used.
- Credentials and permissions.
- Refresh method: manual, scheduled, gateway-based, or another configured method.
- Expected refresh interval and last successful refresh.
- Reconciliation checks between Odoo and Power BI.

An embedded report does not automatically refresh its dataset whenever an Odoo order is created. Dataset refresh depends on the configured data connection and refresh schedule.

### B. Report embedding in Odoo

The `smart_bi_dashboard` add-on may provide an Odoo menu or client action that displays the Power BI report.

Validate:

- The menu/action is visible to the intended Odoo users.
- The report opens in the target Odoo view.
- The user has the necessary Power BI access.
- The browser does not block the embed due to frame/security policy.
- The report does not expose data to unauthorized users.
- The behavior is documented for both authorized and unauthorized accounts.

## 4. Suggested KPI candidates

Select KPIs only when the required data is available and definitions are agreed.

| KPI | Example definition | Business use |
|---|---|---|
| Sales revenue | Sum of eligible completed sales for the selected period | Monitor sales |
| Number of orders | Count of eligible orders | Understand transaction volume |
| Average order value | Eligible sales revenue / eligible order count | Track average basket value |
| Ingredient usage | Sum of material quantities recorded for the period | Monitor consumption |
| Stock variance | Physical count minus recorded stock, using a consistent sign convention | Identify discrepancies |
| Recorded loss | Sum of approved loss quantities or values | Review waste |
| Low-stock items | Count of items below configured thresholds | Support replenishment |

The KPI definition must specify date basis, order states, currency, taxes, returns/refunds, and unit conversions where applicable.

## 5. Data validation checklist

- [ ] Confirm source connection and refresh method.
- [ ] Record the dataset/report name and owner.
- [ ] Reconcile a sample period's sales totals between Odoo and Power BI.
- [ ] Check timezone and date filtering.
- [ ] Check order states, refunds, and cancelled transactions.
- [ ] Confirm material units and conversions.
- [ ] Record the last refresh timestamp and any refresh failures.
- [ ] Restrict report access to authorized users.
- [ ] Avoid storing sensitive report URLs or tokens in public files.
- [ ] Never use Publish to web for private business data.

## 6. Current implementation notes to complete

Fill in only after checking the live setup:

- Data source / connector: `TODO`
- Dataset or semantic model: `TODO`
- Refresh method and frequency: `TODO`
- Last verified refresh: `TODO`
- Reconciliation test result: `TODO`
- Odoo menu/action path: `TODO`
- Access control result: `TODO`

## 7. Known limitation

If the report is visible inside Odoo but the values stop at an earlier date, investigate the data connection, dataset refresh history, gateway/credentials, date range, filters, and source query separately. UI embedding and data freshness are different concerns.
