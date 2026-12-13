# Offline example for a private registry endpoint

Plan one manual ACR endpoint request with an existing subnet and private DNS zone.

**Do not apply this example.** It has no remote backend. Replacing or deleting
the endpoint can remove DNS records and interrupt pulls. Keep the source
registry, subnet, zone and network links under their existing owners.

## Overview

This root calls the [private endpoint module](../../modules/networking/private-endpoint/README.md)
once. It uses Terraform 1.11 or later within major version 1 and AzureRM
4.81.0. All test runs use a mock provider and plan only.

## Prerequisites

Use an existing Premium Azure Container Registry (ACR), virtual network subnet
and `privatelink.azurecr.io` zone in Azure public cloud. Confirm the endpoint
subscription matches the subnet subscription. The registry and DNS owners
supply their own full resource IDs. The example disables automatic provider
registration. Verify `Microsoft.Network` registration before any later deployment.
For a registry in a different subscription or tenant, also confirm
`Microsoft.ContainerRegistry` registration in the endpoint subscription.
Review the [module prerequisites](../../modules/networking/private-endpoint/README.md#prerequisites)
for address capacity, endpoint costs and DNS charges.

## Usage

These synthetic inputs illustrate the shape used in the mock tests.
The all-zero subscription is a placeholder. Never commit actual identifiers.

```hcl
subscription_id     = "00000000-0000-0000-0000-000000000000"
name                = "pep-example-test"
resource_group_name = "rg-example-test"
location            = "australiaeast"
subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
target = {
  service     = "container-registry"
  resource_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.ContainerRegistry/registries/crexampletest001"
}
private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test/providers/Microsoft.Network/privateDnsZones/privatelink.azurecr.io"
ownership_confirmed = true
tags = {
  cost_centre         = "shared"
  owner               = "network"
  environment         = "test"
  data_classification = "internal"
}
```

All inputs are required. The example returns the endpoint `id`,
`private_dns_zone_group_id` and requested `connection`. The test fixture assumes
sole ownership. Check the real inventory, state owners and record lifecycle
before setting `ownership_confirmed` in a deployment composition.

## Testing

Run these commands separately in this directory and the
[module directory](../../modules/networking/private-endpoint/README.md).
Initialisation needs the locked provider package from a mirror or registry.
Mock plans still require the provider schema.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Expect 17 module cases and two example cases. Check that the plan contains
one endpoint, one manual `registry` request and a single group for the
specified zone. Reject any change to the registry, subnet, zone or links.
The negative cases include a conflicting owner, wrong service, invalid
resource IDs, wrong zone, missing tags and a mismatched endpoint subscription.

## Security

For a separately authorised test, use a reviewed composition with protected
state. Obtain explicit registry owner approval and confirm the connection
is approved. Check the normal login and data names from each intended network.
Test a fresh private pull by digest, a denied identity and denied public access.

Follow the [private access checks](../../../../docs/architecture/network-foundations/private-connectivity-checks.md)
for logging, recovery, evidence and teardown. Remove only test-owned resources.
Verify unaffected DNS names and retain sanitised results. No live result is
established by this example.
