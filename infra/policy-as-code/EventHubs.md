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
| GR-001 (`CKV_AAC_EH_001`) | Public network access is explicitly disabled on the namespace and in its network rules. [While it is not, OPA also requires the default action `Deny`](#default-action). | Private endpoint existence and approval, private DNS, trusted-services bypass, IP and virtual network rules, routing, outbound paths and reachability. |
| GR-002 (`CKV_AAC_EH_002`) | Minimum TLS version is 1.2 or higher. Local (SAS) authentication is explicitly disabled. No shared access authorization rule is declared. | Encryption at rest, customer-managed keys, cipher suites, client TLS behaviour, role assignments and managed identity use by clients. |
| GR-003 (`CKV_AAC_EH_003`) | Four required tags on the namespace and on its private endpoint. | Approved values, sensitive content, other resources and cost allocation. |
| GR-004 (`CKV_AAC_EH_004`) | Local authentication is disabled on the namespace. Count the flag once alongside GR-002. | Effective client permissions and key rejection. |

Event hubs and consumer groups have no checked setting.

## Default action

While public network access is off, no control checks the network rule default
action. [Microsoft says](https://learn.microsoft.com/azure/event-hubs/event-hubs-ip-filtering)
`Deny` has no effect without an IP or virtual network rule, and one test
deployment read back `Allow`.

EH-STD-001 requires `Deny` when an approved GR-001 exception opens a public path:

| Control | What it does on an open public path |
| --- | --- |
| OPA | Reports a separate denial when the default action is not `Deny`. |
| Checkov | Fails on the open path whatever the default action. |
| Azure Policy | Flags the open path whatever the default action. |

No control has a recorded-exception route for GR-001. If you skip or exempt the
Checkov check or the Azure Policy definition, check the default action yourself.
It worked when the network rule set reads back `Deny`.

## Requirement controls

These two OPA controls trace to a requirement in the standard, not to a guardrail, so they are not in the guardrail coverage register. Each Checkov
check, OPA rule and Azure Policy definition above names its requirement IDs in a
comment or in `metadata.requirementIds`.

| Control | Requirement | Checked | Not checked |
| --- | --- | --- | --- |
| `EH_STD_009.rego` | EH-STD-009 | A known namespace ID must match the known scope of a CanNotDelete lock. On a creation plan, where both are unknown, the lock's configured `scope` in the same module must reference that namespace's `id` and no other resource or variable. The check reads references only, so it cannot tell a bare `ns.id` from a template string, a conditional with a literal fallback, or a function such as `lower(ns.id)` that uses it. Review the module's lock `scope` expression by hand. | External locks, AzAPI resources and empty target sets provide no proof. Recheck a resolved plan. The tests use synthetic input. |
| `EH_STD_011.rego` | EH-STD-011 | The plan does not delete or replace `azurerm_eventhub_namespace` or `azurerm_eventhub`. | Consumer groups, and removals made outside Terraform. |

To allow an approved removal, pass a data file. Each entry gives the exact
address, who approved it (`approved_by`) and the change record (`change`). An
entry missing any of the three, or with a blank value, approves nothing. Keep the
file with the change record, outside this repository. A test fails if any JSON or
YAML under `infra/policy-as-code` defines `eventhubs_approved_removals`. Delete
the entry after the change:

```json
{"eventhubs_approved_removals": [{
  "address": "module.eh.module.namespace.azurerm_eventhub_namespace.this[0]",
  "approved_by": "<approver role or name>",
  "change": "<change record reference>"}]}
```

```sh
opa eval --input plan.json --data infra/policy-as-code/opa --data approved.json \
  --fail-defined 'data[_].guardrails.deny[_]'
```

It worked when the denial for that address no longer appears. There is no
Checkov check for either control: a Checkov resource check sees one resource and
cannot see the lock beside it, and Checkov does not read resources that the plan
deletes. There is no Azure Policy definition for either; the data loss control
applies only to a plan.
