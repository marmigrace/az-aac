# Private endpoint for Azure Container Registry

Request one private registry connection and a managed DNS zone group.

**Deleting the endpoint removes the records its zone group manages.**
Changing the endpoint name, resource group, location, subnet or target can replace
it. Record affected names, consumers and owners first. Agree on restoration and
rehearse it before a change. Stop on unexpected changes to any shared record.
See [zone group behaviour](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)
and the [AzureRM 4.81.0 resource contract](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/private_endpoint.html.markdown).

## Overview

This module targets one existing Premium Azure Container Registry (ACR) in
Azure public cloud. It fixes the subresource to `registry` and the
Domain Name System (DNS) zone group to `default`. It requests manual approval
under [PLS-DEC-003](../../../../../architecture/patterns/networking/privatelink-standard.md).
The registry owner must approve the connection separately.

This design uses AzureRM directly for one resource and its nested zone group.
The [Azure Verified Module implementation](https://github.com/Azure/terraform-azurerm-avm-res-network-privateendpoint/blob/main/main.tf)
uses AzAPI and a separate zone group module. AzureRM keeps the manual request
and zone binding together and reuses the DNS example's locked provider.
The [provider source](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/private_endpoint_resource.go)
requires a nonblank message for a manual request. The module supplies a fixed message.

## Prerequisites

1. Check the approved inventory and Terraform states for the registry, subnet,
   endpoint and DNS records. Stop if another writer manages the same endpoint
   or names. Do not add a second endpoint to a service module that already owns one.
2. Verify the registry tier, tenant and allowed subscriptions. For a registry
   in another subscription or tenant, confirm `Microsoft.ContainerRegistry`
   registration in the endpoint subscription. Reserve subnet addresses for
   login, each replica's data endpoint and any enabled regional endpoints.
   See [ACR private access](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints).
3. Use the virtual network's region and subscription for the endpoint. Confirm
   the DNS owner accepts zone group management. Use the [existing zone](../private-dns-zone/README.md)
   and arrange client network links and forwarding with its owner.
4. Estimate [endpoint hours and data processed](https://azure.microsoft.com/pricing/details/private-link/).
   Include DNS charges and reconcile usage against the approved budget under PSC-STD-016.

## Usage

In the [reference landing zone](../../../environments/reference-landing-zone/README.md),
the composition owner can pass IDs from existing modules. This illustrates
the interface only. The landing zone does not yet compose this path.

```hcl
module "private_endpoint" {
  source              = "../../modules/networking/private-endpoint"
  name                = var.endpoint_name
  resource_group_name = var.endpoint_group
  location            = var.location
  subnet_id           = module.spoke[var.spoke_key].subnet_ids[var.subnet_key]
  target = {
    service     = "container-registry"
    resource_id = module.registry.id
  }
  private_dns_zone_id = module.private_dns_zone.id
  ownership_confirmed = var.ownership_confirmed
  tags                = var.tags
}
```

All inputs are required. Use 1 to 80 lowercase letters, digits or internal
hyphens for `name`. Supply an existing endpoint group and full resource IDs.
Only `container-registry` and `privatelink.azurecr.io` are supported.
Set `ownership_confirmed` to true only after checking for conflicts. The flag
neither discovers other states nor proves approval. Tags require nonblank
`cost_centre`, `owner`, `environment` and `data_classification` values.

Outputs are `id`, `private_dns_zone_group_id` and `connection`. The latter
records the requested endpoint name, subnet, target, subresource, manual
request mode and zone ID. Keep outputs and state private.

## Testing

Use the [offline example](../../../examples/private-endpoint/README.md#testing).
The mock plans check the target, manual request and zone group under
[PSC-STD-001, PSC-STD-002 and PSC-STD-005](../../../../../architecture/standards/private-connectivity.md).
They cannot establish a live approval, DNS answer or authorised pull.

## Security

Keep approval rights separate from the requester. Match the registry owner's
decision to the exact target and [Approved connection](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)
before use. Block handover if either is missing.

The network owner checks subnet policies, filters and routes. The registry
owner keeps public access off and verifies caller rights and encryption.
This module does not configure those controls, create the zone or edit the
subnet. Check GR-001 isolation and GR-002 transport separately. GR-003 input
checks cannot verify the approved catalogue or cost allocation.
