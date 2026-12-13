# Integration patterns

Choose the interface and delivery contract before granting clients access.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [API Center](apicenter-standard.md) | Prepare an inventory service. Review the tier and access before registering a sanitised definition. | [Example](../../../infra/terraform/examples/api-center/README.md) | [Runbook](../../runbooks/api-center-operations.md) |
| [API Management](apim-standard.md) | Use an internal Developer gateway for testing. Review the production tier separately. | [Example](../../../infra/terraform/examples/api-management/README.md) | [Runbook](../../runbooks/api-management.md) |
| [Application communication](appcommunication-standard.md) | Reconnect SignalR clients while keeping the durable record outside the connection. | Design only | [Runbook](../../runbooks/application-communication-operations.md) |
| [App Configuration](appconfiguration-standard.md) | Prepare a private store. Protect released settings and test a selector rollback. | [Example](../../../infra/terraform/examples/app-configuration/README.md) | [Runbook](../../runbooks/app-configuration-operations.md) |
| [Event Grid](event-grid-event-distribution.md) | Create a namespace and topic. Supply the private path, queue subscription and consumer separately. | [Example](../../../infra/terraform/examples/event-grid/README.md) | [Runbook](../../runbooks/event-grid-operations.md) |
| [Power Platform](powerplatform-standard.md) | Restrict a business connector to one approved backend and test unauthorised calls. | Design only | [Runbook](../../runbooks/power-platform-operations.md) |
| [Event Hubs](private-event-hubs.md) | Stream events privately. Verify checkpoints, retention and consumer restart. | [Example](../../../infra/terraform/examples/event-hubs/README.md) | [Runbook](../../runbooks/event-hubs.md) |
| [Service Bus](servicebus-standard.md) | Use a Premium messaging namespace. Test stalled queues and safe redelivery. | [Example](../../../infra/terraform/examples/service-bus/README.md) | [Runbook](../../runbooks/service-bus-operations.md) |
| [Workflow and data movement](workflow-standard.md) | Trace one durable Logic Apps workflow across a backend call and check retry safety. | Design only | [Runbook](../../runbooks/workflow-data-movement-operations.md) |

Compare the [integration](../../tech-select-guide/technology-selection-guide-integration.md) and [application communication](../../tech-select-guide/technology-selection-guide-app-communication.md) guides. Test duplicate delivery, retries and refusal of unauthorised calls.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md),
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md) and
[identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md).
The standalone [Event Hubs](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md)
kit passed an Azure component test on 11 December 2026 (the
[diagnostics exercise](../../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md)
on 12 December was blocked before private client traffic). Check the
[pattern index](../README.md) for maturity and the
[coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
