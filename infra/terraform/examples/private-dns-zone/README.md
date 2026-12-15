# Single-zone Private Link example

This Terraform root calls the [private DNS zone module](../../modules/networking/private-dns-zone/README.md) once.

**A zone replacement can delete records and break client connections.**
Do not use this example to recreate a centrally managed zone. Removing a map
entry deletes that link. Review affected clients before changing the map.

## Overview

**Offline testing only.** This example has no backend configuration. Do not apply it as supplied.

The candidate uses Terraform 1.11 or later within major version 1
and AzureRM 4.81.0. It expects an existing resource group and existing virtual
networks (VNets). It creates no private endpoint or address. The service module
owns the endpoint and its DNS zone group.

## Prerequisites

1. Confirm the intended service zone with the DNS owner and check for existing
   zones and network links. If the zone exists, use its existing ID instead.
2. Confirm the subscription already has Microsoft.Network registered. The root
   disables automatic resource provider registration.
3. Arrange an approved remote backend and access outside the repository before
   any later deployment. Keep credentials, real IDs, plans and state private.

## Usage

Supply `subscription_id`, `resource_group_name`, `name` and `tags` at runtime.
The optional `virtual_network_links` input maps a stable link name to the VNet
resource ID. Omit it to create a zone with no links. The example below shows
the input shape with synthetic values and cannot identify a real subscription.

```hcl
subscription_id     = "00000000-0000-0000-0000-000000000000"
resource_group_name = "rg-example-test"
name                = "privatelink.vaultcore.azure.net"
virtual_network_links = {
  client = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example-a"
}
tags = {
  cost_centre         = "shared"
  owner               = "network"
  environment         = "test"
  data_classification = "internal"
}
```

The outputs are the zone `id`, its `name` and `virtual_network_link_ids`
keyed by link name. Give the zone ID to the service owner. The zone alone
contains no endpoint record.

## Testing

For a quick check without a provider, run `python3 scripts/check_private_dns_inputs.py`
from the repository root. This checks only the [module inputs](../../modules/networking/private-dns-zone/README.md#testing).

Run these commands from this directory and the module directory separately.
Initialisation needs the locked provider package in a local mirror or access
to the Terraform Registry. The tests use mock providers and plan only.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Expect all checks to pass. The tests need a local provider process even when
mocked. A direct apply, re-plan and destroy of this example ran on 2026-12-15. No client test has run for this candidate.

### Acceptance for a later authorised run

1. Inspect the proposed changes. For a new deployment, expect one private DNS
   zone and exactly one link per selected VNet. Stop on any unexpected change,
   deletion or replacement.
2. Confirm the zone and link IDs, tags and link states after deployment. Check
   registration is off and resolution policy is `Default` for every link.
3. Have the service owner verify the approved endpoint and its zone group.
   From each intended client, resolve the normal service name and compare the
   result with the approved endpoint address. Check unrelated names still
   resolve as expected. Record the result against PSC-STD-004 and PSC-STD-005.
4. Test the authenticated service operation and verify any required denial of
   public access separately. Preserve sanitised results, the revision, test
   date, network role and recovery steps. Keep deployment evidence private.
5. If a client loses resolution, stop further changes. Have the owning teams
   restore the previous links and any missing endpoint records through their
   owning configurations, then repeat the client checks. Rehearse this before
   a planned replacement under PSC-STD-011 and PSC-STD-015.
