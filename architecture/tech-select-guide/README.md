# Technology selection guides

These guides help architects and engineers make evidence-based technology
selections. Start with
[Technology selection guides](./technology-selection-guide-start-here.md),
then choose the topic guide that best matches the workload decision.

## Guide library

- [Analytics](./technology-selection-guide-analytics.md)
- [Application communication](./technology-selection-guide-app-communication.md)
- [Compute](./technology-selection-guide-compute.md)
- [Container registry](./technology-selection-guide-container-registry.md)
- [Databases](./technology-selection-guide-databases.md)
- [Integration](./technology-selection-guide-integration.md)
- [Networking](./technology-selection-guide-networking.md)
- [Storage](./technology-selection-guide-storage.md)
- [Guide template](./technology-selection-guide-template.md)

## Guide-to-platform RA coverage

The links below point to reference architectures that are not evidence of
verification, a supported service catalogue or deployability. Check each
document's maturity and open items, and verify
product capabilities, versions, regions and provider support before selection.
Exception candidates require architecture review. Grouped designs describe
distinct services; a variant or subservice is not a separate RA.
Out-of-scope services are excluded, except Front Door and Traffic Manager,
which the networking guide also explicitly names as exception candidates.

| Guide | Selectable option or named exception candidate | Platform RA |
| --- | --- | --- |
| [Analytics](technology-selection-guide-analytics.md) | Azure Databricks | [Databricks](../reference-architectures/data/azure-databricks-platform.md) |
| Analytics | Azure Data Explorer | [Data Explorer](../reference-architectures/data/azure-data-explorer-platform.md) |
| Analytics | Microsoft Fabric — exception | [Fabric](../reference-architectures/data/microsoft-fabric-platform.md) |
| [Application communication](technology-selection-guide-app-communication.md) | Azure SignalR Service | [Application communication](../reference-architectures/integration/azure-application-communication-platform.md) — grouped; mode support unverified |
| Application communication | Azure Notification Hubs; Azure Web PubSub — exceptions | [Application communication](../reference-architectures/integration/azure-application-communication-platform.md) — grouped, separate service interfaces unverified |
| [Compute](technology-selection-guide-compute.md) | Azure App Service, including Web App for Containers | [App Service](../reference-architectures/compute/azure-app-service-platform.md) — container variant unverified |
| Compute | Azure Virtual Machines; virtual machine scale sets | [Virtual machines](../reference-architectures/compute/azure-virtual-machine-platform.md); [scale sets](../reference-architectures/compute/azure-virtual-machine-scale-sets-platform.md) |
| Compute | Azure Functions | [Functions](../reference-architectures/compute/azure-functions-platform.md) |
| Compute | AKS Automatic; AKS Standard — need a recorded orchestration justification | [AKS](../reference-architectures/containers/azure-kubernetes-service-platform.md) — Automatic variant unverified |
| Compute | Azure Container Instances | [Container Instances](../reference-architectures/containers/azure-container-instances-platform.md) |
| Compute | Azure Batch; Azure Container Apps — exceptions | [Batch](../reference-architectures/compute/azure-batch-platform.md); [Container Apps](../reference-architectures/containers/azure-container-apps-platform.md) |
| [Container registry](technology-selection-guide-container-registry.md) | Azure Container Registry | [Container Registry](../reference-architectures/containers/azure-container-registry-platform.md) |
| Container registry | GitHub Container Registry — non-Azure | [GitHub Container Registry](../reference-architectures/containers/github-container-registry-platform.md) — provider-specific support unverified |
| [Databases](technology-selection-guide-databases.md) | Azure SQL Managed Instance | [Azure SQL](../reference-architectures/data/azure-sql-platform.md) — Managed Instance variant unverified |
| Databases | Azure Database for PostgreSQL Flexible Server | [PostgreSQL](../reference-architectures/data/azure-database-for-postgresql-platform.md) |
| Databases | SQL Server on Azure VMs; Oracle on Azure VMs | [Database engines on Azure VMs](../reference-architectures/data/database-engines-on-azure-vms-platform.md) — grouped; engine and vendor support unverified |
| Databases | Oracle AI Database@Azure (formerly Oracle Database@Azure), exception | [Oracle AI Database@Azure](../reference-architectures/data/oracle-database-at-azure-platform.md) |
| Databases | PostgreSQL elastic clusters — exception | [PostgreSQL](../reference-architectures/data/azure-database-for-postgresql-platform.md) — assessment only; no elastic cluster design |
| Databases | Azure SQL Database Hyperscale — exception | [Azure SQL](../reference-architectures/data/azure-sql-platform.md) — SQL Database variant, not Managed Instance; support unverified |
| [Integration](technology-selection-guide-integration.md) | API Management | [API Management](../reference-architectures/integration/azure-api-management-platform.md) |
| Integration | Logic Apps Standard; Data Factory | [Workflow and data movement](../reference-architectures/integration/azure-workflow-data-movement-platform.md) — grouped, separate service interfaces unverified |
| Integration | Service Bus | [Service Bus](../reference-architectures/integration/azure-service-bus-messaging-platform.md) |
| Integration | Event Grid | [Event Grid](../reference-architectures/integration/azure-event-grid-platform.md) |
| Integration | Event Hubs | [Event Hubs](../reference-architectures/integration/azure-event-hubs-streaming-platform.md) |
| Integration | API Center — exception | [API Center](../reference-architectures/integration/azure-api-center-platform.md) |
| [Networking](technology-selection-guide-networking.md) | Application Gateway with WAF; Azure Load Balancer | [Regional traffic management](../reference-architectures/networking/regional-traffic-management-platform.md) — grouped, SKU and feature support unverified |
| Networking | Azure Front Door; Traffic Manager — exceptions | [Edge connectivity and traffic management](../reference-architectures/networking/edge-connectivity-traffic-management-platform.md) — grouped exception designs unverified |
| [Storage](technology-selection-guide-storage.md) | Azure Blob Storage | [Blob Storage](../reference-architectures/data/azure-blob-storage-platform.md) |
| Storage | Azure Data Lake Storage Gen2 | [Data Lake Storage Gen2](../reference-architectures/data/azure-data-lake-storage-gen2-platform.md) — Blob subservice; support unverified |
| Storage | Azure Files | [Azure Files](../reference-architectures/data/azure-files-platform.md) |
| Storage | Azure NetApp Files | [NetApp Files](../reference-architectures/data/azure-netapp-files-platform.md) |
| Storage | Azure managed disks | [Managed disks](../reference-architectures/data/azure-managed-disks-platform.md) |
| Storage | Azure Elastic SAN | [Elastic SAN](../reference-architectures/data/azure-elastic-san-platform.md) — exception |
| Storage | Azure Managed Lustre | [Managed Lustre](../reference-architectures/data/azure-managed-lustre-platform.md) — exception |
| Storage | Azure Container Storage | [Container Storage](../reference-architectures/data/azure-container-storage-platform.md) — exception |

The registry guide's local-build path is a **no-registry** choice, not a
service requiring a platform RA. Unnamed alternatives still require review.

The [selection workflow](../../docs/diagrams/technology-selection-guide-workflow.drawio.svg) remains
an editable Draw.io SVG. The Word guides have been converted to Markdown.
Embedded decision-tree images and organisation-specific sections were excluded
from the public-safe copies; each guide has a text decision tree built from its
own criteria.

Validate Azure product claims against current primary documentation before
relying on them. Selection guidance is not a substitute for workload-specific
assessment.
