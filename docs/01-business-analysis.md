# Business Analysis — Mì Cay Seoul Odoo ERP

## 1. Business context

The project studies the restaurant operations of Mì Cay Seoul, focusing on the Nguyễn Gia Trí branch in Ho Chi Minh City. The academic report describes a restaurant environment in which POS supports sales, while some inventory, ingredient-consumption, stocktaking, and reporting activities may require manual work or spreadsheets.

The purpose is to analyze the current business processes and design an Odoo-based solution that improves visibility across sales, purchasing, inventory, material usage, payments, and reporting.

> This is an academic and portfolio case study. It should not be presented as an official production deployment for the restaurant.

## 2. Business problems

| ID | Observed / analyzed problem | Business impact | Proposed response |
|---|---|---|---|
| BA-01 | Sales and inventory activities are not always connected in one workflow | Extra reconciliation and risk of inconsistent records | Use Odoo POS and Inventory workflows |
| BA-02 | Ingredient consumption is difficult to track at recipe level | Limited visibility into theoretical material usage | Define product recipes/BOM and track material consumption where supported |
| BA-03 | Stocktaking relies on manual counting and comparison | Time-consuming process and potential counting errors | Record stock counts and investigate variances |
| BA-04 | Losses and discrepancies are difficult to analyze consistently | Reduced visibility into waste and operational causes | Record stock discrepancies/loss reasons where implemented |
| BA-05 | Replenishment decisions may depend on manual monitoring | Risk of stockouts or excess inventory | Configure reorder rules and low-stock monitoring where implemented |
| BA-06 | Reporting data may be separated from daily operations | Management needs additional effort to prepare reports | Connect operational data to Power BI reporting |
| BA-07 | Electronic payment status needs to be reconciled with sales | Risk of incomplete payment confirmation or manual reconciliation | Design and test the payment workflow before production use |

## 3. Objectives

### General objective

Analyze the restaurant's operational processes and develop an Odoo-based solution concept to improve inventory control, material consumption visibility, and access to business reporting.

### Specific objectives

- Document the current sales, purchasing, receiving, inventory, stocktaking, and payment processes.
- Model current and proposed workflows using AS-IS / TO-BE process diagrams.
- Map business requirements to standard Odoo modules and custom add-ons.
- Define material recipes/BOM and inventory control requirements.
- Identify controls for stock discrepancies, low stock, and payment status.
- Provide a reporting path from operational data to Power BI.
- Define functional tests to validate the implementation.

## 4. Stakeholders and roles

| Stakeholder | Main interest / responsibility |
|---|---|
| Restaurant manager | Review sales, stock, losses, and business performance |
| Cashier | Process POS orders and payments |
| Warehouse / inventory staff | Receive ingredients, maintain stock records, and perform stock counts |
| Purchasing staff | Prepare purchasing requests and coordinate supplier receipts |
| System administrator | Manage users, access rights, configuration, and technical operation |
| Project analyst / implementer | Elicit requirements, model workflows, map requirements to Odoo, document and test the solution |

Roles are a proposed functional view. Actual user groups and access rights should be verified in the running Odoo database.

## 5. Functional requirements

| ID | Requirement | Priority | Validation idea |
|---|---|---|---|
| FR-01 | The system shall record restaurant sales through POS | High | Create and confirm a test order |
| FR-02 | The system shall support recording incoming inventory | High | Validate a receipt and resulting stock movement |
| FR-03 | The system shall support product and ingredient master data | High | Create/edit products and units of measure |
| FR-04 | The solution shall define recipes/BOM for applicable menu items | High | Inspect BOM configuration and component quantities |
| FR-05 | The solution shall provide a way to record or review material usage | High | Verify material records after the applicable business event |
| FR-06 | The solution shall support stock counting and discrepancy review | High | Compare recorded quantity with a test count |
| FR-07 | The solution shall support low-stock monitoring where configured | Medium | Test an item below its configured threshold |
| FR-08 | The solution shall provide a POS receipt adapted to the use case | Medium | Complete a test sale and inspect receipt output |
| FR-09 | The payment add-on shall present a payment workflow appropriate to its implemented scope | High | Test pending, success, failure, and duplicate callback cases if applicable |
| FR-10 | The system shall provide access to a Power BI report from Odoo | Medium | Open the dashboard using an authorized account |
| FR-11 | Access to business functions shall be controlled by user permissions | High | Test permitted and prohibited actions with separate users |

**Status:** These are business requirements and testable expectations, not proof that every requirement is currently implemented.

## 6. Non-functional considerations

- **Security:** Credentials and tokens must be kept outside source control.
- **Data integrity:** Inventory and payment changes should be traceable.
- **Usability:** Common cashier and inventory tasks should be understandable to their intended users.
- **Maintainability:** Custom behavior should live in add-ons rather than modifications to Odoo core.
- **Reliability:** Payment callbacks and inventory operations require error handling and duplicate-event protection where relevant.
- **Reporting consistency:** Report totals must be reconciled with their source data and refresh schedule.
- **Performance:** Test with representative data before making performance claims.

## 7. Assumptions and exclusions

- This is a portfolio / academic case study, not an official production system.
- The process models describe the intended business workflow and should be compared with actual operations before deployment.
- Real payment processing, accounting compliance, HR functionality, and production security are not assumed to be complete.
- No hardware or network infrastructure design is included.
