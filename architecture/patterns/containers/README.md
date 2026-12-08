# Containers patterns

Scope: container image registry and promotion capabilities.

| Pattern | Maturity | Scope |
| --- | --- | --- |
| [Private Azure Container Registry golden component](private-acr.md) | Buildable; not verified end-to-end | Module and single-service root exist; connectivity and promotion are external dependencies |
| [Private Azure Kubernetes Service cluster baseline](private-aks.md) | Guidance; Terraform module and root exist; see the [coverage register](../../guardrails/coverage.yaml) | Base SKU, Standard tier cluster with system and user node pools, a documented deviation from AKS Automatic; network, DNS, egress and registry are external dependencies |

The [domain register](../../capabilities/azure-domain-register.yaml) records
that the ACR component path exists; the
[module](../../../infra/terraform/modules/containers/container-registry/README.md)
and [single-service root](../../../infra/terraform/examples/container-registry/README.md)
exist, but controls are partial and Azure and end-to-end validation are
outstanding. ACR and networking work is partial and not yet verified end to end.
Check [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md)
and assess [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document image provenance, access and promotion dependencies.
See the [container registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
and [pattern index](../README.md).
