---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a private migration window for MySQL

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/migration-standard.md) and [standard](../standards/database-migration-service.md) before changing the service.

## Irreversible actions

**After new writes reach the target, switching back can lose transactions. Permit only one writer and record the cutover boundary.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Migration operator representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The proposed source and target use MySQL. If the design changes, reassess DMS-STD-002, DMS-STD-016 before proceeding.

Verify exact source and target version support, network paths, transfer method, maintenance window and a tested return point. Stop if the service does not support the pair.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. On stalled progress inspect task state, source load, network path and target capacity. Freeze cutover until the last consistent checkpoint is known.
3. Rehearse a small transfer and compare row counts, hashes and application totals. Record elapsed time and confirm the original source remains recoverable.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Keep the source authoritative before cutover. After target writes, reconcile the delta under database owner supervision before permitting a return.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm service hours, temporary storage and overlapping database capacity with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DMS-STD-001 | Always | Compare traffic tests with the approved path list for the chosen migration mode. |
| DMS-STD-003 | Always | Compare source, staging and target grants with the documented prerequisites and expiry. |
| DMS-STD-004 | The migration cannot use managed identity. | Inspect protected references and redacted logs. Check who can retrieve the secret. |
| DMS-STD-005 | Always | Review negotiated protocols from source through staging to target against GR-002. |
| DMS-STD-006 | The migration uses staged files. | Check the storage encryption record and the restore operator’s access to required keys. |
| DMS-STD-007 | Always | Check an interruption drill establishes a safe resume or restart point for the chosen mode. |
| DMS-STD-008 | Always | Check the rollback decision names the owner, stop criteria and treatment of writes after cutover. |
| DMS-STD-009 | Always | Check schema, keys, totals and representative values. Include computed columns and nulls with defaults for offline moves to Azure SQL Database. |
| DMS-STD-010 | Always | Check the transfer progress record and a tested escalation at the agreed no-progress threshold. |
| DMS-STD-011 | The migration uses staged files. | Verify a test read outside the transfer window reaches the security responder. |
| DMS-STD-012 | Always | Record the current scenario entry, tool and support status against the exact deployment. |
| DMS-STD-013 | Always | Check removal records and a failed access test after handover. |
| DMS-STD-014 | Always | Match staging inventory with deletion records and any authorised retention holds. |
| DMS-STD-015 | Always | Check the recorded write freeze before an offline copy or before final online synchronisation. |
| DMS-STD-017 | Always | Compare measured throughput, outage duration and overlapping resource charges with the approved plan. |
| DMS-STD-018 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The supported pair depends on the migration mode](https://learn.microsoft.com/en-us/azure/dms/resource-scenario-status).
