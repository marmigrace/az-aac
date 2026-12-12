# Azure Firewall for a virtual network

Create one Standard Azure Firewall with one primary IP configuration and an existing policy.

**Replacing or deleting a firewall can interrupt every connection routed through it.**
Changing its name, resource group, region or subnet forces replacement.
A replacement can change the private address. Before a change, record each route
and next hop, the policy version and a tested way to restore both directions.
Stop if the plan would remove the only inspection path.

## Overview

The firewall uses an existing virtual network (VNet), dedicated subnet, public
IP address and Firewall Policy. It owns none of those dependencies. It creates
no routes, peerings, rules, address resources, diagnostics or access grants.
Changing the supplied policy ID can change effective access even without
changing a rule in this module. Inspect every policy association before use.

The module uses [AzureRM 4.81.0](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/firewall.html.markdown)
directly. One provider resource exposes the tier, policy and IP configuration
to plan tests. This keeps the existing provider dependency and avoids adding an
unverified Azure Verified Module release. See the [provider implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/firewall/firewall_resource.go).

## Prerequisites

1. Confirm the selected region supports the required capacity and failure scenarios.
   The module leaves `zones` unset. Azure manages zone redundancy for new firewalls
   in eligible regions. Check [zone support and address compatibility](https://learn.microsoft.com/azure/reliability/reliability-firewall).
   The configured zone property alone cannot prove backend redundancy.
2. Check that `AzureFirewallSubnet` is dedicated, available and
   [at least /26](https://learn.microsoft.com/azure/firewall/firewall-faq).
   Verify the existing Standard static public IP address is available in the same
   region and zone-redundant for a zone-redundant firewall.
3. Have the security owner check the Standard policy, inherited rules, exceptions
   and approved traffic matrix. An ID check cannot establish resource existence,
   regional compatibility, subnet size, address availability or policy contents.

## Usage

Supply all inputs. Keep ownership of the existing dependencies in their current states.

```hcl
module "azure_firewall" {
  source               = "../../modules/networking/azure-firewall"
  name                 = var.name
  resource_group_name  = var.resource_group_name
  location             = var.location
  subnet_id            = var.subnet_id
  public_ip_address_id = var.public_ip_address_id
  firewall_policy_id   = var.firewall_policy_id
  tags                 = var.tags
}
```

Use an existing resource group name, a supported Azure region and full resource IDs.
The [firewall name](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules#microsoftnetwork)
accepts 1 to 80 characters. Supply nonblank `cost_centre`, `owner`, `environment`
and `data_classification` tags under GR-003. Outputs are `id`, `name`,
`private_ip_address` and `firewall_policy_id`. Verify the private address before
using it as a next hop. Use stable route names as
[resource keys](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)
and the address only as a next-hop value. The module returns the address to
the composition. Restrict access to plans, state, outputs and logs.

## Testing

Follow the [standalone example](../../../examples/azure-firewall/README.md).
The NSI-STD-010 mock plan checks deployment type and tier. Operators still need
to measure capacity and failover, then verify effective routes, return paths,
fresh allowed and denied connections and log delivery against the
[inspection pattern](../../../../../architecture/patterns/networking/firewall-standard.md).

## Operating limits and cost

The module supports one VNet firewall. It omits virtual hubs, forced tunnelling,
multiple public addresses and Premium inspection. Estimate
[deployment hours and processed data](https://azure.microsoft.com/pricing/details/azure-firewall/),
public IP, policy, peering and log costs before requesting any deployment.
Review measured use against the approved budget under NSI-STD-017.
