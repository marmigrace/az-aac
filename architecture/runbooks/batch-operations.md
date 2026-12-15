---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a private Batch account for disposable pools

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/batch-standard.md) and [standard](../standards/batch.md) before changing the service.

## Irreversible actions

**Removing a pool can lose node-local results. Write completed output to independent storage before removing a task node.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Job submitter representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Require the Batch exception review. Confirm private access for the account and node management paths. Agree quotas, image provenance, task timeout and durable output location.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If tasks stay queued, compare pool allocation, job priority, node registration and quota. Check the task journal before resubmitting failed work.
3. Submit a bounded test job after both endpoints are ready. Compare its output hash and verify a disallowed submitter is refused.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Retain successful outputs, recreate the pool from the reviewed image and rerun only incomplete task identifiers. Reconcile the result manifest.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm worker hours, idle nodes and duplicate task attempts with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| BT-STD-001 | Always | Inspect account access configuration and test approved private client paths. |
| BT-STD-002 | Always | Inspect pool communication mode and successful node registration. |
| BT-STD-003 | Always | Inspect pool network configuration and test required private connectivity. |
| BT-STD-004 | Always | Inspect account authentication modes, role assignments and client authentication tests. |
| BT-STD-005 | Always | Inspect pool identity, scoped roles and evidence of credential-free access. |
| BT-STD-006 | Always | Inspect encryption capabilities for the selected pool and storage configuration. |
| BT-STD-007 | Always | Review quota headroom, node availability and retry or checkpoint tests. |
| BT-STD-008 | Always | Run a task, remove a test node and verify durable results remain available. |
| BT-STD-009 | Always | Inspect recent task failures, pool health and alert delivery. |
| BT-STD-010 | Always | Confirm eligibility by allocation mode and inspect security coverage or approved alternative. |
| BT-STD-011 | Always | Compare pool inventory against current Batch and OS lifecycle guidance. |
| BT-STD-012 | Always | Inspect a representative task run, validated results and rollback procedure. |
| BT-STD-013 | Always | Inspect pool scaling, job cost allocation, utilisation and completion metrics. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Entra ID is recommended for Batch account authentication](https://learn.microsoft.com/en-us/azure/batch/security-best-practices).
