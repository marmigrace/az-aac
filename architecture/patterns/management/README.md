# Management patterns

Scope: monitoring and operational management. No pattern is deployable yet.

| Pattern | Maturity |
| --- | --- |
| [Central monitoring](central-monitoring.md) | Guidance only, no Terraform yet |
| [Private Log Analytics workspace](private-log-analytics-workspace.md) | Guidance only, no Terraform yet |

`infra/terraform/modules/management/monitor/` is a planned component path
that does not exist.
Assess [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document telemetry sources, retention, alert ownership and
operational dependencies. See the [pattern index](../README.md).
