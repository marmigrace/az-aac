# StandardV2 NAT Gateway module

Reserve an explicit outbound address for a regional network.

**Replacing the gateway or address can end existing connections and invalidate external allow lists. Stage a separate cutover.**

## Overview

Direct [AzureRM NAT Gateway](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/nat_gateway) and [public IP](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/public_ip) resources fix both tiers without taking ownership of a subnet.
The module omits zones and links one static IPv4 address.
Check the [matching public address requirement](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku) before assigning a StandardV2 gateway.

This module changes no subnet association. It does not provide filtering, transport encryption or proof of the effective route.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/nat-gateway/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `public_ip_name` (string). New static StandardV2 IPv4 address name.
- `idle_timeout_minutes` (number). Gateway TCP idle timeout in whole minutes from 4 to 120.

Check StandardV2 availability, known restrictions and quotas for this region and workload. Approve the public address and verify peak connection demand fits one address.
Budget for the gateway, processing and public address.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/networking/natgateway-standard.md) for approval, verification and recovery steps.

- `id`. Gateway ID after the public address association.
- `public_ip_id`. Associated address ID.
- `outbound_address`. Allocated outbound address for authorised recipients.

Expect one gateway, one public address and their association. Before attaching a test subnet separately, review effective routes and filtering.
Check the observed source address, blocked destinations, failed connections and client recovery.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/nat-gateway.md).
