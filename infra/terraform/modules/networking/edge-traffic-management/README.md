# Traffic Manager priority routing module

Route DNS lookups to one of two public application sites.

**Deleting or renaming a referenced profile can leave dangling aliases. Remove external references and check cached answers before releasing the name.**

## Overview

Direct AzureRM resources keep the [profile](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/traffic_manager_profile)
and two [external endpoints](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/traffic_manager_external_endpoint)
in one small state. No shared DNS zone, proxy, certificate or response cache is managed here.
The generated DNS name and active probes are public even without a customer alias.
Each site must independently authenticate clients and enforce the approved transport policy.

## Prerequisites

Use Terraform 1.11 or later within 1.x.
The [example](../../../examples/edge-traffic-management/README.md) pins AzureRM 4.81.0. Provider references checked on 13 December 2026.
Before upgrading, compare replacement rules and defaults with the approved configuration. Repeat mock tests and review the resulting plan in an authorised lab.

- Supply `resource_group_name` and `tags` with nonblank `owner`, `environment`, `cost_centre` and `data_classification`.
- Start `name` with a lower-case letter. Use lower-case letters, digits and internal hyphens.
- Set `name` to an unused, globally unique DNS label of 3 to 63 characters.
- Give `endpoints` distinct `primary` and `secondary` hostnames. Confirm both are controlled public lab sites. Resolve the full alias chain to exclude loops back to this profile.
- Supply `probe_path` such as `/ready` on both hosts. Require unauthenticated, uncached 200 responses only while the application can serve traffic.
- Check that both sites allow Traffic Manager probes and accept their own hostnames on probes. Verify the application hostname on client requests. Agree certificate renewal ownership.

## Usage

Follow the [pattern](../../../../../architecture/patterns/networking/edge-global.md) for owner decisions and build gates.
Use `id` for monitoring, `fqdn` for isolated DNS tests and `priorities` to verify 1 for primary and 2 for secondary. Keep shared DNS unchanged.

Budget queries, monitoring, standby capacity and logs. Stop without owner consent for probes, approved public access and funding for both sites.

## Testing

Run from this directory using an approved provider mirror or cache.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Every [mock case](tests/baseline.tftest.hcl) must pass. These tests make no Azure calls.
EDGE-STD-008 tests check the HTTPS probe, expected status, timing and bypass flag. EDGE-STD-009 tests check priority and DNS lifetime. Check certificate validity, failover and application recovery separately.
GR-003 tests check the four tags and reject missing, blank or conflicting keys. The owner verifies actual cost allocation.
See the [standard](../../../../../architecture/standards/edge-traffic-management.md) for the remaining operating obligations.
