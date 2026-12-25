# Log Analytics guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/management/log-analytics-workspace/README.md)
uses the Azure Verified Module `Azure/avm-res-operationalinsights-workspace/azurerm`
0.7.0, which creates the workspace and its lock as `azapi_resource`. The Checkov
and OPA controls match `azapi_resource` by the Azure type inside it.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_LAW_001`) | Public network access for query and for ingestion are both explicitly `Disabled` on the workspace. A resource whose type is not known is failed. | Private link scope, private endpoint and its approval, private DNS, routing, reachability, and logs that diagnostic settings send over the Microsoft channel. |
| GR-002 | Nothing. | Encryption at rest and TLS. The module sets neither, and the standard has no requirement for either. |
| GR-003 (`CKV_AAC_LAW_003`) | Four required tags on the workspace, non-blank. | Approved values, sensitive content and other resources, such as the optional Application Insights component. |
| GR-007 (`CKV_AAC_LAW_007`) | Workspace default retention between 30 and 730 whole days for LAW-STD-017. | The approved value, table overrides, event delivery and alerts. |

## Requirement controls

These controls trace to a requirement, not to a guardrail.

| Control | Requirement | Where | Denies or audits when |
| --- | --- | --- | --- |
| `opa/log-analytics/LAW_STD_016.rego` | LAW-STD-016 | OPA, on a plan | A planned workspace has no `CanNotDelete` lock in the same module. A ReadOnly lock does not count. |
| `azure-policy-requirements/log-analytics/LAW-STD-016-log-analytics-lock.json` | LAW-STD-016 | Azure Policy | A workspace has no `CanNotDelete` lock. A lock on the resource group is not matched. |

There is no Checkov check for the lock, because a Checkov check sees one resource
at a time and the lock is a separate resource. The lock definition sits outside
`azure-policy/` because `scripts/check_guardrail_coverage.py` allows only
guardrail definitions there.

## Not matched

`azurerm_log_analytics_workspace`, `azapi_update_resource`,
`azapi_resource_action` and other templates or tools. The OPA lock control does
not match a lock created outside the workspace's module. A clean result for any
of these is not evidence of compliance. Both tools pass a plan that has no
workspace, so confirm the workspace is in the plan.

## Azure Policy limitations

All four definitions default to audit. They never deny. On 25 December 2026 Azure's
own alias list (`az provider show --expand resourceTypes/aliases`) held every
property alias the four definitions use: `retentionInDays`,
`publicNetworkAccessForQuery`, `publicNetworkAccessForIngestion` and
`Microsoft.Authorization/locks/level`. No definition has been evaluated in an
assignment, so a listed alias proves the name, not the audit result. Each
definition keeps `aliasStatus: unverified` in its metadata until one is assigned
in audit mode and its compliance result is read.

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m pytest -q infra/policy-as-code/checkov/log-analytics
opa test infra/policy-as-code/opa/log-analytics
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/log-analytics --fail-defined 'data.loganalytics.guardrails.deny[_]'
checkov -f plan.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/log-analytics/checks --check 'CKV_AAC_LAW_*' --skip-download
```

It worked when the tests pass and both plan commands report no failure.

The `plan-pass.json` fixture comes from a mock-provider plan of the module, not
from Azure. `plan-fail.json` is the same plan with public access on, a blank
owner tag and the lock left out.
