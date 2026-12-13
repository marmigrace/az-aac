---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Reconcile a monthly budget to an owned export

The governance service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/governance/costmanagement-standard.md) and [standard](../standards/cost-management.md) before changing the service.

## Irreversible actions

**A budget notification does not cap consumption. Changing an export path can duplicate charges in reports.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Governance service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Billing owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Agree currency, billing period, amortisation method, recipient and treatment of unallocated costs. Restrict access to the export destination.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a cost spike compare usage dates, new resources, pricing changes and duplicate imports with the source total.
3. Reconcile a closed period by scope and currency. Test notification delivery and verify a repeated file does not double the total.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reload the last reconciled export into a separate reporting partition. Compare totals and retain adjustments before publishing the corrected view.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm unallocated spend, duplicate ingestion and export retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| COST-STD-001 | Always | Inspect export storage network configuration and supported service connectivity. |
| COST-STD-002 | Always | Inspect Azure and billing role assignments and denied-access tests. |
| COST-STD-003 | Always | Inspect export destination protection and access controls. |
| COST-STD-004 | Always | Inspect export schedule, data freshness and rerun procedure. |
| COST-STD-005 | Always | Inspect protected exports and successful historical report reconstruction. |
| COST-STD-006 | Always | Inspect actual and forecast alert settings and tested notification delivery. |
| COST-STD-007 | Always | Inspect audit events, recipient changes and response ownership. |
| COST-STD-008 | Always | Inspect active budget inventory and renewal schedule. |
| COST-STD-009 | Always | Inspect approved allocation logic, effective dates and reconciliation results. |
| COST-STD-010 | Always | Inspect scoped budgets, recipient ownership and action procedures. |
| COST-STD-011 | Always | Inspect allocation rules, actual or amortised basis and invoice reconciliation. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Budgets do not stop resource consumption](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
