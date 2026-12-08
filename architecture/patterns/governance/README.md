# Governance patterns

Scope: policy assignment and resource governance. No patterns are documented
or deployable here yet.

Candidate components in the [domain register](../../capabilities/azure-domain-register.yaml)
are the planned `infra/terraform/modules/governance/policy-guardrails/` and
`infra/terraform/modules/governance/cost-management-export/` paths. Assess
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document assignment scope, ownership, exceptions and cost
allocation dependencies without assuming that policy controls exist. See the
[pattern index](../README.md).
