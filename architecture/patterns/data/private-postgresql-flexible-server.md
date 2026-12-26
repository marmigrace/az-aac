---
type: pattern
maturity: buildable
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private, highly available Azure Database for PostgreSQL flexible server

Buildable, version 0.3, 2026-12-09. Owner role: data platform owner (recommended,
not appointed). Buildable means the Terraform, tests and partial controls exist.
It does not mean proven in Azure.

**Azure run status.** The [11 December Australia East run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
deployed the server and private endpoint, verified public access was disabled,
detected a change to TLS enforcement and removed the resources. It used no HA
or delete lock. The [12 December diagnostics run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)
applied a diagnostic setting in Australia East. No database log row arrived
during the 923-second check. On 25 December Azure
[refused to delete a locked server](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-25-lock.md)
made by hand. Private client access, audit delivery, HA,
failover and restore remain unverified.

**Before you build, read "Decide before you create it" below.** Deleting the
server deletes all its backups. A smaller `storage_mb` or a changed name,
location or resource group replaces the server, and replacement deletes the data.
Geo-redundant backup and the encryption key mode cannot be changed after
creation.

## Use this pattern?

You get **one** Azure Database for PostgreSQL flexible server, reached only
through a private endpoint, with a zone-redundant standby by default. The
[Terraform module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
wraps the Azure Verified Module `avm-res-dbforpostgresql-flexibleserver` 0.3.0,
which is before version 1.0. It fixes these settings:

- Public network access off and no firewall rules
  ([GR-001](../../standards/all-resources/GR-001-network-isolation.md)).
- A private endpoint with a private DNS zone group.
- Microsoft Entra authentication only. Password authentication is off, with no
  input to turn it on.
- `require_secure_transport` on and a minimum TLS version of 1.2
  ([GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)).
- PostgreSQL 15 or later, and no Burstable compute.
- Four required tags on the server and the private endpoint
  ([GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)).
- Service-managed encryption keys.

You do not get a database, a database role, alerts, a read replica, long-term
backup, a customer-managed key, a subnet, a DNS zone or application integration.
Audit logging and the delete lock are off until you set them. Zone redundancy is
the module default, and you can change it. Changing the fixed settings needs
architecture review.

Use it when the workload suits the managed service, needs private connectivity
and zone resilience, and you can supply networking, DNS, identity and operations.
Illustrative uses, none tested: a transactional database for an application in a
connected virtual network, or a database reached from on-premises over private
connectivity. The choices are recommendations, recorded in
[ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md);
the adopting organisation decides whether to accept them. See the
[database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and the
[platform reference architecture](../../reference-architectures/data/azure-database-for-postgresql-platform.md).
`PG-STD` numbers are requirements in the
[PostgreSQL resource standard](../../standards/postgresql.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| You want Burstable compute | It doesn't support high availability ([how-to](https://learn.microsoft.com/en-us/azure/postgresql/high-availability/how-to-configure-high-availability), [compute tiers](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql)). The module rejects it even when high availability is off | A separate non-highly-available design (none exists here) |
| You want the standby as a read copy or a backup | It serves no client traffic, and user errors replicate to it | Read replicas for reads. Point-in-time restore for user errors |
| You need regional recovery | Both servers are in one region | A cross-region design with replicas or geo-redundant backup (not designed here) |
| A client needs a public path | Breaks GR-001. The module has no public access input | Diagnose DNS, routing and network rules |
| Your region lacks zone-redundant support or capacity | The baseline can't be met | A reviewed exception or another region |

**Cost.** The main drivers are compute, storage, the standby, backup storage
beyond the included amount and private networking. The
[standby is billed at the same rate as the primary](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql)
(Cost section, checked on Microsoft Learn on 9 December 2026). No estimate
exists, and pricing was not checked. The module rejects Burstable by design, so the cheapest compute it accepts is General Purpose. The
[Azure test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md)
therefore uses `GP_Standard_D2ds_v5`, which its author believes is the smallest
General Purpose size. That is unverified, as is whether your region offers it.

### What you supply

These are the variables of the
[single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md).
The module's
[variables.tf](../../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf)
holds the validation rules and is authoritative. The role names are generic, and
no one is appointed.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location` | Target subscription, existing resource group and region | Platform operator |
| `name` | The server name, unique across Azure per the kit's notes. The private endpoint is `pep-<name>` | Platform operator |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| `sku_name`, `storage_mb` | General Purpose or Memory Optimized size, and storage. Not Burstable. Size from load testing. No default | Workload owner |
| `server_version` | 15 or later. Check the [version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy). It shows Azure standard support ending 31 January 2027 for 14 and 11 November 2027 for 15, the module minimum (checked 9 December 2026). Read the page for the current dates | Workload owner |
| `entra_administrator` | Tenant ID, object ID, name and type (default `Group`: prefer a group). A [Microsoft Entra administrator](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts) | Identity and security owner |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | An existing subnet in `location` and an existing `privatelink.postgres.database.azure.com` zone (the Azure public cloud name) | Network owner |
| `high_availability_mode` | `ZoneRedundant` (default), `SameZone` or null. The last two need a recorded exception for production | Approver |
| `backup_retention_days` | 7 to 35, default 7 | Approver |
| `geo_redundant_backup_enabled` | Default false. **Set only at creation** | Approver |
| `storage_autogrow_enabled` | Default false. Read the `storage_mb` row in "Decide before you create it" before turning it on | Platform operator |
| `ssl_min_protocol_version` | `TLSv1.2` (default) or `TLSv1.3` | Workload owner |
| `maintenance_window` | Default null, which keeps Azure's [system-managed schedule](https://learn.microsoft.com/azure/postgresql/configure-maintain/concepts-maintenance). Microsoft says to use a custom schedule for production. Day, start hour and minute in UTC | Operations owner |
| `diagnostic_settings` | Default empty, which collects no logs. Set a Log Analytics workspace (step 3) | Monitoring owner |
| `lock` | Default null, which creates no lock. Set `{}` (step 3). The module's `lock` input has not run in Azure: the Azure test kit sets a lock, but has not yet run with it | Platform operator |
| `enable_telemetry` | Default false. Azure Verified Module usage telemetry | Platform operator |
| Deployer identity | Rights to create the resources. A lock needs [`Microsoft.Authorization/locks/*`](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources#who-can-create-or-delete-locks). Other rights are not defined here | Identity and security owner |
| State backend | An approved remote backend, with separate state for each server. Not defined here | Platform operator |

Also supply recovery time and point objectives, alert thresholds, an alert action
group, approvers and an escalation path.

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Deleting the server | **It deletes all its backups, and Microsoft says they [cannot be recovered](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore).** Microsoft pages conflict on a 5-day restore of a deleted server, so do not plan around it (see the [runbook](../../runbooks/postgresql.md#scope)) | Set `lock = {}` (PG-STD-007). The module leaves the lock off by default. The Azure test kit now sets the lock and removes it before its destroy, but that has not yet run on real Azure. Reject any plan that destroys the server |
| `storage_mb` set below the server's actual storage | The module warns that a smaller value replaces the server. **Replacement deletes the data.** After autogrow, Terraform asks for the smaller size on the next plan | Raise `storage_mb` to the current size before you apply. Reject any plan that replaces the server |
| `geo_redundant_backup_enabled` | Set only at creation. Adding it later means a new server | Decide before the first apply, from your regional recovery target |
| Encryption key mode | Fixed at creation. The module has no customer-managed key input | Decide before the first apply. A customer-managed key is not designed here |
| Primary and standby zones | The module has no zone input. Primary and standby roles can reverse on failover, and Azure supports configuring a standby zone when enabling high availability on an existing server. Check the supported transition and Terraform plan rather than assuming replacement | Accept Azure's placement, or do not use this module |
| `name`, `location`, `resource_group_name` | We infer a change replaces the server (untested). The new server is empty | Reject plans that replace or destroy the server. Restore or migrate instead |
| `high_availability_mode` | `SameZone` or null gives no protection against a zone failure | Use `ZoneRedundant` unless a recorded exception allows another value |
| Region | New zone-redundant high availability is [temporarily blocked in several large regions](https://learn.microsoft.com/en-us/azure/postgresql/overview). The apply can fail with the default | Check the region, tier and capacity before you start |

## Logical diagram

**Private PostgreSQL flexible server, logical view.** Maturity: buildable; see
"Azure run status" above. Version 0.3, 2026-12-09; owner as above.
[Source](../../diagrams/private-postgresql-logical.mmd). Related:
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md).

```mermaid
flowchart LR
  subgraph clientnet["Trust boundary: client network (external)"]
    client["External: application and operator clients"]
    dns["External: private DNS zone and resolution"]
  end

  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end

  subgraph service["Trust boundary: Azure Database for PostgreSQL service, public access disabled"]
    primary["In code: primary server"]
    standby["In code, default: zone-redundant standby"]
    backup["In code: automated backups"]
  end

  identity["External: Microsoft Entra ID"]

  client -->|"resolve server name"| dns
  client -->|"PostgreSQL over TLS"| pe
  pe -->|"Private Link connection"| primary
  client -->|"request token"| identity
  primary -->|"synchronous replication"| standby
  primary -->|"back up"| backup
```

Legend: "In code" marks what the module is designed to configure; Azure has
confirmed only what "Azure run status" lists. "External" means someone else must provide the item.

Text description: clients resolve the server name through external private
DNS, obtain a Microsoft Entra token and connect over TLS through a private
endpoint to the primary server. The primary replicates synchronously to a
standby in another availability zone and is backed up automatically. The
endpoint sits in a subnet; the database service does not. The diagram has not
been visually reviewed against the diagram standard.

## Assumptions, dependencies and constraints

This pattern assumes one region and clients that can use Microsoft Entra
authentication.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Terraform 1.9 or later (below 2.0), AzureRM 4.12 or later (below 5.0) and AzAPI 2.12 or later (below 3.0) | Platform operator | The local checks in step 2 pass |
| Subnet, `privatelink.postgres.database.azure.com` zone, zone links and routes | Network owner | The server name resolves to a private address from every client network. [Network policies](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) are disabled on a subnet by default: enable them where NSGs or routes must apply to the endpoint |
| Region, compute and capacity for the chosen high availability mode | Platform operator | Step 1 passes |
| A Log Analytics workspace and a monitor action group | Monitoring owner | Step 7 passes |
| Database roles. The module creates none | Identity and security owner | Step 8 passes |
| Client compatibility | Workload owner | Test engine version, extensions, drivers, TLS settings, token use and reconnect behaviour |

[Private Link](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link)
is Microsoft's recommended alternative to virtual network integration. Private
endpoints aren't supported on a server while it uses virtual network
integration.

## Build it

The linked kit records show which commands ran against Azure, including
the REST reads in step 6. The other commands and Azure CLI output field names
still need verification. The operator supplies the state backend.

1. **Decide and record.** The platform operator records the application, region,
   environment, name, size, version, high availability mode, retention days and
   whether to use geo-redundant backup (PG-STD-010). The approver agrees them.
   - Read the [service overview](https://learn.microsoft.com/en-us/azure/postgresql/overview)
     for your region. Keep the stricter reading of its region markers. It worked
     if the region and size support the high availability mode you chose
     (PG-STD-005), or an exception is recorded.
   - Compare the version with the
     [version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy).
     It worked if the major version is inside standard support (PG-STD-009). The
     module checks only that it is 15 or later.
   - Compare your recovery targets with this pattern. If you need regional
     recovery, stop: this pattern has no regional design.
2. **Run the local checks.** They use mock providers and make no Azure call. In
   `infra/terraform/examples/postgresql-flexible-server/`:

   ```sh
   terraform init -backend=false
   terraform validate
   terraform test
   ```

   Then, in `infra/terraform/modules/data/postgresql-flexible-server/`, run
   `terraform init -backend=false` and `terraform test`, and from the repository
   root run
   `python -m pytest -q infra/policy-as-code/opa/tests/test_postgresql_planned_server.py`.
   It worked if every run passes and pytest reports no skip. A skip proves
   nothing.
3. **Plan and check.** Put the values from "What you supply" in a
   `terraform.tfvars` file that is kept out of git. Include these two, which are
   off by default (PG-STD-006, PG-STD-007):

   ```hcl
   lock = {}
   diagnostic_settings = {
     audit = {
       workspace_resource_id = "<log-analytics-workspace-id>"
     }
   }
   ```

   A diagnostic entry defaults to `allLogs`, which has a charge. To pick
   categories, set `log_categories` and `log_groups = []`. Configure the backend
   (not defined here), then initialise and save the plan. It worked if
   `terraform init` ends with a success message.

   ```sh
   terraform init
   terraform plan -var-file=terraform.tfvars -out=<file>
   terraform show <file>
   terraform show -json <file> > plan.json
   ```

   - It worked if the plan creates the server, the two TLS server parameters, the
     Microsoft Entra administrator, the private endpoint, the diagnostic setting
     and the lock.
   - Check the planned retention, `storage_mb` and high availability mode against
     step 1.
   - Reject a plan that replaces or destroys the server. No policy rule checks
     this, so a person reads the plan.
   - Run the [policy checks](../../../infra/policy-as-code/PostgreSQL.md) from the
     repository root. It worked if both report no failure. A plan with no server
     also passes, so confirm the server is in the plan.

     ```sh
     checkov -f <path-to>/plan.json --framework terraform_plan \
       --external-checks-dir infra/policy-as-code/checkov/postgresql/checks \
       --check CKV_AAC_PG_001,CKV_AAC_PG_002,CKV_AAC_PG_003 --skip-download
     terraform show -json <file> | opa eval --stdin-input \
       --data infra/policy-as-code/opa/postgresql \
       --fail-defined 'data.postgresql.guardrails.deny[_]'
     ```

   - Both plan files are sensitive. Never commit them, state or real IDs.
4. **Optional: rehearse in a test subscription.** The
   [Azure test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md)
   builds the root, reads it back, changes one server setting by hand, fixes it
   and deletes the resources. The 11 December run passed. The diagnostics
   run on 12 December left log delivery unverified. HA (PG-STD-005) and audit
   logging (PG-STD-006) still need testing. **Do not run the kit until its
   [known faults](../../../infra/tests/azure/postgresql-flexible-server/README.md#known-faults) are fixed.**
   Follow the kit README for setup and the command. It worked if the run ends `RESULT: PASS` and the group is empty.
5. **Apply that file** once your change approval allows it. It worked if the
   apply finishes without errors. If it fails in a region with blocked
   zone-redundant deployments, stop and use the exception route in step 1. Do not
   weaken the plan to get it through.

   ```sh
   terraform apply -parallelism=1 <file>
   ```

   `-parallelism=1` makes Terraform change one resource at a time. The Azure test
   kit applies the same way (`SVC_APPLY_ARGS` in its `service.sh`), because in
   its first real run a parallel apply failed once with `ServerIsBusy` on a
   server setting. The cause is **not confirmed**, so the flag is a precaution,
   not a proven fix. If an apply still fails this way, wait until the server
   state is `Ready`, plan again, check that the plan only adds, and apply once
   more.

6. **Confirm what Azure holds.** This is the runbook's
   [server settings check](../../runbooks/postgresql.md#server-settings-check).
   Run its command and compare with its table.

   ```sh
   az postgres flexible-server show --resource-group <group> --name <server-name> \
     --query "{public:network.publicNetworkAccess, entra:authConfig.activeDirectoryAuth, password:authConfig.passwordAuth, ha:highAvailability.mode, sku:sku.name, version:version, retentionDays:backup.backupRetentionDays, geoBackup:backup.geoRedundantBackup}" -o json
   az lock list --resource-group <group> --resource-name <server-name> \
     --resource-type Microsoft.DBforPostgreSQL/flexibleServers
   az monitor diagnostic-settings list --resource <server-resource-id>
   ```

   It worked if all of these are true. Otherwise tell the identity and security
   owner.
   - `public` is `Disabled`, `entra` is `Enabled`, `password` is `Disabled` and
     `ha` is `ZoneRedundant`, or a recorded exception allows another value
     (PG-STD-001, 004, 005).
   - `retentionDays` and `geoBackup` are as agreed in step 1 (PG-STD-010).
   - The lock list shows a `CanNotDelete` lock (PG-STD-007).
   - A diagnostic setting sends PostgreSQL logs to the workspace (PG-STD-006).
   - The server has no firewall rules and a private endpoint connection in the
     `Approved` state (PG-STD-001, 002). Read both through the REST API. The Azure
     CLI refuses to list firewall rules on a server without public access, so use
     `az rest`. Set `<server-resource-id>` from `az postgres flexible-server show
     --query id -o tsv`. These are the same reads as `as-built.yaml` in the test
     kit (API version `2024-08-01`), which `check_as_built.py` ran in the
     11 December 2026 run, not the same commands.

     ```sh
     az rest --method get --query "value" \
       --url "https://management.azure.com<server-resource-id>/firewallRules?api-version=2024-08-01"
     az rest --method get --query "value[].properties.privateLinkServiceConnectionState.status" \
       --url "https://management.azure.com<server-resource-id>/privateEndpointConnections?api-version=2024-08-01"
     ```

     It worked if the first prints `[]` and the second includes `"Approved"`.
7. **Prove the logs and create the alerts.** Manual check, no command. Outline
   only, not tested. The monitoring owner does this, with a named responder in
   the action group.
   - Query the workspace and check that rows appear (PG-STD-006). Table names
     depend on how the setting was created and are not verified here.
   - Create alerts for high availability health, storage use and failed
     connections, with thresholds you choose. No signals or thresholds are
     designed here. Microsoft says to
     [set a storage alert](https://learn.microsoft.com/azure/postgresql/compute-storage/concepts-storage).
   - Send a test notification from the action group. It worked if the named
     responder acknowledges it.
8. **Turn on Defender for open-source relational databases** (PG-STD-011). The
   identity and security owner does this. Defender is a subscription plan and
   may be paid. Get approval first. A non-production server may skip it only when
   the security owner records acceptance of the risk.

   ```sh
   az security pricing show --name OpenSourceRelationalDatabases
   ```

   It worked if `pricingTier` is `Standard`. The command that sets the plan is not
   supplied here because it has no recorded source check. Turn it on in
   Microsoft Defender for Cloud, or find the command on Microsoft Learn.
9. **Create database roles and test access.** Manual check, no command. Outline
   only, not tested. The identity and security owner
   signs in as the Microsoft Entra administrator and grants least-privilege
   database roles. The module creates none, and neither does the test kit. The
   network owner and workload owner then run these tests, which have not been run.
   It worked if every result matches.

   | Test | Expected result |
   | --- | --- |
   | Resolve `<server-name>.postgres.database.azure.com` from a client network | A private address |
   | Connect from a network with no private path | Refused |
   | Connect with a password | Refused |
   | Connect without TLS | Refused |
   | Connect with an identity that has a database role, with certificate verification | Succeeds |

10. **Rehearse failover and restore** outside production before production use.
    Outline only, not tested. No failover command is given. Force a failover and check that the client reconnects and committed data
    remains. Then follow the [restore runbook](../../runbooks/postgresql.md). It
    worked if both recover within your targets. A restored server is not highly
    available and needs steps 3 to 9 again.

## Requirement inheritance

"Inherited" means the module carries the requirement, not that it is met. All
are recommended, not accepted. The module sets PG-STD-001 to 005, 008 and 012 to
014. It does **not** set PG-STD-006, 007, 009 to 011 or 015 to 022 (`set_by` is
absent in the [standard](../../standards/postgresql.yaml)), so the table below
marks them "Inherited" with what you must close yourself. The module only limits
two of them (versions of 15 or later, retention of 7 to 35 days). No policy rule
checks any of them.

| ID | Disposition | Reason |
| --- | --- | --- |
| PG-STD-001 | Inherited | Set by module, you verify. The module turns public access off and creates no firewall rule. You confirm it (step 6). |
| PG-STD-002 | Inherited | Set by module, you verify. The module creates the private endpoint and DNS zone group. You supply the subnet, zone and links (steps 6 and 9). |
| PG-STD-003 | Inherited | Set by module, you verify. The module keeps `require_secure_transport` on and sets the TLS floor. You test a refused plain connection (step 9). |
| PG-STD-004 | Inherited | Set by module, you verify. The module turns Microsoft Entra on and password authentication off. You confirm it (steps 6 and 9). |
| PG-STD-005 | Inherited | Set by module, you verify. The module defaults to `ZoneRedundant`. You check the region (step 1), read the mode back (step 6) and rehearse failover (step 10). The test kit runs no high availability, so Azure has not confirmed it. |
| PG-STD-006 | Inherited | Module does not set it. You close it: steps 3 and 7. The module creates no diagnostic setting unless you set `diagnostic_settings`. |
| PG-STD-007 | Inherited | Module does not set it. You close it: steps 3 and 6. The module creates no lock unless you set `lock`, and that input has not run in Azure. A lock made by hand [blocked a delete](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-25-lock.md). |
| PG-STD-008 | Inherited | Set by module, you verify. The module rejects blank required tags and passes them to the server and private endpoint. |
| PG-STD-009 | Inherited | Module does not set it. You close it: step 1 and [Run it](#run-it). The module rejects versions below 15, which is not a support check. |
| PG-STD-010 | Inherited | Module does not set it. You close it: steps 1, 3 and 6. The module rejects retention outside 7 to 35 days and defaults to 7. Geo-redundant backup is yours to decide before creation. |
| PG-STD-011 | Inherited | Module does not set it. You close it: step 8. The module does not configure Defender. |
| PG-STD-012 | Inherited | Set by module, you verify. The module passes an empty firewall rule list. You read the list through the REST API (step 6). |
| PG-STD-013 | Inherited | Set by module, you verify. The module sets `ssl_min_protocol_version` to `TLSv1.2` by default and also accepts `TLSv1.3`. |
| PG-STD-014 | Inherited | Set by module, you verify. The module turns password authentication off and has no input to turn it on (step 6). |
| PG-STD-015 | Inherited | Module does not set it. The monitoring owner creates the storage alert: step 7 and the [runbook checks](../../runbooks/postgresql.md#alerts-records-and-rehearsals). |
| PG-STD-016 | Inherited | Module does not set it. The monitoring owner creates the availability alert: [runbook checks](../../runbooks/postgresql.md#alerts-records-and-rehearsals). |
| PG-STD-017 | Inherited | Module does not set it. The approver records the backup redundancy choice before creation (step 1). Geo-redundant backup is off by default. |
| PG-STD-018 | Inherited | Module does not set it. The operations owner sets `maintenance_window` for production. The default keeps the system-managed schedule. |
| PG-STD-019 | Inherited | Module does not set it. The database operator rehearses a restore at your interval (step 10). No restore has been run. |
| PG-STD-020 | Inherited | Module does not set it. The approver records the key mode before creation. The module builds service-managed keys only. |
| PG-STD-021 | Inherited | Module does not set it. The platform operator turns on `storage_autogrow_enabled`, which is off by default, or gets a capacity review approved. |
| PG-STD-022 | Inherited | Module does not set it. The workload owner connects the application with a managed identity. The module creates no application identity or database role. |

The [coverage register](../../standards/all-resources/coverage.yaml), entry
`data/postgresql-flexible-server`, records which controls exist. The
[policy page](../../../infra/policy-as-code/PostgreSQL.md) says what each checks:

- GR-001 (PG-STD-001, 012): public access is disabled and there are no firewall
  rules.
- GR-002 (PG-STD-003, 013): secure transport is on and the TLS floor is 1.2 or
  1.3.
- GR-003 (PG-STD-008): the four tags are on the server and its private endpoint.
- The module's OPA planned-server tests check PG-STD-004, 005 and 014 on a plan.
  They are not a deployable policy rule, so nothing stops a plan that breaks them.
- PG-STD-002, 006, 007, 009 to 011 and 015 to 022 have no policy control.

## Run it

The data platform owner owns configuration and recovery. The network owner owns
the endpoint, DNS and client paths. The workload owner owns database roles and
client behaviour. Review cadence, thresholds and recipients are your inputs.

| Alert | Signal | Note |
| --- | --- | --- |
| High availability health | A [high availability health](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql) signal | No threshold or routing is designed |
| Storage use | Storage metric | A full server goes read-only. Alert even with autogrow on |
| Failed or refused connections | Server logs, if `diagnostic_settings` is set | A server with no diagnostic setting raises nothing |
| Threats | Defender alerts | Routing to a responder is untested |

At each deployment, after each restore and at each access review, run the
[server settings check](../../runbooks/postgresql.md#server-settings-check). It
covers PG-STD-006, 007, 009, 010 and 011. For PG-STD-009, compare the version with
the version policy at least once before standard support ends. Plan the next
upgrade early.

Make every server change through a saved, checked plan (step 3). Portal or CLI
changes can differ from state.

| Change | How to do it safely |
| --- | --- |
| Grow storage | Raise `storage_mb` to match the server before the next apply. Reject a plan that replaces the server |
| Change high availability mode | A recorded exception for `SameZone` or null in production. Check the region first |
| Upgrade the major version | Test client and extension compatibility outside production first. Pre-upgrade checks are not designed here |
| Set a maintenance window | Set `maintenance_window` in UTC. Pick a time the workload accepts |
| Restore | Follow the [restore runbook](../../runbooks/postgresql.md). It creates a new server and does not rewind the original |
| Remove the server | If you set a lock, it blocks deletion and the person you name lifts it. Copy the data first. See [Decide before you create it](#decide-before-you-create-it) |

Who may lift the lock is your input. For recovery, use the
[runbook](../../runbooks/postgresql.md). It is untested.

## Gaps and limits

- **Not set by the module (PG-STD-006, 007, 009, 010, 011).** Diagnostics, the
  lock and backup settings are optional or yours to choose. The version support
  check and Defender are outside the module. No automated check covers them.
- **Also not set by the module (PG-STD-015 to 022).** Alerts, records, restore
  rehearsals and application identities are yours. Maintenance window and storage
  autogrow are optional inputs. See the
  [runbook checks](../../runbooks/postgresql.md#alerts-records-and-rehearsals).
- **Limited Azure run.** See "Azure run status" at the top. The
  [test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md)
  reads back PG-STD-001, 002, 003, 004 and 008 (server tags only, not the private
  endpoint's) on one throwaway server, and PG-STD-010 at the 7-day setting only.
  It runs no high availability and sets no lock, diagnostic setting or Defender.
  It does not check DNS resolution or connect from a client. The
  [11 December run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
  passed under the current kit names, and the
  [12 December diagnostics run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)
  applied a diagnostic setting without observing a database log row during the
  923-second check. Private client access, audit delivery, high availability,
  failover and restore remain unverified.
- **Controls are partial.** No policy rule checks the private endpoint's
  existence, DNS, reachability, the Microsoft Entra setting, high availability,
  the lock, diagnostics, retention or a plan that deletes the server. Resources
  declared with `azapi` or other tools are not matched.
- **Azure Policy.** The three definitions default to `Audit`, which does not stop
  creation. Azure [evaluated all three](../../../infra/tests/azure/evidence-2026-12-25-policy.md)
  with that effect. None is left assigned, and `Deny` was not tested.
- **No regional recovery design.** Zone redundancy does not protect against a
  regional outage or data errors. Cross-region read replicas are asynchronous,
  promotion is manual, and a forced promotion can lose data. Replicas have no
  high availability. None is designed here.
- **Backup.** Automated retention stops at 35 days, and long-term retention is not
  designed. Microsoft lists
  [backup immutability](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
  as a preview that cannot be reversed. This pattern has not assessed or
  enabled it. After a restore, the new server is not highly available:
  [post-restore tasks](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)
  apply.
- **Failover.** Microsoft states failover typically takes 60 to 120 seconds, with
  [automatic failover and no expected data loss](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql).
  Not tested here. Clients must retry transient failures. Synchronous replication
  can add commit latency. Demand and limits are not assessed.
- **Same-zone high availability** protects against server failure, not zone
  failure. A customer-managed key is not designed: loss of key access makes the
  server inaccessible.
- **Not assessed:** region availability, versions, extensions, quotas, limits and
  cost. Recovery targets are not set.
- **TLS.** Azure [requires TLS by default and supports TLS 1.2 and 1.3](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls).
  Clients should verify the certificate and host name; Microsoft notes this may not
  be possible with some private DNS setups. **Do not pin certificates**: trust the
  root certificate authorities Microsoft lists, because certificates rotate.
- **Encryption at rest** is [always on](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption).

## Sources

Microsoft statements link to their Microsoft Learn pages, opened 2026-12-08.
Behaviour has been exercised in Azure only as "Azure run status" says. Microsoft pages that
back this pattern:
[reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql),
[high availability how-to](https://learn.microsoft.com/en-us/azure/postgresql/high-availability/how-to-configure-high-availability),
[Private Link networking](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link),
[TLS](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls),
[encryption at rest](https://learn.microsoft.com/en-us/azure/postgresql/security/security-data-encryption),
[Microsoft Entra authentication](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-concepts),
[backup and restore](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore),
[service overview and region limits](https://learn.microsoft.com/en-us/azure/postgresql/overview),
[version policy](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy).

Also: [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
and [ADR-0003](../../standards/decisions/0003-private-entra-only-postgresql-baseline.md),
both recommended and not accepted; the
[restore runbook](../../runbooks/postgresql.md); the
[Azure test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md).
Statements in step 6 about firewall rules and endpoint connections come from the
kit's `as-built.yaml` and the linked 11 December evidence. The Defender plan name
`OpenSourceRelationalDatabases` comes from the runbook and is unverified.
