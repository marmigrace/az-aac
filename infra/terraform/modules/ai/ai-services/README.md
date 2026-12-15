# Document Intelligence account

Use one S0 Document Intelligence account for prebuilt document analysis.

## Overview

Changing the account kind or custom subdomain can require replacement. The example disables purge on removal.
Other callers must also set `features.cognitive_account.purge_soft_delete_on_destroy = false`. Do not depend on immediate name reuse.

The account kind is `FormRecognizer` with a custom subdomain, system-assigned identity, restricted outbound connectivity and no trusted-services bypass.
Public network access and local keys are disabled. Use direct submission of synthetic document bytes.
The profile excludes remote document URLs, storage integrations, model training, Foundry projects and generative model deployments.

The module uses the provider directly to test the selected settings and keep shared dependencies outside this resource boundary.
Check the [AzureRM 4.81.0 resource arguments](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/cognitive_account.html.markdown)
and [Microsoft guidance](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/authentication/managed-identities-secured-access) before upgrading.

## Prerequisites

Approve the API, data classification, processing location, usage limits and representative acceptance samples.
Check service availability, the selected API version and outbound restriction support. Stop if the region cannot honour these controls.
Supply private DNS, a private endpoint and scoped Microsoft Entra permissions for the calling identity.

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

Use the [single-service example](../../../examples/ai-services/README.md) to review the provider settings and deployment inputs.

```sh
cat ../../../examples/ai-services/main.tf
```

| Output | Meaning |
| --- | --- |
| `id` | Azure resource ID for the platform owner. |
| `name` | Resolved service name. |
| `kind` | Single service kind. |
| `custom_subdomain_name` | Subdomain for private DNS planning. |

## Repository Structure

Review the [resource definitions](main.tf), [variables](variables.tf), [outputs](outputs.tf) and [constraints](terraform.tf).
Check the [profile](../../../../../architecture/pattern-catalogue.md#ai-services-standard) against the [resource standard](../../../../../architecture/standards/ai-services.md).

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
