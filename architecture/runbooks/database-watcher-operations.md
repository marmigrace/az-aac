---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Move SQL monitoring away from an existing watcher

The management service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/management/databasewatcher-standard.md) and [standard](../standards/database-watcher.md) before changing the service.

## Irreversible actions

**Removing the old collector before validating its replacement creates a monitoring gap. Preserve historic data and access records.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Management service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Existing watcher representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Export the inventory and compare the planned overlap with the retirement window. Do not create or extend a watcher.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a missing series compare target identifiers, collection interval, permissions and query filters. Hold decommissioning while any alert has no replacement.
3. Compare the same database and time range in both systems. Deliver a synthetic alert to the on-call recipient and verify acknowledgement.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Keep the working collection path where available. Recover dashboards from the export and reconcile residual alert rules before retiring old access.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm overlapping collection, retained stores and old alerts with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DW-STD-001 | Always | Inspect existing paths, store network controls and removal records without changing frozen watchers. |
| DW-STD-002 | Always | Inspect reader roles and deny tests for the retained data store. |
| DW-STD-003 | Always | Inspect store encryption, transport and archive access controls. |
| DW-STD-004 | Always | Compare representative health signals and alert coverage across both solutions. |
| DW-STD-005 | Always | Inspect retention agreement, exported history and representative retrieval tests. |
| DW-STD-006 | Always | Inspect alert mappings and test replacement notifications before removal. |
| DW-STD-007 | Always | Inspect revocation and residual access tests after cutover. |
| DW-STD-008 | Always | Inspect the resource inventory and verify that no new dependency is approved. |
| DW-STD-009 | Always | Inspect dated migration plan, owner and replacement acceptance evidence. |
| DW-STD-010 | Always | Inspect dependency inventory, approved cutover and deletion record. |
| DW-STD-011 | Always | Inspect post-cutover inventory and billing review. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Retirement date is April 30 2027](https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview).
