---
type: pattern
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Run one Azure SQL Database on a private logical server

Guidance, version 0.1, 13 December 2026. Proposed owner is the database platform
owner. Azure tests are **NOT RUN**.
Catalogue `data-azuresql-standard`.

**Deleting the server can remove every database and all point-in-time backups.**
This design has no long-term retention or independent recovery copy.
[Restore to a new database](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)
before considering any replacement. Do not rely on preview server recovery.

## Use this pattern?

Choose the [module](../../../infra/terraform/modules/data/azure-sql/README.md)
for one application that can use Microsoft Entra authentication, a single
database and private connections restricted to TCP port 1433. It creates a
logical server and a zone-redundant General Purpose database on standard-series
hardware, with two provisioned virtual cores. It creates a private endpoint,
Domain Name System (DNS) zone group, server audit, database diagnostics and server delete lock.

The [reference architecture](../../reference-architectures/data/azure-sql-platform.md)
starts with Hyperscale in SQL-DEC-006 and prefers Redirect. This candidate
targets a measured small, steady workload with no need for Hyperscale features.
[Proxy](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-architecture)
keeps the gateway in the path and can reduce throughput. Use this variant only
when network or client constraints preclude Redirect. Record those constraints
and the tier comparison before adoption. Measure latency and reconnects for every
client on the server. The owner has yet to accept this choice.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| A vendor needs SQL Server Agent or instance features | A logical server does not supply the required instance boundary | Check the [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and assess Managed Instance |
| A workload needs regional recovery, retention over 35 days or its own encryption key | This profile lacks those recovery and key arrangements | Design and test the required recovery path |
| Client throughput or storage growth exceeds the tested envelope | This root fixes `GP_Gen5_2` | Compare larger tiers, Hyperscale and a Redirect-capable network |

Budget for provisioned compute and licensing, data and backup storage, diagnostics,
Defender, Private Link and an extra database during restore. [General Purpose
zone redundancy costs extra](https://learn.microsoft.com/en-us/azure/reliability/reliability-sql-database).
Check regional capacity, cost and time limits before any trial.

### What you supply

Use the [Azure SQL example](../../../infra/terraform/examples/azure-sql/README.md)
and its [module inputs](../../../infra/terraform/modules/data/azure-sql/variables.tf).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location` | Existing test group and a short region code where Gen5 zones and zone-redundant backups are available | Platform |
| `server_name`, `database_name` | Unused logical server name and new user database name | Database platform |
| `entra_administrator` | Approved administrator group with `login_username`, `object_id`, `tenant_id`. Verify type and membership outside Terraform | Identity |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Existing endpoint subnet and linked [SQL private zone](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns) named `privatelink.database.windows.net` in Azure public cloud | Network |
| `log_analytics_workspace_id` | Approved workspace with restricted readers and agreed retention | Operations |
| `backup_retention_days` | 7 to 35 whole days, selected against recovery targets. Record acceptance of no long-term retention | Data owner |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance |
| Deployer identity | Write SQL resources, Entra-only settings, audit, diagnostics, endpoint, zone group and lock. Confirm joins and approval rights. Separate database grants from provisioning | Identity |
| State backend | Protected AzureRM backend and a distinct state key per logical server, separate from network state | Platform |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Delete or replace the server or database | Server deletion puts every restore point at risk. A [lock](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) does not prevent destructive SQL statements | Reject deletes, replacements and lock removal. Back up, restore and verify independently before a migration |
| Set the [minimum transport security version](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-settings) | The default setting cannot be restored. Older clients may fail | Test drivers before enforcing Transport Layer Security (TLS) 1.2 |
| Shorten retention or change [backup redundancy](https://learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview) | Older restore points can expire. Changing redundancy affects future backups only | Agree the maximum tolerable data loss and downtime first. Recheck the earliest available restore point |
| Change administrator or service identity | A group change can lock out operators or elevate an app | Verify recovery access and test a second authorised administrator before removing the first |

## Logical diagram

The client resolves the server name privately. Follow the connection from the
endpoint subnet to the logical server and the database it hosts.

![A private client reaches Azure SQL Database through a private endpoint. The server controls identity and auditing. Restore creates a separate database.](../../diagrams/azuresql-standard-logical.drawio.svg)

The endpoint belongs to the server. The database remains a managed service
outside the client subnet. A restore requires a second database with its own
checks and running cost. [Edit the logical view](../../diagrams/azuresql-standard-logical.drawio).

## Assumptions, dependencies and constraints

The workload owner manages schema changes, database grants and client retries.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Virtual network](../../standards/virtual-network.md) and [private connectivity](../../standards/private-connectivity.md) | Network | Clients resolve `<server>.database.windows.net` to the endpoint. Use the [server name](https://learn.microsoft.com/en-us/azure/azure-sql/database/private-endpoint-overview) for certificate validation, never the private address or alias |
| [Managed identity](../../standards/managed-identity.md) and [Entra-only authentication](https://learn.microsoft.com/en-us/azure/azure-sql/database/authentication-azure-ad-only-authentication) | Identity and database platform | Check the application is a separate contained database user. Verify allowed actions and denied administration |
| [Azure Monitor](../../standards/azure-monitor.md), [Log Analytics](../../standards/log-analytics.md), [Defender for Cloud](../../standards/defender-for-cloud.md) | Security and operations | Require existing subscription-level Defender for SQL before deployment. Verify audit delivery, incident routing, vulnerability scans, workspace access and retention |
| Recovery contract | Data owner | Record maximum data loss, or recovery point objective, and maximum outage, or recovery time objective. Time a restore before adoption |

## Build it

These steps are untested. Use synthetic data only in an authorised test after
network proof and cost approval. Keep the backend file, inputs and plan protected.

Verify resource provider registrations before initialisation.
Set `BACKEND_FILE` and `INPUT_FILE` to absolute paths outside the checkout.

1. Verify clients support Entra-only access, trusted certificates, TLS 1.2 and Proxy. Confirm the region admits the selected tier, zones and backup option. Stop if any check fails.
2. Open `infra/terraform/examples/azure-sql/`. Run `terraform init -input=false -backend-config="$BACKEND_FILE"` then `terraform validate`. Match the state key, subscription and provider version to the reviewed change.
3. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out=trial.tfplan` and inspect `terraform show trial.tfplan`. Reject replacement, lock removal, firewall rules, public access, a different admin, lost retention, disabled Express assessment or missing audit export.
4. Apply only the reviewed plan with `terraform apply -input=false trial.tfplan`. Read back the endpoint approval, server security settings, database, audit, diagnostics, backup settings, tags and inherited lock.
5. Follow the [runbook](../../runbooks/azure-sql.md) to grant the application only required actions. Verify private client success, public and unauthorised denials, log delivery and a timed restore. Leave release blocked if a check fails.

## Requirement inheritance

The [Azure SQL standard](../../standards/azure-sql.md) applies to two services.
Each row below addresses the SQL Database branch. The [guardrail register](../../standards/all-resources/coverage.yaml)
records automated checks. "Inherited" means the pattern carries the requirement,
not that it is met. Rows name who must close what the module does not set.

| ID | Disposition | Reason |
| --- | --- | --- |
| SQL-STD-001 | Inherited | Public access off, no firewall rules, private endpoint and DNS zone group. Network owner tests links and resolver paths |
| SQL-STD-003 | Inherited | Entra-only on the logical server. Identity owner verifies admin group membership |
| SQL-STD-013 | Inherited | Database owner checks effective grants and excludes application identities from server administration, the Entra admin group and `db_owner` |
| SQL-STD-004 | Inherited | Minimum TLS 1.2. Workload owner tests client encryption and certificate validation |
| SQL-STD-005 | Inherited | [Transparent data encryption](https://learn.microsoft.com/en-us/azure/azure-sql/database/transparent-data-encryption-tde-overview) with service-managed keys. Verify each user database after restore |
| SQL-STD-006 | Inherited | [Server auditing](https://learn.microsoft.com/en-us/azure/azure-sql/database/auditing-setup) covers new databases. Verify audit events through `master` and [database logs and metrics](https://learn.microsoft.com/en-us/azure/azure-sql/database/metrics-diagnostic-telemetry-logging-streaming-export-configure) separately |
| SQL-STD-007 | Inherited | The server requests [Express vulnerability assessment](https://learn.microsoft.com/en-us/azure/defender-for-cloud/sql-azure-vulnerability-assessment-enable). Security supplies [Defender for SQL](https://learn.microsoft.com/en-us/azure/azure-sql/database/azure-defender-for-sql) and verifies scan results and named recipients |
| SQL-STD-008 | Inherited | Operations owns failed connection, storage and key-access incident routing. No failover group or customer key here |
| SQL-STD-009 | Inherited | General Purpose with zones and zone-redundant backups. Verify support in the target subscription before accepting |
| SQL-STD-010 | Inherited | Enforce the selected short retention window. The data owner records targets, no long-term retention, test schedule and measured restore |
| SQL-STD-011 | Inherited | `CanNotDelete` on every server in this variant. Limit authority to lift it |
| SQL-STD-012 | Inherited | Set required tags on the logical server, database and endpoint. No pool or instance |
| SQL-STD-014 | Inherited | The module creates the private endpoint and uses the Proxy connection policy. The workload owner connects with the server name |
| SQL-STD-015 | Inherited | The module attaches a private DNS zone group. The network owner supplies the zone, links and resolver path, and checks resolution |
| SQL-STD-016 | Not applicable | This pattern creates a logical server, not a managed instance |
| SQL-STD-017 | Not applicable | This pattern creates a logical server, not a managed instance |
| SQL-STD-018 | Inherited | The module sends database Errors, Deadlocks, Timeouts and Basic metrics to your workspace. Operations checks they arrive |
| SQL-STD-019 | Inherited | The module names no recipient. Security configures who receives assessment results and alerts ([runbook](../../runbooks/azure-sql.md)) |
| SQL-STD-020 | Not applicable | This pattern creates a logical server, not a managed instance |
| SQL-STD-021 | Inherited | The module creates no storage alert. Operations creates it at your threshold and tests its routing ([runbook](../../runbooks/azure-sql.md)) |
| SQL-STD-022 | Not applicable | This design has no failover group or geo-replication. If you add one, the line applies |
| SQL-STD-023 | Not applicable | This design uses service-managed keys, not a customer-managed key |
| SQL-STD-024 | Not applicable | This pattern creates a logical server, not a managed instance |
| SQL-STD-025 | Inherited | The module sets zone-redundant backup storage on the database |
| SQL-STD-026 | Inherited | The module sets point-in-time retention from your input and zone-redundant backups. It sets no long-term retention, so the data owner records that none is needed, or chooses another design |
| SQL-STD-027 | Inherited | The module runs no restore. The database platform operator runs the timed restore in the [runbook](../../runbooks/azure-sql.md). None has been run |
| SQL-STD-028 | Not applicable | This pattern creates a logical server, not a managed instance |
| SQL-STD-029 | Inherited | The module and example define the server and database. The operator records why any resource, such as a restored copy, was created outside them |
| SQL-STD-030 | Inherited | This design has no regional recovery. The data owner records the design that meets the targets, or why none is needed |
| SQL-STD-031 | Not applicable | This design uses service-managed keys, so no key vault holds the key |

### Managed Instance needs a separate implementation

The same standard applies again to a future instance. That design must address
its [dedicated delegated subnet](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/connectivity-architecture-overview),
service-aided routes and rules, named inbound sources and disabled public endpoint.
It needs instance-specific Entra administration, application grants, TLS checks,
encryption, auditing, diagnostics, Defender, Resource Health and capacity alerts.
Prove the hardware, zone availability, zone-resilient backups, retention, timed
restore, update policy, locks and tags on an actual instance. Test lag if a
failover group is added. No instance control inherits proof from this server.

## Run it

| Alert | Signal | Note |
| --- | --- | --- |
| Connections failing | [Failed connections and user errors](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-sql-servers-databases-metrics) | Distinguish access errors from a service fault |
| Capacity or protection at risk | Storage percentage, missing audit events or failed restore | Use the [recovery runbook](../../runbooks/azure-sql.md). Escalate missed targets to the data owner |

| Well-Architected pillar | Change | How to do it safely |
| --- | --- | --- |
| Reliability | Restore after logical corruption | Keep the original, reconcile later writes and validate the copy before cutover |
| Security | Rotate group membership | Test approved and denied access. Keep a separate administrator available |
| Cost Optimization | Alter retention | Compare storage spend against recovery obligations before reducing protection |
| Operational Excellence | Change monitoring destinations | Observe fresh success and failure events in the approved workspace |
| Performance Efficiency | Change tier or routing | Compare peak query latency, resource consumption and retry behaviour under load |

## Gaps and limits

[GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) lack SQL-specific Checkov checks, Open Policy Agent rules with tests and Azure Policy definitions here.
The [guardrail coverage register](../../standards/all-resources/coverage.yaml) records a partial [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) suite for `data/azure-sql` (SQL-STD-007: Checkov, OPA with unit tests and an Audit Azure Policy definition) that checks Express vulnerability assessment configuration without proving live Defender coverage, scheduled scans or policy assignment.
The [AzureRM 4.81.0 database page](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/mssql_database)
lists fewer zone-capable tiers than Microsoft Learn. The [provider](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/mssql/mssql_database_resource.go)
sends the zone flag. Require a positive read-back for this tier. Never retry with zones off.
Live enforcement, regional capacity, pricing and restore performance remain unverified.
No schema, application grants, alerts, independent backup or regional replication are created.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
recommends Private Link. The [facts file](../../../sources/claims/azuresql-standard.yaml) records supporting extracts and unresolved claims.
