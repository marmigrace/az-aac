# DDoS Network Protection module

Prepare one protection plan and an attack-status alert for each supplied public address.

**Removing a plan or alert can leave addresses exposed or silence incident notifications. Obtain owner approval and verify replacement coverage first.**

## Overview

Direct [AzureRM protection plan](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/network_ddos_protection_plan) and [metric alerts](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/monitor_metric_alert) keep network ownership separate.
Each public IP gets one enabled alert using the maximum attack indicator and a threshold of one.
Use [attack status](https://learn.microsoft.com/en-us/azure/ddos-protection/alerts) to identify reported attacks. Traffic volume alone can be misleading.

Creating the plan does not associate any network. The operator must reconcile the inventory, configure mitigation logs and review unsupported ingress paths.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/ddos-protection/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `action_group_id` (string). Action group with a tested receiver.
- `public_ip_ids` (map(string)). Map of stable short labels to existing public IP IDs in the plan subscription.

Approve recurring plan and alert charges. Verify every address is eligible and inventory all exclusions.
Confirm the action group has a tested responder. Allow reads of the monitored addresses and the receiver, plus writes to plan and alerts.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/networking/ddos-standard.md) for approval, verification and recovery steps.

- `id`. Plan ID to supply to the virtual network owner.
- `alert_ids`. Alert IDs keyed by public address label.

Expect one plan and one enabled rule per address. Pass the plan ID to the virtual network owner for association in the owning configuration.
Verify effective protection and notification separately. Use approved test procedures only.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/ddos-protection.md).
