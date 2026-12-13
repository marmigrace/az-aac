# Terraform service modules

This directory contains reusable Azure service modules. Place each
module at `modules/<domain>/<service>/`, using the domains in the
[resource coverage register](../../../architecture/resource-coverage.yaml).

Prefer a pinned
[Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) with
the provider it requires, often `azapi`. Use `azurerm` for resources written
here. Modules must not call sibling modules.
Document inputs, defaults, prerequisites, outputs, validation, and applicable
guardrails alongside each module. Keep examples public-safe and never commit
secrets or state files.

| Module | Single-service example |
| --- | --- |
| [Virtual Machines](compute/virtual-machines/README.md) | [virtual-machines](../examples/virtual-machines/README.md) |
| [VM Scale Sets](compute/vm-scale-sets/README.md) | [vm-scale-sets](../examples/vm-scale-sets/README.md) |
| [Container Apps](containers/container-apps/README.md) | [container-apps](../examples/container-apps/README.md) |
| [Azure SQL Database](data/azure-sql/README.md) | [azure-sql](../examples/azure-sql/README.md) |
| [Azure Files](data/azure-files/README.md) | [azure-files](../examples/azure-files/README.md) |
| [API Management](integration/api-management/README.md) | [api-management](../examples/api-management/README.md) |
| [Container Instances](containers/container-instances/README.md) | [container-instances](../examples/container-instances/README.md) |
| [Container Registry](containers/container-registry/README.md) | [container-registry](../examples/container-registry/README.md) |
| [Kubernetes Service](containers/kubernetes-service/README.md) | [kubernetes-service](../examples/kubernetes-service/README.md) |
| [PostgreSQL flexible server](data/postgresql-flexible-server/README.md) | [postgresql-flexible-server](../examples/postgresql-flexible-server/README.md) |
| [Event Hubs](integration/event-hubs/README.md) | [event-hubs](../examples/event-hubs/README.md) |
| [Backup](management/backup/README.md) | [backup](../examples/backup/README.md) |
| [Virtual Network](networking/virtual-network/README.md) | [virtual-network](../examples/virtual-network/README.md) |
| [Key Vault](security/key-vault/README.md) | [key-vault](../examples/key-vault/README.md) |
| [Hybrid VPN gateway](networking/hybrid-connectivity/README.md) | [hybrid-connectivity](../examples/hybrid-connectivity/README.md) |
| [Edge DNS traffic management](networking/edge-traffic-management/README.md) | [edge-traffic-management](../examples/edge-traffic-management/README.md) |
| [Azure Virtual Desktop](compute/virtual-desktop/README.md) | [virtual-desktop](../examples/virtual-desktop/README.md) |
| [Microsoft Foundry](ai/microsoft-foundry/README.md) | [microsoft-foundry](../examples/microsoft-foundry/README.md) |
| [AI Search](ai/ai-search/README.md) | [ai-search](../examples/ai-search/README.md) |
| [AI gateway policy](ai/ai-gateway/README.md) | [ai-gateway](../examples/ai-gateway/README.md) |

A module alone is not a deployable root; use its example. Dependencies outside
the service, such as networks, DNS and identities, are managed externally. The
modules and their checks cover only parts of the guardrails; see the
[policy notes](../../policy-as-code/README.md).
