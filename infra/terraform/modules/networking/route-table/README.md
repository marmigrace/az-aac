# Paired workload routes through one inspection appliance

**Changing only one path can interrupt replies or bypass inspection.**
Changing a table name, group or region can replace a table. Removing a route
can expose a different next hop. Preserve both original route sets and
associations. Agree a joint rollback with both workload owners.

## Overview

This offline candidate creates two new route tables in one subscription and
region. Each table contains a single inline route to the other workload
subnet through the supplied `VirtualAppliance`. It creates no associations,
appliance, peering, forwarding settings or firewall policy.

Use AzureRM directly to keep both single-route declarations visible in the
plan and reuse the existing provider lock without another module dependency.
One owner manages each table. One state writes this pair under HUB-STD-028.
Do not mix inline routes with separate `azurerm_route` resources or share the
tables with another writer. See the AzureRM 4.81.0 [route table arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/route_table.html.markdown)
and [implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/route_table_resource.go).

## Prerequisites

1. Select only workload subnets that need no gateway-learned routes. This design
   disables Border Gateway Protocol (BGP) route propagation on both tables.
   Compare effective routes for existing VPN and ExpressRoute traffic first.
   Stop if either subnet depends on those routes or an existing route table.
2. Exclude GatewaySubnet, the appliance subnet and private endpoint paths.
   Verify the appliance address is reachable directly from both networks.
   Confirm the firewall rule preserves the client address. See
   [Azure routing](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)
   and the [inspection pattern](../../../../../architecture/patterns/networking/firewall-standard.md).
3. Keep the existing HUB-STD-007 forwarding restriction. The current landing
   zone cannot deliver the inspected path. Stop before association until the
   routing design and enforcement checks agree.

## Usage

See the [isolated example](../../../examples/route-table/README.md) for sample inputs.

| Input | Contract |
| --- | --- |
| `spokes` | Supply exactly `source` and `destination`. Each has a distinct table `name`, an existing `resource_group_name` and the local workload `subnet_cidr`. |
| `next_hop_ip_address` | One private IPv4 appliance address outside both workload subnets. |
| `location` | Owner-selected region shared by both tables. |
| `tags` | Include nonblank `cost_centre`, `owner`, `environment` and `data_classification` values under GR-003. |

Use disjoint canonical private IPv4 /16 to /29 prefixes. The module also
accepts documentation /24 to /29 networks and appliance addresses for tests.
The `routes` output describes each planned route. Give the matching
`route_table_ids` entry to each subnet owner for the [VNet module](../virtual-network/README.md)
input `route_table_id`. Both maps use the local side as the key.

## Testing

Follow the [example checks](../../../examples/route-table/README.md#testing).
HUB-STD-005, NSI-STD-004 and NSI-STD-005 plan assertions compare the selected
prefixes and next hop. They cannot prove which route wins or that the
appliance sees traffic in either direction.
