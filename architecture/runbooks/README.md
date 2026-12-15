# Runbooks

Choose the affected service and confirm its recovery target before changing live resources.

Keep a private record of the last working state, the affected consumers and the person authorised to restore service.
Check the [resource standard](../standards/README.md) and [pattern](../patterns/README.md) for each acceptance test.
A [component test](../../infra/tests/azure/README.md) covers only its recorded scope. Rehearse the full procedure in an approved environment.

[AI](#ai) · [Compute](#compute) · [Containers](#containers) · [Data](#data) · [Governance](#governance) · [Integration](#integration) · [Management](#management) · [Networking](#networking) · [Security](#security)

## AI

- [Microsoft Foundry](microsoft-foundry.md)
- [AI gateway](ai-gateway.md)
- [AI Search](ai-search.md)
- [Document Intelligence](ai-services-operations.md)

## Compute

- [App Service](app-service-operations.md)
- [Arc-enabled servers](arc-enabled-servers-operations.md)
- [Batch](batch-operations.md)
- [Virtual Machines](virtual-machines-operations.md)
- [VM Scale Sets](vm-scale-sets-operations.md)
- [DevTest Labs](devtest-labs-operations.md)
- [Functions](functions-operations.md)
- [VM Image Builder](vm-image-builder-operations.md)
- [Azure Virtual Desktop](virtual-desktop.md)

## Containers

- [Container Apps](container-apps.md)
- [Container Instances](container-instances-operations.md)
- [GitHub Container Registry](github-container-registry-operations.md)
- [Container Registry](acr.md)
- [Kubernetes Service](aks.md)

## Data

- [Azure SQL Database](azure-sql.md)
- [Blob Storage](blob-storage-operations.md)
- [Container Storage](container-storage-operations.md)
- [SQL Server on a virtual machine](database-engines-on-vms-operations.md)
- [Databricks](databricks-operations.md)
- [Data Lake Storage](data-lake-storage-operations.md)
- [Managed Disks](managed-disks-operations.md)
- [Elastic SAN](elastic-san-operations.md)
- [Data Explorer](data-explorer-operations.md)
- [Microsoft Fabric](fabric-operations.md)
- [Azure Files](azure-files.md)
- [Managed Lustre](managed-lustre-operations.md)
- [Database Migration Service](database-migration-service-operations.md)
- [MySQL](mysql-operations.md)
- [NetApp Files](netapp-files-operations.md)
- [Oracle Database@Azure](oracle-database-at-azure-operations.md)
- [PostgreSQL flexible server](postgresql.md)
- [Managed Redis](managed-redis-operations.md)
- [SQL Server enabled by Arc](sql-server-enabled-by-arc-operations.md)

## Governance

- [Cost Management](cost-management-operations.md)
- [Management groups and subscriptions](management-groups-subscriptions-operations.md)
- [Azure Policy](azure-policy-operations.md)

## Integration

- [API Center](api-center-operations.md)
- [API Management](api-management.md)
- [Application communication](application-communication-operations.md)
- [App Configuration](app-configuration-operations.md)
- [Event Grid](event-grid-operations.md)
- [Power Platform](power-platform-operations.md)
- [Event Hubs](event-hubs.md)
- [Service Bus](service-bus-operations.md)
- [Workflow and data movement](workflow-data-movement-operations.md)

## Management

- [Automation](automation-operations.md)
- [Azure Monitor](azure-monitor.md)
- [Chaos Studio](chaos-studio-operations.md)
- [Portal dashboards](portal-dashboards-operations.md)
- [Database Watcher](database-watcher-operations.md)
- [ARM and Bicep deployment](arm-bicep-deployment-operations.md)
- [Backup](backup-operations.md)
- [Site Recovery](site-recovery-operations.md)
- [Network Watcher](network-watcher-operations.md)
- [Log Analytics](log-analytics.md)

## Networking

- [Bastion](bastion-operations.md)
- [DDoS Protection](ddos-protection-operations.md)
- [Edge traffic management](edge-traffic-management.md)
- [Network security and inspection](network-security-inspection-operations.md)
- [Hub and spoke](hub-spoke-platform.md)
- [Hybrid connectivity](hybrid-connectivity.md)
- [Regional traffic management](regional-traffic-management-operations.md)
- [NAT Gateway](nat-gateway-operations.md)
- [Private connectivity](private-connectivity-operations.md)
- [Virtual Network](virtual-network.md)
- [Virtual WAN](virtual-wan-operations.md)

## Security

- [Defender for Cloud](defender-for-cloud-operations.md)
- [Entra External ID](entra-external-id-operations.md)
- [Managed identity and workload access](managed-identity.md)
- [Key Vault](key-vault.md)
