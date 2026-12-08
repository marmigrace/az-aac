# To-do list

## Platform and technology reference architectures

The following 30 topics are the proposed programme, agreed for delivery on
2026-12-08. They describe reusable platform capabilities, not complete workload
solutions. Deliver them incrementally, starting with the ACR pilot. A topic
remains open until its architecture and applicable implementation, control,
operational and validation evidence have been reviewed. Azure testing and
deployment require separate authorisation. Diagrams remain placeholders for
a later pass. All 30 topics now have drafts linked from the
[reference architecture domain indexes](architecture/reference-architectures/README.md).
Drafts are not evidence of completed implementation or approval.

### Networking

- [ ] Hub-and-spoke networking (platform draft; existing workload draft requires reconciliation).
- [ ] Private service connectivity and DNS (platform draft).
- [ ] Hybrid connectivity (platform draft).
- [ ] Network security and inspection (platform draft).
- [ ] Edge connectivity and traffic management (platform draft).

### Security and identity

- [ ] Azure platform identity and access (platform draft).
- [ ] Secrets and key management (platform draft).
- [ ] Cloud security posture and threat protection (platform draft).

### Compute

- [ ] Virtual machine platform (platform draft).
- [ ] Virtual machine scale sets (platform draft).
- [ ] Azure Virtual Desktop platform (platform draft).

### Containers

- [ ] Azure Kubernetes Service platform (platform draft).
- [ ] Azure Container Apps platform (platform draft).
- [ ] Azure Container Registry platform (draft pilot; not Azure-verified).
- [ ] Azure Container Instances platform (platform draft).

### Data

- [ ] Azure Blob Storage platform (platform draft).
- [ ] Azure Files platform (platform draft).
- [ ] Azure SQL platform (platform draft).
- [ ] Azure Database for PostgreSQL platform (platform draft).

### Integration

- [ ] API Management platform (platform draft).
- [ ] Service Bus messaging platform (platform draft).
- [ ] Event Hubs streaming platform (platform draft).

### AI

- [ ] Microsoft Foundry platform (platform draft).
- [ ] Azure AI Search platform (platform draft).
- [ ] AI gateway platform (platform draft).

### Management

- [ ] Azure Monitor platform (platform draft).
- [ ] Azure Backup platform (platform draft).
- [ ] Azure Site Recovery platform (platform draft).

### Governance

- [ ] Azure Policy governance platform (platform draft).
- [ ] Azure cost management and allocation (platform draft).

## Additional selection-guide reference architecture backlog

These are additional draft-coverage and review items, separate from the
original 30-topic programme above. The drafts do not establish implementation,
product verification, acceptance or deployment. Review requirements,
service-specific evidence, security, operations, controls and applicable
tests before closing an item; obtain separate deployment authorisation.
Grouped services and variants require individual compatibility and support
verification. See the [coverage table](architecture/tech-select-guide/README.md#guide-to-platform-ra-coverage).

### Compute and containers

- [ ] [App Service](architecture/reference-architectures/compute/azure-app-service-platform.md), including Web App for Containers.
- [ ] [Functions](architecture/reference-architectures/compute/azure-functions-platform.md).
- [ ] [Batch](architecture/reference-architectures/compute/azure-batch-platform.md) exception.
- [ ] [GitHub Container Registry](architecture/reference-architectures/containers/github-container-registry-platform.md).
- [ ] [AKS Automatic variant](architecture/reference-architectures/containers/azure-kubernetes-service-platform.md) in the existing AKS draft.

### Integration

- [ ] [Event Grid](architecture/reference-architectures/integration/azure-event-grid-platform.md).
- [ ] [API Center](architecture/reference-architectures/integration/azure-api-center-platform.md) exception.
- [ ] [Workflow and data movement](architecture/reference-architectures/integration/azure-workflow-data-movement-platform.md): Logic Apps Standard and Data Factory.
- [ ] [Application communication](architecture/reference-architectures/integration/azure-application-communication-platform.md): SignalR Service, Notification Hubs and Web PubSub.

### Data and analytics

- [ ] [Databricks](architecture/reference-architectures/data/azure-databricks-platform.md).
- [ ] [Data Explorer](architecture/reference-architectures/data/azure-data-explorer-platform.md).
- [ ] [Microsoft Fabric](architecture/reference-architectures/data/microsoft-fabric-platform.md) exception.
- [ ] [Data Lake Storage Gen2](architecture/reference-architectures/data/azure-data-lake-storage-gen2-platform.md).
- [ ] [NetApp Files](architecture/reference-architectures/data/azure-netapp-files-platform.md).
- [ ] [Managed disks](architecture/reference-architectures/data/azure-managed-disks-platform.md).
- [ ] [Elastic SAN](architecture/reference-architectures/data/azure-elastic-san-platform.md) exception.
- [ ] [Managed Lustre](architecture/reference-architectures/data/azure-managed-lustre-platform.md) exception.
- [ ] [Container Storage](architecture/reference-architectures/data/azure-container-storage-platform.md) exception.
- [ ] [SQL Server and Oracle on Azure VMs](architecture/reference-architectures/data/database-engines-on-azure-vms-platform.md).
- [ ] [Oracle Database@Azure](architecture/reference-architectures/data/oracle-database-at-azure-platform.md) exception.
- [ ] [SQL Managed Instance and SQL Database Hyperscale variants](architecture/reference-architectures/data/azure-sql-platform.md) in the existing SQL draft.
- [ ] [PostgreSQL Flexible Server and elastic clusters variants](architecture/reference-architectures/data/azure-database-for-postgresql-platform.md) in the existing PostgreSQL draft.
- [ ] Review the [shared analytics and storage baseline](architecture/reference-architectures/data/selection-platform-common.md) alongside each applicable draft.

### Networking

- [ ] [Regional traffic management](architecture/reference-architectures/networking/regional-traffic-management-platform.md): Application Gateway and Load Balancer.
- [ ] [Front Door and Traffic Manager exception variants](architecture/reference-architectures/networking/edge-connectivity-traffic-management-platform.md) in the existing edge draft.

## ACR pilot

ACR and networking work is partial and has not been verified end to end.

- [x] Assess promotion and encryption defaults against Microsoft guidance; the
  proposed choices and any copy mechanism still need approval and validation.
- [ ] Address partial guardrail coverage and test Azure Policy behaviour.
- [ ] Define operational ownership, monitoring and recovery responsibilities.
- [ ] Design and review a controlled plan-and-apply workflow that addresses
  saved-plan provenance and backend verification.
- [ ] Reconcile local validation evidence with the tested revision.
- [ ] Obtain separate authorisation for non-production Azure validation.
- [ ] Review proposed ADRs and complete diagrams when their owners are ready.

## Microsoft guidance monitoring

- [ ] Pilot a weekly check of Microsoft guidance used by the ACR artefacts.
  - Register sources and the artefacts that depend on them.
  - Report changed or unavailable sources and identify potential impacts.
  - Open an issue for review and propose a pull request where an update is needed.
  - Require review and relevant tests before merging; do not change infrastructure automatically.
  - Extend the approach to other Azure domains after evaluating the pilot.
