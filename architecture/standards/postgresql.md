---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# PostgreSQL standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision PostgreSQL, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Test or runbook | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PG-STD-001 | Turn off public network access and keep no firewall rules (no rules is a repository choice). | An approved GR-001 exception allows public access for named client addresses. A recorded exception also needs a skip of the repository policy check. | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | GR-001 | [test_postgresql_planned_server.py](../../infra/policy-as-code/opa/tests/test_postgresql_planned_server.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-overview) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| PG-STD-002 | Connect clients to the server through a private endpoint. | The server uses virtual network integration and has not yet moved to a configuration that supports private endpoints. | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/data/postgresql-flexible-server/tests/baseline.tftest.hcl) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PG-STD-003 | Require encrypted connections that use TLS 1.2 or later. | No exception | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | GR-002 | [test_postgresql_planned_server.py](../../infra/policy-as-code/opa/tests/test_postgresql_planned_server.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-tls) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| PG-STD-004 | Use Microsoft Entra authentication only, with password authentication turned off. | A client cannot use Entra ID. Use SCRAM passwords under an approved exception. | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | Not checked | [test_postgresql_planned_server.py](../../infra/policy-as-code/opa/tests/test_postgresql_planned_server.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-overview) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| PG-STD-005 | Run zone-redundant high availability on General Purpose or Memory Optimized compute. | The region or its capacity cannot provide zone-redundant high availability. | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | Not checked | [test_postgresql_planned_server.py](../../infra/policy-as-code/opa/tests/test_postgresql_planned_server.py) | [Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| PG-STD-006 | Send PostgreSQL audit and server logs to Log Analytics, or another destination your organisation approves, with a diagnostic setting.<br>**Evidence limits** The 12 December probe found no PGSQLServerLogs record after 923 seconds. Generate separate server and audit events and match both at the destination. A diagnostic setting or one event cannot prove both paths. | No exception | You set it | Not checked | [evidence-2026-12-12-diagnostics.md](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-overview) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| PG-STD-007 | Put a CanNotDelete lock on the production server to prevent accidental deletion. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-overview) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| PG-STD-008 | Tag the server and its private endpoint with cost_centre, owner, environment and data_classification (repository tag keys). | No exception | [postgresql-flexible-server](../../infra/terraform/modules/data/postgresql-flexible-server) | GR-003 | [test_postgresql_planned_server.py](../../infra/policy-as-code/opa/tests/test_postgresql_planned_server.py), [baseline.tftest.hcl](../../infra/terraform/modules/data/postgresql-flexible-server/tests/baseline.tftest.hcl) | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/security/security-overview) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| PG-STD-009 | Run a major version still inside Azure standard support. The module only rejects versions below 15, so you check the support window. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-version-policy) | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| PG-STD-010 | Set backup retention to meet your recovery target (the module accepts only 7 to 35 days), and decide on geo-redundant backup before creating the server. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore) | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| PG-STD-011 | Turn on Microsoft Defender for open-source relational databases.<br>**Evidence limits** Confirm the effective OpenSourceRelationalDatabases pricing tier in the intended subscription and check the server is covered. An enabled subscription plan alone cannot prove alert delivery. | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-databases-introduction) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 1 |
| Performance Efficiency | No line |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/postgresql).
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/overview>.
Also used: <https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-support-matrix>.
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/security/security-defender-for-cloud>.
Also used: <https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/concepts-maintenance>.
Summaries are in our words; read the source before relying on a row.

48 recommendations: 5 in code, 23 for you to do, 20 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-001 | Get to know Microsoft's reliability, high availability, backup and regional recovery guidance for the service. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md). The pattern links reliability and backup pages, not the geo-disaster recovery page. |
| PSQL-MS-002 | Match reliability and recovery targets to the workload and pick a compute tier that can meet them. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). No targets are set; they are yours. |
| PSQL-MS-003 | Decide whether you need zone-redundant or zonal high availability. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). The module defaults to zone redundant; the decision is yours. The PostgreSQL overview says new zone-redundant deployments are temporarily blocked in several large regions, so the default can fail to deploy. Check its region list and capacity first. |
| PSQL-MS-004 | Include database recovery in disaster recovery planning and exercises. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [postgresql.md](../../architecture/runbooks/postgresql.md). Failover and restore tests are recommended and a restore runbook is untested. Regional recovery is not designed. |
| PSQL-MS-005 | Add servers to your monitoring, with enhanced metrics and high availability health. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). diagnostic_settings is optional and empty by default. No enhanced metrics, thresholds or alerts. |
| PSQL-MS-006 | Choose and configure the right high availability mode. | In code | [main.tf](../../infra/terraform/modules/data/postgresql-flexible-server/main.tf), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Partial. High availability defaults to ZoneRedundant. It can be SameZone or null, zones are not set, and failover is untested. New zone-redundant deployments are blocked in some regions (see PSQL-MS-003). |
| PSQL-MS-007 | Protect against region failure with geo-redundant backups, cross-region replicas or Azure Backup. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). geo_redundant_backup_enabled is optional and off by default, and is set only at creation. No replicas or Azure Backup. Azure Backup vaulted backup is currently weekly only, so up to a week of data can be lost, and it does not support Premium SSD v2. It does not replace geo-redundant backup or a replica where you need a shorter recovery point. |
| PSQL-MS-008 | Test backup and restore regularly. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [postgresql.md](../../architecture/runbooks/postgresql.md). Point-in-time restore creates a new server. Reconnect clients and check roles, network access, server parameters, availability settings and alerts. Measure data loss and recovery time against the agreed targets. The repository has no completed application recovery drill. |

### Security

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

### Cost Optimization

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

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| PSQL-MS-034 | Define backup and retention policies that meet compliance needs. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). Retention defaults to 7 days; set it from your compliance need. Long-term retention is not designed. |
| PSQL-MS-035 | Automate routine tasks such as starting, stopping and scaling. | Not covered | No automation is described. |
| PSQL-MS-036 | Collect logs and metrics, and base runbooks on the Microsoft troubleshooting guides. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf), [postgresql.md](../../architecture/runbooks/postgresql.md), [evidence-2026-12-12-diagnostics.md](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md). The module leaves diagnostic_settings empty by default. On 12 December, the test found no PGSQLServerLogs row after 923 seconds. The kit still lacks a diagnostics step. Verify delivery for both server and audit events separately. |
| PSQL-MS-037 | Keep PostgreSQL versions current, running pre-upgrade checks and testing upgrades outside production. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Version support dates and compatibility testing are covered; pre-upgrade validation checks are not mentioned. |
| PSQL-MS-038 | Use Azure Backup policies, alone or with built-in backups, for longer retention. | You do it | [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md). Long-term backup options and limits are summarised; no policy is designed. |
| PSQL-MS-039 | Set a custom maintenance window for service updates. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). maintenance_window defaults to null, which keeps Azure's system-managed schedule. Microsoft says to use a custom schedule for production, so set one your workload can accept. |
| PSQL-MS-040 | Monitor server health and performance, using enhanced metrics where useful. | You do it | [private-postgresql-flexible-server.md](../../architecture/patterns/data/private-postgresql-flexible-server.md), [azure-database-for-postgresql-platform.md](../../architecture/reference-architectures/data/azure-database-for-postgresql-platform.md), [variables.tf](../../infra/terraform/modules/data/postgresql-flexible-server/variables.tf). diagnostic_settings is optional and empty by default. Signals, alerts and enhanced metrics are not designed. |

### Performance Efficiency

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
