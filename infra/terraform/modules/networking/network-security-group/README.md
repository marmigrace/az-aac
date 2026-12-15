# Filter one workload subnet against named peers

**Removing a deny or replacing this network security group (NSG) can expose a peer path.**
Changing the name, region or resource group replaces the NSG. Removing an allow
can leave existing sessions open. Before a change, preserve the previous rule set,
identify affected clients and agree how to close sessions and restore access.

## Overview

This offline candidate creates one NSG. The network owner supplies every peer
prefix and the approved flow records. The subnet owner manages the association
through the [VNet module](../virtual-network/README.md). The group alone has no
effect on an unassociated subnet.

Use AzureRM directly to keep both scoped denies and each allow visible in one
planned rule set with the existing provider lock. No additional module or
provider is needed. Use one Terraform state for this NSG. Do not mix the inline
rules with separate `azurerm_network_security_rule` resources or another writer.
See the AzureRM 4.81.0 [NSG arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/network_security_group.html.markdown)
and [implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/network_security_group_resource.go).

## Prerequisites

1. Have the network and workload owners sign off the flows, addresses and spoke
   owner before peering. Include platform dependencies and the hub in the inventory.
2. Review effective rules at the subnet and network interface, including any
   security admin rules that could override the NSG. Check the observed source
   after address translation against the [inspection pattern](../../../../../architecture/patterns/networking/firewall-standard.md).
3. Use only for an ordinary workload subnet. Exclude reserved and appliance
   subnets, service tags, private endpoint policies and internet egress.

## Usage

Use the [isolated example](../../../examples/network-security-group/README.md)
to see a complete input set. The following limits define this candidate.

| Input | Contract |
| --- | --- |
| `name`, `resource_group_name`, `location` | New NSG name, existing group and workload region. |
| `subnet_cidr`, `peer_cidrs` | One local IPv4 network and a non-empty list of disjoint peer networks. Use canonical private /16 to /29 prefixes. Documentation /24 to /29 ranges are for tests only. |
| `rules` | Explicit list of allows. Supply `[]` for denials only. No wildcard allow. |
| `tags` | Include nonblank `cost_centre`, `owner`, `environment` and `data_classification` values under GR-003. |

Each rule takes a unique `name`, a unique integer `priority` from 100 to 4094
and an approved `flow_id` for its description. Use `Inbound` or `Outbound`
for `direction`, `Tcp` or `Udp` for `protocol`, and one integer `destination_port`
from 1 to 65535. The source port can vary. Set `local_cidr` and `peer_cidr`
to individual /32 hosts inside the declared networks. Confirm each address
is assigned and usable. The module cannot verify host reservations or ownership. Direction specifies
which side initiates. Duplicate directional flows fail validation.

Give `id` to the subnet owner for `network_security_group_id`. The other
outputs are `name` and `rule_priorities`, keyed by custom rule name.

## Security

For HUB-STD-004, `deny-peer-inbound` at 4095 and `deny-peer-outbound` at 4096
precede the [default rules](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
and follow explicit allows. They cover only the supplied peer networks.
An omitted peer can retain default access. No rule here establishes firewall
inspection, local segmentation or encryption. The existing forwarding
restriction under HUB-STD-007 remains in force.

## Testing

Follow the [example checks](../../../examples/network-security-group/README.md#testing).
The plan assertions cover the configured NSI-STD-002 and NSI-STD-003 controls.
Verify effective rules and fresh connections separately before relying on them.
