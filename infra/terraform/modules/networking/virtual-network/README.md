# Virtual Network module

Creates one virtual network and its subnets with the Azure Verified Module
[`Azure/avm-res-network-virtualnetwork/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-network-virtualnetwork/azurerm/0.23.0)
0.23.0 (AzAPI provider, Terraform 1.9+). The module is before version 1.0, so
read its release notes before changing the pinned version. It creates no
network security groups, route tables, NAT gateways, peering, DNS or private
endpoints. See the
[pattern](../../../../../architecture/patterns/networking/virtual-network.md)
and [VNet policy notes](../../../../policy-as-code/VNet.md).

## Interface

| Input | Required | Behaviour |
| --- | --- | --- |
| `name` | Yes | Azure VNet naming syntax, 2-64 characters. |
| `parent_id` | Yes | Resource ID of an existing resource group. |
| `location` | Yes | Nonblank region name. |
| `address_space` | Yes | Canonical IPv4 CIDRs without overlaps. IPv6 is not supported here. |
| `tags` | Yes | Nonblank `cost_centre`, `owner`, `environment`, `data_classification`; extra keys allowed. |
| `subnets` | No | Per subnet: `name`, `address_prefixes`, `network_security_group_id`, optional `route_table_id`, `nat_gateway_id`, `delegation`. A security group is required except on Azure reserved subnets. Default outbound access is off. |
| `diagnostic_settings` | No | Sends logs and metrics to a workspace or storage account you supply. Defaults to `allLogs`; to pick categories, set `log_categories` and `log_groups = []`. |
| `lock` | No | `CanNotDelete` only. |
| `encryption_enforcement` | No | `AllowUnencrypted` or `DropUnencrypted`; off when null. Only some VM sizes encrypt, and `DropUnencrypted` needs a registered feature: check [VNet encryption](https://learn.microsoft.com/azure/virtual-network/virtual-network-encryption-overview). |
| `ddos_protection_plan_id` | No | Existing DDoS protection plan; the plan has its own charge. |
| `enable_telemetry` | No | Defaults to `false`; the Microsoft module defaults to `true`. |

Outputs: `id`, `name`, `parent_id`, `location`, `address_space`, `subnet_ids`, `subnet_settings`.

## Defaults to check

| Setting | Default | Basis |
| --- | --- | --- |
| Subnet default outbound access | Off | [Microsoft guidance for private subnets](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access). Provide an outbound path |
| Encryption, DDoS plan, diagnostics, lock | Off | Same as the Azure default; turn on where you need them |

Not checked here: subnet prefixes against the VNet address space or each
other (Azure rejects those at deployment), address reservations, security group
rules and region availability. A subnet with outbound access off needs a NAT
gateway, route table or other explicit path before it can reach the internet.

**Upgrading from the earlier `azurerm_virtual_network` version:** with no state
migration, Terraform plans to destroy and recreate the network. Import or move
state and review the plan first.

## Security and verification

The VNet is not proof of isolation: owners must design and test approved
flows, subnet security, routing, DNS, peering and egress separately before
workloads use it. It does not configure workload TLS or VNet encryption.
See the [policy notes](../../../../policy-as-code/VNet.md) for precise
GR-001/002/003 gaps. Azure's optional
[VNet encryption](https://learn.microsoft.com/azure/virtual-network/virtual-network-encryption-overview)
has compatibility restrictions and does not by itself prove every path is
encrypted; assess it and workload transport independently.

Use the [single-service root](../../../examples/virtual-network/README.md),
external authentication, protected state and reviewed runtime inputs. Never
commit actual addresses, credentials, state or plans. Tests use RFC 5737
documentation-only prefixes; these are not deployment defaults.

For offline module checks, with Terraform 1.9+ and provider download access:

```sh
terraform init -backend=false
terraform validate
terraform test
```

Run from this module directory. Tests use a mock provider, including a mock
apply; they do not contact Azure or validate Azure behaviour.

## How each requirement is tested

Test runs in `tests/baseline.tftest.hcl` are named for the requirement they
prove (`VNET_STD_003_default_outbound_off` for VNET-STD-003). Each run reads the
planned network or subnets from the Microsoft module's outputs, or expects the
input to be rejected.

| Requirement | What the test reads |
| --- | --- |
| VNET-STD-002 | The security group ID on an ordinary subnet and on `AzureBastionSubnet`, none on the four exempt subnets, and rejection of a missing or wrong ID |
| VNET-STD-003 | `defaultOutboundAccess` is `false` on each planned subnet. An opt-in of `true` reaches the subnet, for the exception |
| VNET-STD-005 | The four tags on the planned virtual network, and rejection of a missing, blank or null value |

The tests do not show that an exception was recorded. This module does not set
the other requirements in the
[standard](../../../../../architecture/standards/virtual-network.yaml). To run
the tests, use the commands above. It worked when every run passes.
