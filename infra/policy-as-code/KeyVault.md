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
| GR-005 (`CKV_AAC_KV_005`) | Azure role-based access control is enabled on the vault. | Effective grants, inheritance and elevation. |
| GR-006 (`CKV_AAC_KV_006`) | Purge protection is enabled on the vault. | Key rotation, expiry, recovery and access to secrets. |

## Requirement controls

Keep the existing requirement checks active. Count the flags for KV-STD-004 and KV-STD-005 once alongside GR-005 and GR-006.
KV-STD-003 still has only an OPA check.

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

GR-001 and GR-003 default to `Audit`. GR-005 and GR-006 only audit.
Azure [evaluated all four](../tests/azure/evidence-2026-12-25-policy.md) with the
`Audit` effect. `Deny` was not tested. Try the definitions in an authorised lab before assigning them.

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m pytest -q infra/policy-as-code/checkov/key-vault infra/policy-as-code/checkov/tests/test_identity_guardrails.py
opa test infra/policy-as-code/opa/key-vault
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/key-vault --fail-defined 'data.keyvault.guardrails.deny[_]'
checkov -f plan.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/key-vault/checks --check 'CKV_AAC_KV_*' --skip-download
```

Confirm each expected vault appears in the plan and each check runs. Stop on missing checks, unknown values or failures.

The `plan-pass.json` fixture comes from a mock-provider plan of the module, not
from Azure.
