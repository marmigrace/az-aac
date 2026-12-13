# Data reference architectures

Use the [storage and cache review](../../../docs/architecture/storage-review.md) to check recovery risks and outstanding tests across nine designs.

- [Azure Blob Storage platform](azure-blob-storage-platform.md)
- [Azure Files platform](azure-files-platform.md)
- [Azure SQL platform](azure-sql-platform.md)
- [Azure Database for PostgreSQL platform](azure-database-for-postgresql-platform.md)
- [Azure Database for MySQL flexible server platform](azure-database-for-mysql-platform.md)
- [SQL Server enabled by Azure Arc platform](sql-server-enabled-by-azure-arc-platform.md)
- [Azure Database Migration Service platform](azure-database-migration-service-platform.md)
- [Redis on Azure (Azure Managed Redis) platform](azure-managed-redis-platform.md)
- [Azure Databricks platform](azure-databricks-platform.md)
- [Azure Data Explorer platform](azure-data-explorer-platform.md)
- [Microsoft Fabric platform](microsoft-fabric-platform.md) — exception candidate.
- [Azure Data Lake Storage platform](azure-data-lake-storage-gen2-platform.md).
- [Azure NetApp Files platform](azure-netapp-files-platform.md).
- [Azure managed disks platform](azure-managed-disks-platform.md).
- [Azure Elastic SAN platform](azure-elastic-san-platform.md) — exception candidate.
- [Azure Managed Lustre platform](azure-managed-lustre-platform.md) — exception candidate.
- [Azure Container Storage platform](azure-container-storage-platform.md) — exception candidate.
- [SQL Server and Oracle Database on Azure VMs platform](database-engines-on-azure-vms-platform.md)
- [Oracle AI Database@Azure platform](oracle-database-at-azure-platform.md) — exception candidate.
- [Shared design baseline for analytics and storage candidates](selection-platform-common.md)
  — shared guidance, not an independently offered service.

The SQL design includes Managed Instance and the Hyperscale exception; the
PostgreSQL design covers Flexible Server, with elastic clusters as assessment only.
Apart from the limited Australia East PostgreSQL Flexible Server test runs
([11 December 2026](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md)
and [12 December 2026](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md)),
variant support and product behaviour across these designs remain unverified in Azure.
