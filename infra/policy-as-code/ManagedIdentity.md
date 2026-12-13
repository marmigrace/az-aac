# Managed identity guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/security/managed-identity/README.md) writes
`azurerm_user_assigned_identity`, `azurerm_management_lock` and
`azurerm_federated_identity_credential` itself. The Checkov and OPA controls
match `azurerm_user_assigned_identity`.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 | Nothing. An identity has no network endpoint, so there is no setting to check. This is inferred and untested. | Anything on the host that uses the identity. |
| GR-002 | Nothing. The identity holds no data or key, and the module sets neither encryption nor TLS. | The target service's encryption and TLS. |
| GR-003 (`CKV_AAC_MI_003`) | Four required tags on the identity, each non-blank. | Approved values, sensitive content and other resources. Locks and federated credentials cannot carry tags. |

The standard line for the lock (MI-STD-014) has no control here. The module's
own tests and
[test_managed_identity_planned_identity.py](opa/tests/test_managed_identity_planned_identity.py)
check that the lock is planned, and the [11 December 2026 Azure test run](../tests/azure/managed-identity/evidence-2026-12-11.md)
verified `ScopeLocked` refusal and `CanNotDelete` readback in `eastus`.

## Not matched

`azapi_resource` identities and other templates or tools. A clean result for
those is not evidence of compliance. Both tools pass a plan that has no
identity, so confirm the identity is in the plan.

## Azure Policy limitations

The definition defaults to `Audit`, which does not prevent creation. The
property aliases were **not checked** against Microsoft's alias list, and the
definition has not been evaluated in Azure. Verify it before you assign it.

## Local checks

From the repository root, with Checkov and OPA installed:

```sh
python -m pytest -q infra/policy-as-code/checkov/managed-identity
opa test infra/policy-as-code/opa/managed-identity
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/managed-identity --fail-defined 'data.managedidentity.guardrails.deny[_]'
checkov -f plan.json --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/managed-identity/checks --check 'CKV_AAC_MI_*' --skip-download
```

It worked when the tests pass and both plan commands report no failure.

The `plan-pass.json` fixture comes from a mock-provider plan of the module, not
from Azure.
