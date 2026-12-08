# Technology pattern catalogue

Generated from [pattern-catalogue.yaml](pattern-catalogue.yaml) by `python scripts/check_pattern_catalogue.py --write`. Do not edit by hand.

**No entry is verified end to end in Azure.** `Terraform: Yes` means code exists, not that it is ready for production. Costs are not estimated. Every Terraform root needs a subscription, a name, a location, the required tags and an existing resource group.

| I need | Name | Pattern doc | Terraform | Maturity |
| --- | --- | --- | --- | --- |
| A network to put workloads in | [`networking-vnet-standard`](#networking-vnet-standard) | [Yes](patterns/networking/virtual-network.md) | [Yes](../infra/terraform/examples/virtual-network/README.md) | buildable |
| To store and serve container images | [`containers-acr-private`](#containers-acr-private) | [Yes](patterns/containers/private-acr.md) | [Yes](../infra/terraform/examples/container-registry/README.md) | buildable |
| To run containers on Kubernetes | [`containers-aks-private`](#containers-aks-private) | [Yes](patterns/containers/private-aks.md) | [Yes](../infra/terraform/examples/kubernetes-service/README.md) | guidance |
| To keep secrets and keys | [`security-keyvault-private`](#security-keyvault-private) | [Yes](patterns/security/private-key-vault.md) | [Yes](../infra/terraform/examples/key-vault/README.md) | guidance |
| To take in an event stream | [`integration-eventhubs-private`](#integration-eventhubs-private) | [Yes](patterns/integration/private-event-hubs.md) | [Yes](../infra/terraform/examples/event-hubs/README.md) | guidance |
| A PostgreSQL database | [`data-postgresql-private`](#data-postgresql-private) | [Yes](patterns/data/private-postgresql-flexible-server.md) | [Yes](../infra/terraform/examples/postgresql-flexible-server/README.md) | guidance |
| To route events to subscribers | [`integration-eventgrid-standard`](#integration-eventgrid-standard) | [Yes](patterns/integration/event-grid-event-distribution.md) | No | guidance |
| To collect logs and alert centrally | [`management-monitoring-central`](#management-monitoring-central) | [Yes](patterns/management/central-monitoring.md) | No | guidance |

### networking-vnet-standard

- **Architectural context:** The network boundary for a hub or a workload spoke. The landing zone design owns topology and traffic flows.
- **Problem it solves:** Gives workloads their own address space and a consistent, tagged starting network.
- **When to apply:** The network owner has chosen a separate hub or spoke boundary.
- **When not to apply:** Another segmentation design fits better. A separate network is not needed for every workload.
- **You supply:** Address space
- **Notes:** A network alone does not approve or block flows. Design network rules and routes separately. Subnets are optional inputs.
- **Source:** <https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview>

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

### security-keyvault-private

- **Architectural context:** The secret and key store for one application, region and environment.
- **Problem it solves:** Keeps secrets, keys and certificates out of code and configuration, reached privately and authorised by role.
- **When to apply:** An application needs a managed store, its clients have a private path to Azure, and someone owns each item.
- **When not to apply:** You are storing configuration or customer content, the target service accepts Microsoft Entra sign-in, or you need a single-tenant hardware security module.
- **You supply:** Tenant, Private endpoint subnet, Private DNS zone
- **Notes:** Purge protection cannot be turned off.
- **Source:** <https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault>

### integration-eventhubs-private

- **Architectural context:** The entry point for a time-ordered event stream. Processing and consumers sit outside it.
- **Problem it solves:** Lets several consumers read the same stream independently over private connections.
- **When to apply:** The data is a stream and clients have a private path to Azure.
- **When not to apply:** Each message is a command that must be completed, you are reacting to single state changes, or you need long-term storage.
- **You supply:** SKU and capacity, Event hubs, Private endpoint subnet, Private DNS zone
- **Notes:** Needs Standard tier or higher. The module fixes TLS 1.2.
- **Source:** <https://learn.microsoft.com/azure/event-hubs/private-link-service>

### data-postgresql-private

- **Architectural context:** One relational database server behind private connectivity, not a data platform.
- **Problem it solves:** A managed PostgreSQL database that survives loss of an availability zone and is not reachable publicly.
- **When to apply:** The workload suits the managed service, needs private access and zone resilience, and you can run networking, identity and operations.
- **When not to apply:** You want Burstable compute, need regional recovery from this design, or your region lacks zone-redundant support.
- **You supply:** SKU, version and storage, Entra administrator, Private endpoint subnet, Private DNS zone
- **Notes:** Microsoft Entra authentication only. The standby serves no reads and is not a backup.
- **Source:** <https://learn.microsoft.com/en-us/azure/postgresql/network/concepts-networking-private-link>, <https://learn.microsoft.com/en-us/azure/reliability/reliability-azure-database-postgresql>

### integration-eventgrid-standard

- **Architectural context:** Event routing between publishers and subscribers. Event formats and handlers sit outside it.
- **Problem it solves:** Tells independent subscribers that something happened, and keeps undeliverable events.
- **When to apply:** Publishers announce state changes, each subscriber handles them alone, and handlers cope with repeats.
- **When not to apply:** Order matters, you need a replayable stream, or push delivery must stay on private addresses.
- **You supply:** Nothing more
- **Notes:** Choose push or pull delivery first, because it decides the network design. Dead-lettering is off by default.
- **Source:** <https://learn.microsoft.com/azure/event-grid/choose-right-tier>, <https://learn.microsoft.com/azure/event-grid/delivery-and-retry>

### management-monitoring-central

- **Architectural context:** The shared log and alert store that teams send telemetry to.
- **Problem it solves:** Gives one place to query logs and route alerts.
- **When to apply:** Teams can share a workspace and agree access, retention, alert ownership and cost split.
- **When not to apply:** Data must not share a boundary, you are designing a security monitoring system, or you only need long-term archive.
- **You supply:** Nothing more
- **Notes:** Resource logs are not collected until you set a diagnostic setting. Private access is not decided.
- **Source:** <https://learn.microsoft.com/azure/azure-monitor/logs/workspace-design>
