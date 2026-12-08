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

Event hubs and consumer groups have no checked setting.

## Requirement controls

These two OPA controls trace to a requirement in the standard, not to a guardrail, so they are not in the guardrail coverage register. Each Checkov
check, OPA rule and Azure Policy definition above names its requirement IDs in a
comment or in `metadata.requirementIds`.

| Control | Requirement | Checked | Not checked |
| --- | --- | --- | --- |
| `EH_STD_009.rego` | EH-STD-009 | Each planned namespace has a `CanNotDelete` management lock in the same module, or a lock whose known scope is the namespace ID. | Which resource a lock in the same module points at when the plan cannot tell. Locks made outside Terraform. The module tests cannot read the lock, so `opa/tests/test_event_hubs_lock_plan.py` proves this control on a hand-built plan shaped like the module's plan. |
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
