# Event Grid namespace and topic

Create a Standard namespace and one namespace topic for the private pull design.

## Overview

Removing the topic can lose pending events. Archive payloads and reconcile outstanding deliveries before changing a topic or shortening retention.

The namespace has a system-assigned identity and public access disabled. The topic has a separate retention window.
The pinned provider has no dedicated namespace queue-subscription resource. This root stops before subscription creation.
There is no Basic push path, webhook, dead-letter destination, consumer or publish permission.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/eventgrid_namespace.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/event-grid/configure-private-endpoints-pull) before upgrading.

## Prerequisites

Size throughput against measured fan-out and quota. The network owner supplies a namespace private endpoint and DNS.
Keep the namespace network protocol preference at IPv4 and confirm it before creating the endpoint.
Before publishing, provide a queue subscription, filtered event contract and an authorised managed identity for protected Blob dead-letter writes.
Check delivery permissions, consumer settlement and the independent dead-letter retention period.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `topic_name` | Namespace topic name, 3 to 32 lowercase letters, digits or internal hyphens, starting with a letter. |
| `capacity` | Requested throughput units, 1 to 40 subject to quota. |
| `retention_days` | Topic retention, 1 to 7 whole days. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/event-grid/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/event-grid/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `topic_id` | Namespace topic resource ID for subscriber onboarding. |
| `topic_name` | Namespace topic name. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#integration-eventgrid-standard) against the [resource standard](../../../../../architecture/standards/event-grid.md).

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
