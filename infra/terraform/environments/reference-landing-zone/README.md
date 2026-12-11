# Reference landing zone: hub and spokes

This root ran once in Azure, on 11 December 2026, through the
[hub-spoke platform test kit](../../../tests/azure/hub-spoke-platform/README.md):
one hub, two spokes and four peerings in East US, then removed. The
[evidence](../../../tests/azure/hub-spoke-platform/evidence-2026-12-11.md) lists what
that run did and did not check. It built no firewall, gateway, route table or DNS.
The other checks are offline: `terraform validate`, `terraform test` with mock
providers, and `tflint`. A mock proves what the root sets in the plan. It does not
prove what Azure does.

This root builds one hub VNet and one or more spoke VNets, and peers each
spoke with the hub in both directions. It follows the build steps in the
[hub-spoke platform pattern](../../../../architecture/patterns/networking/hub-spoke-platform.md)
(steps 3, 4 and 8) and the
[standard](../../../../architecture/standards/hub-spoke-platform.yaml). The pattern
is guidance and [ADR-0001](../../../../architecture/standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended, not Accepted.

Each VNet comes from the
[VNet module](../../modules/networking/virtual-network/README.md). This root is
the only place that composes across modules.

## What it can break

Read this before you apply. This root stores no data.

- Removing a spoke from `spokes` deletes both of its peerings and its VNet.
  Traffic between that spoke and the hub stops at once. Follow
  [Remove a spoke](../../../../architecture/runbooks/hub-spoke-platform.md#remove-a-spoke).
- A peering can only be made between VNets whose ranges do not overlap. Changing
  the address space of a VNet that is already peered needs a sync on each
  remote peering. See
  [Change the address space of a peered network](../../../../architecture/runbooks/hub-spoke-platform.md#change-the-address-space-of-a-peered-network).
- Peered networks reach each other in full until you add deny rules. This root
  creates no network security group rules.
- Two Terraform states that manage one peering overwrite each other. Keep one
  state for these peerings (HUB-STD-029).

## What it does not build

No firewall, gateway, DNS, private endpoint, NAT gateway, flow log, alert, or
route table. Those belong to other rows. A subnet can carry an existing route
table through `route_table_id`, which the VNet module passes on. This root does
not create the route table.

## Prerequisites

- Terraform 1.9 or later, below 2.0.
- Providers `Azure/azapi` (`~> 2.12`, used by the Azure Verified Module inside
  the VNet module) and `hashicorp/azurerm` (`>= 4.81, < 5.0`).
- An existing resource group for the hub and one for each spoke. The root does
  not create them.
- One network security group for each non-reserved subnet you define (GR-001).
  The root does not create them. Pass their IDs in `subnets`.
- An approved address plan with no overlap (HUB-STD-001).
- Azure access for the peering deployer, with network write rights on the hub
  and spoke resource groups only. Authenticate in your own session. Never put
  credentials in code or variable files.

## Inputs

None of the region, names, ranges or tags has a default. The adopting
organisation supplies them.

| Variable | Needed | Meaning |
| --- | --- | --- |
| `subscription_id` | Yes | Subscription for all resources. Supply at run time. |
| `location` | Yes | One region for the hub and every spoke. |
| `tags` | Yes | `cost_centre`, `owner`, `environment`, `data_classification`, each not blank (GR-003). |
| `hub` | Yes | `name`, `resource_group_name`, `address_space`, optional `subnets`. |
| `spokes` | Yes | Map of spokes, each with the same fields as `hub`. At least one. |
| `peering_allow_forwarded_traffic` | No, default `false` | Forwarded traffic, both directions. |
| `peering_allow_gateway_transit` | No, default `false` | Sets gateway transit on the hub side. |
| `peering_use_remote_gateways` | No, default `false` | Sets use of remote gateways on the spoke side. Needs a hub gateway, which this root does not create. |

Each subnet takes `name`, `address_prefixes`, `network_security_group_id` and
optional `route_table_id`. Default outbound access is off, as in the module.

Example values, using documentation ranges, in `example.tfvars` outside version
control:

```hcl
subscription_id = "<subscription-id>"
location        = "<region>"
tags = {
  cost_centre         = "<value>"
  owner               = "<value>"
  environment         = "<value>"
  data_classification = "<value>"
}
hub = {
  name                = "<hub-vnet-name>"
  resource_group_name = "<hub-resource-group>"
  address_space       = ["192.0.2.0/24"]
}
spokes = {
  a = {
    name                = "<spoke-vnet-name>"
    resource_group_name = "<spoke-resource-group>"
    address_space       = ["198.51.100.0/24"]
  }
}
```

Outputs: `hub_id`, `hub_subnet_ids`, `spoke_ids`, `spoke_subnet_ids`,
`hub_to_spoke_peering_ids` and `spoke_to_hub_peering_ids`.

## State management

This example uses local state, and has no backend block. The state backend is
an open decision ([issue #38](https://github.com/marmigrace/azure-aac/issues/38)).
The adopter supplies a protected remote backend before any real use, with one
state for the peerings (HUB-STD-029). Never commit state, plan files or
`*.tfvars`. The lock file `.terraform.lock.hcl` is committed. It covers darwin,
linux and windows.

## Guardrails and requirements

| ID | What this root does |
| --- | --- |
| HUB-STD-001 | Rejects overlapping ranges across the hub and spokes, and a hub or spoke with no range. The VNet module checks overlap inside one VNet. Overlap with networks outside this root is not checked. |
| HUB-STD-002 | One peering in each direction for every spoke, with virtual network access allowed. |
| HUB-STD-007 | Forwarded traffic is off on both directions unless `peering_allow_forwarded_traffic` is true. |
| HUB-STD-008 | Gateway transit and remote gateways are off unless their inputs are true. |
| GR-001, GR-003 | Enforced by the VNet module: a network security group on each non-reserved subnet, and the four required tags. |

Other HUB-STD lines (deny rules, routes, DNS, alerts, recovery, limits,
ownership) are not set by this root. The pattern's inheritance table says where
each is delivered.

## Validation

Run from this directory. Nothing here contacts Azure.

```sh
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
terraform test
tflint
```

Each test run is named after the requirement it checks, such as
`HUB_STD_002_peering_both_directions`. It worked if `terraform test` reports
every run as passed.

To check a real plan, supply your own inputs, run `terraform plan -out plan.tfplan`
and read the plan before any apply. Reject a plan that deletes a peering or a
VNet unless the change record says so. After a test deployment, check each side
with `az network vnet peering list` as in build step 8 of the pattern. It worked
if every row shows `Connected`, `allowVirtualNetworkAccess` true and the other
three settings false.

## Operator responsibilities

- Supply region, names, ranges and tags. Record the address plan before you
  peer (HUB-STD-001).
- Add deny rules and allow rules from the flow matrix before any workload
  connects (HUB-STD-004). This root adds none.
- Limit write access on the hub, peerings and rules to the network operator
  group (HUB-STD-012).
- Supply the remote state backend and keep one state per peering.
- Check peering limits and route limits against current Azure limits for each
  spoke (HUB-STD-026, HUB-STD-027).
- Review drift, peering state and cost on the intervals you set.
