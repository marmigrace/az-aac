---
type: recommendations
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for PostgreSQL flexible server: Microsoft recommendations and our answer

Generated from the YAML file beside this page. Do not edit by hand.

Source: [Microsoft guidance for Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/postgresql).
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/overview>.
Also used: <https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-support-matrix>.
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/security/security-defender-for-cloud>.
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-maintenance>.
Summaries are in our words; read the source before relying on a row.

48 recommendations: 5 in code, 23 for you to do, 20 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

## Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-001 | Get to know Microsoft's reliability, high availability, backup and regional recovery guidance for the service. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md). The pattern links reliability and backup pages, not the geo-disaster recovery page. |
| PSQL-MS-002 | Match reliability and recovery targets to the workload and pick a compute tier that can meet them. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). No targets are set; they are yours. |
| PSQL-MS-003 | Decide whether you need zone-redundant or zonal high availability. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). The module defaults to zone redundant; the decision is yours. The PostgreSQL overview says new zone-redundant deployments are temporarily blocked in several large regions, so the default can fail to deploy. Check its region list and capacity first. |
| PSQL-MS-004 | Include database recovery in disaster recovery planning and exercises. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [postgresql.md](../../architecture/runbooks/postgresql.md). Failover and restore tests are recommended and a restore runbook is untested. Regional recovery is not designed. |
| PSQL-MS-005 | Add servers to your monitoring, with enhanced metrics and high availability health. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). diagnostic_settings is optional and empty by default. No enhanced metrics, thresholds or alerts. |
| PSQL-MS-006 | Choose and configure the right high availability mode. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. High availability defaults to ZoneRedundant. It can be SameZone or null, zones are not set, and failover is untested. New zone-redundant deployments are blocked in some regions (see PSQL-MS-003). |
| PSQL-MS-007 | Protect against region failure with geo-redundant backups, cross-region replicas or Azure Backup. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). geo_redundant_backup_enabled is optional and off by default, and is set only at creation. No replicas or Azure Backup. Azure Backup vaulted backup is currently weekly only, so up to a week of data can be lost, and it does not support Premium SSD v2. It does not replace geo-redundant backup or a replica where you need a shorter recovery point. |
| PSQL-MS-008 | Test backup and restore regularly. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [postgresql.md](../../architecture/runbooks/postgresql.md). A restore test and runbook are described; no frequency is set and neither has been run. |

## Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-009 | Review the Azure security baseline for the service. | Not covered | The baseline has not been reviewed or mapped here. |
| PSQL-MS-010 | Control and audit identity and access, using Microsoft Entra ID. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. Microsoft Entra authentication only, with a required administrator. Database roles, least privilege and sign-in auditing are yours. |
| PSQL-MS-011 | Isolate the server from other components and public networks with server and network firewall controls. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. Public access is off, there are no firewall rules and a private endpoint is created. Security group rules are yours; see the guardrail coverage register for policy checks. |
| PSQL-MS-012 | Add native protections such as row-level security and connection throttling, and audit server configuration. | Not covered | Row-level security, throttling and configuration audits are not described. |
| PSQL-MS-013 | Restrict database access with network security groups, application security groups and firewall rules. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf). The module adds no firewall rules and turns public access off. It creates no network or application security groups; those are yours. |
| PSQL-MS-014 | Connect to databases over Azure Private Link. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. Creates the private endpoint and its DNS zone group. You supply the subnet, private DNS zone and zone links; not deployed. |
| PSQL-MS-015 | Use Microsoft Entra ID to authenticate and authorise, including managed identities. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. Microsoft Entra authentication on and password authentication off. Managed identities, database roles and client compatibility are yours. |
| PSQL-MS-016 | Turn on Microsoft Defender for Cloud to track misconfigurations and vulnerabilities. | Not covered | Not discussed. |
| PSQL-MS-017 | Use row-level security to limit which rows each role can see and change. | Not covered | Schema-level controls are not described. |
| PSQL-MS-018 | Where compliance needs it, use customer-managed keys in Key Vault, including cross-tenant keys where relevant. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf). The module has no customer-managed key input. The key mode is set only at creation; cross-tenant keys are not discussed. |
| PSQL-MS-019 | For the highest security needs, use confidential computing to protect data in use. | Not covered | Not discussed. |
| PSQL-MS-020 | Throttle connections from IP addresses with repeated failed sign-ins. | Not covered | Connection throttling is not discussed. Microsoft pages disagree on the server parameter name (the Well-Architected guide says connection_throttling; the Defender for Cloud page, marked preview, says connection_throttle), so the correct name is unverified; confirm it on a server. |
| PSQL-MS-021 | Run security audits regularly. | Not covered | Access review is listed as an operator duty; no security audit is described. |

## Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-022 | Estimate the starting cost with the Azure pricing calculator. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Cost items are listed; no estimate exists. |
| PSQL-MS-023 | Choose between the Burstable, General Purpose and Memory Optimized tiers to suit the workload. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). sku_name has no default and Burstable is rejected. Choose the tier and size after load testing. |
| PSQL-MS-024 | Watch capacity and demand to decide when and how to scale. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Capacity monitoring is recommended; no scaling triggers are set. |
| PSQL-MS-025 | Consider one or three year compute reservations. | Not covered | Discounts are not discussed. |
| PSQL-MS-026 | Use the backup storage included with your provisioned storage, free up to the same size. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md). It says storage beyond the included amount can cost more; the amount is not stated. |
| PSQL-MS-027 | Allow for high availability roughly doubling instance cost. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md) |
| PSQL-MS-028 | Understand Azure Backup protected instance and backup storage charges. | Not covered | Azure Backup charges are not described. |
| PSQL-MS-029 | Put the server in the same region as the application to limit transfer cost. | Not covered | Region is your input; co-location is not discussed. |
| PSQL-MS-030 | Consolidate databases and servers where practical. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Shared servers do not isolate consumers by themselves; weigh risk against cost. |
| PSQL-MS-031 | Right-size the tier and SKU, using Azure Advisor suggestions. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Sizing after load testing is recommended. Azure Advisor is not mentioned. |
| PSQL-MS-032 | Scale compute and storage as demand changes, noting storage cannot shrink. | Not covered | No scaling procedure, and the storage limit is not mentioned. |
| PSQL-MS-033 | Stop the server when it is not needed. | Not covered | Start and stop is not discussed. A stopped server stays stopped for only seven days, then restarts and charges resume. |

## Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-034 | Define backup and retention policies that meet compliance needs. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Retention defaults to 7 days; set it from your compliance need. Long-term retention is not designed. |
| PSQL-MS-035 | Automate routine tasks such as starting, stopping and scaling. | Not covered | No automation is described. |
| PSQL-MS-036 | Collect logs and metrics, and base runbooks on the Microsoft troubleshooting guides. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf), [postgresql.md](../../architecture/runbooks/postgresql.md). diagnostic_settings is optional and empty by default. Only a restore runbook exists and the troubleshooting guides are not linked. |
| PSQL-MS-037 | Keep PostgreSQL versions current, running pre-upgrade checks and testing upgrades outside production. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Version support dates and compatibility testing are covered; pre-upgrade validation checks are not mentioned. |
| PSQL-MS-038 | Use Azure Backup policies, alone or with built-in backups, for longer retention. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Long-term backup options and limits are summarised; no policy is designed. |
| PSQL-MS-039 | Set a custom maintenance window for service updates. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). maintenance_window defaults to null, which keeps Azure's system-managed schedule. Microsoft says to use a custom schedule for production, so set one your workload can accept. |
| PSQL-MS-040 | Monitor server health and performance, using enhanced metrics where useful. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). diagnostic_settings is optional and empty by default. Signals, alerts and enhanced metrics are not designed. |

## Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-041 | Use built-in features to find queries to improve. | Not covered | Query design is left to consumers; no tooling is described. |
| PSQL-MS-042 | Use index tuning to get advice on indexes to add or drop. | Not covered | Indexing is not discussed. |
| PSQL-MS-043 | Send read-only work to read replicas where the application allows. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Replicas are asynchronous and no replica design is supplied. |
| PSQL-MS-044 | Use query store to track query performance over time. | Not covered | Not discussed. |
| PSQL-MS-045 | Use Query Performance Insight to find slow and resource-heavy queries. | Not covered | Not discussed. |
| PSQL-MS-046 | Use index tuning with query store for index recommendations. | Not covered | Not discussed. |
| PSQL-MS-047 | Use intelligent tuning to adjust the server to its workload automatically. | Not covered | Not discussed. |
| PSQL-MS-048 | Turn on PgBouncer for connection pooling. | Not covered | Connection pooling is not discussed. |
