# Key Vault guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/security/key-vault/README.md) uses the Azure
Verified Module `Azure/avm-res-keyvault-vault/azurerm` 0.13.2, which creates
`azapi_resource` vaults and private endpoints. The Checkov and OPA controls
match `azapi_resource` by the Azure type inside it.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_KV_001`) | Public network access is explicitly `Disabled` on the vault. A resource whose type is not known is failed. | Private endpoint existence and approval, private DNS, firewall rules, routing and reachability. |
| GR-002 | Nothing. | Encryption at rest and TLS. The module sets neither, and the standard has no requirement for either. |
| GR-003 (`CKV_AAC_KV_003`) | Four required tags on the vault and on its private endpoint. | Approved values, sensitive content and other resources. |

## Requirement controls

These OPA controls trace to a requirement, not to a guardrail. They have no
Checkov check or Azure Policy definition.

| Control | Requirement | Denies a planned vault when | Exception |
| --- | --- | --- | --- |
| `KV_STD_003.rego` | KV-STD-003 | The firewall bypass is not `None` | The standard allows an approved one. No route is built |
| `KV_STD_004.rego` | KV-STD-004 | Azure role-based access control is not on | None |
| `KV_STD_005.rego` | KV-STD-005 | Purge protection is not on | The standard excepts a throwaway test vault. No route is built, so that plan is denied |

## Not matched

`azurerm_key_vault`, `azapi_update_resource`, `azapi_resource_action` and other
templates or tools. A clean result for those is not evidence of compliance.
Both tools pass a plan that has no vault, so confirm the vault is in the plan.

## Azure Policy limitations

Both definitions default to `Audit`, which does not prevent creation. The
property aliases were **not checked** against Microsoft's alias list, and
neither definition has been evaluated in Azure. Verify them before you assign
either one.

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m pytest -q infra/policy-as-code/checkov/key-vault
opa test infra/policy-as-code/opa/key-vault
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/key-vault --fail-defined 'data.keyvault.guardrails.deny[_]'
checkov -f plan.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/key-vault/checks --check 'CKV_AAC_KV_*' --skip-download
```

It worked when the tests pass and both plan commands report no failure.

The `plan-pass.json` fixture comes from a mock-provider plan of the module, not
from Azure.
