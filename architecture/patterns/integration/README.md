# Integration patterns

Scope: messaging and application integration. No pattern is deployable yet.

| Pattern | Maturity |
| --- | --- |
| [Internal API Management gateway](apim-standard.md) | Guidance with a [Developer example](../../../infra/terraform/examples/api-management/README.md) for test use only |
| [Private event streaming with Event Hubs](private-event-hubs.md) | Guidance; Terraform module exists, not deployed |
| [Event distribution with Event Grid](event-grid-event-distribution.md) | Guidance only, no Terraform yet |
| [Standard brokered messaging with Azure Service Bus](servicebus-standard.md) | Guidance only, no Terraform yet |

The [Event Hubs module](../../../infra/terraform/modules/integration/event-hubs/README.md)
has mock-provider tests only; its control coverage is in the
[coverage register](../../standards/all-resources/coverage.yaml).
Assess [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document producer and consumer access, connectivity and delivery
assumptions. See the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [pattern index](../README.md).
