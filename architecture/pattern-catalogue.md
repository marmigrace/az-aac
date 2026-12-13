# Technology pattern catalogue

Generated from [pattern-catalogue.yaml](pattern-catalogue.yaml) by `python scripts/check_pattern_catalogue.py --write`. Do not edit by hand.

**No entry is verified end to end in Azure.** `Terraform: Yes` means code exists, not that it is ready for production. Costs are not estimated. Check each root for its inputs and scope. Named component examples run separately. They do not build the full path.

`planned` means the menu has the item, but its pattern is not written.

**75 entries:** 75 with a pattern doc, 50 with a Terraform root, 9 with component examples only, 0 planned.

## AI

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To prepare a Foundry account and project | [`ai-foundry-standard`](#ai-foundry-standard) | [Yes](reference-architectures/ai/microsoft-foundry-platform.md) | [Yes](patterns/ai/foundry-standard.md) | [Yes](../infra/terraform/examples/microsoft-foundry/README.md) | guidance |
| To run a private search service for direct indexing | [`ai-search-standard`](#ai-search-standard) | [Yes](reference-architectures/ai/azure-ai-search-platform.md) | [Yes](patterns/ai/search-standard.md) | [Yes](../infra/terraform/examples/ai-search/README.md) | guidance |
| To control access to one model through an existing API | [`ai-gateway-standard`](#ai-gateway-standard) | [Yes](reference-architectures/ai/azure-ai-gateway-platform.md) | [Yes](patterns/ai/gateway-standard.md) | [Yes](../infra/terraform/examples/ai-gateway/README.md) | guidance |
| To offer prebuilt AI APIs such as speech, translation and document reading | [`ai-services-standard`](#ai-services-standard) | [Yes](reference-architectures/ai/azure-ai-services-platform.md) | [Yes](patterns/ai/services-standard.md) | [Yes](../infra/terraform/examples/ai-services/README.md) | guidance |

## Compute

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To host a web application without managing servers | [`compute-appservice-standard`](#compute-appservice-standard) | [Yes](reference-architectures/compute/azure-app-service-platform.md) | [Yes](patterns/compute/appservice-standard.md) | [Yes](../infra/terraform/examples/app-service/README.md) | guidance |
| To run short-lived code when events happen | [`compute-functions-standard`](#compute-functions-standard) | [Yes](reference-architectures/compute/azure-functions-platform.md) | [Yes](patterns/compute/functions-standard.md) | [Yes](../infra/terraform/examples/functions/README.md) | guidance |
| To run a server with operating system control | [`compute-vm-standard`](#compute-vm-standard) | [Yes](reference-architectures/compute/azure-virtual-machine-platform.md) | [Yes](patterns/compute/compute-vm-standard.md) | [Yes](../infra/terraform/examples/virtual-machines/README.md) | guidance |
| A group of virtual machines that scales together | [`compute-vmss-standard`](#compute-vmss-standard) | [Yes](reference-architectures/compute/azure-virtual-machine-scale-sets-platform.md) | [Yes](patterns/compute/compute-vmss-standard.md) | [Yes](../infra/terraform/examples/vm-scale-sets/README.md) | guidance |
| To prepare pooled virtual desktops | [`compute-virtualdesktop-standard`](#compute-virtualdesktop-standard) | [Yes](reference-architectures/compute/azure-virtual-desktop-platform.md) | [Yes](patterns/compute/virtualdesktop-standard.md) | [Yes](../infra/terraform/examples/virtual-desktop/README.md) | guidance |
| To run large batch or high-performance computing jobs | [`compute-batch-standard`](#compute-batch-standard) | [Yes](reference-architectures/compute/azure-batch-platform.md) | [Yes](patterns/compute/batch-standard.md) | [Yes](../infra/terraform/examples/batch/README.md) | guidance |
| To manage servers that run outside Azure | [`compute-arcservers-standard`](#compute-arcservers-standard) | [Yes](reference-architectures/compute/azure-arc-enabled-servers-platform.md) | [Yes](patterns/compute/arcservers-standard.md) | No | guidance |
| To build and publish virtual machine images for several teams | [`compute-imagebuilder-standard`](#compute-imagebuilder-standard) | [Yes](reference-architectures/compute/azure-vm-image-builder-platform.md) | [Yes](patterns/compute/imagebuilder-standard.md) | [Yes](../infra/terraform/examples/vm-image-builder/README.md) | guidance |
| To let teams create their own development and test VMs within limits | [`compute-devtestlabs-standard`](#compute-devtestlabs-standard) | [Yes](reference-architectures/compute/azure-devtest-labs-platform.md) | [Yes](patterns/compute/devtestlabs-standard.md) | [devtest-labs](../infra/terraform/examples/devtest-labs/README.md) | guidance |

## Containers

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To store and serve container images | [`containers-acr-private`](#containers-acr-private) | [Yes](reference-architectures/containers/azure-container-registry-platform.md) | [Yes](patterns/containers/private-acr.md) | [Yes](../infra/terraform/examples/container-registry/README.md) | buildable |
| To run containers on Kubernetes | [`containers-aks-private`](#containers-aks-private) | [Yes](reference-architectures/containers/azure-kubernetes-service-platform.md) | [Yes](patterns/containers/private-aks.md) | [Yes](../infra/terraform/examples/kubernetes-service/README.md) | buildable |
| Run a private HTTP application from an approved container image | [`containers-containerapps-standard`](#containers-containerapps-standard) | [Yes](reference-architectures/containers/azure-container-apps-platform.md) | [Yes](patterns/containers/containerapps-standard.md) | [Yes](../infra/terraform/examples/container-apps/README.md) | guidance |
| To run individual containers without managing virtual machines | [`containers-containerinstances-standard`](#containers-containerinstances-standard) | [Yes](reference-architectures/containers/azure-container-instances-platform.md) | [Yes](patterns/containers/containers-containerinstances-standard.md) | [Yes](../infra/terraform/examples/container-instances/README.md) | guidance |
| A GitHub-hosted registry for build and tooling images | [`containers-ghcr-standard`](#containers-ghcr-standard) | [Yes](reference-architectures/containers/github-container-registry-platform.md) | [Yes](patterns/containers/ghcr-standard.md) | No | guidance |

## Data

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| A PostgreSQL database | [`data-postgresql-private`](#data-postgresql-private) | [Yes](reference-architectures/data/azure-database-for-postgresql-platform.md) | [Yes](patterns/data/private-postgresql-flexible-server.md) | [Yes](../infra/terraform/examples/postgresql-flexible-server/README.md) | buildable |
| A private Azure SQL Database on a logical server | [`data-azuresql-standard`](#data-azuresql-standard) | [Yes](reference-architectures/data/azure-sql-platform.md) | [Yes](patterns/data/azuresql-standard.md) | [Yes](../infra/terraform/examples/azure-sql/README.md) | guidance |
| To run SQL Server or Oracle on virtual machines | [`data-databasevm-standard`](#data-databasevm-standard) | [Yes](reference-architectures/data/database-engines-on-azure-vms-platform.md) | [Yes](patterns/data/databasevm-standard.md) | [database-engines-on-vms](../infra/terraform/examples/database-engines-on-vms/README.md) | guidance |
| To run Oracle with RAC or Exadata on Azure | [`data-oracle-managed`](#data-oracle-managed) | [Yes](reference-architectures/data/oracle-database-at-azure-platform.md) | [Yes](patterns/data/oracle-managed.md) | No | guidance |
| A managed MySQL database for workload teams | [`data-mysql-standard`](#data-mysql-standard) | [Yes](reference-architectures/data/azure-database-for-mysql-platform.md) | [Yes](patterns/data/mysql-standard.md) | [Yes](../infra/terraform/examples/mysql/README.md) | guidance |
| A fast in-memory data store or cache | [`data-redis-managed`](#data-redis-managed) | [Yes](reference-architectures/data/azure-managed-redis-platform.md) | [Yes](patterns/data/redis-managed.md) | [Yes](../infra/terraform/examples/managed-redis/README.md) | guidance |
| To manage SQL Server running outside Azure | [`data-sqlserver-arc`](#data-sqlserver-arc) | [Yes](reference-architectures/data/sql-server-enabled-by-azure-arc-platform.md) | [Yes](patterns/data/sqlserver-arc.md) | No | guidance |
| To move existing databases to Azure | [`data-migration-standard`](#data-migration-standard) | [Yes](reference-architectures/data/azure-database-migration-service-platform.md) | [Yes](patterns/data/migration-standard.md) | [Yes](../infra/terraform/examples/database-migration-service/README.md) | guidance |
| To analyse high volumes of events and telemetry quickly | [`data-explorer-standard`](#data-explorer-standard) | [Yes](reference-architectures/data/azure-data-explorer-platform.md) | [Yes](patterns/data/explorer-standard.md) | [Yes](../infra/terraform/examples/data-explorer/README.md) | guidance |
| A shared data engineering and analytics workspace | [`data-databricks-standard`](#data-databricks-standard) | [Yes](reference-architectures/data/azure-databricks-platform.md) | [Yes](patterns/data/databricks-standard.md) | [Yes](../infra/terraform/examples/databricks/README.md) | guidance |
| A shared object store for several workload teams | [`data-blob-standard`](#data-blob-standard) | [Yes](reference-architectures/data/azure-blob-storage-platform.md) | [Yes](patterns/data/blob-standard.md) | [Yes](../infra/terraform/examples/blob-storage/README.md) | guidance |
| A private Azure Files share for Windows clients | [`data-files-standard`](#data-files-standard) | [Yes](reference-architectures/data/azure-files-platform.md) | [Yes](patterns/data/files-standard.md) | [Yes](../infra/terraform/examples/azure-files/README.md) | guidance |
| A data lake with real directories and fine-grained permissions | [`data-datalake-standard`](#data-datalake-standard) | [Yes](reference-architectures/data/azure-data-lake-storage-gen2-platform.md) | [Yes](patterns/data/datalake-standard.md) | [Yes](../infra/terraform/examples/data-lake-storage/README.md) | guidance |
| A single SaaS analytics platform for engineers and analysts | [`data-fabric-standard`](#data-fabric-standard) | [Yes](reference-architectures/data/microsoft-fabric-platform.md) | [Yes](patterns/data/fabric-standard.md) | No | guidance |
| To give virtual machines durable block storage | [`data-disks-managed`](#data-disks-managed) | [Yes](reference-architectures/data/azure-managed-disks-platform.md) | [Yes](patterns/data/disks-managed.md) | [Yes](../infra/terraform/examples/managed-disks/README.md) | guidance |
| To share pooled block storage across many workloads | [`data-elasticsan-standard`](#data-elasticsan-standard) | [Yes](reference-architectures/data/azure-elastic-san-platform.md) | [Yes](patterns/data/elasticsan-standard.md) | [elastic-san](../infra/terraform/examples/elastic-san/README.md) | guidance |
| To provide persistent volumes for stateful AKS workloads | [`data-containerstorage-standard`](#data-containerstorage-standard) | [Yes](reference-architectures/data/azure-container-storage-platform.md) | [Yes](patterns/data/containerstorage-standard.md) | [container-storage](../infra/terraform/examples/container-storage/README.md) | guidance |
| A high-throughput, low-latency file share | [`data-netappfiles-standard`](#data-netappfiles-standard) | [Yes](reference-architectures/data/azure-netapp-files-platform.md) | [Yes](patterns/data/netappfiles-standard.md) | [netapp-files](../infra/terraform/examples/netapp-files/README.md) | guidance |
| A parallel file system for high-performance computing jobs | [`data-lustre-managed`](#data-lustre-managed) | [Yes](reference-architectures/data/azure-managed-lustre-platform.md) | [Yes](patterns/data/lustre-managed.md) | [Yes](../infra/terraform/examples/managed-lustre/README.md) | guidance |

## Governance

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To set and check rules across Azure resources | [`governance-policy-standard`](#governance-policy-standard) | [Yes](reference-architectures/governance/azure-policy-governance-platform.md) | [Yes](patterns/governance/policy-standard.md) | No | guidance |
| To see, budget and allocate Azure spending | [`governance-costmanagement-standard`](#governance-costmanagement-standard) | [Yes](reference-architectures/governance/azure-cost-management-allocation-platform.md) | [Yes](patterns/governance/costmanagement-standard.md) | No | guidance |
| To organise subscriptions and issue them to workload teams | [`governance-managementgroups-standard`](#governance-managementgroups-standard) | [Yes](reference-architectures/governance/management-groups-subscriptions-platform.md) | [Yes](patterns/governance/managementgroups-standard.md) | No | guidance |

## Integration

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To take in an event stream | [`integration-eventhubs-private`](#integration-eventhubs-private) | [Yes](reference-architectures/integration/azure-event-hubs-streaming-platform.md) | [Yes](patterns/integration/private-event-hubs.md) | [Yes](../infra/terraform/examples/event-hubs/README.md) | buildable |
| To route events to subscribers | [`integration-eventgrid-standard`](#integration-eventgrid-standard) | [Yes](reference-architectures/integration/azure-event-grid-platform.md) | [Yes](patterns/integration/event-grid-event-distribution.md) | [Yes](../infra/terraform/examples/event-grid/README.md) | guidance |
| To exchange messages between applications through a broker | [`integration-servicebus-standard`](#integration-servicebus-standard) | [Yes](reference-architectures/integration/azure-service-bus-messaging-platform.md) | [Yes](patterns/integration/servicebus-standard.md) | [Yes](../infra/terraform/examples/service-bus/README.md) | guidance |
| An internal API Management gateway for development and testing | [`integration-apim-standard`](#integration-apim-standard) | [Yes](reference-architectures/integration/azure-api-management-platform.md) | [Yes](patterns/integration/apim-standard.md) | [Yes](../infra/terraform/examples/api-management/README.md) | guidance |
| To find APIs and MCP servers in one inventory | [`integration-apicenter-standard`](#integration-apicenter-standard) | [Yes](reference-architectures/integration/azure-api-center-platform.md) | [Yes](patterns/integration/apicenter-standard.md) | [Yes](../infra/terraform/examples/api-center/README.md) | guidance |
| To send live updates or push notifications to users | [`integration-appcommunication-standard`](#integration-appcommunication-standard) | [Yes](reference-architectures/integration/azure-application-communication-platform.md) | [Yes](patterns/integration/appcommunication-standard.md) | No | guidance |
| To orchestrate workflows across systems or move bulk data | [`integration-workflow-standard`](#integration-workflow-standard) | [Yes](reference-architectures/integration/azure-workflow-data-movement-platform.md) | [Yes](patterns/integration/workflow-standard.md) | No | guidance |
| To manage application settings and feature flags centrally | [`integration-appconfiguration-standard`](#integration-appconfiguration-standard) | [Yes](reference-architectures/integration/azure-app-configuration-platform.md) | [Yes](patterns/integration/appconfiguration-standard.md) | [Yes](../infra/terraform/examples/app-configuration/README.md) | guidance |
| To let Power Platform apps and flows reach Azure and private resources | [`integration-powerplatform-standard`](#integration-powerplatform-standard) | [Yes](reference-architectures/integration/power-platform-azure-integration-platform.md) | [Yes](patterns/integration/powerplatform-standard.md) | No | guidance |

## Management

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To collect logs and alert centrally | [`management-monitoring-central`](#management-monitoring-central) | [Yes](reference-architectures/management/azure-monitor-platform.md) | [Yes](patterns/management/central-monitoring.md) | [diagnostic-setting](../infra/terraform/examples/diagnostic-setting/README.md), [log-analytics-workspace](../infra/terraform/examples/log-analytics-workspace/README.md) | guidance |
| To store logs where only private networks can reach them | [`management-loganalytics-private`](#management-loganalytics-private) | [Yes](reference-architectures/management/log-analytics-workspace-platform.md) | [Yes](patterns/management/private-log-analytics-workspace.md) | [Yes](../infra/terraform/examples/log-analytics-workspace/README.md) | buildable |
| To protect platform assets and restore them when needed | [`management-backup-standard`](#management-backup-standard) | [Yes](reference-architectures/management/azure-backup-platform.md) | [Yes](patterns/management/management-backup-standard.md) | [Yes](../infra/terraform/examples/backup/README.md) | guidance |
| To replicate workloads and fail over during a disruption | [`management-siterecovery-standard`](#management-siterecovery-standard) | [Yes](reference-architectures/management/azure-site-recovery-platform.md) | [Yes](patterns/management/management-siterecovery-standard.md) | [Yes](../infra/terraform/examples/site-recovery/README.md) | guidance |
| To diagnose, monitor and log Azure network traffic | [`management-networkwatcher-standard`](#management-networkwatcher-standard) | [Yes](reference-architectures/management/network-watcher-platform.md) | [Yes](patterns/management/networkwatcher-standard.md) | [Yes](../infra/terraform/examples/network-watcher/README.md) | guidance |
| To run scheduled or event-driven operational tasks safely | [`management-automation-standard`](#management-automation-standard) | [Yes](reference-architectures/management/azure-automation-platform.md) | [Yes](patterns/management/automation-standard.md) | [Yes](../infra/terraform/examples/automation/README.md) | guidance |
| To test resilience by injecting controlled faults | [`management-chaos-standard`](#management-chaos-standard) | [Yes](reference-architectures/management/azure-chaos-studio-platform.md) | [Yes](patterns/management/chaos-standard.md) | [Yes](../infra/terraform/examples/chaos-studio/README.md) | guidance |
| A shared operational view of Azure resources | [`management-dashboards-standard`](#management-dashboards-standard) | [Yes](reference-architectures/management/azure-portal-dashboards-platform.md) | [Yes](patterns/management/dashboards-standard.md) | No | guidance |
| To migrate off existing Database watcher before retirement | [`management-databasewatcher-standard`](#management-databasewatcher-standard) | [Yes](reference-architectures/management/database-watcher-platform.md) | [Yes](patterns/management/databasewatcher-standard.md) | No | guidance |
| To deploy Azure resources with ARM templates or Bicep | [`management-deployment-standard`](#management-deployment-standard) | [Yes](reference-architectures/management/arm-bicep-deployment-platform.md) | [Yes](patterns/management/deployment-standard.md) | No | guidance |

## Networking

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| A network to put workloads in | [`networking-vnet-standard`](#networking-vnet-standard) | [Yes](reference-architectures/networking/hub-spoke-landing-zone.md) | [Yes](patterns/networking/virtual-network.md) | [Yes](../infra/terraform/examples/virtual-network/README.md) | buildable |
| To share connectivity services across separately managed networks | [`networking-hubspoke-standard`](#networking-hubspoke-standard) | [Yes](reference-architectures/networking/hub-spoke-platform.md) | [Yes](patterns/networking/hub-spoke-platform.md) | [Yes](../infra/terraform/environments/reference-landing-zone/README.md) | buildable |
| To inspect traffic between two workload spokes | [`networking-firewall-standard`](#networking-firewall-standard) | [Yes](reference-architectures/networking/network-security-inspection-platform.md) | [Yes](patterns/networking/firewall-standard.md) | [network-security-group](../infra/terraform/examples/network-security-group/README.md), [route-table](../infra/terraform/examples/route-table/README.md), [firewall-policy](../infra/terraform/examples/firewall-policy/README.md), [azure-firewall](../infra/terraform/examples/azure-firewall/README.md) | guidance |
| To reach Azure services privately with working DNS | [`networking-privatelink-standard`](#networking-privatelink-standard) | [Yes](reference-architectures/networking/private-service-connectivity-platform.md) | [Yes](patterns/networking/privatelink-standard.md) | [private-dns-zone](../infra/terraform/examples/private-dns-zone/README.md), [private-endpoint](../infra/terraform/examples/private-endpoint/README.md) | guidance |
| To prepare a redundant VPN gateway for one site | [`networking-hybrid-standard`](#networking-hybrid-standard) | [Yes](reference-architectures/networking/hybrid-connectivity-platform.md) | [Yes](patterns/networking/hybrid-standard.md) | [Yes](../infra/terraform/examples/hybrid-connectivity/README.md) | guidance |
| To direct DNS clients to a primary or standby site | [`networking-edge-global`](#networking-edge-global) | [Yes](reference-architectures/networking/edge-connectivity-traffic-management-platform.md) | [Yes](patterns/networking/edge-global.md) | [Yes](../infra/terraform/examples/edge-traffic-management/README.md) | guidance |
| To balance traffic across backends within one region | [`networking-loadbalancing-regional`](#networking-loadbalancing-regional) | [Yes](reference-architectures/networking/regional-traffic-management-platform.md) | [Yes](patterns/networking/loadbalancing-regional.md) | [Yes](../infra/terraform/examples/regional-traffic-management/README.md) | guidance |
| To administer VMs without giving them public IPs | [`networking-bastion-standard`](#networking-bastion-standard) | [Yes](reference-architectures/networking/azure-bastion-platform.md) | [Yes](patterns/networking/bastion-standard.md) | [Yes](../infra/terraform/examples/bastion/README.md) | guidance |
| To give private subnets predictable outbound internet access | [`networking-natgateway-standard`](#networking-natgateway-standard) | [Yes](reference-architectures/networking/nat-gateway-platform.md) | [Yes](patterns/networking/natgateway-standard.md) | [Yes](../infra/terraform/examples/nat-gateway/README.md) | guidance |
| To connect many branches and regions through managed hubs | [`networking-vwan-standard`](#networking-vwan-standard) | [Yes](reference-architectures/networking/virtual-wan-platform.md) | [Yes](patterns/networking/vwan-standard.md) | [Yes](../infra/terraform/examples/virtual-wan/README.md) | guidance |
| To protect public IP addresses from DDoS attacks | [`networking-ddos-standard`](#networking-ddos-standard) | [Yes](reference-architectures/networking/ddos-protection-platform.md) | [Yes](patterns/networking/ddos-standard.md) | [Yes](../infra/terraform/examples/ddos-protection/README.md) | guidance |

## Security

| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- | --- |
| To keep secrets and keys | [`security-keyvault-private`](#security-keyvault-private) | [Yes](reference-architectures/security/secrets-key-management-platform.md) | [Yes](patterns/security/private-key-vault.md) | [Yes](../infra/terraform/examples/key-vault/README.md) | buildable |
| To control who and what can access Azure | [`security-identity-standard`](#security-identity-standard) | [Yes](reference-architectures/security/platform-identity-access.md) | [Yes](patterns/security/identity-standard.md) | [managed-identity](../infra/terraform/examples/managed-identity/README.md) | guidance |
| To let a workload sign in to Azure services without a stored secret | [`security-managedidentity-userassigned`](#security-managedidentity-userassigned) | [Yes](reference-architectures/security/platform-identity-access.md) | [Yes](patterns/security/user-assigned-managed-identity.md) | [Yes](../infra/terraform/examples/managed-identity/README.md) | buildable |
| To find security weaknesses and route threat alerts | [`security-defender-standard`](#security-defender-standard) | [Yes](reference-architectures/security/cloud-security-posture-threat-protection-platform.md) | [Yes](patterns/security/defender-standard.md) | No | guidance |
| To sign up and sign in customers of my applications | [`security-externalid-standard`](#security-externalid-standard) | [Yes](reference-architectures/security/microsoft-entra-external-id-platform.md) | [Yes](patterns/security/externalid-standard.md) | No | guidance |

## Entries

### ai-foundry-standard

- **Architectural context:** A private AIServices account with a project and separate system identities.
- **Problem it solves:** Separates project setup from chargeable model deployment.
- **When to apply:** The owner can verify private access, role inheritance and the processing boundary.
- **When not to apply:** An agent, a legacy hub or a provisioned deployment is required.
- **You supply:** location, model, name, project_name, resource_group_name, subscription_id, tags
- **Notes:** Leave model unset unless separately approved. Check instant access, geography, version support, quota and safety before inference.
- **Source:** <https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements>, <https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types>

### ai-search-standard

- **Architectural context:** A Standard S1 service with managed identity, public access disabled and client key authentication off.
- **Problem it solves:** Separates search capacity from producer and consumer access to indexes.
- **When to apply:** The producer can rebuild the index from retained data and use push ingestion.
- **When not to apply:** The design needs a managed indexer, agentic retrieval or a different service tier.
- **You supply:** location, name, partitions, replicas, resource_group_name, subscription_id, tags
- **Notes:** Supply private access and grants separately. Test allowed results, denials and a rebuild with synthetic records.
- **Source:** <https://learn.microsoft.com/en-us/azure/reliability/reliability-foundry-iq>, <https://learn.microsoft.com/en-us/azure/search/search-sku-tier>

### ai-gateway-standard

- **Architectural context:** An API-level policy for one isolated POST operation on an existing internal API Management service.
- **Problem it solves:** Authenticates one client, limits calls and routes to one approved deployment with managed identity.
- **When to apply:** The owner can isolate the API and check inherited behaviour and diagnostic settings.
- **When not to apply:** An existing API policy must be retained, several clients share the operation or token spend needs a hard cap.
- **You supply:** api_management_id, api_name, api_version, audience, backend_host, calls_per_day, calls_per_minute, client_id, deployment_name, subscription_id, tenant_id
- **Notes:** Supply the parent service ID, API and model endpoint. The policy creates none of them. Check direct model denial and logging separately.
- **Source:** <https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities>, <https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy>

### ai-services-standard

- **Architectural context:** A platform offering of Foundry Tools (Azure AI services) accounts that decides access, network, quota, data handling and cost once.
- **Problem it solves:** Gives workload teams a repeatable, controlled way to call prebuilt or customisable AI APIs.
- **When to apply:** Applications call a prebuilt or customisable AI API and use no generative model deployments.
- **When not to apply:** The account has or will have a model deployment, agent or project (use the Foundry entry), or the need is search or a shared model gateway.
- **You supply:** name, resource_group_name, location, tags
- **Notes:** Use one Document Intelligence account with local authentication disabled and a private client path. The application owns redaction and human review of uncertain fields. Purging a resource is permanent, and a deleted one can be recovered only within 48 hours. Azure Language Studio retires on 20 March 2027.
- **Source:** <https://learn.microsoft.com/azure/ai-services/what-are-ai-services>, <https://learn.microsoft.com/azure/ai-services/recover-purge-resources>

### compute-appservice-standard

- **Architectural context:** A shared hosting service for workload teams' web applications, run from code or a custom container. Registry, identity, network, telemetry and data services are external dependencies.
- **Problem it solves:** It gives teams a common contract for plans, access and monitoring instead of each building its own web hosting.
- **When to apply:** The workload's runtime, network and operating needs fit App Service, including Web App for Containers.
- **When not to apply:** The workload needs operating system control (assess virtual machines) or has Kubernetes requirements (assess AKS).
- **You supply:** plan_name, subnet_id
- **Notes:** Use a zone-redundant Linux Premium plan with a Python web app. Keep inbound private access separate from outbound virtual network integration. Docker Compose multi-container apps are excluded because the feature retires on 31 March 2027. Apps in the same plan share its instances, so assess noisy neighbours and cost.
- **Source:** <https://learn.microsoft.com/azure/app-service/overview>, <https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container>

### compute-functions-standard

- **Architectural context:** A shared hosting and integration contract for function apps. Event sources, storage, identity, network and monitoring are external dependencies.
- **Problem it solves:** It sets who handles hosting, triggers, retries and recovery for event-driven code.
- **When to apply:** The work is event-driven or a short-lived process, and trigger behaviour, duration and dependencies suit the chosen plan.
- **When not to apply:** Trigger behaviour, execution duration, dependencies or operating constraints do not suit any available hosting plan.
- **You supply:** plan_name, subnet_id, identity_id, storage_account_name, container_name
- **Notes:** Use a Python Flex Consumption app with delegated outbound integration and a user-assigned identity for storage. Supply code and trigger binding separately. Support for the .NET in-process model ended on 10 November 2026 and Linux Consumption is retiring on 30 September 2028. Flex Consumption, the default for new serverless apps, is Linux only and has no deployment slots.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale>, <https://learn.microsoft.com/en-us/azure/azure-functions/dotnet-isolated-process-guide>

### compute-vm-standard

- **Architectural context:** A managed service for provisioning and operating individually managed virtual machines. It relies on an existing landing zone, identity, network, monitoring and recovery services.
- **Problem it solves:** It gives teams one contract for images, sizes, access, disk protection and lifecycle of individual machines.
- **When to apply:** Consumers need operating system level control and accept the responsibility for managing it.
- **When not to apply:** A coordinated group needs scaling (assess scale sets) or another hosting model gives suitable lower operating effort.
- **You supply:** Private interface, designated subnet, release version, size, zone, identity and named SSH key
- **Notes:** Do not use Azure Disk Encryption: it retires on 15 September 2028, after which its encrypted disks fail to unlock after a reboot. Design outbound access explicitly, as newer API versions default to private subnets.
- **Source:** <https://learn.microsoft.com/en-us/azure/virtual-machines/overview>, <https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview>

### compute-vmss-standard

- **Architectural context:** A managed group lifecycle and capacity interface for virtual machines. Traffic routing, health meaning, state and application recovery stay with the consumer.
- **Problem it solves:** It coordinates group creation, capacity changes, image rollout and instance health.
- **When to apply:** Consumers need a coordinated VM group and can define capacity, health, rollout and instance lifecycle expectations.
- **When not to apply:** Instances need to be managed individually (assess the virtual machine platform) or another compute model fits better.
- **You supply:** Subnet, zones, capacity bounds, image, named SSH key, identity, health endpoint and drain contract
- **Notes:** Do not use Azure Disk Encryption, which retires on 15 September 2028 and then leaves its disks unable to unlock after a reboot. Orchestration mode (Flexible by default) cannot be changed after creation.
- **Source:** <https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes>, <https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview>

### compute-virtualdesktop-standard

- **Architectural context:** A private pool, workspace, desktop group and association for supplied session hosts.
- **Problem it solves:** Separates desktop control-plane ownership from the host image, network, profiles and identity.
- **When to apply:** The host owner supplies compatible virtual machines and capacity during one host outage.
- **When not to apply:** Personal desktops, RemoteApp or automated host provisioning are required.
- **You supply:** host_subnet_id, location, max_sessions, name, required_sessions, resource_group_name, session_host_ids, subscription_id, tags
- **Notes:** Host registration, private endpoints, discovery, user access and profile recovery need separate evidence.
- **Source:** <https://learn.microsoft.com/en-us/azure/virtual-desktop/overview>, <https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows>

### compute-batch-standard

- **Architectural context:** A reusable job execution platform with pools of compute nodes. Input and output data, identity, network and monitoring are external dependencies.
- **Problem it solves:** It gives teams a governed way to submit, run and monitor jobs and tasks.
- **When to apply:** Batch or high-performance computing work passes architecture review, and job, data, image, licence and network needs fit the service.
- **When not to apply:** No architecture review has assessed it as an exception, or job, data, image, licence or network needs do not fit.
- **You supply:** name, resource_group_name, location, tags
- **Notes:** Create an account in Batch service allocation mode with Microsoft Entra authentication and public access disabled. Leave pools and job data outside the account change. Exclude Azure Disk Encryption for pools (retires 15 September 2028) and classic node communication (retirement date 31 March 2026 has passed). Batch is public by default, so disable public network access when creating the account.
- **Source:** <https://learn.microsoft.com/azure/batch/batch-technical-overview>, <https://learn.microsoft.com/en-us/azure/batch/security-best-practices>

### compute-arcservers-standard

- **Architectural context:** Azure management of Windows and Linux servers on other infrastructure, through an agent on each server. Server owners keep the operating system, workload and recovery.
- **Problem it solves:** Gives a governed way to bring servers into Azure inventory, governance and management while limiting what Azure can do on each one.
- **When to apply:** Long-lived servers stay outside Azure and need Azure-based inventory, governance or management.
- **When not to apply:** The machines are Azure virtual machines, short-lived servers or virtual desktop virtual machines, or you need a migration design.
- **You supply:** Host inventory, onboarding principal, proxy route
- **Notes:** Register a single existing host through a dedicated onboarding identity. Keep the agent identity out of reusable machine images.
- **Source:** <https://learn.microsoft.com/azure/azure-arc/servers/overview>, <https://learn.microsoft.com/azure/azure-arc/servers/security-extensions>

### compute-imagebuilder-standard

- **Architectural context:** A shared image build service using VM Image Builder, publishing to Azure Compute Gallery. Consumers own application layers, testing and rollout.
- **Problem it solves:** Gives teams consistent, rebuildable virtual machine images with controlled build identity, network and release.
- **When to apply:** Several teams need generalised images that can be rebuilt and released through a shared gallery.
- **When not to apply:** The source image is specialised, or builds need an availability SLA or zone resilience. It is not a hardening baseline or a patching service.
- **You supply:** identity_id, build_subnet_id, container_subnet_id, candidate_image_id, image_version
- **Notes:** Image template only. Register a versioned Ubuntu image template with automatic execution disabled. Keep the build path and candidate gallery separate from production promotion. The default Gen1 build size is in a series that retires on 1 May 2028, so set a current size. Deleting a template deletes any VHD output held in the service-managed storage account.
- **Source:** <https://learn.microsoft.com/azure/virtual-machines/image-builder-overview>, <https://learn.microsoft.com/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions>

### compute-devtestlabs-standard

- **Architectural context:** A shared DevTest Labs service for disposable development, test and training machines, relying on enterprise identity, network and monitoring.
- **Problem it solves:** Gives developers and testers self-service virtual machines under central size, count, shutdown and network limits.
- **When to apply:** Several teams need self-service development, test or training VMs within central limits, after comparing the alternatives.
- **When not to apply:** You have production workloads or durable data, or need a managed desktop service.
- **You supply:** shutdown_utc
- **Notes:** Schedule shutdown in an existing lab or create a lab with its own network, size and count policies and a disposable Linux VM without a public IP. Check effective policies and private administration before admitting users.
- **Source:** <https://learn.microsoft.com/azure/devtest-labs/devtest-lab-overview>, <https://learn.microsoft.com/azure/devtest-labs/devtest-lab-shared-ip>

### containers-acr-private

- **Architectural context:** The image store between your build process and your container runtime. It is one registry, not a container platform.
- **Problem it solves:** Keeps images in a registry with public access and the admin account turned off.
- **When to apply:** You need one private registry and can supply the private endpoint, DNS, client paths, identities and release process.
- **When not to apply:** You need public access, customer-managed keys, geo-replication or more than one registry.
- **You supply:** Nothing more
- **Notes:** The Terraform creates no private endpoint or DNS. Premium tier.
- **Source:** <https://learn.microsoft.com/azure/container-registry/container-registry-intro>

### containers-aks-private

- **Architectural context:** A Kubernetes runtime in an existing virtual network, run by a platform team.
- **Problem it solves:** Runs containers on Kubernetes with a private API server and controlled outbound traffic.
- **When to apply:** Linux workloads need Kubernetes, the API server must be private, and a team can own node pools, upgrades and policy.
- **When not to apply:** You want Azure to manage nodes, you need Windows nodes, or you do not need Kubernetes.
- **You supply:** Node subnet, Managed identity, Outbound type, Administrator groups, Node pools
- **Notes:** Deviates from Microsoft's recommendation of AKS Automatic for most new production workloads.
- **Source:** <https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-kubernetes-service>

### containers-containerapps-standard

- **Architectural context:** Shared container runtime that relies on enterprise identity, network, DNS, registry and monitoring services.
- **Problem it solves:** Gives consumer teams managed serverless containers, with ingress and scaling, under a clear operating contract.
- **When to apply:** Use for an HTTP service with application authentication and at least two replicas.
- **When not to apply:** Choose a different profile for jobs, privileged application identities or Kubernetes controls.
- **You supply:** Dedicated infrastructure subnet, endpoint subnet and private zone, pull identity, approved digest, image with health endpoints on port 8081, new revision suffix, workspace and replica bounds
- **Notes:** Verify the subnet size, private name resolution, outbound destinations and registry access before rollout. Prove that the application rejects unauthorised callers.
- **Source:** <https://learn.microsoft.com/en-us/azure/container-apps/networking>, <https://learn.microsoft.com/en-us/azure/container-apps/scale-app>

### containers-containerinstances-standard

- **Architectural context:** Container execution service that relies on an external registry, identity, network, DNS and monitoring.
- **Problem it solves:** Gives a controlled way to run short-lived or other suitable containers without VM administration or a higher-level service.
- **When to apply:** Consumers need individual container execution and can accept its networking, lifecycle, scale and operational limits.
- **When not to apply:** Kubernetes orchestration or a managed application platform is required; evaluate AKS or Container Apps.
- **You supply:** Delegated subnet, NAT, private registry variant, user-assigned identity, approved digest and review references
- **Notes:** Block deployment pending registry exception and provider confirmation. A container group in a virtual network must use a NAT gateway for outbound traffic, so forced egress through a firewall route does not fit. Do not pass secrets on the command line, because they are stored as plain text.
- **Source:** <https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview>

### containers-ghcr-standard

- **Architectural context:** External, non-Azure registry between build and release clients and the tools or runtimes that pull images.
- **Problem it solves:** Offers GitHub-native image storage and access, particularly for development, build and tooling images.
- **When to apply:** Evaluating a registry for suitable consumers, after comparing deployment target, identity, network, provenance and pull demand.
- **When not to apply:** Azure runtimes need to pull private images; prefer Azure Container Registry, as a long-lived token would likely be needed.
- **You supply:** Package visibility, publisher repository, pull identities
- **Notes:** Use one private package linked to a publishing repository. Permit a named workflow to publish and a separate client to pull by digest.
- **Source:** <https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry>, <https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility>

### data-postgresql-private

- **Architectural context:** One relational database server behind private connectivity, not a data platform.
- **Problem it solves:** A managed PostgreSQL database that survives loss of an availability zone and is not reachable publicly.
- **When to apply:** The workload suits the managed service, needs private access and zone resilience, and you can run networking, identity and operations.
- **When not to apply:** You want Burstable compute, need regional recovery from this design, or your region lacks zone-redundant support.
- **You supply:** SKU, version and storage, Entra administrator, Private endpoint subnet, Private DNS zone
- **Notes:** Microsoft Entra authentication only. The standby serves no reads and is not a backup.
- **Source:** <https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link>, <https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql>

### data-azuresql-standard

- **Architectural context:** One private SQL Database on a logical server. Consumers own schemas, queries and recovery validation.
- **Problem it solves:** Gives multiple workload teams a reusable managed database boundary instead of separately run database servers.
- **When to apply:** Use for a General Purpose database with a private endpoint and Microsoft Entra authentication.
- **When not to apply:** Managed Instance, elastic pools and Hyperscale need separate implementations.
- **You supply:** Server and database names, administrator group, endpoint subnet and zone, workspace, backup retention and approved tags
- **Notes:** Record why the fixed GP_Gen5_2 tier and Proxy suit the workload before departing from the Hyperscale and Redirect recommendations. Test a restore and verify audit delivery.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-sql/database/service-tier-hyperscale>, <https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/update-policy>

### data-databasevm-standard

- **Architectural context:** A database operating boundary on top of the virtual machine platform. The database team runs the engine and the compute team runs the VM and operating system.
- **Problem it solves:** Hosts databases whose vendor certification or existing code does not suit a managed option.
- **When to apply:** A vendor certifies SQL Server but not Managed Instance, or needs Oracle only or existing PL/SQL without a funded rebuild.
- **When not to apply:** A managed SQL option passes compatibility checks, or Oracle RAC is needed, which is not certified or supported on Azure VMs for Enterprise Edition.
- **You supply:** virtual_machine_id, licence_review_ref
- **Notes:** Register an existing Windows SQL Server VM or build a private Linux host for SQL Server or Oracle. Use an approved image and SSH public key. The database owner installs the engine, confirms licensing and tests backup and restore.
- **Source:** <https://learn.microsoft.com/en-us/sql/sql-server/end-of-support/sql-server-end-of-support-overview>, <https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/performance-guidelines-best-practices-storage>

### data-oracle-managed

- **Architectural context:** A data platform service delivered jointly with Oracle, integrated with Azure network, identity and monitoring. The product is now named Oracle AI Database@Azure.
- **Problem it solves:** Provides an option for Oracle requirements such as RAC or Exadata that Azure VMs do not meet.
- **When to apply:** Architecture review finds Oracle-specific needs such as RAC or Exadata, and region, contract and support are confirmed.
- **When not to apply:** You buy through a Cloud Solution Provider or Outsourcer Channel Agreement, or Oracle on Azure VMs meets support and licensing needs.
- **You supply:** Oracle tenancy, network allocation, restore owner
- **Notes:** Use a linked Oracle tenancy and a dedicated private client path for one managed database service. Assign named Azure and Oracle incident owners.
- **Source:** <https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure>

### data-mysql-standard

- **Architectural context:** A data platform service using Azure Database for MySQL flexible server, relying on enterprise identity, network and monitoring.
- **Problem it solves:** Gives teams a repeatable managed MySQL Community Edition capability.
- **When to apply:** A workload needs a managed MySQL Community Edition engine and architecture review accepts it as an exception.
- **When not to apply:** You need a schema, application or migration design. The database selection guide has no MySQL option, so do not use it without review.
- **You supply:** delegated_subnet_id, private_dns_zone_id, bootstrap_login, bootstrap_password, password_revision
- **Notes:** Choose a General Purpose flexible server with delegated networking, private DNS and a standby in a different zone. Require encrypted connections.
- **Source:** <https://learn.microsoft.com/azure/mysql/concepts-version-policy>, <https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore>

### data-redis-managed

- **Architectural context:** A common platform offering using Azure Managed Redis, not one instance shared by all consumers.
- **Problem it solves:** Provides in-memory data for workload teams and a target for existing Azure Cache for Redis instances.
- **When to apply:** You have a new Redis need or must migrate from Azure Cache for Redis.
- **When not to apply:** You need a system of record, or the source system already meets latency and load needs.
- **You supply:** private_endpoint_subnet_id, private_dns_zone_id
- **Notes:** Use an encrypted, highly available Balanced cache with cluster-aware clients, identity authentication and no key eviction. Keep the authoritative record elsewhere. Azure Cache for Redis Enterprise and Enterprise Flash retire on 31 March 2027, and Basic, Standard and Premium on 30 September 2028. Changing cluster policy recreates the cache, and joining an existing instance to a geo-replication group clears its data.
- **Source:** <https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq>, <https://learn.microsoft.com/azure/redis/how-to-scale>

### data-sqlserver-arc

- **Architectural context:** Extends Azure management to SQL Server instances on other infrastructure, building on the Arc-enabled servers platform. Instance owners keep the host, data and recovery.
- **Problem it solves:** Gives a repeatable way to get Azure-based inventory, licensing and management for those instances.
- **When to apply:** SQL Server 2014 or later stays outside Azure and needs Azure-based inventory, licensing or management.
- **When not to apply:** SQL Server runs in containers or Azure VMs, is the Business Intelligence edition, or you need migration or high availability design.
- **You supply:** SQL instance, connected host, licence owner
- **Notes:** Onboard one existing SQL Server through an approved Arc-enabled host. Keep patch, licence and backup authority explicit for each instance. Purview access policies retire on 30 October 2027 and the access they granted is removed. Dropping a database deletes its automated backups at once.
- **Source:** <https://learn.microsoft.com/sql/relational-databases/security/purview-access-policies-retirement>, <https://learn.microsoft.com/sql/sql-server/azure-arc/overview>

### data-migration-standard

- **Architectural context:** A transition capability used while moving databases onto Azure data platforms. It is not a replication, backup or recovery service.
- **Problem it solves:** Gives teams a reusable way to migrate supported database sources.
- **When to apply:** A planned migration has a source, target and mode listed in the supported scenarios.
- **When not to apply:** You need compatibility remediation, application changes, login and job migration, target platform design or ongoing replication.
- **You supply:** subnet_id, rehearsal_ref
- **Notes:** Prepare a subnet-connected Premium migration service for a separately approved MySQL migration. Keep credentials, migration jobs and cutover outside the Terraform state. Database Migration Service (classic) is retired for SQL Server scenarios from 15 March 2026. Stop application writes at the right point, or changes can be lost or mixed.
- **Source:** <https://learn.microsoft.com/azure/dms/how-to-migrate-ssis-packages-managed-instance>, <https://learn.microsoft.com/azure/dms/resource-scenario-status>

### data-explorer-standard

- **Architectural context:** A shared analytics service using Azure Data Explorer, fed by sources whose owners run delivery.
- **Problem it solves:** Analyses large volumes of time-stamped data in near real time using Kusto Query Language.
- **When to apply:** The analytics selection guide confirms fit for time-stamped events and telemetry queried with KQL.
- **When not to apply:** You need a complete ingestion pipeline, a workload schema or an enterprise monitoring platform.
- **You supply:** private_endpoint_subnet_id, cluster_zone_id, blob_zone_id, queue_zone_id, table_zone_id
- **Notes:** Choose a private zonal cluster with restricted egress, tenant scope and a ReadOnly management lock. Separate database creation, ingestion connections and query grants from cluster provisioning. Virtual network injection is retired, so use private endpoints. There is no native backup and restore, and you should plan as if deletion cannot be undone.
- **Source:** <https://learn.microsoft.com/azure/reliability/reliability-data-explorer>, <https://learn.microsoft.com/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint>

### data-databricks-standard

- **Architectural context:** A platform service using Azure Databricks workspaces and classic compute, relying on enterprise identity, network and governance.
- **Problem it solves:** Gives workload teams a reusable data engineering and analytics capability.
- **When to apply:** The analytics selection guide confirms fit.
- **When not to apply:** You need a workload pipeline, data model or machine learning design. Serverless compute is not offered by this design yet.
- **You supply:** virtual_network_id, host_subnet_name, container_subnet_name, access_connector_id, private_endpoint_subnet_id
- **Notes:** Use a Premium workspace with dedicated virtual network subnets, secure cluster connectivity and no public workspace access. Exclude serverless networking from this design.
- **Source:** <https://learn.microsoft.com/azure/databricks/admin/account-settings/standard-tier>, <https://learn.microsoft.com/azure/databricks/admin/workspace/delete-workspace>

### data-blob-standard

- **Architectural context:** A shared platform capability for object data, giving a starting point for access, protection and operations. Consumer teams own object meaning, classification and application access.
- **Problem it solves:** Gives teams common object storage without each designing access and protection from scratch. It is not a workload data model.
- **When to apply:** Consumers need object interfaces, with API and SDK compatibility tested.
- **When not to apply:** You need file shares, attached block storage, a data lake, application integration or a migration plan.
- **You supply:** private_endpoint_subnet_id, private_dns_zone_id, log_analytics_workspace_id, account_replication_type, soft_delete_retention_days
- **Notes:** Private block blob storage with versioning. A backup vault and a tested restore are separate tasks.
- **Source:** <https://learn.microsoft.com/en-us/azure/storage/common/general-purpose-version-1-account-migration-overview>, <https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview>

### data-files-standard

- **Architectural context:** A shared platform capability for file shares across workload teams. Consumer teams keep application permissions, file structure and migration.
- **Problem it solves:** Gives teams managed file shares without each building their own. Protocol, client, identity and feature combinations still need checking.
- **When to apply:** Use for one classic SMB 3.1.1 share with domain-joined Windows clients and a separately protected copy.
- **When not to apply:** NFS, multiple protocols and account key mounts need a different design.
- **You supply:** Microsoft Entra Domain Services, client permissions, account and share names, endpoint name and subnet, private zone, quota, retention and workspace
- **Notes:** Prove remounts and recovery of overwritten content and permissions. Share soft delete alone is insufficient.
- **Source:** <https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol>, <https://learn.microsoft.com/en-us/azure/storage/files/storage-files-introduction>

### data-datalake-standard

- **Architectural context:** Shared analytics storage with a hierarchical namespace, below analytics engines and ingestion pipelines.
- **Problem it solves:** Avoids lakes that drift into broad access, storage keys in code and data that cannot be recovered after a bad pipeline run.
- **When to apply:** Analytics benefits from directories, including atomic directory rename and delete.
- **When not to apply:** Only object storage is needed, or you need versioning, point-in-time restore or object replication. Also avoid it for workloads that depend on the WASB driver or page blob operations.
- **You supply:** private_endpoint_subnet_id, blob_zone_id, dfs_zone_id, log_analytics_workspace_id, recovery_decision_ref
- **Notes:** Use a zone-redundant hierarchical namespace account with private Blob and DFS endpoints. Own each dataset as a separately governed directory.
- **Source:** <https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview>, <https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2>

### data-fabric-standard

- **Architectural context:** A shared analytics capability covering ingestion, transformation, stream processing, analytics and reporting. It is not an application or a complete data estate.
- **Problem it solves:** Consolidates analytics tooling into one software as a service platform.
- **When to apply:** You want consolidated SaaS analytics.
- **When not to apply:** The organisation will not accept tenant-level controls in place of some Azure resource controls.
- **You supply:** Workspace, capacity, reader audience
- **Notes:** Use one governed workspace per release stage and a separate reader audience. Keep source definitions and original inputs outside the capacity lifecycle. Standalone Power BI Copilot and App Copilot retire on 15 January 2027, and Spark Runtime 1.3 support runs only through March 2027. Deleted workspaces are permanently removed after retention, and items cannot move between regions.
- **Source:** <https://learn.microsoft.com/fabric/data-engineering/lifecycle>, <https://learn.microsoft.com/fabric/admin/retention-recovery>

### data-disks-managed

- **Architectural context:** Block storage for virtual machine operating system and data disks, alongside the virtual machine platform.
- **Problem it solves:** Stops disk types being chosen by habit, encryption options blocking each other, untested snapshots passing as backups and disks being deleted by accident.
- **When to apply:** You need operating system disks, or per-VM or clustered data disks.
- **When not to apply:** You need a file share. For many large, input and output heavy workloads, Elastic SAN can be more cost effective.
- **You supply:** size_gib
- **Notes:** Create an empty Premium ZRS data disk for one writer with network export denied. The compute owner controls attachment and deletion behaviour. Azure Disk Encryption retires on 15 September 2028, after which its disks fail to unlock on reboot, and Standard HDD OS disks retire on 8 September 2028. Disks cannot be shrunk.
- **Source:** <https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview>, <https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview>

### data-elasticsan-standard

- **Architectural context:** Consolidated block storage over iSCSI for virtual machines, Azure VMware Solution and AKS.
- **Problem it solves:** Lets teams buy capacity and performance once and share it, with network access, redundancy and backup designed up front.
- **When to apply:** You have many input and output intensive workloads or top-tier databases that could share storage.
- **When not to apply:** You need mandatory encryption in transit with no exception, per-host authentication, a managed file share or built-in cross-region replication.
- **You supply:** elastic_san_id, transport_exception_ref, private_san_review_ref, private_endpoint_subnet_id, private_dns_zone_id
- **Notes:** Use an existing SAN or create a zone-redundant SAN with public access disabled and named volumes. Verify the private endpoint and DNS before connecting clients. The owner must resolve the GR-002 transport exception before use.
- **Source:** <https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction>, <https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san>

### data-containerstorage-standard

- **Architectural context:** Volume orchestration for Kubernetes on AKS, backed by local NVMe or Azure Elastic SAN.
- **Problem it solves:** Creates volumes on request and stops teams treating node-local storage as durable or assuming cluster backup covers every volume.
- **When to apply:** Stateful AKS workloads can use Elastic SAN, or local NVMe where the application tolerates data loss or replicates its own data.
- **When not to apply:** You need read-write-many volumes, Windows nodes, non-x86-64 volume node pools or Azure Disks backing.
- **You supply:** cluster_id, upgrade_rehearsal_ref, workload_class
- **Notes:** Install the extension on an existing AKS cluster and optionally add a dedicated NVMe node pool. Terraform renders a storage class and a disposable workload. The cluster owner applies them separately and checks recovery from an external checkpoint.
- **Source:** <https://learn.microsoft.com/en-us/azure/storage/container-storage/container-storage-introduction>, <https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-local-disk>

### data-netappfiles-standard

- **Architectural context:** A shared file platform offering SMB and NFS, for file sharing, home directories, databases and high-performance computing.
- **Problem it solves:** Serves applications that need more performance than a general file share gives, or NFS and SMB access to the same data.
- **When to apply:** You need high throughput and low latency, are migrating from on-premises NetApp, or need SMB and NFS on the same data.
- **When not to apply:** Azure Files meets the requirements, or you need internet access or IPv6.
- **You supply:** pool_name, pool_size_tib
- **Notes:** Create an account and pool first. After the directory owner prepares Kerberos, add NFSv4.1 volumes, restricted exports and daily vaulted backups. Check subnet delegation, mount permissions and a restore before use.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-netapp-files/azure-netapp-files-introduction>, <https://learn.microsoft.com/en-us/azure/azure-netapp-files/volume-delete>

### data-lustre-managed

- **Architectural context:** Fast shared file storage for compute jobs, separate from the authoritative data store. One pattern creates it per job, exports results and deletes it.
- **Problem it solves:** Lets many nodes read and write the same files quickly.
- **When to apply:** A job needs Lustre semantics or throughput that a managed file share cannot give, using supported Linux clients over IPv4.
- **When not to apply:** Shared files do not need parallel throughput, or you need durable or authoritative storage.
- **You supply:** subnet_id, zone, maintenance_start_utc
- **Notes:** Use a single-zone Managed Lustre file system with root squash and a dedicated subnet. Require a separately managed import and export process.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-overview>, <https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data>

### governance-policy-standard

- **Architectural context:** Shared governance service applied at scopes in the landing zone hierarchy.
- **Problem it solves:** Provides a way to define, assign, review and report governance controls.
- **When to apply:** Scope owners and control intent can be agreed for Azure resources.
- **When not to apply:** You need identity authorisation, network controls, pre-deployment checks or security review, or are governing non-Azure assets.
- **You supply:** Definition version, assignment scope, exemptions
- **Notes:** Start with a versioned definition and one audit-only assignment at a pilot scope. Leave remediation and enforcement for separate approval. Azure Blueprints retires on 31 January 2027, so export and migrate policy assigned through it. Editing a policy definition affects every assignment of it at once.
- **Source:** <https://learn.microsoft.com/en-us/azure/governance/policy/overview>, <https://learn.microsoft.com/en-us/azure/governance/blueprints/overview>

### governance-costmanagement-standard

- **Architectural context:** Shared reporting service between Azure billing scopes, resource owners and finance systems.
- **Problem it solves:** Gives platform and finance teams a basis to review spending, budgets and allocation evidence.
- **When to apply:** Billing and resource owners can agree access, scope, allocation rules and operational response.
- **When not to apply:** You need general ledger integration, taxation, invoicing or workload optimisation design.
- **You supply:** Spending scope, currency, notification group, export destination
- **Notes:** Use one monthly budget and one scheduled export for a named spending scope. Allocate shared charges in a separate reconciliation ledger.
- **Source:** <https://learn.microsoft.com/en-us/azure/cost-management-billing/cost-management-billing-overview>, <https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets>

### governance-managementgroups-standard

- **Architectural context:** The management group hierarchy above resource groups, with a subscription vending service for workload teams.
- **Problem it solves:** Workload teams receive placed, governed subscriptions instead of building their own.
- **When to apply:** You run a shared Azure platform and can name owners for the hierarchy, billing and privileged access.
- **When not to apply:** You need policy definitions, network topology or spend management, which have their own designs. Manual subscription issue may suit a very small estate.
- **You supply:** Pilot subscription, current and proposed parent, inherited access
- **Notes:** Use a dedicated pilot subscription under a workload management group. Keep the current parent and a tested control-plane recovery path on record.
- **Source:** <https://learn.microsoft.com/azure/governance/management-groups/overview>, <https://learn.microsoft.com/azure/cost-management-billing/manage/cancel-azure-subscription>

### integration-eventhubs-private

- **Architectural context:** The entry point for a time-ordered event stream. Processing and consumers sit outside it.
- **Problem it solves:** Lets several consumers read the same stream independently over private connections.
- **When to apply:** The data is a stream and clients have a private path to Azure.
- **When not to apply:** Each message is a command that must be completed, you are reacting to single state changes, or you need long-term storage.
- **You supply:** SKU and capacity, Event hubs, Private endpoint subnet, Private DNS zone
- **Notes:** Needs Standard tier or higher. The module fixes TLS 1.2 and creates a CanNotDelete lock by default.
- **Source:** <https://learn.microsoft.com/azure/event-hubs/private-link-service>

### integration-eventgrid-standard

- **Architectural context:** Event routing between publishers and subscribers. Event formats and handlers sit outside it.
- **Problem it solves:** Tells independent subscribers that something happened, and keeps undeliverable events.
- **When to apply:** Publishers announce state changes, each subscriber handles them alone, and handlers cope with repeats.
- **When not to apply:** Order matters, you need a replayable stream, or push delivery must stay on private addresses.
- **You supply:** topic_name, capacity, retention_days
- **Notes:** The root provisions a Standard namespace and topic. Provide private access, a queue subscription, authorisation and a recovery path before testing delivery.
- **Source:** <https://learn.microsoft.com/azure/event-grid/choose-right-tier>, <https://learn.microsoft.com/azure/event-grid/delivery-and-retry>

### integration-servicebus-standard

- **Architectural context:** A shared integration service offering queues and publish/subscribe to workload teams. Consumers own message content, processing and business recovery.
- **Problem it solves:** It gives teams governed brokered messaging with clear platform and consumer boundaries.
- **When to apply:** Use for brokered message exchange through queues or topics.
- **When not to apply:** Assess Event Hubs separately for a streaming need. It does not cover applications, business workflows or message schemas.
- **You supply:** capacity, queues, topics, role_assignments, private_endpoint_subnet_id
- **Notes:** The Premium example needs private connectivity. Consumers own duplicate handling, message expiry and dead-letter recovery.
- **Source:** <https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-performance-improvements>, <https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration>

### integration-apim-standard

- **Architectural context:** A shared gateway between API consumers and separately owned backend services.
- **Problem it solves:** It provides reusable, governed API access and management with explicit consumer and backend contracts.
- **When to apply:** Use a new Developer instance to test private gateway access and backend policies.
- **When not to apply:** Exclude production, existing services, API imports and policy rollout from this example.
- **You supply:** Unused service name, publisher contact, dedicated subnet, private name resolution, workspace and test ownership
- **Notes:** Use a dedicated subnet in the same region and subscription. Keep deployment separate from API imports. Confirm the service ID and backend access before attaching a policy.
- **Source:** <https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/analytics-dashboard-retirement-march-2027>, <https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/trusted-service-connectivity-retirement-march-2026>

### integration-apicenter-standard

- **Architectural context:** A catalogue where publishers record APIs and consumers discover them, separate from the runtime gateway.
- **Problem it solves:** It gives governed discovery of API inventory with named publishers and lifecycle information.
- **When to apply:** Consider as an architecture review candidate for API inventory, including MCP servers.
- **When not to apply:** It is not a runtime gateway or API implementation. Keep an existing inventory or manual process if it meets the same checks.
- **You supply:** name, resource_group_name, location, tags
- **Notes:** Evaluation service only. Use a separate evaluation service for a private API inventory. Keep runtime gateways, portal access and publication under distinct approvals.
- **Source:** <https://learn.microsoft.com/en-us/azure/api-center/overview>, <https://learn.microsoft.com/en-us/azure/api-center/register-discover-mcp-server>

### integration-appcommunication-standard

- **Architectural context:** Distinct integration offerings: SignalR Service for live updates, with Notification Hubs for mobile push and Web PubSub for WebSocket messaging.
- **Problem it solves:** It provides reusable communication interfaces while workload teams keep application logic, content and consent.
- **When to apply:** Use SignalR Service for live application updates. Notification Hubs and Web PubSub are architecture review candidates.
- **When not to apply:** Azure Communication Services, staff email and Teams are out of scope.
- **You supply:** Trusted origins, negotiation service, reconnect contract
- **Notes:** Use Default mode with an application server handling negotiation. Authorise each group join and store the durable business state in the application. Legacy Firebase Cloud Messaging APIs have been retired, so require FCM v1. Do not use SignalR Classic mode for new work, and do not assume end-to-end delivery.
- **Source:** <https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-gcm-to-fcm>, <https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode>

### integration-workflow-standard

- **Architectural context:** Two separate integration capabilities: Logic Apps Standard for orchestration and Data Factory for scheduled or bulk movement.
- **Problem it solves:** It provides shared hosting, access and operations while workload teams own their workflows and pipelines.
- **When to apply:** Use Logic Apps Standard to orchestrate across systems, and Data Factory for scheduled or bulk data movement.
- **When not to apply:** Compute-hosted integration code and data transformation design are excluded.
- **You supply:** Workflow identity, connector, business key
- **Notes:** Use a stateful Logic Apps Standard workflow with a built-in connector and a durable business key. Keep bulk transfer in a separate data pipeline.
- **Source:** <https://learn.microsoft.com/en-us/azure/logic-apps/single-tenant-overview-compare>, <https://learn.microsoft.com/en-us/azure/data-factory/introduction>

### integration-appconfiguration-standard

- **Architectural context:** A platform offering of Azure App Configuration stores. Consumers own keys, values, feature flag behaviour and application fallback.
- **Problem it solves:** Gives teams configuration stores without each designing access, networking and recovery.
- **When to apply:** Applications read settings and feature flags at run time.
- **When not to apply:** You need a secrets store, a general data store or the application's configuration schema.
- **You supply:** retention_days
- **Notes:** Use a private Standard store with key authentication disabled, protected retention and a read-only runtime identity. Publish each version under a new label. Restrict edits to released keys and change the selector through review.
- **Source:** <https://learn.microsoft.com/azure/azure-app-configuration/overview>, <https://learn.microsoft.com/azure/azure-app-configuration/howto-disable-access-key-authentication>

### integration-powerplatform-standard

- **Architectural context:** Environments, connector policies and delegated subnets between Power Platform and Azure services. It covers mainly outbound calls.
- **Problem it solves:** Gives teams a shared, controlled way to call Azure and private resources from apps and flows.
- **When to apply:** Several teams' Power Platform solutions need Azure services or private resources.
- **When not to apply:** You need app or flow design, Dataverse data models, licence selection, migration or a detailed inbound design.
- **You supply:** Environment pair, connector policy, release identity
- **Notes:** Separate development and production environments. Use a reviewed connector group, connection references and a managed solution for promotion.
- **Source:** <https://learn.microsoft.com/power-platform/admin/vnet-support-overview>, <https://learn.microsoft.com/power-platform/admin/environments-overview>

### management-monitoring-central

- **Architectural context:** The shared log and alert store that teams send telemetry to.
- **Problem it solves:** Gives one place to query logs and route alerts.
- **When to apply:** Teams can share a workspace and agree access, retention, alert ownership and cost split.
- **When not to apply:** Data must not share a boundary, you are designing a security monitoring system, or you only need long-term archive.
- **You supply:** Key Vault resource ID, Workspace resource ID, Alert owner
- **Notes:** The two roots are independent. The diagnostic example routes Key Vault AuditEvent to an existing workspace. Alerting and private access remain separate decisions.
- **Source:** <https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design>

### management-loganalytics-private

- **Architectural context:** One Log Analytics workspace reached only through an Azure Monitor Private Link Scope. Collection and alert content sit outside it.
- **Problem it solves:** Keeps logs off the public internet for query and ingestion, with set access, retention, deletion safeguards and audit logs.
- **When to apply:** Senders and operators have a private path to Azure and one workspace suits your access, residency and cost boundaries.
- **When not to apply:** A sender has no private path, data must not share a boundary, you need security analytics, or you only need a long-term archive.
- **You supply:** Private link scope, Private endpoint subnet, Private DNS zones, Retention, Reader groups
- **Notes:** The 11 December 2026 Azure component test checked the workspace lock and local authentication drift. It did not test private ingestion, query access or alerts. A permanent delete or shorter retention removes data for good.
- **Source:** <https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-security>, <https://learn.microsoft.com/azure/azure-monitor/logs/delete-workspace>

### management-backup-standard

- **Architectural context:** A governed platform protection and restore interface, with vaults and policies run by operators and restore acceptance held by consumers.
- **Problem it solves:** Gives consumers a controlled way to request protection, review status and request authorised restores.
- **When to apply:** Consumers can identify protectable assets, owners, recovery needs and retention obligations, and service and vault choices are verified for their asset types and regions.
- **When not to apply:** Assets are unsupported or incompatible, or you need workload disaster recovery or replication. Backup does not replace a tested workload recovery plan.
- **You supply:** Standalone VM, existing same-region Recovery Services vault, retention and UTC start
- **Notes:** Choose storage redundancy before protecting anything, as it defaults to geo-redundant and cannot be changed afterwards. Reducing retention or deleting backup data can destroy recovery points.
- **Source:** <https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices>, <https://learn.microsoft.com/en-us/azure/backup/secure-by-default>

### management-siterecovery-standard

- **Architectural context:** A platform recovery service interface for replication and failover, separate from the backup platform.
- **Problem it solves:** Gives a governed way to request, configure, observe and exercise replication and failover with clear consumer responsibilities.
- **When to apply:** A consumer can identify its assets, dependencies, recovery authority and objectives, and the source, destination and configurations are verified as supported.
- **When not to apply:** You need backup or long-term retention, or a complete workload disaster recovery solution. Consider workload-native recovery where compatibility or consistency needs differ.
- **You supply:** Decision on zonal recovery, independent protection, cache, isolated network and return authority
- **Notes:** Candidate zone-to-zone Terraform consumes existing dependencies and explicit adopter review references. Do not combine zonal replication and VM-level Backup. Independent backup and runtime recovery verification remain external. No Azure evidence or independent acceptance is recorded.
- **Source:** <https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview>

### management-networkwatcher-standard

- **Architectural context:** Shared network monitoring and diagnostics for Azure infrastructure as a service, using regional instances, flow logs and connection monitor.
- **Problem it solves:** Addresses patchy flow logging, overly wide diagnostic access, unowned traffic records and unexplained connection failures.
- **When to apply:** Teams running virtual networks need to diagnose connectivity, watch important paths and keep traffic records.
- **When not to apply:** You need platform as a service monitoring or web analytics. Use the Azure Monitor platform for wider telemetry.
- **You supply:** network_watcher_name, virtual_network_id, storage_account_id, dedicated_storage_confirmed, retention_days
- **Notes:** Flow logging only. Use the existing regional watcher to capture virtual network flow records in dedicated storage. Exclude packet capture and shared watcher management. NSG flow logs retire on 30 September 2027, new ones cannot be created, and existing flow log resources are deleted after that date. Opting out of automatic enablement is permanent without Azure support.
- **Source:** <https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-overview>, <https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-migrate>

### management-automation-standard

- **Architectural context:** A shared runbook service with accounts, triggers, cloud and hybrid execution, and scoped identities.
- **Problem it solves:** Replaces tasks run from personal machines or unmanaged schedulers that use shared credentials, leave no record and fail unnoticed.
- **When to apply:** Operational processes suit runbooks, schedules or webhooks. Use a hybrid worker for private, local, long-running or elevated tasks.
- **When not to apply:** The work is infrastructure provisioning, patching, machine configuration or business workflow orchestration, or does not fit runbook limits or supported runtimes.
- **You supply:** name, resource_group_name, location, tags
- **Notes:** Prepare an isolated Automation account for hybrid execution. The operator supplies the worker group, private endpoints and reviewed job content. State Configuration retires on 30 September 2027, so do not onboard new machines to it. Cloud sandbox jobs cannot reach private endpoints.
- **Source:** <https://learn.microsoft.com/en-us/azure/automation/overview>, <https://learn.microsoft.com/en-us/azure/automation/automation-dsc-overview>

### management-chaos-standard

- **Architectural context:** A shared testing capability with scoped identities, safety and recovery arrangements, and run reports.
- **Problem it solves:** Makes resilience testing repeatable and bounded, so recovery assumptions are tried before they are needed.
- **When to apply:** You have health signals, a recovery owner and authority to test, for uses such as game days or disaster recovery testing.
- **When not to apply:** You need resilience design or load test design. Use a manual exercise where there is no supported action, region or acceptable permission.
- **You supply:** isolated_group_confirmed
- **Notes:** Workspace definition only. Define a workspace for one disposable resource group. Keep capabilities, scenario authoring and execution outside the provisioning change.
- **Source:** <https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview>, <https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-vs-experiments>

### management-dashboards-standard

- **Architectural context:** Private and published Azure portal dashboards with controlled access, alongside the Azure Monitor platform for alerts and telemetry.
- **Problem it solves:** Replaces views that each person builds alone, which are not shared, reviewed or owned.
- **When to apply:** Operators need resource tiles, metrics, Markdown notes and links to portal tasks in one place.
- **When not to apply:** Only Azure Monitor data is needed, where Microsoft recommends dashboards with Grafana first. Assess workbooks, Power BI or Azure Managed Grafana for richer analysis, business reporting or Grafana alerts.
- **You supply:** Tile queries, data permissions, reader group
- **Notes:** Start with a private layout. Publish a separate reviewed dashboard to the operations group with read-only access for consumers.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards>, <https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/best-practices-visualize>

### management-databasewatcher-standard

- **Architectural context:** Migration and offboarding only, for existing watchers monitoring Azure SQL Database or Azure SQL Managed Instance.
- **Problem it solves:** Avoids an unplanned monitoring gap, lost history and leftover access, endpoints or charges when watchers stop.
- **When to apply:** A watcher already exists and you need to run it until cutover, migrate its users and offboard it.
- **When not to apply:** No watcher exists, as one cannot be created. Choose another monitoring option.
- **You supply:** Watch list, replacement alerts, cutover window
- **Notes:** Use a migration-only inventory for an existing watcher. Match every database, dashboard, alert and retained dataset to a replacement owner. The preview service retires on 30 April 2027, and watchers cannot be created or edited since 9 November 2026. Database Hub keeps telemetry for only up to seven days.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-sql/database-watcher-overview>, <https://learn.microsoft.com/en-us/fabric/database/hub/microsoft-sql-query-performance-monitoring-telemetry>

### management-deployment-standard

- **Architectural context:** Template deployment with tool boundaries, deployment stacks, template specs and what-if, for teams that meet or already run these tools.
- **Problem it solves:** Stops one deployment overwriting or removing another team's resources through unclear tool boundaries, review and delete behaviour.
- **When to apply:** Deployments are Azure-only and a team already uses Bicep or ARM templates, or its organisation chooses them.
- **When not to apply:** You have multicloud or on-premises needs, where Terraform is likely better. The source repository itself uses Terraform.
- **You supply:** Pinned source, target group, deployment identity
- **Notes:** Use a versioned Bicep source, pinned module inputs and a reviewed incremental group deployment. Give each managed resource a single deployment owner. Azure Blueprints retires on 31 January 2027: export before then, as unexported definitions, versions and assignments are deleted and blueprint locks stop working. Complete mode is being deprecated.
- **Source:** <https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview>, <https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement>

### networking-vnet-standard

- **Architectural context:** The network boundary for a hub or a workload spoke. The landing zone design owns topology and traffic flows.
- **Problem it solves:** Gives workloads their own address space and a consistent, tagged starting network.
- **When to apply:** The network owner has chosen a separate hub or spoke boundary.
- **When not to apply:** Another segmentation design fits better. A separate network is not needed for every workload.
- **You supply:** Address space
- **Notes:** A network alone does not approve or block flows. Design network rules and routes separately. Subnets are optional inputs.
- **Source:** <https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview>

### networking-hubspoke-standard

- **Architectural context:** One hub and one or more spokes in the same subscription and region.
- **Problem it solves:** The network team builds both sides of each hub peering for separately managed spokes.
- **When to apply:** Several networks need shared services and one team can operate the hub.
- **When not to apply:** Use isolated networks if nothing is shared. Choose a separate design for multiple subscriptions or regions, a managed hub, forwarding or gateway transit.
- **You supply:** Existing resource groups, names, tags and non-overlapping IPv4 ranges, Network and spoke owners, operator access and protected Terraform state, Approved flows, subnet security groups, rules and any route tables, Logging, alerts, test clients, recovery targets and a cost allocation rule
- **Notes:** The root creates networks and peerings together. It cannot stage logging before peering. Keep workloads out until checks pass. The limited Azure test sent no traffic. Shared services, DNS, inspection and workload connectivity need separate work.
- **Source:** <https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke>, <https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview>

### networking-firewall-standard

- **Architectural context:** Shared network controls and inspection between platform and consumer trust boundaries.
- **Problem it solves:** It defines forward and return routes, subnet rules, firewall checks and ownership.
- **When to apply:** Traffic crosses boundaries and approved flows require network controls or inspection.
- **When not to apply:** Central inspection is not required and the owner agrees to a local rule or direct path. It does not replace application, identity or endpoint security.
- **You supply:** Approved flow matrix, Route ownership, Inspection and recovery requirements
- **Notes:** Test the four components separately. The hub blocks forwarding and has no inspection root. Agree policy, peering directions and routing before testing traffic or incurring cost.
- **Source:** <https://learn.microsoft.com/en-us/azure/firewall/overview>, <https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview>

### networking-privatelink-standard

- **Architectural context:** Shared private endpoint and DNS integration between consumer networks and supported services.
- **Problem it solves:** It gives an agreed network path and name resolution interface for private service access.
- **When to apply:** Consumers need private access and the service, region, endpoint type and client network support it.
- **When not to apply:** Private access is unsupported or public access is necessary, which needs a documented exception. Service-specific needs may favour service endpoints or another design.
- **You supply:** Zone owner and ID or new zone name, Registry and subnet IDs, Existing resource group, Tags
- **Notes:** One example creates a new DNS zone and links. The other requests a manual registry endpoint with an existing zone. Check ownership before use. Verify approval, public access, the resolver and each client path separately.
- **Source:** <https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns>, <https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration>

### networking-hybrid-standard

- **Architectural context:** An active-active VPN gateway on a supplied hub subnet with two public addresses.
- **Problem it solves:** Provides the Azure gateway boundary for a separately authorised site connection.
- **When to apply:** The hub and site owners agree both paths, capacity and failover responsibilities.
- **When not to apply:** A managed WAN hub, a circuit or a complete connection is required.
- **You supply:** gateway_subnet_id, location, name, public_ip_ids, resource_group_name, subscription_id, tags
- **Notes:** The example creates no peer, tunnel, connection, route or ExpressRoute circuit. Confirm both paths separately.
- **Source:** <https://learn.microsoft.com/en-us/azure/vpn-gateway/whats-new>, <https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption>

### networking-edge-global

- **Architectural context:** A Traffic Manager priority profile selects between two owner-approved public HTTPS sites.
- **Problem it solves:** Redirects new DNS lookups when a health probe fails. Clients connect directly to the selected site.
- **When to apply:** Both sites can enforce their own access, certificate and cache controls.
- **When not to apply:** A reverse proxy, origin isolation or inline inspection is required.
- **You supply:** endpoints, name, probe_path, resource_group_name, subscription_id, tags
- **Notes:** The profile can generate probes before any DNS cutover. Allow for cached answers and test degraded sites.
- **Source:** <https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview>, <https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq>

### networking-loadbalancing-regional

- **Architectural context:** Regional ingress, using Application Gateway WAF v2 for HTTP(S) or Standard Load Balancer for TCP and UDP.
- **Problem it solves:** It gives workload teams regional listeners, backend pools and health checks.
- **When to apply:** Choose the gateway for regional web routing and inspection, or the load balancer for regional transport traffic.
- **When not to apply:** You need global routing or Kubernetes ingress, which are outside this design.
- **You supply:** subnet_id
- **Notes:** Use one internal Standard frontend with a TCP rule and probe on 443. The application team supplies healthy backends and terminates TLS.
- **Source:** <https://learn.microsoft.com/azure/application-gateway/overview>, <https://learn.microsoft.com/azure/load-balancer/load-balancer-overview>

### networking-bastion-standard

- **Architectural context:** A shared administrative access path to virtual machines in its own and peered networks.
- **Problem it solves:** It provides RDP and SSH over private IP addresses, so teams do not each build their own jump path.
- **When to apply:** People need interactive RDP or SSH access to VMs and the organisation can operate a shared path.
- **When not to apply:** The need is Azure Virtual Desktop or Remote Desktop Services, a default route arrives over ExpressRoute or VPN, peered networks span tenants, or Private Link access to Bastion is required.
- **You supply:** virtual_network_name, network_resource_group_name, scale_units
- **Notes:** Use a private-only Premium host in a dedicated AzureBastionSubnet. Separate access to the tunnel from permission to sign in to the guest.
- **Source:** <https://learn.microsoft.com/en-us/azure/bastion/bastion-overview>, <https://learn.microsoft.com/en-us/azure/bastion/bastion-faq>

### networking-natgateway-standard

- **Architectural context:** Explicit outbound connectivity attached to subnets within one virtual network.
- **Problem it solves:** It provides known outbound public addresses and plannable SNAT capacity instead of implicit outbound access.
- **When to apply:** Subnets need outbound internet access from stable addresses.
- **When not to apply:** Traffic is force-tunnelled to an appliance or gateway, the network is a secured Virtual WAN hub, or the subnet is a gateway subnet, hosts SQL Managed Instance or has Basic SKU resources.
- **You supply:** public_ip_name, idle_timeout_minutes
- **Notes:** Pair a StandardV2 gateway with a matching static public address. Keep subnet association separate so the network owner controls cutover. Basic public IP addresses were retired on 30 September 2025. A Standard gateway cannot be upgraded to StandardV2, the zone choice cannot be changed, and it does not filter by destination.
- **Source:** <https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview>, <https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-design>

### networking-vwan-standard

- **Architectural context:** A shared connectivity platform where Microsoft manages the hub network and the platform team manages connections, routing and security.
- **Problem it solves:** It reduces the effort of running your own hubs, peerings and transit routes.
- **When to apply:** You need multi-region global connectivity, SD-WAN, more than 30 branch sites, or transit between VPN and ExpressRoute.
- **When not to apply:** You need IPv6, NAT Gateway or DDoS Protection in the hub, or full routing control. A self-managed hub-spoke also suits fewer than 30 site-to-site tunnels per region without full mesh.
- **You supply:** hub_name, hub_prefix
- **Notes:** Start with one Standard WAN and one regional hub using a reserved /23. Leave branch transit off. Connect sites only after route review.
- **Source:** <https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/define-an-azure-network-topology>, <https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about>

### networking-ddos-standard

- **Architectural context:** A shared capability deciding which public IPs are protected, who pays, what is monitored and how to respond.
- **Problem it solves:** It reduces the risk of network-layer attacks making internet-facing workloads unavailable.
- **When to apply:** Supported public IPs in Azure virtual networks need protection, telemetry and alerting beyond free infrastructure protection.
- **When not to apply:** Resources are unsupported, such as Virtual WAN hub IPs or multitenant PaaS. Layer 7 protection needs a web application firewall instead.
- **You supply:** action_group_id, public_ip_ids
- **Notes:** Use a network protection plan and per-address metric alerts. Keep the network association under the existing virtual network owner. Basic public IP addresses were retired on 30 September 2025, so do not design on them. A plan cannot move between subscriptions, and a protected virtual network cannot move resource group or subscription.
- **Source:** <https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview>, <https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison>

### security-keyvault-private

- **Architectural context:** The secret and key store for one application, region and environment.
- **Problem it solves:** Keeps secrets, keys and certificates out of code and configuration, reached privately and authorised by role.
- **When to apply:** An application needs a managed store, its clients have a private path to Azure, and someone owns each item.
- **When not to apply:** You are storing configuration or customer content, the target service accepts Microsoft Entra sign-in, or you need a single-tenant hardware security module.
- **You supply:** Tenant, Private endpoint subnet, Private DNS zone
- **Notes:** Purge protection cannot be turned off.
- **Source:** <https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault>

### security-identity-standard

- **Architectural context:** Shared identity and access capability for platform operators, service teams and workloads, built on Microsoft Entra ID.
- **Problem it solves:** Gives people and workloads scoped, auditable access with a manageable identity lifecycle.
- **When to apply:** You need Azure platform access and identity interfaces for workloads, with an existing tenant and authorised administrators.
- **When not to apply:** You need application design, workforce HR processes, tenant creation or a complete conditional access configuration.
- **You supply:** Workload identity, token audience, role and scope
- **Notes:** Use one user-assigned managed identity per workload and environment. Separate the operator attaching it from the owner granting access to the target.
- **Source:** <https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication>, <https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access>

### security-managedidentity-userassigned

- **Architectural context:** One user-assigned managed identity for one workload in one environment. The host, the target service and the role choices sit outside it.
- **Problem it solves:** Gives a workload a platform-issued identity with no secret to store, and federated credentials for outside issuers such as a pipeline.
- **When to apply:** A workload on Azure compute calls a service that accepts Microsoft Entra tokens, or must present a token from an outside issuer as the workload.
- **When not to apply:** One resource needs an identity that ends with it, the target cannot accept Microsoft Entra tokens, or you need an app registration with its own credentials.
- **You supply:** Region, Name, Role assignments, Federated credentials, Approver group
- **Notes:** The 11 December 2026 Azure component test checked tag drift and the identity lock. Recheck effective access independently. Deleting the identity cannot be undone by recreating it, because the new identity has a new principal ID and none of the old role assignments or credentials.
- **Source:** <https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview>, <https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations>

### security-defender-standard

- **Architectural context:** Shared security service across Azure platform and participating workload scopes, feeding security operations and resource owners.
- **Problem it solves:** Assesses security posture, receives protection signals and routes findings to accountable responders.
- **When to apply:** Security, governance and consumer teams can agree assessment coverage and response ownership.
- **When not to apply:** You need a replacement for workload security controls, policy enforcement, identity governance or incident response.
- **You supply:** Pilot subscription, workload plan, alert destination
- **Notes:** Begin with a subscription inventory and a named plan owner. Pilot one approved workload plan with a monitored alert route.
- **Source:** <https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction>, <https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription>

### security-externalid-standard

- **Architectural context:** A shared Microsoft Entra External ID external tenant for application teams. Application owners keep authorisation, sessions and tokens.
- **Problem it solves:** Gives people outside the organisation a shared, protected sign-up and sign-in service.
- **When to apply:** You need identity for consumers or business customers.
- **When not to apply:** You need workforce identity or Azure access, or partner (B2B guest) collaboration, which the design does not yet cover.
- **You supply:** Tenant location, user flow, client and API identifiers
- **Notes:** Use a dedicated external tenant, a single customer user flow and separate client and resource registrations. The application presents the issued token to the API.
- **Source:** <https://learn.microsoft.com/entra/external-id/external-identities-overview>, <https://learn.microsoft.com/entra/external-id/customers/how-to-create-external-tenant-portal>
