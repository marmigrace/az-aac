---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for PostgreSQL restore runbook

Maturity: guidance. **The restore procedure was not run.** Steps marked
"outline only, not tested" or "manual check, no command" have no command. The
other commands are unrun in this runbook, except the reads that the
[Azure test kit](../../infra/tests/azure/postgresql-flexible-server/README.md)
ran in the [11 December 2026 run](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
(`RESULT: PASS` in `australiaeast` under the current kit names, after earlier
failed runs). The [12 December 2026 diagnostics run](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)
also applied a diagnostic setting in `australiaeast`, with no database log row
observed during the 923-second check. Neither run had a delete lock or high
availability. Rehearse this runbook outside production before relying on it.

## Scope

Restore of one server built from the
[private PostgreSQL pattern](../patterns/data/private-postgresql-flexible-server.md),
and its return to Terraform management. The module cannot create a restored
server, so the restore is done outside Terraform and then imported. `PG-STD`
numbers are requirements in the
[PostgreSQL resource standard](../standards/postgresql.md).

[Point-in-time restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
creates a **new server** without high availability. The original server is not
rewound.

**Deleting a server also deletes all its backups.** Microsoft states that they
[cannot be recovered](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).
A separate Microsoft page documents a
[restore of a deleted server for 5 days](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server).
The pages conflict, so design to the safer reading. If a server has already been
deleted, act at once and see [Deleted server](#deleted-server).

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

1. Manual check, no command. Stop writes to the affected database if the data
   owner asks for it.
2. Manual check, no command. Record the incident time and the restore point in
   UTC.
3. Manual check, no command. Get approval. A restore adds cost while both
   servers exist.

### 2. Restore

**Check the region before you restore.** The
[service overview](https://learn.microsoft.com/en-us/azure/postgresql/overview)
says new zone-redundant high availability deployments are temporarily blocked in
several large regions. The apply in step 3 can fail there with the module default
`ZoneRedundant`. The same page also says new server deployments are temporarily
blocked in regions with another marker, which could block the restore itself. Its
markers are hard to reconcile, so read the current page, assume the stricter
reading and agree the high availability fallback now:

- `high_availability_mode = "SameZone"`, which does not protect against a zone
  failure. Whether the region accepts it is unverified.
- `high_availability_mode = null`, which leaves the server without high
  availability.

Either fallback needs a recorded exception for production. If you use Azure CLI
for high availability instead of Terraform, note that Microsoft Learn says
[Azure CLI 2.87.0 removed `--high-availability`](https://learn.microsoft.com/en-us/azure/postgresql/high-availability/how-to-configure-high-availability)
and you now use `--zonal-resiliency Enabled` (checked 9 December 2026). The same
page says an in-place major version upgrade, or converting a primary server to a
read replica, disables high availability, and you must enable it again by hand.

For a deleted server, skip these steps and use [Deleted server](#deleted-server).

1. **Outline only, not tested.** Restore to a new server name in the same
   resource group or an approved one, using the steps in the
   [backup and restore guidance](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).
   No command is given here because none is verified in this repository. It
   worked if the new server shows state `Ready`:

   ```sh
   az postgres flexible-server show --resource-group <group> --name <restored-server-name> --query state -o tsv
   ```

2. **Immediately verify that public network access is disabled** (the reads
   here ran in the test kit's 2026-12-11 run, not on a restored server) and that there
   are no firewall rules. Whether a restore keeps this setting is unverified. If
   access is enabled, disable it before doing anything else and tell the
   security owner. The CLI refuses to list firewall rules on a server without
   public access, so read them through the REST API (the reads the test kit uses):

   ```sh
   az postgres flexible-server show --resource-group <group> --name <restored-server-name> --query network.publicNetworkAccess -o tsv
   az rest --method get --query "value" \
     --url "https://management.azure.com<restored-server-resource-id>/firewallRules?api-version=2024-08-01"
   ```

   It worked if the first prints `Disabled` and the second prints `[]`.
   The command that turns public access off is not supplied: **outline only, not
   tested.**

### 3. Bring the server under Terraform

**Warning: never change `name` in the existing root or state to point at the
restored server. Terraform could replace or destroy the original server.**

1. Manual check, no command. Copy the
   [single-service root](../../infra/terraform/examples/postgresql-flexible-server/README.md)
   configuration, use the new state key and set `name` to the restored server.
   Set version, size and storage to match the restored server. The module has
   no zone input. Never set `storage_mb` below the server's actual storage: the
   module warns that a smaller value replaces the server. Set
   `high_availability_mode` to the value agreed in step 2.
2. Run `terraform plan` to list the resource addresses the module would create.
   Do not apply. Addresses come from the Microsoft module and are not recorded
   here. It worked if the plan lists the server and its dependent resources and
   you have written down each address.
3. Run `terraform import <address> <resource-id>` for each resource that already
   exists on the restored server, starting with the server itself. The
   addresses and ID formats are not recorded here, so this step is **outline
   only, not tested**. It worked if each import reports success.
4. Run `terraform plan -out=<file>` again. It worked if the server shows no
   replacement. If the plan replaces or destroys anything, stop.
5. Review that the plan adds what is missing: private endpoint and DNS zone
   group, Microsoft Entra administrator, TLS parameters, high availability,
   diagnostics and lock. It worked if you can name every resource the plan adds
   and each is on this list.
6. Get approval, then run `terraform apply <file>`. It worked if the apply ends
   without errors and a new plan shows no changes.

### 4. Verify the restored server

Manual check, no command, except the reads in step 2 and the
[server settings check](#server-settings-check). Outline only, not tested. It
worked if every row matches.

| Check | Expected |
| --- | --- |
| Public network access | Disabled; no firewall rules |
| High availability | **Off after the restore**; after the apply, healthy in the agreed mode (see the region check in step 2) |
| Private endpoint and DNS | Name resolves to a private address from each client network |
| Authentication | Microsoft Entra only; intended administrator; database roles and grants correct |
| TLS | `require_secure_transport` on; minimum version as required; non-TLS connection fails |
| Server parameters and extensions | Match the original, including any set outside Terraform |
| Backup | Retention as required. Geo-redundant backup can be set only at creation; confirm what the restored server has |
| Monitoring | Diagnostic settings, alerts and delete lock in place |
| Read replicas | Recreated if the design uses them |
| Data | Data owner confirms contents and restore point |

### 5. Cut over clients

Outline only, not tested. Every step here is a manual check with no command.

1. The restored server has a new name. Update connection settings, or the DNS
   alias if clients use one, for every consumer.
2. Do not pin the server certificate in clients
   ([TLS](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls)).
3. Restart or recycle connection pools so no client stays on the old server.
4. Test reads, writes and expected denial from each client network.
5. Record the time service resumed and the data lost, against RTO and RPO.

### 6. Retire the original

**Warning: deleting the original server deletes all its backups.** They are the
only server backup history from before the restore. See [Scope](#scope) for the
Microsoft statements, and do not rely on the [deleted server restore](#deleted-server).

1. Confirm that the restored server has completed its own backup. No command is
   verified here, so this is **outline only, not tested**. It worked if the
   portal or a backup listing shows a completed backup you can name.
2. Outline only, not tested. Take a copy of the original data that does not
   depend on the server, for example with `pg_dump` or Azure Backup long-term
   retention (our recommendation; neither procedure is written or tested here).
   It worked if you can read the copy.
3. Manual check, no command. Get agreement from the data owner and approver. Keep
   the original until then.
4. Remove its lock, retire it through its own state, and record the decision. Lock
   removal was tested [once by script](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-25-lock.md), not by the test kit. Find the lock, then
   delete it by ID. The `az lock delete --ids` form is the one the test kit's
   teardown script uses for locks it finds. It worked if the list is empty.

   ```sh
   az lock list --resource-group <group> --resource-name <original-server-name> \
     --resource-type Microsoft.DBforPostgreSQL/flexibleServers --query "[].id" -o tsv
   az lock delete --ids <lock-id>
   az lock list --resource-group <group> --resource-name <original-server-name> \
     --resource-type Microsoft.DBforPostgreSQL/flexibleServers --query "[].id" -o tsv
   ```

5. Manual check, no command. Update repositories and inventory so the new state
   is the only one that manages the new server.

## Server settings check

Do this after each deployment, after a restore and at each access review. The
module cannot set the requirements below, so a person checks them. Nothing in
this section changes the server.

1. Read the server's settings. The `--query` field names follow the Azure CLI
   output and are untested, except `network.publicNetworkAccess` and `state`,
   which the test kit read in its 2026-12-11 run.

   ```sh
   az postgres flexible-server show --resource-group <group> --name <server-name> \
     --query "{public:network.publicNetworkAccess, entra:authConfig.activeDirectoryAuth, password:authConfig.passwordAuth, ha:highAvailability.mode, sku:sku.name, version:version, retentionDays:backup.backupRetentionDays, geoBackup:backup.geoRedundantBackup}" -o json
   ```

2. Check the server's diagnostic settings, delete lock and Defender plan with
   the commands in the table.
3. Compare each value with the table. If one differs, tell the identity and
   security owner. Do not change the server from this runbook.

| Requirement | What to check | Expected |
| --- | --- | --- |
| PG-STD-006 | `az monitor diagnostic-settings list --resource <server-resource-id>` | A setting sends PostgreSQL logs to Log Analytics or a destination your organisation approves |
| PG-STD-007 | `az lock list --resource-group <group> --resource-name <server-name> --resource-type Microsoft.DBforPostgreSQL/flexibleServers` | A `CanNotDelete` lock on a production server |
| PG-STD-009 | `version` from the settings read (check item 1), against the [version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy) | A major version inside standard support. The module accepts 15 or later, which is not a support check |
| PG-STD-010 | `retentionDays` and `geoBackup` from the settings read (check item 1) | Retention from 7 to 35 days that meets your recovery target. Geo-redundant backup is chosen at creation and cannot be changed later |
| PG-STD-011 | `az security pricing show --name OpenSourceRelationalDatabases` (confirm the subscription, server coverage and exclusions separately) | `pricingTier` is `Standard`, unless the security owner accepts the risk for a non-production server |

The module can set PG-STD-006 and PG-STD-007 through its `diagnostic_settings`
and `lock` inputs, and PG-STD-010 through its backup inputs. They are optional
or left to the adopter, so the module does not enforce them. PG-STD-009 and
PG-STD-011 are outside the module. No automated check covers these five
requirements.

The policy checks and tests ran on the plan. In the 2026-12-11 run under the
current kit names, the test kit read PG-STD-001 to 004, 008 (server tags only)
and 010 (at the 7-day setting) on one deployed throwaway server. The 2026-12-12
diagnostics run applied a diagnostic setting without confirming log delivery.
Zone-redundant high availability (PG-STD-005) was never read back from a
deployed server. Check item 1 shows `public`,
`entra`, `password` and `ha` for the deployed server. It worked when `public` is
`Disabled`, `entra` is `Enabled`, `password` is `Disabled` and `ha` is
`ZoneRedundant`, or a recorded exception allows another value. For no firewall
rules and an approved private endpoint connection (PG-STD-001, 002), use the two
`az rest` reads in
[step 6 of the pattern](../patterns/data/private-postgresql-flexible-server.md#build-it).
The CLI refuses to list firewall rules on a server without public access.

## Alerts, records and rehearsals

Manual check, no command. Outline only, not tested. Do these before production
use and at each access review. The database operator checks each row and tells
the named owner about any gap.

| Requirement | Owner | It passes when |
| --- | --- | --- |
| PG-STD-015 | Monitoring owner | An alert on `storage_percent` fires above your storage alert percentage and notifies a monitored action group |
| PG-STD-016 | Monitoring owner | An alert on `is_db_alive` fires when the value is `0` and notifies a monitored action group |
| PG-STD-017 | Approver | A dated record made before creation names the backup storage redundancy, and the server's geo-redundant backup setting matches it |
| PG-STD-018 | Operations owner | A production server has a custom maintenance day and start time that the workload accepts |
| PG-STD-019 | Database operator | A dated record inside your rehearsal interval shows a restore to a new server, its result and the post-restore checks |
| PG-STD-020 | Approver | A dated record made before creation names service-managed or customer-managed keys and gives the reason |
| PG-STD-021 | Platform operator | Storage autogrow is on, or a dated capacity review covers the server |
| PG-STD-022 | Workload owner | The application connects with a managed identity and holds no database password in code or configuration |

## Deleted server

Outline only, not tested. Microsoft limits this to
[five days after deletion](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server),
and other Microsoft pages say the backups cannot be recovered. Open an Azure
support case as well.

1. Manual check, no command. Get approval.
2. Outline only, not tested. In the activity log, find the delete event and
   record its `submissionTimestamp`.
3. Outline only, not tested. Follow Microsoft's page, which uses the
   `Servers - Create or Update` REST API, version `2025-08-01`. That version comes
   from the deleted-server page. The `2024-08-01` version in the reads above comes
   from the test kit's `as-built.yaml`, which ran with it. The two differ, and
   this runbook has not checked that either page supports the other. Set `createMode` to `ReviveDropped`, `pointInTimeUTC` to
   that timestamp, `sourceServerResourceId` to the deleted server's resource ID,
   and the location.
4. The documented request body sets no network properties. **Check public network
   access and firewall rules as soon as the server exists**, and disable public
   access if it is on.
5. Continue from [step 3](#3-bring-the-server-under-terraform).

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
