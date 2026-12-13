# Virtual WAN hub module

Prepare one Standard WAN and an unconnected regional hub.

**Changing hub addressing can force replacement. Export routing and all dependencies before approving a replacement or removing a hub.**

## Overview

Direct AzureRM [WAN](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_wan) and [hub](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_hub) resources avoid implicit connections.
This profile starts with two router units and no branch-to-branch connectivity. Keep the VPN encryption setting enabled.
Budget for Standard before rollout. A [downgrade to Basic](https://learn.microsoft.com/en-us/azure/virtual-wan/virtual-wan-about) is unavailable.

Branch settings alone cannot guarantee isolation. Gateways, routing policies, connections, inspection and failover are external.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/virtual-wan/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `hub_name` (string). New hub name.
- `hub_prefix` (string). Canonical, non-overlapping IPv4 /23 from the private address plan. The mock uses a reserved benchmark range.

Confirm the /23 fits the gateway and inspection plan. Compare it with all current and planned hub, branch and spoke networks.
Approve hub charges before starting, including charges while no connections exist.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/networking/vwan-standard.md) for approval, verification and recovery steps.

- `id`. WAN ID.
- `hub_id`. Regional hub ID for later connection review.
- `hub_prefix`. Reserved hub address space.

Expect one WAN and one unconnected hub. Check provisioning state and export routes before choosing routing intent or custom tables.
Test forwarding and isolation in both directions before allowing consumer traffic.

## Testing

Run these offline checks in this directory.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Expect all mock plans and rejection cases to pass. Repeat before upgrading, then review provider changes and replacement risks.
There is no live Azure result for this profile.

## Security

The operator must check access and encryption for every dependency. No role assignments or policy changes are included.
Tags are checked as inputs. The module has no dedicated automated guardrail suite.
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/virtual-wan.md).
