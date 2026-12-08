# Virtual Network module

Creates exactly one `azurerm_virtual_network` in an existing resource group.
It creates no subnets, NSGs, routes, peering, DNS, policy assignments or
other connectivity and calls no modules. See the
[pattern](../../../../../architecture/patterns/networking/virtual-network.md)
and [VNet-scoped policy notes](../../../../policy-as-code/VNet.md).

## Interface

All inputs are required; there are no deployment defaults.

| Input | Type | Validation and responsibility |
| --- | --- | --- |
| `name` | string | Azure VNet naming syntax, 2–64 characters. Operator ensures uniqueness. |
| `resource_group_name` | string | Nonblank, no surrounding whitespace; must already exist. |
| `location` | string | Nonblank, no surrounding whitespace; operator checks region. |
| `address_space` | list(string) | One or more canonical IPv4 CIDRs with no overlaps within the list. IPv6 is deliberately unsupported by this interface. Operator reserves ranges, checks Azure restrictions and overlaps with all connected and planned networks. |
| `tags` | map(string) | Exact `cost_centre`, `owner`, `environment`, `data_classification` keys with nonblank values; other tags allowed. Operator supplies approved, meaningful, non-sensitive values. |

Outputs: `id`, `name`, `resource_group_name`, `location`, `address_space`.
Outputs and state contain network metadata. A syntactically valid CIDR may
still be unsuitable or rejected by Azure. Validations do not verify address
allocation, resource group existence, tag catalogue or region availability.
[Azure naming rules](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules)
are subject to change.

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

For offline module checks, with Terraform 1.7+ and provider download access:

```sh
terraform init -backend=false
terraform validate
terraform test
```

Run from this module directory. Tests use a mock provider, including a mock
apply; they do not contact Azure or validate Azure behaviour.
