# Private Azure Bastion module

Prepare native client administration over a private path.

**Replacing a host interrupts sessions. Agree a tested alternate access path before any cutover.**

## Overview

Direct [AzureRM Bastion](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/bastion_host) uses Premium without a public address.
The module reads the existing AzureBastionSubnet and rejects a single IPv4 range smaller than /26 or any mixed address list.
The [private-only configuration](https://learn.microsoft.com/en-us/azure/bastion/private-only-deployment) requires Premium.

Exclude on-premises clients, IP-based access, shareable links and recording. Clipboard and transfer settings alone cannot prevent native client data movement.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/bastion/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `virtual_network_name` (string). Existing virtual network containing AzureBastionSubnet.
- `network_resource_group_name` (string). Existing network resource group.
- `scale_units` (number). Approved concurrent session capacity in whole units from 2 to 50.

Use a new host and an existing dedicated subnet in the deployment region. Grant subnet read and join permissions separately.
Stop until the network owner confirms the private host security rules, route compatibility, audit destination, capacity and zone support.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/networking/bastion-standard.md) for approval, verification and recovery steps.

- `id`. Host ID.
- `sku`. Host tier.
- `subnet_id`. Subnet used by the host.

Expect a Premium host with no public address. From a private Azure client, check a permitted native session by target resource ID.
Prove an unapproved identity cannot connect and the audit record arrives.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/bastion.md).
