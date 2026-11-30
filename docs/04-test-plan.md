# Functional Test Plan

## 1. Purpose

This plan defines a starting set of tests for validating the business workflows and custom add-ons. It is a test template; results must be recorded only after executing the tests in the current environment.

## 2. Test environment

Record before execution:

| Field | Value to record |
|---|---|
| Odoo version | Odoo 17 Community (confirm exact build) |
| Deployment | Docker Desktop on Windows |
| Database | Use a non-production test database |
| Add-on version / Git commit | Record commit hash |
| Tester and date | Record tester and test date |
| Dataset | Sample products, ingredients, users, and orders |

## 3. Test scenarios

| Test ID | Area | Steps | Expected result | Status |
|---|---|---|---|---|
| TC-01 | POS | Create a test order and confirm it | Order is recorded and visible in POS/order history | Not run |
| TC-02 | Receipt | Complete a sale and inspect the printed/preview receipt | Receipt displays expected fields and formatting | Not run |
| TC-03 | Receiving | Create a receipt for a test ingredient and validate it | Stock changes according to the validated receipt | Not run |
| TC-04 | BOM | Open a configured recipe/BOM | Components and quantities match the test recipe | Not run |
| TC-05 | Material usage | Complete the relevant business event | Material usage is recorded according to implemented logic | Not run |
| TC-06 | Stocktaking | Enter a physical count different from recorded stock | System shows a variance or supports discrepancy review | Not run |
| TC-07 | Loss tracking | Create a test loss/variance record | Record saves and can be retrieved by authorized user | Not run |
| TC-08 | Low-stock rule | Set a test product below a configured threshold | Expected warning/reordering behavior appears, if configured | Not run |
| TC-09 | Payment pending | Start a test payment | Pending state is displayed or recorded as designed | Not run |
| TC-10 | Payment success | Simulate or execute an authorized sandbox success response | Payment status changes only after valid confirmation | Not run |
| TC-11 | Payment failure | Simulate a failed or rejected payment | Failed status is handled without falsely marking order paid | Not run |
| TC-12 | Duplicate callback | Send the same callback twice in a sandbox | Duplicate event does not create duplicate payment effects | Not run |
| TC-13 | BI access | Open dashboard as an authorized user | Report loads when the account has required permission | Not run |
| TC-14 | BI access control | Open dashboard with an unauthorized account | Access is denied or handled according to configured permissions | Not run |
| TC-15 | Restart | Restart Docker services and access Odoo again | Services recover and data remains available | Not run |
| TC-16 | Access rights | Test permitted and prohibited actions with different users | Access follows configured groups and rules | Not run |

## 4. Defect log template

| Defect ID | Test ID | Steps to reproduce | Actual result | Expected result | Severity | Status |
|---|---|---|---|---|---|---|
| BUG-001 | TC-XX | Describe reproducible steps | Record actual behavior | Record expected behavior | Low / Medium / High / Critical | Open |

## 5. Evidence checklist

For each completed test, capture:

- Test ID and date.
- Initial conditions and sample records.
- Steps performed.
- Expected and actual results.
- Screenshot or sanitized log.
- Pass / Fail / Blocked.
- Defect ID if the test fails.

## 6. Acceptance criteria

A test should be marked **Pass** only when the observed result matches the expected result and evidence has been saved. If a test was not executed, keep the status as **Not run**. If an external service or credential is unavailable, use **Blocked** and state the reason.

Do not claim that payment integration, automatic material deduction, or Power BI refresh is fully validated unless end-to-end evidence exists.
