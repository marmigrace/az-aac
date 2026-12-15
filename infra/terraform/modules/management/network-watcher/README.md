# Virtual network flow log module

Send a single virtual network flow log through an existing regional Network Watcher.

**The provider warns that creating the log can overwrite storage lifecycle rules. Stop unless the account is empty, dedicated and has no existing rules.**

## Overview

Direct [AzureRM flow logging](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/network_watcher_flow_log) keeps the regional watcher outside this state.
Only a whole virtual network can be targeted. Positive retention is mandatory and shortening it can delete evidence.
Check [flow log coverage](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) for the selected workloads before depending on those records.

The confirmation records an operator decision. Terraform does not read the account policies or check region alignment. Connection monitoring, packet capture and traffic analytics are separate.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/network-watcher/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `network_watcher_name` (string). Existing regional watcher name in resource_group_name.
- `virtual_network_id` (string). Virtual network to monitor.
- `storage_account_id` (string). Dedicated Standard StorageV2 destination.
- `dedicated_storage_confirmed` (bool). Confirm a dedicated empty account with no existing lifecycle rules at onboarding.
- `retention_days` (number). Approved retention in whole days from 1 to 365 under this profile.

Check registration of Microsoft.Insights and Microsoft.Network. Use the watcher group for the deployment and the same region and subscription for every dependency.
Verify encryption, restricted network access and storage writes. Keep the onboarding confirmation tied to the account and review its rules on later changes.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/management/networkwatcher-standard.md) for approval, verification and recovery steps.

- `id`. Flow log ID.
- `target_resource_id`. Network under observation.
- `retention_days`. Requested storage retention in days.

Expect one enabled flow log. Inspect effective retention and verify fresh allowed and denied test records after provisioning or a storage key change.
Preserve evidence before reducing retention or stopping the log.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/network-watcher.md).
