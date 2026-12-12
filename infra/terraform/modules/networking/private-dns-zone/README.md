# Private DNS zone for Azure Private Link

Create one private Domain Name System (DNS) zone and link only the virtual networks you name.

**Replacing or deleting the zone can lose its records and interrupt every client that uses them.**
Removing a link or changing its name can cut off a network. Before either change,
list the affected records, zone groups, clients and owners. Agree how to restore
each name and how to test recovery. Stop if a plan replaces a shared zone.

## Overview

This is an offline candidate. The network owner manages the zone and virtual
network (VNet) links in one Terraform state. The service owner manages the
private endpoint, its address and the zone group that maintains its records.
This module creates no endpoints, record sets, networks, resolvers, routing,
access grants or policies.

Use the existing AzureRM provider directly for the two resource types in the
[Microsoft Terraform example](https://learn.microsoft.com/azure/private-link/create-private-endpoint-terraform).
The [Azure Verified Module](https://registry.terraform.io/modules/Azure/avm-res-network-privatednszone/azurerm/latest?tab=dependencies)
adds provider and module dependencies. This narrow candidate can use the
repository's existing AzureRM lock and keep each planned link visible to tests.
An exact release of the verified module has yet to be evaluated offline.

## Prerequisites

1. Check the [zone name for the service, subresource and Azure cloud](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
   The module checks name format only. A missing record can break a public name
   that clients previously resolved.
2. Check the central DNS inventory and other Terraform states. If a suitable zone
   exists, give its ID to the service owner and ask its current owner to manage
   links. Skip this module. It cannot discover conflicting zones or links in
   another state.
3. Confirm the approved DNS path from each client network. For custom DNS,
   confirm the forwarding or resolver path with the DNS owner. A link alone
   cannot configure that path. See [DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration).

## Usage

Call this module once for the new zone. Supply the existing resource group name
and the approved tags. In a composition, the existing VNet module's `id` output
supplies the full network ID. Keep the map keys stable.

```hcl
module "private_dns_zone" {
  source                = "../../modules/networking/private-dns-zone"
  name                  = var.name
  resource_group_name   = var.resource_group_name
  virtual_network_links = { client = module.virtual_network.id }
  tags                  = var.tags
}
```

| Input | Contract |
| --- | --- |
| `name` | Lowercase zone beginning with `privatelink.`, with valid DNS labels and no trailing dot. Other naming schemes fall outside this candidate. |
| `resource_group_name` | Existing group that owns the zone and its links. |
| `virtual_network_links` | Optional map from a link name to a full VNet resource ID. The default `{}` creates no links. Use 1 to 80 lowercase letters, digits or internal hyphens. Each VNet can appear once, regardless of case. |
| `tags` | Supply nonblank `cost_centre`, `owner`, `environment` and `data_classification` values under GR-003. The zone and links receive all supplied tags. |

Pass the zone output `id` to the existing service module's `private_dns_zone_id`
input when that module owns the endpoint and zone group. Examples include
Key Vault, Blob Storage, PostgreSQL Flexible Server, Event Hubs and Service Bus.
Confirm the zone matches that service before passing the ID. The other outputs
are `name` and `virtual_network_link_ids`, a map keyed by link name.

## Testing

Run the [input check](../../../../../scripts/check_private_dns_inputs.py)
from the repository root with Python 3 and Terraform on the command path.

```sh
python3 scripts/check_private_dns_inputs.py
```

Expect 11 passes. The check copies only `variables.tf` to a temporary directory.
It tests two valid inputs and nine rejected inputs without a provider, backend
or Azure sign-in. It does not run the module or its provider tests.

Use the [single-zone example](../../../examples/private-dns-zone/README.md)
for the separate mock plans. The PSC-STD-004 test checks one prerequisite,
the configured links. The network owner must still test name resolution from
every intended client network and compare each answer with the approved endpoint.

## Security

Every [virtual network link](https://learn.microsoft.com/azure/dns/private-dns-virtual-network-links)
uses resolution only. The module disables automatic virtual machine record
registration and sets `resolution_policy` to `Default`, leaving
[internet fallback](https://learn.microsoft.com/azure/dns/private-dns-fallback)
off. See the AzureRM 4.81.0 [link arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/private_dns_zone_virtual_network_link.html.markdown)
and [provider implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/privatedns/private_dns_zone_virtual_network_link_resource.go).
The service owner remains responsible for public access, approval,
authentication and encrypted transport. Review any shared DNS change with all
affected service owners.
