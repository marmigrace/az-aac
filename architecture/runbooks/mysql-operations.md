---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Host a private MySQL writer with a zonal standby

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/mysql-standard.md) and [standard](../standards/mysql.md) before changing the service.

## Irreversible actions

**The initial connectivity mode constrains later changes. Keep the source server available until a separately restored target passes client checks.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Application pool representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The chosen server requires delegated access and a supported zone pair. If the design changes, reassess MYSQL-STD-002, MYSQL-STD-007 before proceeding.

Confirm supported engine version, zone pair, delegated subnet, DNS link and bootstrap handoff. Decide the restore window from business recovery needs.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If connections fail after a role change, compare DNS, connection pool retries and server state. Check transaction outcome before retrying a write.
3. Write a synthetic transaction over TLS and verify the application role cannot alter another schema. Restore to an earlier point and compare records.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Reconnect to the active writer for a transient failure. For corruption, restore to a new server and reconcile missing commits before switching clients.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm primary and standby compute, provisioned storage and backup retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| MYSQL-STD-001 | Always | Check private endpoint or delegated subnet design, name resolution and application connectivity. |
| MYSQL-STD-003 | Always | Check the mapped database principal and successful token-based login from the application. For a permitted fallback, record the GR-004 owner and expiry, GR-006 secret storage and rotation, and GR-002 transport controls. Test the application principal and reject an unauthorised login. |
| MYSQL-STD-004 | Always | Inspect database grants. Confirm that a routine application account cannot administer users. |
| MYSQL-STD-005 | Always | Check `require_secure_transport` is `ON`. Test certificate validation and rejection of plaintext sessions. |
| MYSQL-STD-006 | The region and tier support zone redundancy. | Verify the standby occupies another zone. Test application reconnection after failover. |
| MYSQL-STD-008 | Always | Check separate access controls and a successful import into an isolated server. |
| MYSQL-STD-009 | Always | Compare the earliest available restore time with the agreed window. |
| MYSQL-STD-010 | Always | Check recovered transactions, connection settings and application cutover against the recovery targets. |
| MYSQL-STD-011 | Always | Check `audit_log_enabled` is `ON`. Find a test grant in the audit destination. |
| MYSQL-STD-012 | Always | Check a test alert reaches the database operator at the agreed threshold. |
| MYSQL-STD-013 | The server is eligible for the plan. | Check effective plan coverage on the resource. Trace a sample alert to the responsible team. |
| MYSQL-STD-014 | Always | Check the version against the current support schedule and the planned upgrade date. |
| MYSQL-STD-015 | Always | Check the effective deletion lock. Confirm the backup design also covers destructive database statements. |
| MYSQL-STD-016 | Always | Compare a representative load test with utilisation, latency and the quoted tier cost. |
| MYSQL-STD-017 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The initial network mode constrains later changes](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-networking).
