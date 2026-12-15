# Event Hubs module

Creates one Azure Event Hubs namespace, its event hubs and consumer groups, and
a private endpoint. It uses the Azure Verified Module
[`Azure/avm-res-eventhub-namespace/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-eventhub-namespace/azurerm/0.2.0)
0.2.0 (Terraform 1.9+). The module is before version 1.0. It creates no
consumer groups, so this module creates them with `azurerm`.

**Always on:** public network access off, private endpoint with a private DNS
zone and the namespace's tags, shared access signature (SAS) authentication
disabled so that clients use Microsoft Entra ID, minimum TLS 1.2, and a
CanNotDelete lock on the namespace (EH-STD-009). Telemetry is off by default.

The EH-STD-009 production lock check requires a CanNotDelete lock whose scope matches the namespace ID. On a creation plan, where both IDs are still unknown, the check instead requires the lock's configured `scope` to reference this module's own namespace `id` and nothing else. It reads references only, so a template, a conditional with a literal fallback or a function round that reference also passes.
A new plan can leave these values unknown. The policy then accepts the lock only if its configured `scope` references this namespace's `id`, and denies it otherwise.
A null lock is not proof of an approved exception.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azurerm_eventhub_namespace` (includes the network rule set) | `Microsoft.EventHub/namespaces` | Yes | Always |
| `azurerm_eventhub` | `Microsoft.EventHub/namespaces/eventhubs` | No tags | One per event hub |
| `azurerm_eventhub_consumer_group` | `Microsoft.EventHub/namespaces/eventhubs/consumergroups` | No tags | One per listed group |
| `azurerm_private_endpoint` (includes the DNS zone group) | `Microsoft.Network/privateEndpoints` | Yes | Always |
| `azurerm_management_lock` | `Microsoft.Authorization/locks` | No tags | By default. Not when `lock = null` |

The Microsoft module uses `azapi` only for telemetry and for private endpoint
locks and role assignments, which this module does not use.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Public network access | Off, not configurable | Hardening. The [Azure default is on](https://learn.microsoft.com/azure/event-hubs/event-hubs-ip-filtering); use [private endpoints](https://learn.microsoft.com/azure/event-hubs/private-link-service) |
| Network rule default action | `Allow`, not configurable | Has no effect here because public network access is off. See [why it is `Allow`](#why-the-default-action-is-allow) |
| SAS (local) authentication | Disabled, not configurable | Hardening. Microsoft [recommends Entra ID](https://learn.microsoft.com/azure/event-hubs/authenticate-shared-access-signature); Azure leaves SAS on unless disabled |
| Minimum TLS version | 1.2, not configurable | [Azure default](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version). See limits below |
| Trusted-services bypass | Off | Recommended by the [pattern](../../../../../architecture/patterns/integration/private-event-hubs.md). Some [Azure services need it](https://learn.microsoft.com/azure/event-hubs/private-link-service) |
| Auto-inflate | Off | [Standard tier only](https://learn.microsoft.com/azure/event-hubs/event-hubs-auto-inflate). Azure default is off |
| Consumer groups | None besides `$Default` | Azure [creates `$Default`](https://learn.microsoft.com/azure/event-hubs/event-hubs-features) on every event hub |
| Lock | CanNotDelete | EH-STD-009. Leave `lock` out to keep it. `lock = null` removes it, fails the EH-STD-009 policy check, and has no recorded-exception route yet |
| Telemetry | Off | The Microsoft module's own default is on |

You choose the tier, capacity, partition counts and retention. The module
rejects values above the published
[tier limits](https://learn.microsoft.com/azure/event-hubs/event-hubs-quotas):

| Limit | Standard | Premium |
| --- | --- | --- |
| Capacity (throughput or processing units) | 1 to 40 | [1, 2, 4, 6, 8, 10, 12 or 16](https://learn.microsoft.com/azure/event-hubs/event-hubs-scalability) |
| Partitions per event hub | 32 | 100 |
| Retention days | 7 | 90 |

Azure also limits event hubs per namespace, consumer groups per event hub and
total partitions per Premium namespace. The module does not check those. Outside
Premium and Dedicated, you
[cannot change the partition count later](https://learn.microsoft.com/azure/event-hubs/event-hubs-features).

Basic is rejected because it has no private endpoints. Dedicated is not
designed.

## Why the default action is `Allow`

Public network access is off, and that is what blocks public traffic
(EH-STD-001). The network rule default action does not.
[Microsoft says](https://learn.microsoft.com/azure/event-hubs/event-hubs-ip-filtering)
`Deny` has no effect without at least one IP or virtual network rule. This
module creates neither.

- One test deployment (Standard, public access off, no rules) sent `Deny` and
  read back `Allow`.
- AzureRM 4.81.0 stores the value it reads back and does not suppress the
  difference. Sending `Deny` would therefore show a change on every later plan.
  A [provider issue](https://github.com/hashicorp/terraform-provider-azurerm/issues/33100)
  reports that behaviour.

If an approved GR-001 exception opens a public path, EH-STD-001 requires `Deny`.
This module has no input for a public path, so such a change must edit the
module. Add at least one IP or virtual network rule with `Deny`.

Existing deployments: the module sent `Deny` before. Where Azure already holds
`Allow`, the next plan should show no change to the default action. Nothing is
replaced or deleted. If a plan shows `Deny` changing to `Allow`, check that
public network access is still off before you apply.

The [11 December 2026 Azure test run](../../../../tests/azure/event-hubs/evidence-2026-12-11.md)
passed in `eastus`, but the module changed on 13 December 2026 (`check_stale_proof.py`)
and has not been re-run since that change. To check it worked, apply it
in a test subscription and run `terraform plan` again. It worked when the plan
shows no change.

## Changing the tier can delete your events

**Changing `sku` between Standard and Premium replaces the namespace.** That
deletes its event hubs, consumer groups and retained events. AzureRM 4.81.0
forces replacement for any change to or from Premium. Changing `name`,
`location` or `resource_group_name` also replaces it.

Read every plan and reject one that replaces the namespace. To change tier,
create a second namespace, move producers and consumers, drain or copy the
events you need, then remove the old one. Do not rely on the lock to stop a
replacement: the lock depends on the namespace, so Terraform deletes the lock
first (inferred from the dependency, not tested).
The [policy check](../../../../policy-as-code/EventHubs.md) `EH-STD-011`
rejects a plan that deletes or replaces a namespace or event hub.

## Before you turn on auto-inflate

Auto-inflate raises capacity but
[does not lower it](https://learn.microsoft.com/azure/event-hubs/event-hubs-auto-inflate).
Terraform keeps the `capacity` you give it, so expect the next plan to ask for
the smaller value. Raise `capacity` to the current value before you apply.

## Limits of the Microsoft module (0.2.0)

- **TLS 1.3 cannot be selected.** The module fixes `minimum_tls_version` at 1.2,
  and AzureRM 4.81.0 does not accept 1.3. If your baseline requires 1.3, do not
  use this module without an approved exception or another way to set it.
- **A system-assigned identity is always added** to the namespace. This module
  grants it no roles.
- **Diagnostic settings are not offered.** The Microsoft module accepts
  `diagnostic_settings` but creates nothing from it. Create them separately.
- **Auto-inflate stops at 20 throughput units**, below the Azure limit of 40.
- It sets `namespace_name` on `azurerm_eventhub`, which AzureRM marks as
  deprecated and plans to remove in version 5.0.
- Customer-managed keys are accepted but not applied. Capture, schema registry
  and multi-region are not offered here.

## Inputs and responsibilities

**Derived name:** the private endpoint is `pep-<name>`.

**You supply:** resource group, region, name, tags, tier, capacity, event hubs,
subnet and private DNS zone (`privatelink.servicebus.windows.net` in Azure
public cloud). The private endpoint is created in `location`, so the subnet must
be [in that region](https://learn.microsoft.com/azure/event-hubs/private-link-service).

It creates no DNS zones, role assignments, alerts or policy assignments. Grant
producers and consumers the narrowest
[Event Hubs data role](https://learn.microsoft.com/azure/event-hubs/authorize-access-azure-active-directory)
yourself. Consumers own checkpoint storage.

**Outputs:** `id` (the namespace ID), `name`, `event_hub_ids`.

## The lock

Existing deployments: the lock was off by default before this change, so the
first plan after upgrading adds a lock. Nothing is replaced or deleted. A
CanNotDelete lock refuses a delete made with the Azure CLI or the portal. It can
also refuse `terraform destroy` with `ScopeLocked`, part way through: child
resources inherit the lock, and Terraform does not always delete the lock before
them (seen in a test deployment). Do not rely on the lock to stop a destroy or a
replacement. Only the `EH-STD-011` policy check on a saved plan does that.

To destroy a namespace on purpose:

1. Get the approvals for the removal.
2. Apply with `lock = null`. The lock is gone when `az lock list` no longer shows it.
3. Run `terraform destroy` with `lock = null`.

For a disposable namespace, follow the teardown steps in the
[test kit](../../../../tests/azure/event-hubs/README.md#teardown-always-runs).

Only `CanNotDelete` is accepted; `ReadOnly` is rejected. `lock = null` drops the
lock, but the EH-STD-009 policy check denies that plan and no recorded-exception
route exists yet. Lifting the lock to remove a namespace is a temporary manual
action, not an exception. Leaving `lock` out gives the lock.

Check it worked: `terraform plan` lists `azurerm_management_lock` for the
namespace, and `az lock list` (after apply) shows level `CanNotDelete`.

## How each requirement is tested

Tests in `tests/baseline.tftest.hcl` are named for the requirement they prove
(`EH_STD_004_sas_off` for EH-STD-004). They run with `command = apply` against
mock providers, so each assertion reads the planned namespace or private
endpoint from the Azure Verified Module's outputs. No Azure call is made.

| Requirement | What the test reads |
| --- | --- |
| EH-STD-001 | `public_network_access_enabled` on the namespace and its network rules, and network rule `default_action` (`Allow`) |
| EH-STD-002 | Private endpoint count, subnet and DNS zone group |
| EH-STD-003 | Network rule `trusted_service_access_enabled` |
| EH-STD-004 | Namespace `local_authentication_enabled` |
| EH-STD-005 | Namespace `minimum_tls_version` |
| EH-STD-007 | Tags on the namespace and the private endpoint |
| EH-STD-008 | Namespace `sku`, and rejection of Basic |
| EH-STD-009 | Not proved by a module test. The Microsoft module does not output the lock, so no `EH_STD_009_*` run exists. The runs `lock_read_only_rejected`, `lock_input_defaults_to_can_not_delete` and `lock_input_null_drops_the_lock` read only the input. The proof is `infra/policy-as-code/opa/tests/test_event_hubs_lock_plan.py`, which runs the OPA control on a hand-built plan with and without the lock, plus the OPA unit tests |

To run them: `terraform init -backend=false`, then `terraform test`. It worked
when every run passes.

Tests use mock providers. `scripts/tests/test_secure_module_settings.py` pins
the arguments passed to the Microsoft module. Update it only after a security
review. The [11 December 2026 Azure test run](../../../../tests/azure/event-hubs/evidence-2026-12-11.md)
passed in `eastus`, though the module changed on 13 December 2026 (`check_stale_proof.py`)
and has not been re-run since. The
[policy checks](../../../../policy-as-code/EventHubs.md) for this module are
partial.
