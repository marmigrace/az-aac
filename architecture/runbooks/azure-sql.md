---
type: runbook
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Azure SQL Database operations and recovery

## Scope

Use for the [General Purpose database](../patterns/data/azuresql-standard.md).
Terraform manages one server, database, endpoint, DNS zone group, audit policy,
diagnostics and lock. Operators manage database grants, alerts and restores.
**All Azure steps are untested. Azure tests are NOT RUN.**

## Data loss and one-way choices

[Deleting the server can erase its point-in-time backups](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups).
This profile has no long-term copy. Never delete the original to make room for a restore.
Restoring an earlier point omits later transactions. Freeze or reconcile writes
before any cutover. The data owner must approve the recovery point, any data
loss and disposal. A [management lock](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
does not stop SQL updates or deletes. Once set, the [minimum TLS version](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-settings)
cannot return to the unset default.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Database platform operator | Reads service health, coordinates restore and verifies protection | Server change and recovery execution |
| Workload and data owners | Stop writes, validate transactions, test the application and reconcile data | Recovery point, cutover and disposal |
| Network and identity owners | Check private DNS, access routes, Entra membership and authentication | Network and administrator changes |
| Operations and security | Check audit delivery, Defender and alert routing | Incident escalation and privileged access |

## Prerequisites

1. Record the source server, database, `server_fqdn`, approved workspace, network owner and test client. Verify resource identity against protected state before any change.
2. Confirm the operator can read backup windows and restore a new database on this server. Confirm separate Entra access to query the database. Azure resource permissions alone do not establish data access.
3. Confirm the data owner's maximum tolerable loss and downtime, retention, test interval and cutover authority. Check budget and quota for the restored copy. Stop if any are unknown.
4. Check SQL-STD-029. Confirm the server and database came from the reviewed Terraform. Record why any resource was created another way, including a restored copy.
5. Review the Activity log and Service Health. Record the first failure time in UTC. Preserve evidence before changing permissions or routing.

## Signals

Use the [database metrics](../patterns/data/azuresql-standard.md#run-it) and agree
alert thresholds, windows and recipients. Test delivery to a named person.

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Clients cannot sign in | Azure Monitor `connection_failed`, `connection_failed_user_error`, driver error and audit events | [Access](#check-connectivity-and-grants) |
| Writes slow down or stop | `storage_percent`, CPU, data and log input/output, timeouts or deadlocks | [Capacity](#check-capacity-and-protection) |
| Suspected corruption or lost rows | Failed application checks, audit window and last correct transaction | [Restore](#time-a-point-in-time-restore) |
| Audit missing or security alert | Last workspace event, Defender incident, failed vulnerability scan, encryption status or service incident | [Protection](#check-capacity-and-protection) |

## Check connectivity and grants

1. Check SQL-STD-001. Confirm public access is disabled and the private endpoint is approved. Run `nslookup "$SERVER_FQDN"` on each client network. Compare the answer to the endpoint interface. If different, inspect zone links and forwarding. Never open public access as a fix.
2. Test the [logical server name](https://learn.microsoft.com/en-us/azure/azure-sql/database/private-endpoint-overview) over TCP 1433 with Proxy. Set encryption on and certificate trust bypass off. Confirm a private, authorised connection succeeds and a public connection fails.
3. Check SQL-STD-004. Read back the minimum Transport Layer Security (TLS) version of 1.2. Confirm the application negotiates at least 1.2. Use an isolated compatibility client to verify an older protocol fails. Record whether failure came from the client or the service.
4. Verify SQL-STD-003. Inspect Entra-only status and actual administrator group membership. Confirm a named group member connects. Verify SQL authentication is rejected. A failed attempt with an unknown password alone cannot prove enforcement.
5. Apply SQL-STD-013 in the user database. Ask the authorised Entra administrator to create a contained user for the verified application identity. Grant only required object or procedure permissions through a workload role. Verify group nesting and direct grants. Test an allowed operation and a denied privileged operation. Reject server administration, Entra administrator membership or `db_owner` rights.

## Check capacity and protection

1. Check SQL-STD-008 and SQL-STD-021. Test routing of failed connection alerts, and of storage alerts at your threshold, to the named responder. The service manages the key. Simulate a loss of key access and verify the named responder receives the incident through the agreed route. Record any detection gap and block handover until the alert path works. No failover group exists to monitor for lag. SQL-STD-022 applies only if you add a failover group or geo-replication: alert a named owner when lag exceeds the recovery point objective. SQL-STD-023 and SQL-STD-031 apply only with a customer-managed key: alert on lost key vault access, and confirm the vault has soft delete and purge protection on.
2. Compare the affected interval with normal throughput, space, CPU, log writes and query plans. Ask the workload owner to suspend an identified runaway task or undo a query release. If pressure persists, escalate for capacity review. Avoid a blind restart.
3. Verify SQL-STD-005 and SQL-STD-009. Check transparent data encryption, General Purpose tier, zone redundancy and zone-redundant backup storage on every user database. Escalate missing settings before any cutover.
4. Prove SQL-STD-006. Run a benign query and a denied sign-in. Confirm the server audit policy captures completed batches and successful and failed database authentication. Check the `master` export using `AzureDiagnostics | where Category == "SQLSecurityAuditEvents"`. Filter to the test server and time window. Check user database metrics and the Errors, Deadlocks and Timeouts categories separately. A configured sink alone is insufficient.
5. Check SQL-STD-007. Verify [Defender for SQL](https://learn.microsoft.com/en-us/azure/azure-sql/database/azure-defender-for-sql) covers this server. Confirm Express vulnerability assessment is enabled. Check the latest scan, resolve findings with security. Check SQL-STD-019: assessment results and alerts must reach a named security recipient.
6. Confirm SQL-STD-011 and SQL-STD-012. Inspect the server's `CanNotDelete` lock, inherited protection and all four approved tags on server, databases and endpoint. If missing, investigate changes and recover the settings through the reviewed configuration.

## Time a point-in-time restore

Run SQL-STD-027 before go-live, at the data owner's interval and after
suspected corruption. Compare the result with the targets recorded under
SQL-STD-010. For a drill use only synthetic data in an isolated test.
The [restore](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)
creates a second, billable database on the same server, outside this Terraform root.

1. Check the actual earliest and latest restorable points against the agreed 7 to 35 days of retention, backup redundancy and decision against long-term retention. A new database may need more time. If no suitable point exists, escalate without deleting anything.
2. For a drill commit marker A, record its server UTC timestamp, then commit marker B after a distinct interval. Pick a UTC instant between commits. Wait until the point is available. For an incident, isolate writers and agree the last safe instant with the data owner.
3. Start the timer. In the source database select **Restore**, choose point-in-time recovery, supply the UTC point and a new unique target name on the same server. Verify target tier, zones and backup redundancy before submission. Record the operation ID privately.
4. Wait for the new database to show online. Confirm the original is intact. Recheck private connectivity, encryption, users, grants, audit, backup settings, tags and lock. Configure and verify separate diagnostic settings and alerts for the copy.
5. Query the copy through the approved private path. Expect A present and B absent in the drill. Run integrity, row reconciliation and application checks. Stop on any mismatch. Keep the original isolated if corruption is suspected.
6. Record the recovery time through application verification. Compare the last recovered commit with the incident or simulated loss time. Report the chosen rollback interval separately from backup freshness. Compare time and loss with the agreed targets.
7. In a drill keep the application on its original database. Obtain disposal approval for the copy. If an inherited lock blocks cleanup, request a controlled unlock window. Verify the exact target, remove only the drill copy and immediately reinstate and verify server protection, even if deletion fails.
8. In an incident reconcile later writes and obtain explicit data owner acceptance. Change only the application database name, refresh connections and verify a business transaction. Keep a single writer. Reconcile the restored database with infrastructure state through a separately reviewed change.

## Rollback

1. For access or diagnostic changes restore the last approved settings and repeat authorised, denied and audit checks. Never re-enable SQL authentication or public access to recover connectivity.
2. For a failed cutover stop writes on the copy. Check whether any new writes occurred. Return to the original only if it is safe and the data owner accepts the reconciliation. Otherwise keep both copies, isolate writers and escalate for forward recovery.
3. Confirm business checks, audit delivery, lock state and the active database name. Keep the incident open until the owner accepts service and data integrity.

## Not covered

Managed Instance, regional loss, deleted-server recovery and customer-managed key
recovery require separate designs. The database platform and data owners must
agree those procedures before offering them.

Check SQL-STD-030. The data owner records the design that meets the regional
recovery targets, or why none is needed.

A managed instance design must also cover these requirements, which this runbook
does not check:

- SQL-STD-016: the public endpoint is off.
- SQL-STD-017: the instance subnet allows inbound traffic from named sources only.
- SQL-STD-020: a Resource Health alert reaches a named owner.
- SQL-STD-024: zone redundancy is on.
- SQL-STD-028: the update policy is set explicitly and recorded.

## Evidence to keep

Keep the UTC timeline, approved point, source and target references, retention,
marker results, validation, data loss, recovery duration, approvals, lock check,
cleanup and billed cost in protected records. Redact SQL text, identities and
private addresses from any shared report.
