---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database Migration Service platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain with
network, identity and management dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates.
Use the managed service to move supported database sources to Azure data
platforms ([overview](https://learn.microsoft.com/azure/dms/dms-overview)).
It is a transition capability, not a data replication or recovery service.

DMS (classic) SQL Server scenarios were retired on 15 March 2026
([notice](https://learn.microsoft.com/azure/dms/how-to-migrate-ssis-packages-managed-instance)).
Base new designs on the current service. The status of classic non-SQL
scenarios is unverified.

The platform recommends the service instance, paths and access. Consumers own
compatibility remediation, data validation, cutover and rollback decisions.
Downtime tolerance, window and acceptance criteria are inputs the adopting
organisation supplies.

## Supported scenarios

From [supported scenarios](https://learn.microsoft.com/azure/dms/resource-scenario-status);
check it again before each migration.

| Source to target | Offline | Online |
| --- | --- | --- |
| SQL Server to Azure SQL Database | GA | Not supported |
| SQL Server to SQL Managed Instance or SQL Server on Azure VM | GA | GA |
| Oracle to Azure SQL targets | Preview | Not supported |
| MySQL to Azure Database for MySQL flexible server | GA | GA |
| MongoDB to Azure Cosmos DB | GA | GA |
| PostgreSQL to Azure Database for PostgreSQL flexible server | Not listed as supported | GA |

The service does not assess compatibility or migrate logins, and does not
support migrating TDE-encrypted databases, according to the comparison table
in the [overview](https://learn.microsoft.com/azure/dms/dms-overview). The
[SQL Managed Instance overview](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview)
says encrypted database migration is supported through the service. Resolve
this conflict by test before relying on it.

## Topology, flows and decisions

**Diagram placeholder:** source, self-hosted integration runtime, backup share
or storage, migration service, target and operator boundaries. No figure
exists.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DM-D1; S-REQ-001 | Assess the source and confirm the scenario first. For SQL Server to Managed Instance, Microsoft directs users to the [migration experience in Azure Arc](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/migration-overview) ([self-hosted integration runtime](https://learn.microsoft.com/data-migration/sql-server/self-hosted-integration-runtime) guidance); or compare [Managed Instance link](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview). |
| DM-D2; S-REQ-002 | Design each path. A self-hosted integration runtime is needed to reach backups on a network share and is used for SQL Database migration; do not reuse a Data Factory runtime ([preparation](https://learn.microsoft.com/sql/sql-server/azure-arc/migration-sql-database-prepare)). That page describes the Azure Arc portal route to SQL Database, which is preview; the GA status in the table above applies to the Database Migration Service scenario, not that route. Private endpoints to source and target are listed as supported ([overview](https://learn.microsoft.com/azure/dms/dms-overview)). |
| DM-D3; S-REQ-002 | Use time-limited migration identities and grants, and remove them, the runtime and staging copies afterwards. |
| DM-D4; S-REQ-003 | Choose offline where downtime allows; it starts downtime when migration starts. Choose online to limit downtime to cutover. Rehearse both with representative data. |
| DM-D5; S-REQ-003/004 | Define reconciliation, cutover criteria and the rollback point before starting. Writes to the target after cutover are not returned to the source by this design. |

DM-T1: migration credentials, runtime host or backup files exposed
(S-REQ-002, GR-001/002); security owner reviews host, share and storage.
DM-T2: incomplete or inconsistent data at cutover (S-REQ-003); data owner
reconciles. Formal threat model and residual-risk acceptance absent.

## WAF and operations

Reliability: keep the source recoverable until acceptance (DM-D5). Security:
least privilege and cleanup (DM-D3). Cost Optimization: include runtime host,
staging storage, network transfer and parallel running; service pricing is
unverified. Operational Excellence: name a cutover owner, monitor progress and
record results (DM-D5); runbooks missing. Performance Efficiency: measure
source load, runtime capacity and bandwidth in rehearsal (DM-D4).

## Deployment and open items

Terraform: no Azure Verified Module for Database Migration Service is
identified. This repository implements no module or migration pipeline, and no
guardrail coverage is established.

Microsoft Learn links above were opened and checked 2026-12-08. Region, limits, network detail and per-scenario
prerequisites are unverified. DM-OPEN-001: data and network owners verify the
scenario, paths and TDE handling. DM-OPEN-002: engineering establishes
deployment and policy coverage. Both open.
