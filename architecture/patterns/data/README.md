# Data patterns

Choose a data service and identify the copy, permissions and recovery path that must survive a failure.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Azure SQL Database](azuresql-standard.md) | Use one General Purpose database on a private logical server. Assess Managed Instance separately. | [Example](../../../infra/terraform/examples/azure-sql/README.md) | [Runbook](../../runbooks/azure-sql.md) |
| [Blob Storage](blob-standard.md) | Use a flat namespace with versioning. Recover an object without overwriting later writes. | [Example](../../../infra/terraform/examples/blob-storage/README.md) | [Runbook](../../runbooks/blob-storage-operations.md) |
| [Container Storage](containerstorage-standard.md) | Install the extension on an existing cluster. Use disposable local storage and keep checkpoints elsewhere. | [Component only](../../../infra/terraform/examples/container-storage/README.md) | [Runbook](../../runbooks/container-storage-operations.md) |
| [SQL Server on a virtual machine](databasevm-standard.md) | Register an existing Windows SQL Server host. Protect the databases independently of host recovery. | [Component only](../../../infra/terraform/examples/database-engines-on-vms/README.md) | [Runbook](../../runbooks/database-engines-on-vms-operations.md) |
| [Databricks](databricks-standard.md) | Isolate a workspace for classic compute. Supply private sign-in and catalogue grants. | [Example](../../../infra/terraform/examples/databricks/README.md) | [Runbook](../../runbooks/databricks-operations.md) |
| [Data Lake Storage](datalake-standard.md) | Separate directory access from account access. Resolve the versioning exception and prove recovery before adoption. | [Example](../../../infra/terraform/examples/data-lake-storage/README.md) | [Runbook](../../runbooks/data-lake-storage-operations.md) |
| [Managed Disks](disks-managed.md) | Create an empty zone-redundant data disk for one writer. The compute owner controls attachment. | [Example](../../../infra/terraform/examples/managed-disks/README.md) | [Runbook](../../runbooks/managed-disks-operations.md) |
| [Elastic SAN](elasticsan-standard.md) | Add a private volume group and endpoint to an existing SAN. Confirm transport approval and host isolation. | [Component only](../../../infra/terraform/examples/elastic-san/README.md) | [Runbook](../../runbooks/elastic-san-operations.md) |
| [Data Explorer](explorer-standard.md) | Restrict cluster access. Keep the replay source and ingestion checkpoint outside the cluster. | [Example](../../../infra/terraform/examples/data-explorer/README.md) | [Runbook](../../runbooks/data-explorer-operations.md) |
| [Microsoft Fabric](fabric-standard.md) | Separate publishing workspaces from report audiences. Test refresh, access and rollback for each item. | Design only | [Runbook](../../runbooks/fabric-operations.md) |
| [Azure Files](files-standard.md) | Provide a private share for Windows clients. Check permissions on a separate recovery copy. | [Example](../../../infra/terraform/examples/azure-files/README.md) | [Runbook](../../runbooks/azure-files.md) |
| [Managed Lustre](lustre-managed.md) | Run restartable jobs on scratch storage. Verify exported results and metadata before removal. | [Example](../../../infra/terraform/examples/managed-lustre/README.md) | [Runbook](../../runbooks/managed-lustre-operations.md) |
| [Database Migration Service](migration-standard.md) | Prepare the service for a MySQL migration. Rehearse cutover and reconciliation separately. | [Example](../../../infra/terraform/examples/database-migration-service/README.md) | [Runbook](../../runbooks/database-migration-service-operations.md) |
| [MySQL](mysql-standard.md) | Use delegated networking and a zonal standby. Confirm architecture approval and test an isolated restore. | [Example](../../../infra/terraform/examples/mysql/README.md) | [Runbook](../../runbooks/mysql-operations.md) |
| [NetApp Files](netappfiles-standard.md) | Prepare an account and pool. Approve volumes, protocols and restored file access separately. | [Component only](../../../infra/terraform/examples/netapp-files/README.md) | [Runbook](../../runbooks/netapp-files-operations.md) |
| [Oracle Database@Azure](oracle-managed.md) | Confirm tenancy, private routing, licence ownership and recovery across both providers. | Design only | [Runbook](../../runbooks/oracle-database-at-azure-operations.md) |
| [PostgreSQL flexible server](private-postgresql-flexible-server.md) | Combine private access and high availability. Measure recovery with a new server and real client checks. | [Example](../../../infra/terraform/examples/postgresql-flexible-server/README.md) | [Runbook](../../runbooks/postgresql.md) |
| [Managed Redis](redis-managed.md) | Keep the source authoritative. Limit refill traffic when recovering a cold cache. | [Example](../../../infra/terraform/examples/managed-redis/README.md) | [Runbook](../../runbooks/managed-redis-operations.md) |
| [SQL Server enabled by Arc](sqlserver-arc.md) | Inventory an existing instance. Keep backup, licensing and patch authority explicit. | Design only | [Runbook](../../runbooks/sql-server-enabled-by-arc-operations.md) |

Compare the [database](../../tech-select-guide/technology-selection-guide-databases.md), [analytics](../../tech-select-guide/technology-selection-guide-analytics.md) and [storage](../../tech-select-guide/technology-selection-guide-storage.md) guides. Check what the [PostgreSQL test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md) and its [11 December 2026 run](../../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-11.md) cover before planning recovery.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md),
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md),
[identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) (partial Blob Storage checks) and
[continuous assessment](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) (partial Azure SQL checks).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps across GR-001 to GR-012.
