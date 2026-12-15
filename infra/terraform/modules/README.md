# Terraform service modules

Use a module for one service and its example as the root for a standalone plan.

**Check replacement and deletion behaviour before changing any input.** Keep state, plan files and sensitive inputs outside Git.
The example shows what the module manages. The pattern identifies external dependencies, approvals and operator checks.
Review [guardrail coverage](../../../architecture/standards/all-resources/coverage.yaml) and [policy guidance](../../policy-as-code/README.md) before adoption.

| Domain | Module | Example root | Design |
| --- | --- | --- | --- |
| AI | [AI policy on an existing API](ai/ai-gateway/README.md) | [ai-gateway](../examples/ai-gateway/README.md) | [AI gateway](../../../architecture/patterns/ai/gateway-standard.md) |
| AI | [Private Azure AI Search](ai/ai-search/README.md) | [ai-search](../examples/ai-search/README.md) | [AI Search](../../../architecture/patterns/ai/search-standard.md) |
| AI | [Document Intelligence account](ai/ai-services/README.md) | [ai-services](../examples/ai-services/README.md) | [Document Intelligence](../../../architecture/patterns/ai/services-standard.md) |
| AI | [Microsoft Foundry account and project](ai/microsoft-foundry/README.md) | [microsoft-foundry](../examples/microsoft-foundry/README.md) | [Microsoft Foundry](../../../architecture/patterns/ai/foundry-standard.md) |
| Compute | [Zonal Linux App Service](compute/app-service/README.md) | [app-service](../examples/app-service/README.md) | [App Service](../../../architecture/patterns/compute/appservice-standard.md) |
| Compute | [Private Batch account](compute/batch/README.md) | [batch](../examples/batch/README.md) | [Batch](../../../architecture/patterns/compute/batch-standard.md) |
| Compute | [DevTest Labs daily shutdown](compute/devtest-labs/README.md) | [devtest-labs](../examples/devtest-labs/README.md) | [DevTest Labs](../../../architecture/patterns/compute/devtestlabs-standard.md) |
| Compute | [Flex Consumption Python host](compute/functions/README.md) | [functions](../examples/functions/README.md) | [Functions](../../../architecture/patterns/compute/functions-standard.md) |
| Compute | [Pooled Azure Virtual Desktop](compute/virtual-desktop/README.md) | [virtual-desktop](../examples/virtual-desktop/README.md) | [Azure Virtual Desktop](../../../architecture/patterns/compute/virtualdesktop-standard.md) |
| Compute | [Private Ubuntu virtual machine](compute/virtual-machines/README.md) | [virtual-machines](../examples/virtual-machines/README.md) | [Virtual Machines](../../../architecture/patterns/compute/compute-vm-standard.md) |
| Compute | [Isolated VM Image Builder template](compute/vm-image-builder/README.md) | [vm-image-builder](../examples/vm-image-builder/README.md) | [VM Image Builder](../../../architecture/patterns/compute/imagebuilder-standard.md) |
| Compute | [Flexible Linux scale set](compute/vm-scale-sets/README.md) | [vm-scale-sets](../examples/vm-scale-sets/README.md) | [VM Scale Sets](../../../architecture/patterns/compute/compute-vmss-standard.md) |
| Containers | [Private Azure Container Apps](containers/container-apps/README.md) | [container-apps](../examples/container-apps/README.md) | [Container Apps](../../../architecture/patterns/containers/containerapps-standard.md) |
| Containers | [Private Linux container job](containers/container-instances/README.md) | [container-instances](../examples/container-instances/README.md) | [Container Instances](../../../architecture/patterns/containers/containers-containerinstances-standard.md) |
| Containers | [Azure Container Registry](containers/container-registry/README.md) | [container-registry](../examples/container-registry/README.md) | [Container Registry](../../../architecture/patterns/containers/private-acr.md) |
| Containers | [Kubernetes Service](containers/kubernetes-service/README.md) | [kubernetes-service](../examples/kubernetes-service/README.md) | [Kubernetes Service](../../../architecture/patterns/containers/private-aks.md) |
| Data | [Private Azure Files](data/azure-files/README.md) | [azure-files](../examples/azure-files/README.md) | [Azure Files](../../../architecture/patterns/data/files-standard.md) |
| Data | [Private Azure SQL Database](data/azure-sql/README.md) | [azure-sql](../examples/azure-sql/README.md) | [Azure SQL Database](../../../architecture/patterns/data/azuresql-standard.md) |
| Data | [Blob storage](data/blob-storage/README.md) | [blob-storage](../examples/blob-storage/README.md) | [Blob Storage](../../../architecture/patterns/data/blob-standard.md) |
| Data | [Azure Container Storage installer](data/container-storage/README.md) | [container-storage](../examples/container-storage/README.md) | [Container Storage](../../../architecture/patterns/data/containerstorage-standard.md) |
| Data | [Private Data Explorer analytics cluster](data/data-explorer/README.md) | [data-explorer](../examples/data-explorer/README.md) | [Data Explorer](../../../architecture/patterns/data/explorer-standard.md) |
| Data | [Hierarchical lake storage](data/data-lake-storage/README.md) | [data-lake-storage](../examples/data-lake-storage/README.md) | [Data Lake Storage](../../../architecture/patterns/data/datalake-standard.md) |
| Data | [SQL Server registration for a Windows virtual machine](data/database-engines-on-vms/README.md) | [database-engines-on-vms](../examples/database-engines-on-vms/README.md) | [SQL Server on a virtual machine](../../../architecture/patterns/data/databasevm-standard.md) |
| Data | [MySQL migration service instance](data/database-migration-service/README.md) | [database-migration-service](../examples/database-migration-service/README.md) | [Database Migration Service](../../../architecture/patterns/data/migration-standard.md) |
| Data | [Private Databricks workspace for classic compute](data/databricks/README.md) | [databricks](../examples/databricks/README.md) | [Databricks](../../../architecture/patterns/data/databricks-standard.md) |
| Data | [Private Elastic SAN volume group](data/elastic-san/README.md) | [elastic-san](../examples/elastic-san/README.md) | [Elastic SAN](../../../architecture/patterns/data/elasticsan-standard.md) |
| Data | [Zone-redundant managed data disk](data/managed-disks/README.md) | [managed-disks](../examples/managed-disks/README.md) | [Managed Disks](../../../architecture/patterns/data/disks-managed.md) |
| Data | [Managed Lustre scratch file system](data/managed-lustre/README.md) | [managed-lustre](../examples/managed-lustre/README.md) | [Managed Lustre](../../../architecture/patterns/data/lustre-managed.md) |
| Data | [Managed Redis cache](data/managed-redis/README.md) | [managed-redis](../examples/managed-redis/README.md) | [Managed Redis](../../../architecture/patterns/data/redis-managed.md) |
| Data | [Zone-redundant MySQL Flexible Server](data/mysql/README.md) | [mysql](../examples/mysql/README.md) | [MySQL](../../../architecture/patterns/data/mysql-standard.md) |
| Data | [NetApp Files capacity pool](data/netapp-files/README.md) | [netapp-files](../examples/netapp-files/README.md) | [NetApp Files](../../../architecture/patterns/data/netappfiles-standard.md) |
| Data | [PostgreSQL flexible server](data/postgresql-flexible-server/README.md) | [postgresql-flexible-server](../examples/postgresql-flexible-server/README.md) | [PostgreSQL flexible server](../../../architecture/patterns/data/private-postgresql-flexible-server.md) |
| Integration | [API Center evaluation inventory](integration/api-center/README.md) | [api-center](../examples/api-center/README.md) | [API Center](../../../architecture/patterns/integration/apicenter-standard.md) |
| Integration | [Internal API Management](integration/api-management/README.md) | [api-management](../examples/api-management/README.md) | [API Management](../../../architecture/patterns/integration/apim-standard.md) |
| Integration | [Private App Configuration store](integration/app-configuration/README.md) | [app-configuration](../examples/app-configuration/README.md) | [App Configuration](../../../architecture/patterns/integration/appconfiguration-standard.md) |
| Integration | [Event Grid namespace and topic](integration/event-grid/README.md) | [event-grid](../examples/event-grid/README.md) | [Event Grid](../../../architecture/patterns/integration/event-grid-event-distribution.md) |
| Integration | [Event Hubs](integration/event-hubs/README.md) | [event-hubs](../examples/event-hubs/README.md) | [Event Hubs](../../../architecture/patterns/integration/private-event-hubs.md) |
| Integration | [Service Bus](integration/service-bus/README.md) | [service-bus](../examples/service-bus/README.md) | [Service Bus](../../../architecture/patterns/integration/servicebus-standard.md) |
| Management | [Private Automation account for hybrid workers](management/automation/README.md) | [automation](../examples/automation/README.md) | [Automation](../../../architecture/patterns/management/automation-standard.md) |
| Management | [Daily backup for a standalone Linux VM](management/backup/README.md) | [backup](../examples/backup/README.md) | [Backup](../../../architecture/patterns/management/management-backup-standard.md) |
| Management | [Chaos Studio Workspace](management/chaos-studio/README.md) | [chaos-studio](../examples/chaos-studio/README.md) | [Chaos Studio](../../../architecture/patterns/management/chaos-standard.md) |
| Management | [Diagnostic setting](management/diagnostic-setting/README.md) | [diagnostic-setting](../examples/diagnostic-setting/README.md) | [Azure Monitor](../../../architecture/patterns/management/central-monitoring.md) |
| Management | [Log Analytics workspace](management/log-analytics-workspace/README.md) | [log-analytics-workspace](../examples/log-analytics-workspace/README.md) | [Log Analytics](../../../architecture/patterns/management/private-log-analytics-workspace.md) |
| Management | [Virtual network flow log](management/network-watcher/README.md) | [network-watcher](../examples/network-watcher/README.md) | [Network Watcher](../../../architecture/patterns/management/networkwatcher-standard.md) |
| Management | [Zone-to-zone Site Recovery](management/site-recovery/README.md) | [site-recovery](../examples/site-recovery/README.md) | [Site Recovery](../../../architecture/patterns/management/management-siterecovery-standard.md) |
| Networking | [Azure Firewall for a virtual network](networking/azure-firewall/README.md) | [azure-firewall](../examples/azure-firewall/README.md) | [Network security and inspection](../../../architecture/patterns/networking/firewall-standard.md) |
| Networking | [Private Azure Bastion](networking/bastion/README.md) | [bastion](../examples/bastion/README.md) | [Bastion](../../../architecture/patterns/networking/bastion-standard.md) |
| Networking | [DDoS Network Protection](networking/ddos-protection/README.md) | [ddos-protection](../examples/ddos-protection/README.md) | [DDoS Protection](../../../architecture/patterns/networking/ddos-standard.md) |
| Networking | [Traffic Manager priority routing](networking/edge-traffic-management/README.md) | [edge-traffic-management](../examples/edge-traffic-management/README.md) | [Edge traffic management](../../../architecture/patterns/networking/edge-global.md) |
| Networking | [Standard Azure Firewall Policy](networking/firewall-policy/README.md) | [firewall-policy](../examples/firewall-policy/README.md) | [Network security and inspection](../../../architecture/patterns/networking/firewall-standard.md) |
| Networking | [Active-active VPN gateway](networking/hybrid-connectivity/README.md) | [hybrid-connectivity](../examples/hybrid-connectivity/README.md) | [Hybrid connectivity](../../../architecture/patterns/networking/hybrid-standard.md) |
| Networking | [StandardV2 NAT Gateway](networking/nat-gateway/README.md) | [nat-gateway](../examples/nat-gateway/README.md) | [NAT Gateway](../../../architecture/patterns/networking/natgateway-standard.md) |
| Networking | [Workload network security group](networking/network-security-group/README.md) | [network-security-group](../examples/network-security-group/README.md) | [Network security and inspection](../../../architecture/patterns/networking/firewall-standard.md) |
| Networking | [Private DNS zone for Azure Private Link](networking/private-dns-zone/README.md) | [private-dns-zone](../examples/private-dns-zone/README.md) | [Private connectivity](../../../architecture/patterns/networking/privatelink-standard.md) |
| Networking | [Private endpoint for Azure Container Registry](networking/private-endpoint/README.md) | [private-endpoint](../examples/private-endpoint/README.md) | [Private connectivity](../../../architecture/patterns/networking/privatelink-standard.md) |
| Networking | [Internal TCP Load Balancer](networking/regional-traffic-management/README.md) | [regional-traffic-management](../examples/regional-traffic-management/README.md) | [Regional traffic management](../../../architecture/patterns/networking/loadbalancing-regional.md) |
| Networking | [Paired workload route tables](networking/route-table/README.md) | [route-table](../examples/route-table/README.md) | [Network security and inspection](../../../architecture/patterns/networking/firewall-standard.md) |
| Networking | [Virtual Network](networking/virtual-network/README.md) | [virtual-network](../examples/virtual-network/README.md) | [Virtual Network](../../../architecture/patterns/networking/virtual-network.md) |
| Networking | [Virtual WAN hub](networking/virtual-wan/README.md) | [virtual-wan](../examples/virtual-wan/README.md) | [Virtual WAN](../../../architecture/patterns/networking/vwan-standard.md) |
| Security | [Key Vault](security/key-vault/README.md) | [key-vault](../examples/key-vault/README.md) | [Key Vault](../../../architecture/patterns/security/private-key-vault.md) |
| Security | [Managed identity](security/managed-identity/README.md) | [managed-identity](../examples/managed-identity/README.md) | [User-assigned managed identity](../../../architecture/patterns/security/user-assigned-managed-identity.md) |

## Adding a module

Use `modules/<domain>/<service>/` and the domains in the [resource register](../../../architecture/resource-coverage.yaml).
Prefer a pinned [Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) with its required provider, often `azapi`.
Use `azurerm` for resources authored here. Keep modules independent and never call a sibling module.

Document inputs, defaults, prerequisites, outputs, validation and applicable guardrails alongside the module.
Include a public-safe [example](../examples/README.md) and mock tests. Compose services in the [reference environment](../environments/reference-landing-zone/README.md).
