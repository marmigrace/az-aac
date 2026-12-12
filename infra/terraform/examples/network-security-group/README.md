# One workload security group

**Offline example only.** Removing a rule can interrupt clients or expose a peer. Changing the group name, region or resource group replaces the NSG.

## Overview

This root calls the [network-security-group module](../../modules/networking/network-security-group/README.md)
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

```hcl
subscription_id     = "00000000-0000-0000-0000-000000000000"
name                = "nsg-workload-test"
resource_group_name = "rg-example-test"
location            = "australiaeast"
subnet_cidr         = "192.0.2.0/24"
peer_cidrs          = ["198.51.100.0/24", "203.0.113.0/24"]
rules = [
  {
    name             = "allow-web"
    flow_id          = "flow-web"
    priority         = 100
    direction        = "Inbound"
    protocol         = "Tcp"
    local_cidr       = "192.0.2.10/32"
    peer_cidr        = "198.51.100.10/32"
    destination_port = 443
  },
  {
    name             = "allow-dns"
    flow_id          = "flow-dns"
    priority         = 4094
    direction        = "Outbound"
    protocol         = "Udp"
    local_cidr       = "192.0.2.20/32"
    peer_cidr        = "203.0.113.20/32"
    destination_port = 53
  }
]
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

1. Expect one NSG, two peer denies and one allow per authorised initiation.
   Reject extra rules, wider prefixes, unexpected replacements or a missing peer.
2. Give the NSG ID to the subnet owner. Confirm the association and read
   effective interface, subnet and security admin rules.
3. Test fresh approved and prohibited connections in each direction. Include
   required local and platform traffic. Confirm the expected point of denial.
   Record existing session handling. Restore the reviewed rules and repeat
   the tests on any unexpected result.
