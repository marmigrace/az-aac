---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Register an existing SQL Server VM for managed oversight

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/databasevm-standard.md) and [standard](../standards/database-engines-on-vms.md) before changing the service.

## Irreversible actions

**A licence change affects billing. Registration is no substitute for a recoverable database or an independent copy of the transaction log.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Database owner representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The registration covers SQL Server on Windows only. If the design changes, reassess DBVM-STD-007, DBVM-STD-010, DBVM-STD-011 before proceeding.

Confirm edition, entitlement, agent compatibility and the owner of database backups. Exclude Oracle hosts from this registration.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When registration is unhealthy, compare extension status and guest logs with an independent database query. Keep application incidents separate from agent incidents.
3. Compare the registered VM ID and licence with the approved host. Restore a synthetic database separately and check a committed transaction.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Recover the agent configuration through the SQL platform owner. For database loss, restore an isolated copy and reconcile logs before switching clients.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm VM compute, database licensing, disks and backup storage with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| DBVM-STD-001 | Always | Check host and subnet rules. Test from an allowed client and a denied network. |
| DBVM-STD-002 | Always | Check that client networks cannot use administrative ports or connect to replica management endpoints. |
| DBVM-STD-003 | Always | Check effective engine privileges and a denied administrative operation from the application. |
| DBVM-STD-004 | Always | Inspect the negotiated protocol on each client and replication path. Test rejection of unprotected connections. |
| DBVM-STD-005 | Always | Check an isolated restore using the protected key material held outside the source machine. |
| DBVM-STD-006 | The SQL Server deployment uses availability groups. | Check replica placement, listener reconnection and committed data after the simulated outage. |
| DBVM-STD-008 | Always | Inspect a timed host loss exercise and a successful application transaction. |
| DBVM-STD-009 | The host runs SQL Server on Windows. | Check the backup chain for the selected recovery model and a successful restore to the agreed recovery point. |
| DBVM-STD-012 | Always | Confirm a missed backup or log gap reaches the database operator before the recovery window expires. |
| DBVM-STD-013 | Always | Find a controlled permission change in the protected audit destination with actor, object and time. |
| DBVM-STD-014 | The host is eligible for Defender for Servers. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. |
| DBVM-STD-015 | The machine runs an eligible SQL Server instance. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. |
| DBVM-STD-016 | Always | Match the installed versions and edition to the current support records for the application and database. |
| DBVM-STD-017 | Always | Check a representative upgrade record with rollback criteria and application tests. |
| DBVM-STD-018 | Always | Check the licence owner’s calculation for each active and standby host against the proposed size. |
| DBVM-STD-019 | Always | Compare measured data and log latency with both machine and disk limits and the proposed cost. |
| DBVM-STD-020 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Network security groups can control traffic for SQL Server virtual machines](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/security-considerations-best-practices).
