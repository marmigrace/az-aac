# Containers patterns

Scope: container image registries, promotion and container hosting.

| Pattern | Maturity | Scope |
| --- | --- | --- |
| [Private Azure Container Registry golden component](private-acr.md) | Buildable; not verified end-to-end | Module and single-service root exist; connectivity and promotion are external dependencies |
| [Private Azure Kubernetes Service cluster baseline](private-aks.md) | Buildable. Terraform and partial policy controls exist. No Azure test has run | Base SKU, Standard tier cluster with system and user node pools, a documented deviation from AKS Automatic. Network, DNS, egress and registry are external dependencies |
| [Private HTTP service on Azure Container Apps](containerapps-standard.md) | Guidance with an [offline example](../../../infra/terraform/examples/container-apps/README.md) | Private endpoint, managed registry pull and HTTP probes |
| [Run a single Linux job from a private registry](containers-containerinstances-standard.md) | Guidance pending provider and registry decisions | Private Linux job with an external checkpoint |

The ACR
[module](../../../infra/terraform/modules/containers/container-registry/README.md)
and [single-service root](../../../infra/terraform/examples/container-registry/README.md)
exist, but controls are partial and Azure and end-to-end validation are
outstanding. ACR and networking work is partial and not yet verified end to end.
Check [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md)
and assess [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document image provenance, access and promotion dependencies.
See the [container registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
and [pattern index](../README.md).
