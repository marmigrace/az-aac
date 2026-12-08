# Integration patterns

Scope: messaging and application integration. No pattern is deployable yet.

| Pattern | Maturity |
| --- | --- |
| [Private event streaming with Event Hubs](private-event-hubs.md) | Guidance only, no Terraform yet |
| [Event distribution with Event Grid](event-grid-event-distribution.md) | Guidance only, no Terraform yet |

The [domain register](../../capabilities/azure-domain-register.yaml) lists
`infra/terraform/modules/integration/event-hubs/` as a planned component path.
Assess [GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document producer and consumer access, connectivity and delivery
assumptions. See the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [pattern index](../README.md).
