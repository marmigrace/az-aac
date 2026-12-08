# Management patterns

Scope: monitoring and operational management. No pattern is deployable yet.

| Pattern | Maturity |
| --- | --- |
| [Central monitoring](central-monitoring.md) | Guidance only, no Terraform yet |

The [domain register](../../capabilities/azure-domain-register.yaml) lists
`infra/terraform/modules/management/monitor/` as a planned component path.
Assess [GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document telemetry sources, retention, alert ownership and
operational dependencies. See the [pattern index](../README.md).
