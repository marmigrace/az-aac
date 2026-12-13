---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Connect a private Oracle workload across provider boundaries

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/oracle-managed.md) and [standard](../standards/oracle-database-at-azure.md) before changing the service.

## Irreversible actions

**Removing a tenancy link or database resource can break management or access. Record both provider identifiers and the last verified restore point privately.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Application tier representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm commercial entitlement, tenancy link, address ownership, name resolution and independent database recovery arrangements.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When sessions fail, correlate private name resolution and routing with listener health and service incidents in both provider domains.
3. Connect from an approved test host and deny access from a separate segment. Compare a restored transaction with the original commit record.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Use the agreed database recovery procedure to restore a separate target. Confirm transaction consistency with the database owner before switching the client alias.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm database infrastructure, Oracle licences and reserved capacity with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| ODA-STD-001 | Always | Inspect delegated network design, DNS, effective rules and denied access tests. |
| ODA-STD-002 | Always | Review both identity inventories and test approved administrator access. |
| ODA-STD-003 | Always | Inspect database grants and negative privilege tests. |
| ODA-STD-004 | Always | Inspect database listener configuration and verify encrypted connections. |
| ODA-STD-005 | Always | Inspect key owners, rotation, access and recovery evidence. |
| ODA-STD-006 | Always | Review database configuration, zone or site design and failover results. |
| ODA-STD-007 | Always | Restore to an isolated destination and verify data integrity against recovery targets. |
| ODA-STD-008 | Always | Inspect telemetry coverage, escalation routes and tested alerts. |
| ODA-STD-009 | Always | Inspect audit configuration, threat monitoring and investigation ownership. |
| ODA-STD-010 | Always | Inspect vendor support and commercial entitlement records. |
| ODA-STD-011 | Maintenance or migration | Inspect change ownership, rollback method and tested recovery plan. Identify the provider responsible for each maintenance or migration operation. Match the dated provider approval to the service, change window and rollback record before work starts. Internal approval alone is insufficient. |
| ODA-STD-012 | Always | Reconcile approved pricing, billing data and consumption allocations. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[An OCI tenancy is required](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview).
