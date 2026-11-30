# Business Process Analysis — AS-IS / TO-BE

## 1. Purpose

This document summarizes the main restaurant workflows described in the project report. The diagrams use Mermaid flowcharts to make the process logic readable in GitHub. They are **simplified process representations**, not formal BPMN 2.0 exports.

## 2. AS-IS: sales and inventory visibility

The report describes sales being supported by POS, while some inventory, ingredient consumption, stocktaking, and reconciliation work may be completed manually or in spreadsheets.

```mermaid
flowchart TD
    A[Customer places order] --> B[Cashier records order in POS]
    B --> C[Order is completed]
    C --> D[Sales data available in POS]
    D --> E[Staff separately update or review inventory records]
    E --> F[Manual stocktaking / spreadsheet comparison]
    F --> G[Manager reviews discrepancies and sales]
```

### Pain points

- Sales and material records may require separate reconciliation.
- Manual data entry creates opportunities for errors.
- Ingredient-level consumption and stock discrepancies can be difficult to trace.
- Management reporting may require additional data preparation.

## 3. TO-BE: sales and material management

```mermaid
flowchart TD
    A[Customer places order] --> B[Cashier records order in Odoo POS]
    B --> C[Order is validated]
    C --> D[Sales transaction is recorded]
    D --> E[Material-consumption logic / BOM]
    E --> F[Inventory or material records updated]
    F --> G[Manager reviews stock and usage]
    G --> H{Stock below configured threshold?}
    H -- Yes --> I[Review replenishment suggestion]
    H -- No --> J[Continue monitoring]
```

**Implementation note:** The exact trigger that updates material records must be verified against the current custom code and test behavior. Standard Odoo BOM configuration alone does not prove that a POS order automatically consumes every ingredient.

## 4. Purchasing and receiving

```mermaid
flowchart TD
    A[Identify replenishment need] --> B[Review stock and demand]
    B --> C[Prepare purchase order]
    C --> D[Supplier delivers ingredients]
    D --> E[Count and inspect received quantity]
    E --> F{Quantity / quality acceptable?}
    F -- Yes --> G[Validate receipt in Odoo]
    G --> H[Inventory quantity updated]
    F -- No --> I[Record discrepancy and resolve with supplier]
```

The flow represents the proposed target process. Confirm the actual use of Purchase and Inventory documents in the current environment before treating all steps as implemented.

## 5. Stocktaking and loss tracking

```mermaid
flowchart TD
    A[Start stock count] --> B[Count physical ingredients]
    B --> C[Compare physical and recorded quantities]
    C --> D{Variance exists?}
    D -- No --> E[Close stock count]
    D -- Yes --> F[Investigate possible cause]
    F --> G[Record reason / loss record where supported]
    G --> H[Approve and adjust stock according to policy]
    H --> I[Review variance history]
```

Suggested variance categories include preparation waste, spoilage, incorrect recording, damaged goods, and unexplained difference. These are suggested categories; use only those supported by the implementation and the restaurant's procedures.

## 6. Electronic payment workflow

```mermaid
sequenceDiagram
    actor Cashier
    participant POS as Odoo POS
    participant Pay as Payment service
    participant DB as Odoo database

    Cashier->>POS: Create order and select payment method
    POS->>Pay: Initiate payment / display QR (if implemented)
    Pay-->>POS: Payment result or callback (if implemented)
    POS->>DB: Record verified payment status
    POS-->>Cashier: Display final status
```

This is a target integration sequence, not evidence that a live bank/payment connection is active. Before production use, validate callback signatures, transaction references, amount/currency matching, duplicate callbacks, timeout handling, and reconciliation.

## 7. Power BI reporting flow

```mermaid
flowchart LR
    A[Odoo operational data] --> B[Configured data connection / refresh process]
    B --> C[Power BI dataset and report]
    C --> D[Power BI access control]
    D --> E[Dashboard entry point in Odoo]
    E --> F[Authorized manager views report]
```

Embedding a report in Odoo provides an access point. It does not by itself guarantee that the report data is live or refreshed after every transaction.

## 8. BA handoff artifacts

Recommended artifacts to keep alongside these diagrams:

- Business requirements list and acceptance criteria.
- Current and target BPMN diagrams created in a BPMN tool.
- Fit-gap matrix: requirement, standard Odoo capability, customization, and status.
- Test scenarios with evidence and defect notes.
- Role/access matrix.
- Decision log for process assumptions and unresolved questions.
