# Zonal Linux App Service

Host one Python 3.12 code app on a new Linux Premium plan.

## Overview

The three P1v3 workers incur charges even before code arrives. Replacing the app can change its identity and break grants.

The plan requests zone balancing across three workers. The app uses a system-assigned identity and routes application egress through the integration subnet.
HTTPS is mandatory. Both the application and deployment sites use a TLS 1.2 minimum. FTP and basic publishing credentials are disabled.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/linux_web_app.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable) before upgrading.

## Prerequisites

Check Premium and zone support on the target deployment unit. Reserve a subnet delegated to `Microsoft.Web/serverFarms`.
The network owner provides the production slot private endpoint and both application and deployment DNS records.
The workload owner supplies a signed release, persistent data storage, caller authentication and a representative health request. There are no extra slots.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `plan_name` | Name for a new Linux plan, 3 to 32 lowercase letters, digits or internal hyphens. |
| `subnet_id` | Existing integration subnet resource ID. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/app-service/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/app-service/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `plan_id` | Resource ID for worker monitoring. |
| `worker_count` | Initial Premium worker count. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#compute-appservice-standard) against the [resource standard](../../../../../architecture/standards/app-service.md).

## Testing

```sh
terraform fmt -check -recursive
terraform validate
terraform test
```

Tests use a mock provider and plan only. Azure tests are **NOT RUN**.
The [test cases](tests/requirements.tftest.hcl) exercise planned settings, input boundaries and invalid configurations.

## Contributing

The project accepts [draft pull requests](../../../../../CONTRIBUTING.md) through intake.

## Security

Review [GR-001, GR-002 and GR-003](../../../../../architecture/standards/all-resources/coverage.yaml) separately.
Confirm network isolation, transport and storage protection, and approved tag values on the live resources.
Keep state, plans, logs and identifiers private. The provider can record sensitive attributes even when outputs omit them.

## Licence

[MIT](../../../../../LICENSE).
