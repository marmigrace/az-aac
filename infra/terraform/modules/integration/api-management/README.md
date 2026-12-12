# Internal API Management module

Create a new Developer gateway on a dedicated test subnet.

## Overview

**Never point creation at a populated service.** During initial provisioning the provider removes sample APIs, products and subscriptions.
Freeze imports until the new service is ready. Changing the configured subnet or leaving Internal mode forces replacement in this provider.
Build a second service, migrate the APIs and identity grants, and test before switching DNS.

Internal virtual network injection controls gateway reachability. The public management path still needs restricted access.
The direct management interface and public sign-up are disabled. A sign-in redirect does not turn off the portal.
The operator must disable that portal and verify denial before admitting APIs.

The [verified service module 0.10.0](https://github.com/Azure/terraform-azurerm-avm-res-apimanagement-service/blob/v0.10.0/main.tf)
also manages settings through AzAPI. Direct [AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management)
keeps the identity, protocol switches and subnet visible to plan assertions in one provider.
The candidate does not control TLS 1.3 or attach an API policy.

## Prerequisites

Use Terraform 1.11 or later within version 1 and the pinned AzureRM 4.81.0 provider.
Read the [pattern](../../../../../architecture/patterns/integration/apim-standard.md) and the [standard](../../../../../architecture/standards/api-management.md).
Use a fresh name and a dedicated, undelegated subnet with an approved network security group.
Provide the service management route and return path. Configure exact gateway DNS records separately.
Confirm firewall, name resolution and trust from the gateway to the intended backend independently.
Use the example provider features to prevent automatic purge and recovery.
Keep secrets and custom certificates out of this module.

## Install

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/api-management/README.md). Check this module separately.

```sh
terraform validate
```

| Input | Contract |
| --- | --- |
| `resource_group_name`, `location` | Existing group and approved Azure public cloud region code |
| `log_analytics_workspace_id` | Existing workspace resource ID with agreed retention |
| `name`, `publisher_name`, `publisher_email` | Unused service name, publisher and monitored mailbox |
| `subnet_id` | Dedicated subnet in the service subscription and region |
| `tags` | Use `dev` or `test` for environment. Production is rejected |

Publish only `service_id`, `name`, `resource_group_name`, `gateway_url`, `private_ip_addresses`, `principal_id`, `sku_name` and `network_type` to the approved inventory.
An API team verifies the service ID and targets its own API revision using `api_management_name`, `resource_group_name` and `api_name`.
Give one team control of the [API policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management_api_policy).
Keep parent controls in the effective policy. Require caller authentication and a separately authorised backend identity.
An AI gateway needs its own feature review. This module creates no APIs or AI policies.

Supply non-blank `cost_centre`, `owner`, `environment` and `data_classification` values. Verify the approved vocabulary separately.

## Repository Structure

[Resources](main.tf), [inputs](variables.tf), [outputs](outputs.tf) and [mock tests](tests/baseline.tftest.hcl) define this contract.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Use only the supplied plan tests with the mock provider. Run them in both directories.
A pass cannot establish live connectivity, effective access, recovery or cost.

## Contributing

Open a draft pull request linked to the implementation issue. A second reviewer checks the standard before merge.

## Security

Recheck legacy cipher flags, portal settings, state sensitivity and soft deletion on any provider upgrade.
Do not purge on rollback. Use the release history and a separate restore target.
No service-specific GR-001, GR-002 or GR-003 policy suite checks the planned instance.
Treat tenant access keys in state as secrets.

## Licence

See the [repository licence](../../../../../LICENSE).
