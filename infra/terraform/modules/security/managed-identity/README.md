# Managed identity module

Creates one user-assigned managed identity, a `CanNotDelete` lock on it, and any
federated credentials you ask for. It creates no role assignment, host, alert or
secret. It uses `azurerm` only and no
[Azure Verified Module](https://registry.terraform.io/modules/Azure/avm-res-managedidentity-userassignedidentity/azurerm/0.6.0)
(see [Why not the Azure Verified Module](#why-not-the-azure-verified-module)).

## Changes that lose data

Read this before you plan a change to an existing identity.

- **Changing `name`, `resource_group_name` or `location` replaces the identity.**
  The new identity has a new principal ID. It gets none of the old role
  assignments or federated credentials back, and every workload that signs in as
  the old one stops working. This is inferred and not tested. Azure does not
  move an identity to another resource group.
- **Deleting an identity cannot be undone.** Role assignments stay behind and
  show as "Identity not found". The service principal is soft deleted for 30
  days and cannot be restored.
- **Changing an issuer or subject, or removing a credential, stops the workload
  that used it** from signing in as the identity. This is inferred and not tested.
- **Setting `lock` to `null`, then destroying, deletes the identity.** Remove
  the lock through a reviewed plan first. If one apply removes the lock and the
  identity together, Azure can take a short time to stop enforcing a lock it has
  just lost. If the destroy fails with `ScopeLocked`, apply the change that
  removes the lock, wait, then destroy.
- **Removing or reordering a credential replaces every credential after it, and
  the workloads on them cannot sign in meanwhile.** Append new credentials only.
  Remove from the end.
- Stop and ask for approval if a plan replaces or destroys the identity.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azurerm_user_assigned_identity` | `Microsoft.ManagedIdentity/userAssignedIdentities` | Yes | Always |
| `azurerm_federated_identity_credential` | `Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials` | No tags | One for each `federated_credentials` entry, at most 20 |
| `azurerm_management_lock` | `Microsoft.Authorization/locks` | No tags | Unless `lock = null` |

Policy checks match `azurerm_user_assigned_identity`. Provider installed:
`hashicorp/azurerm`.

The credentials are 20 resources named `slot_01` to `slot_20`. Position N
exists only when your list holds at least N entries. Each depends on the one
before it, so Terraform sends the writes one after another. Azure can refuse
writes made at the same time with HTTP 409 (MI-STD-018). Two chained credentials
succeeded without HTTP 409 in the [11 December 2026 Azure test run](../../../../tests/azure/managed-identity/evidence-2026-12-11.md),
while larger batches remain untested. The lock depends on the last slot, so it is made after
every credential. On a full destroy only, it is removed before them. Removing
one credential while the lock is on is refused with `ScopeLocked`, because the
lock is on the parent identity. Azure still allowed a new credential to be
created under the lock. Both were read from Azure on 15 December 2026
([evidence](../../../../tests/azure/managed-identity/evidence-2026-12-15.md)).
Lift the lock before you remove a credential, and restore it after.

## Inputs and outputs

**You supply:** `name`, `resource_group_name` (an existing group), `location` and
`tags`. There is no default region. The tags must hold non-blank `cost_centre`,
`owner`, `environment` and `data_classification` values (GR-003, MI-STD-019).

**Name:** 3 to 128 letters, numbers, hyphens and underscores, starting with a
letter or number (MI-STD-017). **An identity assigned to a virtual machine or
scale set is limited to 24 characters.** The module cannot see the host, so it
does not check that. Shorten the name for those hosts.

**Optional:**

| Input | Default | Notes |
| --- | --- | --- |
| `federated_credentials` | None | A list. Each has `name` (3 to 120 characters, cannot change), `issuer` and `subject`. At most 20. No `*` in a subject. Names are unique, and so is each issuer and subject pair. Issuer and subject are each at most 600 characters. The audience is fixed to `api://AzureADTokenExchange` for the public cloud. Sovereign clouds are unverified |
| `lock` | `CanNotDelete` | `null` removes it, for a throwaway test identity only. The lock is named `lock-<identity name>` unless you set `name`. Only `CanNotDelete` is accepted |

**Outputs:**

| Output | Use |
| --- | --- |
| `id` | The resource ID. Pass it to the host that uses the identity |
| `principal_id` | Role assignments name it. Keep it in a record outside the identity |
| `client_id` | A workload gives it when it asks for a token as this identity |
| `tenant_id` | The Microsoft Entra tenant |
| `name` | The identity name |

Role assignments are your input and this module makes none (MI-STD-002).
In one Azure CLI run in East US the lock refused a federated credential delete. The Terraform path was not tested (see the credential section above).

## Why not the Azure Verified Module

The module `avm-res-managedidentity-userassignedidentity` 0.6.0 creates the same
`azurerm` resources, so a policy check on `azurerm_user_assigned_identity` would
match either. This module does not call it, for three reasons.

- It creates every federated credential in one `for_each`. Terraform cannot
  chain the instances of one resource, so the writes go out together and Azure
  can refuse them with HTTP 409. This module chains them.
- It takes the audience as an input. This module fixes it.
- It can create role assignments. This module creates none.

## How each requirement is tested

Both proofs use mock providers and make no Azure call. The mock provider in
`tests/baseline.tftest.hcl` returns fixed values. A plan run reads what the
module sends to the provider. An apply run proves only how the module maps
outputs. The order in which Terraform creates resources, and the planned values
as a set, are proven in
[test_managed_identity_planned_identity.py](../../../../policy-as-code/opa/tests/test_managed_identity_planned_identity.py).

| Requirement | Run in `tests/baseline.tftest.hcl` | Test on the plan |
| --- | --- | --- |
| MI-STD-005 | `MI_STD_005_*` | `test_mi_std_005_*` |
| MI-STD-002 | None | `test_mi_std_002_module_creates_no_role_assignment` (plan test only. It proves the module creates no role assignment resource) |
| MI-STD-004 | None | None. No test checks it, and the module has no resource that makes a secret |
| MI-STD-006 | `MI_STD_006_*`, `MI_STD_005_subject_of_601_characters_rejected` | None. The module rejects a wildcard, a blank subject and a subject over 600 characters. Nothing checks that a subject names one workload |
| MI-STD-014 | `MI_STD_014_*` | `test_mi_std_014_*` |
| MI-STD-017 | `MI_STD_017_*` | None |
| MI-STD-018 | None | `test_mi_std_018_*` (the credential order) |
| MI-STD-019 | `MI_STD_019_*` | `test_mi_std_019_*` |

Run the module tests, then the plan tests, from the repository root:

```sh
terraform -chdir=infra/terraform/modules/security/managed-identity init -backend=false
terraform -chdir=infra/terraform/modules/security/managed-identity test
python -m pytest -q infra/policy-as-code/opa/tests/test_managed_identity_planned_identity.py
```

It worked when every run passes and pytest reports no skip. A skip proves
nothing. Do not commit the `.terraform.lock.hcl` file that `init` creates here.
Only the example root keeps one.

Lines the module does not set are MI-STD-001, 003, 007 to 013, 015 and 016. The
[pattern](../../../../../architecture/patterns/security/user-assigned-managed-identity.md)
and the [runbook](../../../../../architecture/runbooks/managed-identity.md) say
who does them. The module creates no secret, certificate or key, which is only
part of MI-STD-004. The module has no test for it.

The [11 December 2026 Azure test run](../../../../tests/azure/managed-identity/evidence-2026-12-11.md)
passed in `eastus`. The
[policy checks](../../../../policy-as-code/ManagedIdentity.md) are partial.
