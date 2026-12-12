# Private Azure Container Apps module

Run one stateless HTTP app on a new zone-redundant Consumption workload profile.

## Overview

**Replacing the environment interrupts every app in it.** A name, region, group,
infrastructure subnet, environment type or zone change can force replacement.
Keep data outside replicas and retain the last working image by digest.

The [pattern](../../../../../architecture/patterns/containers/containerapps-standard.md)
selects a private endpoint and an external environment with public access off.
The app accepts traffic from outside its environment over this private path.
The image authenticates and authorises each request.

The Azure Verified Modules for the
[environment 0.6.0](https://github.com/Azure/terraform-azurerm-avm-res-app-managedenvironment/blob/v0.6.0/main.tf)
and [app 0.10.0](https://github.com/Azure/terraform-azurerm-avm-res-app-containerapp/blob/v0.10.0/main.tf)
use AzAPI. The [app outputs](https://github.com/Azure/terraform-azurerm-avm-res-app-containerapp/blob/v0.10.0/outputs.tf)
omit the image, scale rules and probes. Direct AzureRM resources let mock tests inspect those settings on the planned app.

## Prerequisites

- Use Terraform 1.11 or later within version 1 and AzureRM 4.81.0.
- Supply an existing group and two separate subnets in the chosen region. Reserve a delegated subnet for the environment.
- Ask the network owner to confirm the linked private zone, outbound routes, registry connectivity and quota.
- Grant the user-assigned identity pull access to the approved private repository.
  Confirm the registry accepts Azure Resource Manager audience tokens.
- Check the image rejects anonymous and unauthorised requests on the app port.
  Its separate HTTP listener on port 8081 must answer `/startup`, `/ready` and `/live` without redirects.

## Install

Run from this directory in a clean checkout. A trusted provider mirror supports offline use.

```sh
terraform init -backend=false -input=false
```

## Usage

Use the [example root](../../../examples/container-apps/README.md) for an authorised trial.
Review [inputs](variables.tf) and [outputs](outputs.tf) before planning.

```sh
terraform validate
```

| Inputs | Contract |
| --- | --- |
| `environment_name`, `app_name`, `location`, `resource_group_name`, `tags` | Lower-case region code. Use separate test and production environments. Include cost centre, owner, environment and data classification |
| `infrastructure_subnet_id`, `private_endpoint_subnet_id`, `private_dns_zone_id` | Supply full resource IDs. Use the regional Container Apps Private Link zone |
| `pull_identity_id`, `registry_login_server`, `image_repository`, `image_digest` | Supply the identity resource ID, registry host, path without a tag and SHA-256 digest |
| `revision_suffix`, `target_port`, `concurrent_requests` | Use a fresh suffix, port other than 8081 and threshold of 1 to 1,000 requests |
| `min_replicas`, `max_replicas` | Defaults 2 and 10. Use 2 to 30 inclusive with minimum no greater than maximum |
| `log_analytics_workspace_id` | Azure Monitor exports console and system logs to this existing workspace |

The replica and request caps are module choices. Each replica requests 0.5 virtual processor cores and 1 GiB of memory.
Confirm capacity during rollout. In Single mode, restore a prior digest with its compatible configuration and a new suffix.

## Repository Structure

`main.tf` defines the environment, log export and app. `network.tf` creates the endpoint and DNS zone group.
Outputs identify the environment, endpoint, diagnostic setting, app, ingress host, image and latest revision.

## Testing

```sh
terraform fmt -check -recursive
terraform test
```

Require every [mock run](tests/baseline.tftest.hcl) to pass. Repeat in the example.
Before upgrading the provider, check both peer flags in its source and review a protected replacement plan.
Run the [operating checks](../../../../../architecture/runbooks/container-apps.md) before release.

## Contributing

Draft pull requests need an implementation issue raised through [intake](../../../../../AGENTS.md).

## Security

The [standard](../../../../../architecture/standards/container-apps.md) also requires checks outside this module.
The attached identity can be available to application code. Limit its grants. No application secrets belong in these inputs.
Security and operations own Defender, alert routing, roles, log retention and the release decision.
Read back both peer encryption and peer authentication. The provider reads only the latter.

## Licence

See the [repository licence](../../../../../LICENSE).
