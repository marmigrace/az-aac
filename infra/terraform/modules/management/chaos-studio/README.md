# Chaos Studio Workspace module

Prepare a Workspace scoped to one dedicated test group without creating or running any scenarios.

**Removing the deployment can delete nested resources with default provider settings. The example retains the Workspace. Plan separate clean-up and preserve any reports first.**

## Overview

AzureRM 4.81.0 exposes classic experiments. An [incremental group template](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/resource_group_template_deployment) uses the [Workspace API](https://learn.microsoft.com/en-us/rest/api/chaosstudio/workspaces/create-or-update?view=rest-chaosstudio-2026-11-01) without adding another provider.
The template can discover only its deployment group. Tags enter as a separate object parameter.

The confirmation is an operator assertion. Mock plans cannot validate the ARM API or discover unexpected group members. Terraform tracks the deployment record and can miss nested drift.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/chaos-studio/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Workspace region. Check residency for discovery data and reports.
- `tags` (map(string)). Use environment=test with owner, cost_centre and data_classification.
- `isolated_group_confirmed` (bool). Confirm the entire deployment group is a dedicated test scope with no shared or production resources.

Use a fresh Workspace name and an isolated group tagged for test. Check [deployment regions](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-region-availability) and Microsoft.Chaos registration.
Stop if any group member falls outside the approved inventory. Recheck after membership changes. Do not authorise faults through this example.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/management/chaos-standard.md) for approval, verification and recovery steps.

- `deployment_id`. Deployment record ID, separate from the Workspace.
- `id`. Workspace ID returned by the deployment.
- `mode`. Incremental deployment mode.

Review the decoded template before deployment. Expect one Workspace only, no role changes and no scenario runs. Inspect the actual scope afterwards.
Keep the example provider setting that retains nested resources. Removal and renaming can leave a Workspace behind.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/chaos-studio.md).
