# Key Vault module

Creates one Azure Key Vault and its private endpoint. It uses the Azure Verified
Module
[`Azure/avm-res-keyvault-vault/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-keyvault-vault/azurerm/0.13.2)
0.13.2 (Terraform 1.11+). The module is before version 1.0. It creates no
secrets, keys, certificates or role assignments.

**Always on:** Azure role-based access control (RBAC) for data access, public
network access off, network rules deny by default, private endpoint with a
private DNS zone and the vault's tags, and soft delete.

> **Warning: purge protection cannot be turned off.** `purge_protection` is on
> by default. Once it is enabled on a vault,
> [nobody can disable or override it](https://learn.microsoft.com/azure/key-vault/general/soft-delete-overview).
> A deleted vault then stays, and its name stays taken, until retention ends.
> Setting the input to `false` later does not disable it. Set `false` only for
> a throwaway test vault, before you first create it.

## Resources created

| Terraform resource type | Azure resource type and API version | Tagged | When |
| --- | --- | --- | --- |
| `azapi_resource` | `Microsoft.KeyVault/vaults@2026-02-01` | Yes | Always |
| `azapi_resource` | `Microsoft.Network/privateEndpoints@2025-05-01` | Yes | Always |
| `azapi_resource` | `Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2025-05-01` | No tags | Always |
| `azapi_resource` | `Microsoft.Insights/diagnosticSettings@2021-05-01-preview` | No tags | One per `diagnostic_settings` entry |
| `azapi_resource` | `Microsoft.Authorization/locks@2020-05-01` | No tags | Only with `lock` |
| `time_sleep` | None (pause before removing the lock) | No tags | Only with `lock` |

It also reads the private endpoint's network interface and, with diagnostic
settings, the vault's log categories. Policy checks must match `azapi_resource`
by its `type`, not `azurerm_key_vault`.

Providers installed: `Azure/azapi`, `hashicorp/azurerm`, `hashicorp/random` and
`hashicorp/time`. The Microsoft module requires `azurerm` and `random`, but
creates nothing with them as called here. Configure `azurerm` anyway.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Authorisation | Azure RBAC, not configurable | [Recommended](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault) over legacy access policies, and the [default from API 2026-02-01](https://learn.microsoft.com/azure/key-vault/general/rbac-guide) |
| Public network access | Off, not configurable | [Recommended](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault). The [Azure default is open](https://learn.microsoft.com/azure/key-vault/general/network-security) |
| Network rule default action | `Deny`, not configurable | Hardening, and the Microsoft module's default. [Azure leaves the firewall off](https://learn.microsoft.com/azure/key-vault/general/network-security) |
| `trusted_service_access_enabled` | Off (`None`) | Hardening, and the Microsoft module's default. The [Azure default is `AzureServices`](https://learn.microsoft.com/azure/templates/microsoft.keyvault/vaults). The bypass [applies even with public access off](https://learn.microsoft.com/azure/key-vault/general/network-security) |
| Soft delete | On, not configurable | [Azure default](https://learn.microsoft.com/azure/templates/microsoft.keyvault/vaults); cannot be turned off |
| `soft_delete_retention_days` | 90 | [Azure default](https://learn.microsoft.com/azure/key-vault/general/soft-delete-overview). 7 to 90; **cannot be changed after creation** |
| `purge_protection` | On, **irreversible** | [Recommended](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault). The [Azure default is off](https://learn.microsoft.com/azure/key-vault/general/soft-delete-overview) |
| `sku_name` | `standard` | [Azure CLI default](https://learn.microsoft.com/cli/azure/keyvault#az-keyvault-create). The Microsoft module's own default is `premium` |
| Access for VM deployment, disk encryption and template deployment | Off, not configurable | The Microsoft module's defaults. [Setting descriptions](https://learn.microsoft.com/azure/templates/microsoft.keyvault/vaults) |
| `diagnostic_settings` | None | Azure creates none until you ask. Microsoft [recommends audit logging](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault): **set this for production** |
| `diagnostic_settings` entry | `allLogs` and `AllMetrics` | The Microsoft module's defaults. To pick categories, set `log_categories` and `log_groups = []`. This input always writes to the `AzureDiagnostics` table. Leave diagnostic_settings empty and use the diagnostic-setting module for diagnostics (KV-STD-011). |
| `lock` | None | Set `{}` for a CanNotDelete lock on the vault only |
| `enable_telemetry` | Off | The Microsoft module's own default is on |

## Inputs and responsibilities

**Derived names:** private endpoint `pep-<name>`, private link connection
`pse-<name>`, DNS zone group `default`, lock `lock-<name>`, diagnostic setting
`diag-<name>`. The last two apply only when you give no name. Give each
diagnostic setting a name if you add more than one.

**You supply:** resource group ID, region, tenant ID, name, tags, subnet and
private DNS zone (`privatelink.vaultcore.azure.net` in Azure public cloud;
[other clouds differ](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
The zone must already be linked to the networks that resolve the vault. The
private endpoint is created in `location`.

Vault names are globally unique and 3 to 24 characters. The
[naming convention](../../../../../architecture/naming-convention.md) usually
needs the region left out, for example `kv-orders-test-001`.

It creates no resource group, subnet, DNS zone, alerts or policy assignments.
Grant people and workloads the narrowest
[Key Vault data role](https://learn.microsoft.com/azure/key-vault/general/rbac-guide)
yourself; until then nobody can read or write data. Add secrets and keys from a
network that reaches the private endpoint. The
[reference architecture](../../../../../architecture/reference-architectures/security/secrets-key-management-platform.md)
recommends one vault per application, region and environment.

Key Vault accepts
[TLS 1.2 and 1.3](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault).
The module sets no minimum; control TLS versions on clients.

## Removing a vault

Destroying soft-deletes the vault; it does not purge it. The name stays taken
until the retention period ends or someone purges it. Purging needs purge
protection off and
[permission at subscription level](https://learn.microsoft.com/azure/key-vault/general/key-vault-recovery),
which resource group Contributor does not give.

**Outputs:** `id`, `name`, `uri`.

## How each requirement is tested

The Microsoft module outputs its private endpoint but not the vault's settings.
So the proof is in two places. Both use mock providers and make no Azure call.

| Requirement | Test run in `tests/baseline.tftest.hcl` | Test on the planned vault |
| --- | --- | --- |
| KV-STD-002 | `KV_STD_002_*`: endpoint count, subnet, `vault` target and DNS zone group | `test_kv_std_002_*`: public access off, network rules `Deny` |
| KV-STD-003 | None | `test_kv_std_003_*`: bypass `None`, and `AzureServices` only when asked |
| KV-STD-004 | None | `test_kv_std_004_*`: RBAC on, no access policies |
| KV-STD-005 | None | `test_kv_std_005_*`: purge protection on unless turned off |
| KV-STD-007 | `KV_STD_007_*`: private endpoint tags, and a missing tag rejected | `test_kv_std_007_*`: vault tags |

The planned-vault tests are in
[test_key_vault_planned_vault.py](../../../../policy-as-code/opa/tests/test_key_vault_planned_vault.py).
They are skipped where Terraform is not installed, and a skip proves nothing.

To run them, from this folder and then from the repository root:

```sh
terraform init -backend=false
terraform test
python -m pytest -q infra/policy-as-code/opa/tests/test_key_vault_planned_vault.py
```

It worked when every run passes and pytest reports no skip.

KV-STD-001, 006, 008, 009 and 010 are not set by this module on its own. Set
`lock = {}` for KV-STD-008, `diagnostic_settings` for the log half of
KV-STD-006, and choose retention for KV-STD-009.

`scripts/tests/test_secure_module_settings.py` pins the arguments passed to the
Microsoft module. Update it only after a security review. The
[policy checks](../../../../policy-as-code/KeyVault.md) are partial. The
[Azure test](../../../../tests/azure/key-vault/README.md) passed in `eastus` on
11 December 2026 ([evidence](../../../../tests/azure/key-vault/evidence-2026-12-11.md)),
and the [11 December 2026 diagnostics run](../../../../tests/azure/key-vault/evidence-2026-12-11-diagnostics.md)
verified `AuditEvent` delivery to `AZKVAuditLogs`.
