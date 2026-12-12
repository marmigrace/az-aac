# Active-active VPN gateway module

Create one route-based virtual private network (VPN) gateway in a supplied hub.

**Changing the gateway name, region, generation or address bindings can replace the gateway and interrupt both paths. Preserve peer settings first.**

## Overview

The gateway uses VpnGw2AZ Generation 2 with two IP configurations and Border Gateway Protocol (BGP) off.
Direct AzureRM resources let the network team keep ownership of both public addresses, the hub and the entire connection lifecycle.
No tunnel, credential, peer, route, ExpressRoute circuit or provider order belongs to this module.

The [4.81.0 gateway reference](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_network_gateway) restricts active-active in one sentence.
That conflicts with the Microsoft guidance linked from the pattern.
The [versioned implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/virtual_network_gateway_resource.go) allows this generation and passes the active-active flag separately.
Confirm region, quotas and current service acceptance before relying on this combination.

## Prerequisites

Use Terraform 1.11 or later within 1.x.
The [example](../../../examples/hybrid-connectivity/README.md) pins AzureRM 4.81.0. Provider references checked on 13 December 2026.
Before upgrading, compare replacement rules and defaults with the approved configuration. Repeat mock tests and review the resulting plan in an authorised lab.

- Supply `resource_group_name` and `tags` with nonblank `owner`, `environment`, `cost_centre` and `data_classification`.
- Start `name` with a lower-case letter. Use lower-case letters, digits and internal hyphens.
- Set `location` and a 3 to 64 character `name`.
- Supply `gateway_subnet_id` for a dedicated `GatewaySubnet`. Follow the hub standard's /26 growth recommendation where possible. Check the /27 minimum for this design.
- Keep gateway route propagation enabled on the subnet. The gateway's BGP switch controls dynamic exchange with peers separately.
- Supply `public_ip_ids` as an ordered pair of unused Standard static IPv4 resource IDs. Keep their order stable.
- Check subscription, region and zone compatibility. For zone redundancy, confirm support and two zone-redundant addresses. IDs alone cannot prove these properties.

## Usage

Follow the [pattern](../../../../../architecture/patterns/networking/hybrid-standard.md) for owner decisions and build gates.
Pass `id` and `public_ip_ids` to the connection owner. Verify the bindings, approved prefixes and device support for two tunnels before connection work.

Budget gateway hours, both addresses, data transfer and monitoring. Stop without approved public exposure, test funding, a peer owner or a withdrawal plan.

## Testing

Run from this directory using an approved provider mirror or cache.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Every [mock case](tests/baseline.tftest.hcl) must pass. These tests make no Azure calls.
HYC-STD-008 covers two interfaces here. HYC-STD-001 and HYC-STD-009 tests check BGP and the selected size only. They cannot establish prefix approval, throughput or failover.
GR-003 tests check the four tags and reject missing, blank or conflicting keys. The owner verifies actual cost allocation.
See the [standard](../../../../../architecture/standards/hybrid-connectivity.md) for the remaining operating obligations.
