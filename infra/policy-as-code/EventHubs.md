# Event Hubs guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/integration/event-hubs/README.md) uses the
Azure Verified Module `Azure/avm-res-eventhub-namespace/azurerm` 0.2.0, which
creates `azurerm` resources. The controls match `azurerm_eventhub_namespace`
(including its inline `network_rulesets`), `azurerm_private_endpoint`,
`azurerm_eventhub_namespace_authorization_rule` and
`azurerm_eventhub_authorization_rule`.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_EH_001`) | Public network access is explicitly disabled on the namespace and in its network rules. The network rule default action is `Deny`. | Private endpoint existence and approval, private DNS, trusted-services bypass, IP and virtual network rules, routing, outbound paths and reachability. |
| GR-002 (`CKV_AAC_EH_002`) | Minimum TLS version is 1.2 or higher. Local (SAS) authentication is explicitly disabled. No shared access authorization rule is declared. | Encryption at rest, customer-managed keys, cipher suites, client TLS behaviour, role assignments and managed identity use by clients. |
| GR-003 (`CKV_AAC_EH_003`) | Four required tags on the namespace and on its private endpoint. | Approved values, sensitive content, other resources and cost allocation. |

Event hubs, consumer groups and management locks have no checked setting.

## Decisions

- **Shared access rules fail GR-002**, at namespace and event hub level. The
  module disables local authentication, so a rule it creates could not be used,
  but its keys would still be stored in Terraform state. A rule added to a
  namespace outside the plan could rely on local authentication that the
  controls cannot see. If an approved exception needs a rule, record it and
  suppress the finding for that resource only.
- **No separate network rule set resource is matched.** The module sets the
  rules inline on the namespace, and no standalone `azurerm` rule set resource
  is known. This was not confirmed against the provider schema.
- **Trusted-services bypass does not fail.** The module allows it with an
  approved exception. Review `trusted_service_access_enabled` yourself.

## Differences between the controls

- Both treat a private endpoint as an Event Hubs endpoint when its target
  subresource is `namespace` or unknown. Checkov also does this when no
  subresource is visible, because it cannot see which values are unknown.
- Service Bus and Relay private endpoints also use the subresource
  `namespace`, so GR-003 requires the same tags on them.
- Values that are unknown or absent fail, even where Azure's default is safe.
- `azapi` resources and templates written with other tools are not matched.
  This includes an `azapi` change to a namespace or its network rules.
- OPA reads Terraform show plan JSON. An empty or malformed plan produces no
  denials, so confirm that the expected namespace is in the plan.

## Azure Policy

| Definition | Source for the fields |
| --- | --- |
| `GR-001-event-hubs-network.json` | The two `publicNetworkAccess` aliases used by the Microsoft built-in [public access policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Event%20Hub/AuditPublicNetworkAccess.json). The `networkRuleSets/defaultAction` alias was **not** found in a built-in and is not verified. |
| `GR-002-event-hubs-tls.json` | The built-ins for [minimum TLS](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Network/EventHub-TLS_Audit.json) (preview), [local authentication](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Event%20Hub/DisableLocalAuth_AuditDeny.json) and [namespace authorization rules](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Event%20Hub/AuditNamespaceAccessRules_Audit.json). The event hub rule condition uses the resource type only. |
| `GR-003-event-hubs-tags.json` | Tag fields, and the private endpoint `groupIds` alias used by the built-in [private DNS policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Event%20Hub/PrivateDNSZone_DINE.json). |

No definition has been created or evaluated in Azure. Not verified:

- that Azure accepts each definition, in particular the `defaultAction` alias;
- that compliance scans list existing network rule sets and authorization
  rules;
- the effect of `Deny` on a Terraform apply, including requests that omit a
  property for which Azure has a safe default.

Start with `Audit`. GR-002 excludes `RootManageSharedAccessKey`, which Azure
creates on each namespace; disabling local authentication is the control for
it. GR-003 does not cover manual private endpoint connections and does not
reject whitespace-only values.

## Test fixtures and local checks

All Event Hubs plan fixtures are synthetic. They follow the resource shapes in
the module source, not a real plan, because an `azurerm` plan needs an Azure
sign-in. Run these controls against a real plan before relying on them.

```sh
opa test infra/policy-as-code/opa/event-hubs -v
python -m pytest -q infra/policy-as-code/checkov/event-hubs
checkov -f <plan.json> --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/event-hubs/checks --check CKV_AAC_EH_001,CKV_AAC_EH_002,CKV_AAC_EH_003 --skip-download
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/event-hubs --fail-defined 'data.eventhubs.guardrails.deny[_]'
```

The pytest plan tests for OPA are skipped unless `opa` is on `PATH` or `OPA`
names it. Protect plan files and plan JSON as sensitive.
