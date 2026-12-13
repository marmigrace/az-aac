# Internal TCP Load Balancer module

Prepare a private TCP listener and a backend pool for a regional service.

**Replacement can change the private address and drop connections. Drain clients and retain the old pool until checks pass.**

## Overview

Direct [AzureRM Load Balancer resources](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/lb) leave backend membership with the network interface owners.
This profile fixes the regional Standard tier, three frontend zones and one TCP rule with a matching probe.
During maintenance, [drain existing TCP sessions](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview) as well as checking probe health. A failed probe can leave existing connections open.

A successful TCP probe does not verify a certificate or application health. This component creates no Web Application Firewall or outbound path.

## Prerequisites

Use Terraform 1.11 or later within 1.x and AzureRM 4.81.0 within 4.x.
The [example](../../../examples/regional-traffic-management/README.md) pins the provider. All inputs are required.

- `name` (string). New resource name. Start with a letter and use 3 to 40 lower-case letters, digits or internal hyphens.
- `resource_group_name` (string). Existing group for the new resources.
- `location` (string). Approved Azure region in short form. Check service and zone support before use.
- `tags` (map(string)). Tags including owner, environment, cost_centre and data_classification.
- `subnet_id` (string). Frontend subnet.

Confirm the subnet is in the same subscription and region with three supported zones. Reserve capacity for failover.
Check frontend access, probe rules and separate backend encryption before attaching any interface.

## Usage

Use the example from an isolated checkout. See the [pattern](../../../../../architecture/patterns/networking/loadbalancing-regional.md) for approval, verification and recovery steps.

- `id`. Regional load balancer ID.
- `backend_pool_id`. Pool ID for separately managed interfaces.
- `frontend_address`. Assigned private address for the DNS owner.

Expect one private listener on port 443 and an empty pool. Attach test backends separately before checking permitted and denied client paths.
Verify healthy traffic during loss of one backend, then restore it.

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
See [guardrail coverage](../../../../../architecture/standards/all-resources/coverage.yaml) and the [service standard](../../../../../architecture/standards/regional-traffic-management.md).
