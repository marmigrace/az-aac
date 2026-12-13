# Service Bus guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned, and none has been tested in
Azure.

The [module](../terraform/modules/integration/service-bus/README.md) uses the
Azure Verified Module `Azure/avm-res-servicebus-namespace/azurerm` 0.5.0, which
creates `azurerm` resources. The controls match `azurerm_servicebus_namespace`
(including its inline `network_rule_set`), `azurerm_private_endpoint`,
`azurerm_servicebus_namespace_authorization_rule`,
`azurerm_servicebus_queue_authorization_rule` and
`azurerm_servicebus_topic_authorization_rule`.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_SB_001`) | Public network access is explicitly disabled on the namespace and in its network rule set. While it is not, OPA also requires the default action `Deny`. | Private endpoint existence and approval, private DNS, trusted-services bypass, IP and virtual network rules, routing, outbound paths and reachability. |
| GR-002 (`CKV_AAC_SB_002`) | Minimum TLS version is 1.2 or higher. Local (shared access signature) authentication is explicitly disabled. No shared access authorization rule is declared at namespace, queue or topic level. | Encryption at rest, customer-managed keys, cipher suites, client TLS behaviour, role assignments and managed identity use by clients. |
| GR-003 (`CKV_AAC_SB_003`) | Four required tags on the namespace and on its private endpoint. | Approved values, sensitive content, other resources and cost allocation. |
| GR-004 (`CKV_AAC_SB_004`) | Local authentication is disabled on the namespace. Count the flag once alongside GR-002. | Effective client permissions and key rejection. |

Queues, topics and subscriptions have no checked setting.

## Production lock check

The Open Policy Agent rule `SB_STD_010.rego` checks SB-STD-010 for each planned AzureRM namespace.
Use the production baseline for every namespace in the input. Environment tags cannot authorise an exception.
A missing lock, an unresolved scope or a scope that differs from the namespace ID blocks the check.
New namespace IDs can be unknown at plan time. Record the block and require resolved evidence before claiming protection.
No exception is inferred from a null Terraform input. Empty plans, external locks and AzAPI resources provide no proof.
This rule runs when evaluating the Service Bus policy directory. The saved plan harness does not select this service.

## Gaps to know about

- The Azure Policy definitions use the aliases
  `Microsoft.ServiceBus/namespaces/publicNetworkAccess`,
  `Microsoft.ServiceBus/namespaces/networkRuleSets/publicNetworkAccess`,
  `Microsoft.ServiceBus/namespaces/minimumTlsVersion` and
  `Microsoft.ServiceBus/namespaces/disableLocalAuth`. They follow the Event Hubs
  definitions. No one has checked in Azure that each alias exists, so treat them
  as unverified until a person lists the aliases with `az provider
  show --namespace Microsoft.ServiceBus --expand "resourceTypes/aliases"`.
- No control checks the network rule default action while public network access
  is off. SB-STD-002 requires `Deny` when an approved GR-001 exception opens a
  public path. OPA reports a separate denial when the default action is not
  `Deny`. Checkov and Azure Policy flag the open path whatever the default
  action. If you skip or exempt either, check the default action yourself.
- SB-STD-001, 005, 007, 008, 009 and 012 have no policy control (SB-STD-010 is
  covered by `SB_STD_010.rego` above). The module
  tests are their only proof, and they use mock providers. No test reads Azure.
  A plan that replaces or deletes a namespace, queue, topic or subscription is
  not rejected by any control.
- The Checkov and OPA tests use hand-built plans shaped like the module's plan,
  not a saved plan from Terraform.
