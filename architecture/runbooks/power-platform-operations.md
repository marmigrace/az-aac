---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Restrict a business connector to its intended backend

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/powerplatform-standard.md) and [standard](../standards/power-platform.md) before changing the service.

## Irreversible actions

**Changing a connector rule can suspend dependent flows. Preserve the previous managed solution and an inventory of running processes.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Business maker representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm environment ownership, network support, connector restrictions and the service identity behind each reference. Test controls in a disposable environment.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a suspended flow compare environment policy changes, connection references, account state and the last completed transaction.
3. Run a synthetic transaction through the permitted connector and attempt a prohibited connector combination. Verify only the approved transaction reaches the backend.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the reviewed solution and bindings through the environment owner. Reconcile unfinished runs before resuming schedules. Keep prohibited paths closed.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm user licensing, connector entitlements and capacity use with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| PP-STD-001 | Always | Inspect connector allowlists, private connectivity support and denied-path tests. |
| PP-STD-002 | Always | Inspect environment inventory, ownership and access assignments. |
| PP-STD-003 | Always | Inspect connector authentication, ownership, credential lifecycle and fallback approval. |
| PP-STD-004 | Always | Inspect transport, data storage and secure input and output settings where supported. |
| PP-STD-005 | Always | Inspect workload targets, dependency map and load or failure tests. |
| PP-STD-006 | Always | Inspect backup scope, solution exports and representative restore results. |
| PP-STD-007 | Always | Inspect audit access, failure telemetry and tested alerts. |
| PP-STD-008 | Always | Inspect effective data policies and negative transfer tests. |
| PP-STD-009 | Always | Inspect connector inventory, entitlement and lifecycle review. |
| PP-STD-010 | Always | Inspect impact assessment, test environment results and staged rollout approval. |
| PP-STD-011 | Always | Inspect capacity usage, licence allocation and budget review. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A data policy violation can suspend or quarantine an app, flow or chatbot](https://learn.microsoft.com/en-us/power-platform/admin/wp-data-loss-prevention).
