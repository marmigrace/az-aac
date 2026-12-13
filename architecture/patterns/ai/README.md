# AI patterns

Choose how to process documents, retrieve content or govern access to a deployed model.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Microsoft Foundry](foundry-standard.md) | Prepare a private account and project. Approve model access, deployment and budgets separately. | [Example](../../../infra/terraform/examples/microsoft-foundry/README.md) | [Runbook](../../runbooks/microsoft-foundry.md) |
| [AI gateway](gateway-standard.md) | Apply a policy to an isolated API with one operation. Test inherited controls and log redaction. | [Example](../../../infra/terraform/examples/ai-gateway/README.md) | [Runbook](../../runbooks/ai-gateway.md) |
| [AI Search](search-standard.md) | Build a private service. Supply grants and demonstrate an index rebuild from trusted records. | [Example](../../../infra/terraform/examples/ai-search/README.md) | [Runbook](../../runbooks/ai-search.md) |
| [Document Intelligence](services-standard.md) | Use a restricted account. Supply private access and verify extraction with approved sample documents. | [Example](../../../infra/terraform/examples/ai-services/README.md) | [Runbook](../../runbooks/ai-services-operations.md) |

For the original Foundry, Search and gateway examples, review the [deployment handover](../../../docs/architecture/connectivity-desktop-ai/claude-handover.md).

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
