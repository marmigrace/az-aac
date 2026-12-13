# Two workload route tables

**Offline example only.** Changing the next hop or replacing either table can break both paths. These tables suppress gateway-learned routes.

## Overview

This root calls the [route-table module](../../modules/networking/route-table/README.md)
once. It creates no subnet associations. It has no backend configuration.
Do not apply it as supplied.

## Prerequisites

Use Terraform 1.11 or later within major version 1 and AzureRM 4.81.0.
The resource groups must exist. Confirm Microsoft.Network is already registered.
Automatic provider registration is off. Any later deployment needs a reviewed
remote backend and scoped permissions. Keep credentials, real identifiers,
plans and state private.

## Usage

Supply these inputs at runtime. These synthetic values illustrate the mock
tests only. See the module for scope, ownership, outputs and recovery risks.
The root marks `routes` sensitive because it includes the next hop. Protect the
state even when Terraform hides that output.

```hcl
subscription_id     = "00000000-0000-0000-0000-000000000000"
location            = "australiaeast"
next_hop_ip_address = "203.0.113.10"
spokes = {
  source      = { name = "rt-source", resource_group_name = "rg-source", subnet_cidr = "192.0.2.0/24" }
  destination = { name = "rt-destination", resource_group_name = "rg-destination", subnet_cidr = "198.51.100.0/24" }
}
tags = { owner = "network", cost_centre = "example", environment = "test", data_classification = "internal" }
```

## Testing

Run the following commands separately in this directory and the module
directory. Initialisation needs the locked provider locally or registry access.
The mock tests use plans only and still require a working provider process.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Expect formatting and validation to succeed. The positive plans must match
the supplied inputs. The negative cases must reject invalid settings.
These checks provide no Azure evidence.

### Checks for a later authorised integration

1. Expect two route tables with one opposite-prefix route each. Reject
   changes to other tables, peerings or forwarding. Preserve both previous
   route sets and subnet associations.
2. Check each side with its owner. Exclude any subnet that relies on routes
   propagated from a gateway. Do not attach tables under the current forwarding
   restriction.
3. After a separately approved integration, compare both effective routes with
   the planned next hop. Correlate fresh allowed and denied flows with firewall
   logs. Test the return path and check for bypass. On failure, restore both
   original paths and repeat the checks.
