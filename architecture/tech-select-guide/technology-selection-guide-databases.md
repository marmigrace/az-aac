---
type: selection-guide
maturity: guidance
sources_checked: null
review_by: 2027-01-08
---

# Technology Selection Guide - Databases

## 1. Business Context

### 1.1 Drivers & Objectives

Choose a database based on data model, compatibility, scale, availability, and recovery needs.

Consider the skills and operational responsibilities required for each database option.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| New builds, migrations and vendor products | Detailed design for a chosen technology is covered by its Reference Architecture ([Azure SQL](../reference-architectures/data/azure-sql-platform.md), [PostgreSQL](../reference-architectures/data/azure-database-for-postgresql-platform.md), [database engines on Azure VMs](../reference-architectures/data/database-engines-on-azure-vms-platform.md)) and Cloud Patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Vendor certification and existing code are checked before cost, preference or familiarity.

Where more than one option fits, compare compatibility, operational
responsibility, and service model before considering an exception.

### 2.2 Decision Tree

Use the criteria and validation checks below to identify a candidate. Verify it against workload requirements and authoritative product documentation.

### 2.3 Alternatives and Exceptions

| What the default can't provide | Use instead |
| --- | --- |
| Oracle: the vendor certifies Oracle only, or existing PL/SQL code has no funded rebuild | Oracle on Azure VMs |
| Vendor support: the vendor certifies SQL Server but not SQL Managed Instance | SQL Server on Azure VMs |
| None of the above fits, such as Oracle RAC or Exadata, scale-out across servers, or more storage than SQL Managed Instance offers | A architecture review. Candidates include Oracle AI Database@Azure (formerly Oracle Database@Azure), PostgreSQL elastic clusters and Azure SQL Database Hyperscale (as the larger-storage option: unverified) |

Microsoft calls [Hyperscale](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale) the recommended default tier for new OLTP workloads. Treating it as an exception here is a recommended deviation that needs a rationale from the owner.

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure SQL Managed Instance | PaaS | Managed SQL Server with close to full SQL Server compatibility | [Microsoft Learn](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview) |
| Azure Database for PostgreSQL Flexible Server | PaaS | Managed PostgreSQL. Microsoft runs patching, backups and HA once enabled. No database licence charge (unverified) | [Microsoft Learn](https://learn.microsoft.com/azure/postgresql/flexible-server/overview) |

### 3.2 Compatibility and Features

| Technology | Scheduling and cross-database | PL/SQL packages | Extensions | Scale beyond one server | Private network |
| --- | --- | --- | --- | --- | --- |
| SQL Managed Instance | SQL Agent supports T-SQL, SSIS and selected replication steps. Alerts and proxies are unsupported. Microsoft Learn pages ([job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance), [T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server)) conflict on operating system command (CmdExec) and PowerShell job-step support, so test both, and every other required step, before selecting. Cross-database queries. CLR from binary only. | No | Not applicable | No. No Hyperscale tier | Deployed inside the virtual network, where the VNet-local endpoint gives private access. [Private endpoints](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/private-endpoint-overview) are supported for access from other virtual networks, tenants or PaaS services |

### 3.3 Availability and Recovery

| Technology | Zone-redundant HA | Readable copy | Backup beyond 35 days |
| --- | --- | --- | --- |
| SQL Managed Instance | Yes, on General Purpose, Next-gen General Purpose and Business Critical, at extra cost (extra cost unverified) | Built in on Business Critical. General Purpose can use a failover group secondary. The standby licensing benefit applies only when the secondary is reserved for disaster recovery, not read workloads. Confirm current feature and licence eligibility. Microsoft Learn: https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/failover-group-standby-replica-how-to-configure | Long-term retention up to 10 years |
| PostgreSQL Flexible Server | Yes, except Burstable | A separately billed read replica, not on Burstable. The HA standby isn't readable | Azure Backup provides long-term retention up to 10 years. The generally available logical backup supports databases up to 1 TB and restores as files; separate physical backup v2 is preview with different limits. Confirm eligibility and restore process. Microsoft Learn: https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-overview |

### 3.4 Operations and Support

| Technology | Who runs it |
| --- | --- |
| SQL Managed Instance | Microsoft runs the platform |

### 3.5 Cost

| Technology | What you pay for | Licence | High availability | Ways to save |
| --- | --- | --- | --- | --- |
| PostgreSQL Flexible Server | Compute by tier, storage, and backup storage beyond the free allowance equal to provisioned storage | None (unverified) | A standby replica doubles the deployment cost | Reserved capacity, up to 40% for one year and 60% for three. Stop and start for non-production |

## 4. Applicability

### 4.1 Selection Validation

Apply the decision tree to each distinct relational database need after confirming the data model, relationships, query and transaction patterns, scale and consistency. The result is a starting candidate, confirmed by these checks. Use the linked Reference Architecture and applicable Cloud Patterns for detailed design after selection.

| Check | Evidence |
| --- | --- |
| The vendor supports the chosen technology | Written vendor support statement |
| For Oracle, existing PL/SQL code has no funded rebuild | Application owner's confirmation |
| Every feature and extension the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| The licence position is confirmed, including Oracle per-vCPU licensing (unverified) before any VM is added or resized | Licence check |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

| Scenario | Outcome | Reason |
| --- | --- | --- |
| An existing SQL Server application with SQL Agent jobs moves to Azure | SQL Managed Instance | Inventory and test required job steps; use SQL Server on VMs if a required step is unsupported. |
| A new application has no vendor database constraint | Compare SQL Managed Instance and PostgreSQL Flexible Server | Select by data model, compatibility, features, and operational requirements |
| Purchased software is certified only on Oracle Database 19c | Oracle on Azure VMs | Confirm vendor support, licensing, and edition before deployment |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Prepare to choose a data store in Azure](https://learn.microsoft.com/azure/architecture/guide/technology-choices/data-stores-getting-started) | Data requirements to identify first, private network support and data residency |
| [What is Azure SQL Managed Instance?](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview) | SQL Managed Instance compatibility and cost options |
| [T-SQL differences between SQL Server and Azure SQL Managed Instance](https://learn.microsoft.com/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server) | SQL Agent and CLR limits; compare the [Job Automation with SQL Agent Jobs](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance) page, which conflicts on operating system command and PowerShell job-step support. Test both. |
| [Availability through local and zone redundancy](https://learn.microsoft.com/azure/azure-sql/managed-instance/high-availability-sla-local-zone-redundancy) | SQL Managed Instance zone redundancy |
| [Stop and start an instance](https://learn.microsoft.com/azure/azure-sql/managed-instance/instance-stop-start-how-to) | SQL Managed Instance cost option limits |
| [Read replicas in Azure Database for PostgreSQL](https://learn.microsoft.com/azure/postgresql/read-replica/concepts-read-replicas) | PostgreSQL readable copies |
| [Backup and restore in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/azure/postgresql/backup-restore/concepts-backup-restore) | PostgreSQL backup cost and long-term retention |
| [How to optimize costs in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/azure/postgresql/configure-maintain/how-to-cost-optimization) | PostgreSQL reservations and high availability cost |
| [Elastic clusters in Azure Database for PostgreSQL](https://learn.microsoft.com/azure/postgresql/elastic-clusters/concepts-elastic-clusters) | PostgreSQL scale-out |
| [Architectures for Oracle database on Azure Virtual Machines](https://learn.microsoft.com/azure/virtual-machines/workloads/oracle/oracle-reference-architecture) | Oracle RAC support on Azure VMs |
| [FAQ for Oracle AI Database@Azure (formerly Oracle Database@Azure)](https://learn.microsoft.com/azure/oracle/oracle-db/faq-oracle-database-azure) | Oracle RAC on Exadata in Azure |
