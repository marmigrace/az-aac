# Isolated VM Image Builder template

Register a pinned Ubuntu image template for candidate builds in one region.

## Overview

The root creates a template with automatic builds disabled. A separately authorised build incurs staging and image storage costs.
Deleting the deployment record keeps the nested template. Inspect the staging group and candidate outputs before any cleanup.

The resource uses `Microsoft.VirtualMachineImages/imageTemplates@2024-02-01`. It pins Canonical Ubuntu 22.04 Gen2 and checks that `/etc/os-release` exists.
A later build uses `Standard_D2s_v5` with a 90-minute limit and places one candidate replica in the same region.
The candidate is excluded from latest. This is a source-image smoke test with no downloaded scripts, package installation, promotion or release.

The pinned provider lacks a dedicated resource for this service. This module uses one incremental Azure Resource Manager template through AzureRM.
Set `features.template_deployment.delete_nested_items_during_deletion = false` in every calling provider configuration.
The example sets it explicitly. A removed deployment can leave resources running and billable.
Use a new deployment name and reconcile nested resources separately. Check drift in Azure before changing the template.
The template rejects tags starting with an opening square bracket to keep them out of expression syntax.
Mock tests inspect the encoded template. Only Azure can confirm the resource API accepts the payload.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/resource_group_template_deployment.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/templates/microsoft.virtualmachineimages/2024-02-01/imagetemplates) before upgrading.

## Prerequisites

Supply two distinct subnets in the same virtual network. Reserve and delegate the container subnet separately.
Verify the regional Marketplace version, VM quota, staging permissions, egress restrictions and an existing candidate gallery image definition.
Restrict the build identity to its duties. It must have no production publishing rights. Isolate candidate readers from production consumers.

All inputs are required. The name limits below are profile restrictions. Check Azure availability and regional support separately.
Use the approved `owner`, `cost_centre`, `environment` and `data_classification` values at creation.
Supply up to 50 tags with keys unique regardless of case. Keys must be 1 to 512 characters with no outer spaces or `< > % & ? / :` characters.
Use non-blank values up to 256 characters.

| Input | Meaning |
| --- | --- |
| `name` | Lowercase name, 3 to 32 characters, starting with a letter and ending in a letter or digit. |
| `resource_group_name` | Name of the existing resource group. |
| `location` | Approved lower-case region code without spaces. |
| `identity_id` | Resource ID of the existing user-assigned managed identity. |
| `build_subnet_id` | Existing private subnet resource ID for the build VM. |
| `container_subnet_id` | Separate delegated subnet ID on the same network for the build container. |
| `candidate_image_id` | Existing candidate gallery image definition ID without a version. |
| `image_version` | Pinned Ubuntu 22.04 Gen2 Marketplace version, three numeric components. |
| `tags` | Approved non-blank tags including owner, cost_centre, environment and data_classification. |

## Install

Use Terraform 1.9 or later within 1.x and the pinned AzureRM 4.81.0 provider. Run from this directory in a clean checkout.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [single-service example](../../../examples/vm-image-builder/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/vm-image-builder/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Deployment record ID, distinct from the nested Azure resource. |
| `template_name` | Name of the resource declared in the template. |
| `image_version` | Exact source version in the template. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#compute-imagebuilder-standard) against the [resource standard](../../../../../architecture/standards/vm-image-builder.md).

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
