# API Center evaluation inventory

Create an empty API Center for an isolated evaluation.

## Overview

The example keeps the service when the deployment record is removed. Check ongoing charges and ownership separately. Never reuse an existing service name.

The embedded resource uses `Microsoft.ApiCenter/services@2024-03-01` and empty properties. This API contract does not select a pricing plan.
Confirm the actual tier after provisioning. Require a separately verified Standard plan before production use.
This example does not register APIs, create a workspace, configure a portal or enable publishing.

The pinned provider lacks a dedicated resource for this service. This module uses one incremental Azure Resource Manager template through AzureRM.
Set `features.template_deployment.delete_nested_items_during_deletion = false` in every calling provider configuration.
The example sets it explicitly. A removed deployment can leave resources running and billable.
Use a new deployment name and reconcile nested resources separately. Check drift in Azure before changing the template.
The template rejects tags starting with an opening square bracket to keep them out of expression syntax.
Mock tests inspect the encoded template. Only Azure can confirm the resource API accepts the payload.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/resource_group_template_deployment.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/templates/microsoft.apicenter/2024-03-01/services) before upgrading.

## Prerequisites

Agree a registration owner, plan, location and inventory boundary. Check inherited access and anonymous portal visibility.
Require a documented network decision before creation. Do not add private metadata without approved pathways and tested sign-in restrictions.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/api-center/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/api-center/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Deployment record ID, distinct from the nested Azure resource. |
| `service_name` | Name of the resource declared in the template. |
| `deployment_name` | Deployment name for resource reconciliation. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#integration-apicenter-standard) against the [resource standard](../../../../../architecture/standards/api-center.md).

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
