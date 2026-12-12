# Microsoft Foundry account and project module

Create a private AIServices account and one project. Only an explicit model object requests a deployment.

**Account removal can destroy every child. The example disables immediate purge. Other callers must set `features.cognitive_account.purge_soft_delete_on_destroy = false`. Do not promise restoration or immediate name reuse.**

## Overview

Use direct AzureRM resources to constrain the account kind, project settings and optional Standard deployment independently. This avoids bringing in agent dependencies or a legacy hub.

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Check the [pattern](../../../../../architecture/patterns/ai/foundry-standard.md) before choosing this configuration.

- Supply an unused `name` for the account and custom subdomain, `resource_group_name`, `location`, `project_name` and `tags`. Use 2 to 64 letters, digits, hyphens or underscores for the project, starting with a letter or digit.
- Keep `model = null`. A deployment needs a separate decision on `deployment_name`, `name`, exact `version`, positive whole `capacity` units and an existing approved `rai_policy_name`.
- Check Standard availability, applicable geography, quota units and model retirement. Confirm instant access and Auto restrictions independently. Do not infer zero model access from the deployment count.
- Confirm Microsoft.CognitiveServices registration and scoped account and project rights. Grant deployment rights only for an approved opt-in. The network owner supplies approved private connectivity and DNS.
- Use nonblank `cost_centre`, `owner`, `environment` and `data_classification` tags. Use 3 to 63 lower-case letters, digits and interior single hyphens for the service name, starting with a letter.

## Usage

Start from the [isolated example](../../../examples/microsoft-foundry/README.md). The [input definitions](variables.tf) are the contract.

Use `account_id` for network handover and `project_id` for scoped access. Confirm `project_name` and nullable `deployment_id`. The deployment belongs to the account. No role grants are created.

Compare token charges, allocated capacity, monitoring and endpoint hours. Stop without an approved geography, quota, budget or safety policy for inference.

## Testing

Run locally with the provider available and no cloud credentials.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Test project-only and opt-in plans, identity, network access, version and capacity. No mock proves model availability, policy suitability or actual cost.
Check the [mock cases](tests/baseline.tftest.hcl) and [operating steps](../../../../../architecture/runbooks/microsoft-foundry.md) before changing defaults.

## Security

Use restricted, encrypted state. Review provider changes for replacements, network defaults, permissions and deletion behaviour before refreshing the lock.
Repeat the negative cases and inspect a saved plan before any authorised deployment.

Provider resources checked on 13 December 2026 include [cognitive_account](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_account), [cognitive_account_project](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_account_project), [cognitive_deployment](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_deployment).
