# Azure Container Registry

This single-service module creates one Premium ACR using `azurerm` 4.x.
It fixes public access, local admin, anonymous pull and trusted-services
network bypass to disabled. It creates no identities, role assignments,
network resources, diagnostic settings, policies, or other modules.

## Fixed settings to check

| Setting | Value | Basis |
| --- | --- | --- |
| SKU | Premium | [Private endpoints need Premium](https://learn.microsoft.com/azure/container-registry/container-registry-private-link) |
| Public network access | Off | Differs from the Azure default; follows Microsoft guidance to restrict access |
| Local admin, anonymous pull | Off | Same as the Azure default |
| Trusted services bypass | None | Differs from the Azure default; see the effect on image import below |

## Deleting or replacing the registry

**Deleting the registry deletes its images.** Changing `name`, `location` or
`resource_group_name` replaces it.

The module sets `prevent_destroy`, so Terraform rejects a plan that destroys or
replaces the registry. The trade-off:

- `terraform destroy` fails for this registry, including throwaway test
  registries. To delete it on purpose, export the images you need, remove the
  `prevent_destroy` line in a reviewed change, then plan again.
- It does not apply if you remove the module block from your configuration:
  Terraform then plans to destroy the registry. It also does not stop deletion
  in the portal, CLI or API.

Add a `CanNotDelete`
[management lock](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)
on the registry. This module has no lock input, so create the lock separately.
[Image locks do not replace it](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock).

### Zone redundancy

The module ignores changes to `zone_redundancy_enabled`. Microsoft states that
[zone redundancy is on by default](https://learn.microsoft.com/azure/container-registry/zone-redundancy)
in supported regions, although the API might still show `Disabled` while the
display is updated. In AzureRM 4.81.0 the argument defaults to `false` and a
change forces replacement, so without this a later `Enabled` reading would
plan to replace the registry. The trade-off: Terraform neither reports nor
changes this setting after creation. Check it in Azure if you need evidence.
The `zone_redundancy_enabled` replacement edge case is inferred from provider
source and has not been exercised in Azure (the module's
[11 December 2026 Azure test run](../../../../tests/azure/container-registry/evidence-2026-12-11.md)
verified initial provisioning, readback and drift detection).

## Interface

| Input | Type | Meaning |
| --- | --- | --- |
| `name` | string | Globally unique, 5–50 alphanumeric characters. |
| `resource_group_name` | string | Existing resource group. |
| `location` | string | Supported Azure region. |
| `tags` | map(string) | Exact GR-003 keys with non-blank values; additional tags allowed. |

All inputs are required. Outputs are `id`, `name`, and `login_server`.
The ID is an input to separately managed private endpoint and authorisation
configurations. The module validates presence, not approved tag values.

## Prerequisites and operations

See the [single-service root](../../../examples/container-registry/README.md)
for provider, state, and execution guidance. Provision an approved private
endpoint targeting the registry externally after the registry exists, together
with private DNS, network routes and access to both login and data endpoints.
Configure and test resolution and connectivity from each intended build and
runtime network. A disabled public endpoint alone does not provide access.
Manage network rules, private endpoint approval, DNS links, ingress and egress
outside this module. Plan how the dependent endpoint receives the registry ID.
No cross-domain module composition is performed here.

Use managed identities where supported, with separately managed least-privilege
registry roles appropriate to the registry authorisation mode. Disabling the
admin account does not itself configure identity, roles, tokens, or prevent all
other local authentication methods. Confirm trusted clients and operating
access before use.

The default `None` trusted-services bypass is deliberate. Microsoft states
that network-restricted source and/or destination registries must allow
trusted services for ACR import; therefore ACR-to-ACR import involving this
restricted registry will fail under this baseline. Any change to that fixed
setting requires an authorised security assessment of the network bypass,
or use an approved alternative promotion path. Do not assume trusted-service
bypass is equivalent to private-only traffic.

Follow [ADR-0002](../../../../../architecture/standards/decisions/0002-immutable-container-promotion-acr.md):
record and verify promoted digests, deploy by digest, and explicitly manage
image locks, retention and recovery. No registry setting here makes images
immutable or proves provenance.

ACR supports HTTPS and service encryption at rest, but this module does not
configure or validate a minimum TLS version, ciphers, client paths or data
encryption compliance. Verify current service behaviour and obligations.
Customer-managed keys are not configured; assess the workload requirement and
key lifecycle before creation (Microsoft documents that CMK encryption must
be enabled when the registry is created). This is not a complete GR-001,
GR-002, or GR-003 implementation: see the [ACR policy notes](../../../../policy-as-code/ACR.md).

## How each requirement is tested

Test runs in `tests/baseline.tftest.hcl` are named for the requirement they
prove (`ACR_STD_004_admin_account_off` for ACR-STD-004). Each run reads the
planned registry, or expects the input to be rejected. The mock provider makes
no Azure calls.

| Requirement | What the test reads |
| --- | --- |
| ACR-STD-001 | `sku` is `Premium` |
| ACR-STD-003 | `public_network_access_enabled` is `false` |
| ACR-STD-004 | `admin_enabled` is `false` |
| ACR-STD-005 | `anonymous_pull_enabled` is `false` |
| ACR-STD-008 | The four tags on the registry, and rejection of a missing or blank value |

The module has no input for the exceptions to ACR-STD-003 and ACR-STD-005. It
does not set the other requirements in the
[standard](../../../../../architecture/standards/container-registry.yaml).

To run the tests, with Terraform 1.11 or later, run these from this module
directory. It worked when every run passes.

```sh
terraform init -backend=false
terraform test
```

Sources: [Private Link](https://learn.microsoft.com/azure/container-registry/container-registry-private-link),
[image import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images),
[authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
[encryption](https://learn.microsoft.com/azure/container-registry/container-registry-customer-managed-keys).
