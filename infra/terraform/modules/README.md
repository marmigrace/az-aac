# Terraform service modules

This directory contains reusable Azure service modules. Place each
module at `modules/<domain>/<service>/`, using the domains in the
[Azure domain register](../../../architecture/capabilities/azure-domain-register.yaml).

Prefer a pinned
[Azure Verified Module](https://azure.github.io/Azure-Verified-Modules/) with
the provider it requires, often `azapi`. Use `azurerm` for resources written
here. Modules must not call sibling modules.
Document inputs, defaults, prerequisites, outputs, validation, and applicable
guardrails alongside each module. Keep examples public-safe and never commit
secrets or state files.

| Module | Single-service example |
| --- | --- |
| [Container Registry](containers/container-registry/README.md) | [container-registry](../examples/container-registry/README.md) |
| [Kubernetes Service](containers/kubernetes-service/README.md) | [kubernetes-service](../examples/kubernetes-service/README.md) |
| [PostgreSQL flexible server](data/postgresql-flexible-server/README.md) | [postgresql-flexible-server](../examples/postgresql-flexible-server/README.md) |
| [Event Hubs](integration/event-hubs/README.md) | [event-hubs](../examples/event-hubs/README.md) |
| [Virtual Network](networking/virtual-network/README.md) | [virtual-network](../examples/virtual-network/README.md) |
| [Key Vault](security/key-vault/README.md) | [key-vault](../examples/key-vault/README.md) |

A module alone is not a deployable root; use its example. Dependencies outside
the service, such as networks, DNS and identities, are managed externally. The
modules and their checks cover only parts of the guardrails; see the
[policy notes](../../policy-as-code/README.md).
