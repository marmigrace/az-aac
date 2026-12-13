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
| New builds, migrations and vendor products with a relational database need | Non-relational data stores, which this guide does not compare |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([Azure SQL](../reference-architectures/data/azure-sql-platform.md), [PostgreSQL](../reference-architectures/data/azure-database-for-postgresql-platform.md), [database engines on Azure VMs](../reference-architectures/data/database-engines-on-azure-vms-platform.md), and exception candidate [Oracle AI Database@Azure](../reference-architectures/data/oracle-database-at-azure-platform.md)) and patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Vendor certification and existing code are checked before cost, preference or familiarity.

Where more than one option fits, compare compatibility, operational
responsibility, and service model before considering an exception.

### 2.2 Decision Tree

Apply to each relational database need. Start at question 1 and follow the
first answer that applies. The result is a starting candidate; confirm it with
the [selection validation](#41-selection-validation) checks.

1. Does the vendor certify Oracle only, or does existing PL/SQL code have no
   funded rebuild?
   - Yes, and Oracle RAC or Exadata is needed: architecture review (candidate:
     Oracle AI Database@Azure).
   - Yes, otherwise: **Oracle on Azure VMs**.
   - No: go to 2.
2. Is there a vendor product certified on SQL Server, or an existing SQL Server
   application?
   - Yes, and the vendor supports SQL Managed Instance (where a vendor is
     involved) and every required feature and job step passes testing on it:
     **Azure SQL Managed Instance**.
   - Yes, otherwise: **SQL Server on Azure VMs**.
   - No: go to 3.
3. Does the need exceed one server (scale-out), or need more storage than SQL
   Managed Instance offers?
   - Yes: architecture review (candidates: PostgreSQL elastic clusters, Azure
     SQL Database Hyperscale; Hyperscale as the larger-storage option is
     unverified).
   - No: go to 4.
4. Is there a vendor product certified on PostgreSQL, or existing PostgreSQL
   code?
   - Yes: **Azure Database for PostgreSQL Flexible Server**, once every needed
     version and extension is confirmed and the vendor supports it.
   - No: go to 5.
5. No database constraint: compare **SQL Managed Instance** and **PostgreSQL
   Flexible Server** by data model, compatibility, features and operational
   requirements.

### 2.3 Alternatives and Exceptions

| What the default can't provide | Use instead |
| --- | --- |
| Oracle: the vendor certifies Oracle only, or existing PL/SQL code has no funded rebuild | Oracle on Azure VMs |
| Vendor support: the vendor certifies SQL Server but not SQL Managed Instance | SQL Server on Azure VMs |
| None of the above fits, such as Oracle RAC or Exadata, scale-out across servers, or more storage than SQL Managed Instance offers | An architecture review. Candidates include Oracle AI Database@Azure (formerly Oracle Database@Azure), PostgreSQL elastic clusters and Azure SQL Database Hyperscale (as the larger-storage option: unverified) |

Microsoft calls [Hyperscale](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale) the recommended default tier for new OLTP workloads. Treating it as an exception here is a recommended deviation that needs a rationale from the owner. This guide does not assess Azure SQL Database as a single database or elastic pool, and records no reason for leaving it out. If you hold existing provisioned single Hyperscale databases, note that [Azure Hybrid Benefit for them ends in December 2026](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale), which affects cost.

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure SQL Managed Instance | PaaS | Managed SQL Server with close to full SQL Server compatibility | [Microsoft Learn](https://learn.microsoft.com/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview) |
| Azure Database for PostgreSQL Flexible Server | PaaS | Managed PostgreSQL. Microsoft runs patching, backups and HA once enabled. No database licence charge (unverified) | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/postgresql/overview) |
| SQL Server on Azure VMs | IaaS | SQL Server on a virtual machine you run | [Microsoft Learn](https://learn.microsoft.com/azure/azure-sql/virtual-machines/windows/sql-server-on-azure-vm-iaas-what-is-overview) |
| Oracle on Azure VMs | IaaS | Oracle Database on a virtual machine you run | [Microsoft Learn](https://learn.microsoft.com/azure/virtual-machines/workloads/oracle/oracle-reference-architecture) |

### 3.2 Compatibility and Features

| Technology | Scheduling and cross-database | PL/SQL packages | Extensions | Scale beyond one server | Private network |
| --- | --- | --- | --- | --- | --- |
| SQL Managed Instance | SQL Agent supports T-SQL, SSIS and selected replication steps. Alerts and proxies are unsupported. Microsoft Learn pages ([job automation](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/job-automation-managed-instance), [T-SQL differences](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/transact-sql-tsql-differences-sql-server)) conflict on operating system command (CmdExec) and PowerShell job-step support, so test both, and every other required step, before selecting. Cross-database queries. CLR from binary only. | No | Not applicable | No. No Hyperscale tier | Deployed inside the virtual network, where the VNet-local endpoint gives private access. [Private endpoints](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/private-endpoint-overview) are supported for access from other virtual networks, tenants or PaaS services |
| PostgreSQL Flexible Server | Unverified: confirm the scheduler extension and any cross-database need | No Oracle PL/SQL compatibility assumed (unverified); plan a rebuild | Supported extensions vary by version (unverified); check each one | Not on one server. [Elastic clusters](https://learn.microsoft.com/en-us/azure/postgresql/elastic-clusters/concepts-elastic-clusters) are the exception candidate | [Private endpoint](https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link) or virtual network integration |
| SQL Server on Azure VMs | not assessed | not assessed | not assessed | not assessed | not assessed |
| Oracle on Azure VMs | not assessed | not assessed | not assessed | not assessed | not assessed |

### 3.3 Availability and Recovery

| Technology | Zone-redundant HA | Readable copy | Backup beyond 35 days |
| --- | --- | --- | --- |
| SQL Managed Instance | Yes, on General Purpose, Next-gen General Purpose and Business Critical, at extra cost (extra cost unverified) | Built in on Business Critical. General Purpose can use a failover group secondary. The standby licensing benefit applies only when the secondary is reserved for disaster recovery, not read workloads. Confirm current feature and licence eligibility. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/failover-group-standby-replica-how-to-configure> | Long-term retention up to 10 years |
| PostgreSQL Flexible Server | Yes, except Burstable. New zone-redundant HA is [temporarily blocked in several large regions](https://learn.microsoft.com/en-us/azure/postgresql/overview) | A separately billed read replica, not on Burstable. The HA standby isn't readable | Azure Backup provides long-term retention up to 10 years. The generally available logical backup supports servers with up to 1 TB of user data and restores as files; separate physical backup v2 is preview with different limits. Databases owned by service roles, including the default `postgres` database, are excluded ([support matrix](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-support-matrix)). Vaulted backup is currently weekly only, so up to a week of data can be lost, and it does not support Premium SSD v2 storage. It does not replace geo-redundant backup or a replica where you need a shorter recovery point. Confirm eligibility and restore process. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-overview> |
| SQL Server on Azure VMs | not assessed | not assessed | not assessed |
| Oracle on Azure VMs | not assessed | not assessed | not assessed |

### 3.4 Operations and Support

| Technology | Who runs it |
| --- | --- |
| SQL Managed Instance | Microsoft runs the platform |
| PostgreSQL Flexible Server | Microsoft runs the platform. Your team runs access, configuration, version upgrade timing, monitoring, recovery testing, schema and queries |
| SQL Server on Azure VMs | not assessed |
| Oracle on Azure VMs | not assessed |

### 3.5 Cost

| Technology | What you pay for | Licence | High availability | Ways to save |
| --- | --- | --- | --- | --- |
| PostgreSQL Flexible Server | Compute by tier, storage, and backup storage beyond the free allowance equal to provisioned storage | None (unverified) | A standby replica doubles the deployment cost | Reserved capacity, up to 40% for one year and 60% for three. Stop and start for non-production. A stopped server [restarts after seven days](https://learn.microsoft.com/en-us/azure/postgresql/overview) and charges resume |
| SQL Managed Instance | not assessed | not assessed | not assessed | not assessed |
| SQL Server on Azure VMs | not assessed | not assessed | not assessed | not assessed |
| Oracle on Azure VMs | not assessed | not assessed | not assessed | not assessed |

## 4. Applicability

### 4.1 Selection Validation

Apply the decision tree to each distinct relational database need after confirming the data model, relationships, query and transaction patterns, scale and consistency. The result is a starting candidate, confirmed by these checks. Use the linked Reference Architecture and applicable patterns for detailed design after selection.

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
| [Read replicas in Azure Database for PostgreSQL](https://learn.microsoft.com/en-us/azure/postgresql/read-replica/concepts-read-replicas) | PostgreSQL readable copies |
| [Backup and restore in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore) | PostgreSQL backup cost and long-term retention |
| [How to optimize costs in Azure Database for PostgreSQL flexible server](https://learn.microsoft.com/azure/postgresql/configure-maintain/how-to-cost-optimization) | PostgreSQL reservations and high availability cost |
| [Elastic clusters in Azure Database for PostgreSQL](https://learn.microsoft.com/en-us/azure/postgresql/elastic-clusters/concepts-elastic-clusters) | PostgreSQL scale-out |
| [Azure Backup support matrix for PostgreSQL flexible server](https://learn.microsoft.com/en-us/azure/backup/backup-azure-database-postgresql-flex-support-matrix) | Vaulted backup frequency and storage limits |
| [Azure Database for PostgreSQL overview](https://learn.microsoft.com/en-us/azure/postgresql/overview) | Seven-day stop limit and zone-redundant HA region blocks |
| [Hyperscale service tier](https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale) | Hyperscale default wording and Azure Hybrid Benefit end |
| [Architectures for Oracle database on Azure Virtual Machines](https://learn.microsoft.com/azure/virtual-machines/workloads/oracle/oracle-reference-architecture) | Oracle RAC support on Azure VMs |
| [FAQ for Oracle AI Database@Azure (formerly Oracle Database@Azure)](https://learn.microsoft.com/azure/oracle/oracle-db/faq-oracle-database-azure) | Oracle RAC on Exadata in Azure |
