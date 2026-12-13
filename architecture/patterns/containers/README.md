# Containers patterns

Choose where to publish an image, then decide how to run it and recover the workload.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Container Apps](containerapps-standard.md) | Run a private HTTP service with a managed registry pull. Test probes and revision rollback. | [Example](../../../infra/terraform/examples/container-apps/README.md) | [Runbook](../../runbooks/container-apps.md) |
| [Container Instances](containers-containerinstances-standard.md) | Run a private Linux job. Keep the restart checkpoint outside the container group. | [Example](../../../infra/terraform/examples/container-instances/README.md) | [Runbook](../../runbooks/container-instances-operations.md) |
| [GitHub Container Registry](ghcr-standard.md) | Publish a private tooling image. Check package permissions and prove the intended runner can pull it. | Design only | [Runbook](../../runbooks/github-container-registry-operations.md) |
| [Container Registry](private-acr.md) | Create a private registry. Verify network access, promotion controls and the image digest separately. | [Example](../../../infra/terraform/examples/container-registry/README.md) | [Runbook](../../runbooks/acr.md) |
| [Kubernetes Service](private-aks.md) | Use a private Standard tier cluster with system and user pools. Review the departure from AKS Automatic. | [Example](../../../infra/terraform/examples/kubernetes-service/README.md) | [Runbook](../../runbooks/aks.md) |

Read the [registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md) and [image promotion decision](../../standards/decisions/0002-immutable-container-promotion-acr.md). Check the source digest and target permissions before promotion.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md),
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md) and
[change and deployment integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md).
The standalone [ACR](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md)
and [AKS](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-11.md)
kits passed Azure component tests on 11 December 2026, and the
[AKS diagnostics test](../../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md)
proved admin audit log delivery on 12 December 2026 (the
[ACR diagnostics exercise](../../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md)
stopped before login). Check the [pattern index](../README.md) for maturity and
the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
