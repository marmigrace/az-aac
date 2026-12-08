---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for PostgreSQL restore runbook

Maturity: guidance. **No step in this runbook has been tested**, and nothing
has been deployed to Azure. Rehearse it outside production before relying on it.

## Scope

Restore of one server built from the
[private PostgreSQL pattern](../patterns/data/private-postgresql-flexible-server.md),
and its return to Terraform management. The module cannot create a restored
server, so the restore is done outside Terraform and then imported.

[Point-in-time restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
creates a **new server** without high availability. The original server is not
rewound.

For a deleted server, Microsoft documents a
[best-effort restore for 5 days](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server).
Other Microsoft Learn pages conflict with this. Act at once, and do not treat it
as a recovery guarantee.

## Roles

Generic roles; no person or team is assigned.

| Role | Responsibility |
| --- | --- |
| Database operator | Restore, configuration, plans and import |
| Network owner | Private endpoint, DNS and client paths |
| Identity and security owner | Administrator, database access and exceptions |
| Data owner | Chooses the restore point and validates the data |
| Approver | Authorises restore, apply, cutover and retirement; adopter input |

## Prerequisites

- Inputs the adopting organisation supplies: RPO, RTO, approver, name for the
  restored server and communication channel.
- Azure permissions to restore and configure the server.
- A protected remote state backend and a **new state key** for the restored
  server.
- A client with a private network path to the server.

## Procedure

### 1. Contain and decide

1. Stop writes to the affected database if the data owner asks for it.
2. Record the incident time and the restore point in UTC.
3. Get approval. A restore adds cost while both servers exist.

### 2. Restore

1. Restore to a new server name in the same resource group or an approved one,
   using the steps in the
   [backup and restore guidance](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).
2. **Immediately verify that public network access is disabled** and that there
   are no firewall rules. Whether a restore keeps this setting is unverified. If
   access is enabled, disable it before doing anything else and tell the
   security owner.

### 3. Bring the server under Terraform

**Warning: never change `name` in the existing root or state to point at the
restored server. Terraform could replace or destroy the original server.**

1. Copy the [single-service root](../../infra/terraform/examples/postgresql-flexible-server/README.md)
   configuration, use the new state key and set `name` to the restored server.
   Set version, size and storage to match the restored server. The module has
   no zone input. Never set `storage_mb` below the server's actual storage: the
   module warns that a smaller value replaces the server.
2. Run `terraform plan` to list the resource addresses the module would create.
   Do not apply. Addresses come from the Microsoft module and are not recorded
   here.
3. Run `terraform import` for each resource that already exists on the restored
   server, starting with the server itself.
4. Plan again. The server must show no replacement. If the plan replaces or
   destroys anything, stop.
5. Review that the plan adds what is missing: private endpoint and DNS zone
   group, Microsoft Entra administrator, TLS parameters, high availability,
   diagnostics and lock.
6. Get approval, then apply the saved plan.

### 4. Verify the restored server

| Check | Expected |
| --- | --- |
| Public network access | Disabled; no firewall rules |
| High availability | **Off after the restore**; on and healthy after the apply, if your design requires it |
| Private endpoint and DNS | Name resolves to a private address from each client network |
| Authentication | Microsoft Entra only; intended administrator; database roles and grants correct |
| TLS | `require_secure_transport` on; minimum version as required; non-TLS connection fails |
| Server parameters and extensions | Match the original, including any set outside Terraform |
| Backup | Retention as required. Geo-redundant backup can be set only at creation; confirm what the restored server has |
| Monitoring | Diagnostic settings, alerts and delete lock in place |
| Read replicas | Recreated if the design uses them |
| Data | Data owner confirms contents and restore point |

### 5. Cut over clients

1. The restored server has a new name. Update connection settings, or the DNS
   alias if clients use one, for every consumer.
2. Do not pin the server certificate in clients
   ([TLS](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls)).
3. Restart or recycle connection pools so no client stays on the old server.
4. Test reads, writes and expected denial from each client network.
5. Record the time service resumed and the data lost, against RTO and RPO.

### 6. Retire the original

Keep the original until the data owner and approver agree. Remove its lock,
retire it through its own state, and record the decision. Update repositories
and inventory so the new state is the only one that manages the new server.

## Rollback

Before cutover, discard the restored server and keep the original. After
cutover, writes exist only on the restored server; moving back loses them unless
the data owner arranges a data copy. No procedure for that exists.

## Not covered

Regional recovery, geo-restore, replica promotion, restore of long-term backup
files and restoring one consumer's database on a shared server. These are gaps.

## Evidence to keep

Keep outside source control, with restricted access: approval, restore point,
public access check, plan and apply results, validation results, cutover time
and incident notes. Do not store credentials, identifiers or addresses in this
repository.
