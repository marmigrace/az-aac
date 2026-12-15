---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Inventory an existing SQL Server through Azure Arc

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/sqlserver-arc.md) and [standard](../standards/sql-server-enabled-by-arc.md) before changing the service.

## Irreversible actions

**Duplicate management paths can schedule conflicting maintenance. Keep the original host and database recovery controls active during onboarding.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Registered server representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Reconcile host identity, connected machine mode, SQL extension, outbound destinations and the existing patch schedule.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When inventory stops, compare connected machine heartbeat, extension status and proxy connectivity. Test database availability independently.
3. Match the instance name, edition and inventory timestamp to the guest. Check the approved reader can view inventory without changing server settings.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the last working extension and network settings through the host owner. Reconcile instance and licence records without deleting the guest.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm SQL licensing, optional management features and telemetry with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ARCSQL-STD-001 | Always | Inspect host agent dependencies and test registration and telemetry flows. |
| ARCSQL-STD-002 | Always | Inspect extension identity, SQL privileges and supported least-privilege mode. |
| ARCSQL-STD-003 | Always | Inspect Azure role assignments and denied operator tests. |
| ARCSQL-STD-004 | Always | Inspect SQL configuration and verify encrypted client sessions. |
| ARCSQL-STD-005 | Always | Inspect key escrow and demonstrate recovery of an encrypted test backup. |
| ARCSQL-STD-006 | Always | Inspect database failover design and disconnected operation tests. |
| ARCSQL-STD-007 | Always | Review SQL backup jobs and perform a point-in-time recovery test where required. |
| ARCSQL-STD-008 | Always | Inspect health signals and simulated disconnection alert delivery. |
| ARCSQL-STD-009 | Always | Verify feature eligibility, security coverage and alert delivery. |
| ARCSQL-STD-010 | Always | Inspect support matrix, lifecycle and full agent mode evidence. |
| ARCSQL-STD-011 | Always | Inspect authorised scope, change record, credential revocation and rollback plan. |
| ARCSQL-STD-012 | Always | Inspect declared licence type, entitlement and billing reconciliation. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Arc connected machine network requirements apply](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/prerequisites).
