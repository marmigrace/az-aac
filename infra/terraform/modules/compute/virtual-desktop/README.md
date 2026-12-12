# Pooled Azure Virtual Desktop module

Publish a desktop application group to a private workspace for an externally operated host fleet.

**Replacing a pool or workspace can break sessions and feeds. Drain the hosts and confirm profile recovery before removing the old deployment.**

## Overview

The [host pool](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_desktop_host_pool)
uses breadth-first balancing and disables public access.
The [workspace](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_desktop_workspace)
also disables public access. The module creates one desktop
[application group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_desktop_application_group)
and its [association](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_desktop_workspace_application_group_association).
Direct AzureRM resources isolate these four objects from virtual machines (VMs), join credentials, user entitlement and shared discovery.
Confirm the deployment scope before creation. The pinned provider exposes no selector for it.

## Prerequisites

Use Terraform 1.11 or later within 1.x.
The [example](../../../examples/virtual-desktop/README.md) pins AzureRM 4.81.0. Provider references checked on 13 December 2026.
Before upgrading, compare replacement rules and defaults with the approved configuration. Repeat mock tests and review the resulting plan in an authorised lab.

- Supply `resource_group_name` and `tags` with nonblank `owner`, `environment`, `cost_centre` and `data_classification`.
- Start `name` with a lower-case letter. Use lower-case letters, digits and internal hyphens.
- Set `location` and a 3 to 48 character `name` for the pool. The workspace adds `-ws` and the application group adds `-desktop`.
- Supply `host_subnet_id` and at least two distinct VM resource IDs in `session_host_ids`. The compute owner verifies actual attachment, image, zone, egress and registration.
- Set `max_sessions` to a measured whole number from 1 to 999999 per host. Equal-sized hosts must cover `required_sessions` after losing one host.
- Have the network owner arrange private feed and connection endpoints with DNS. Protect the separate global discovery workspace throughout.
- Confirm approved groups, multifactor authentication, licences, profile recovery and a scaling schedule before assigning any users.

## Usage

Follow the [pattern](../../../../../architecture/patterns/compute/virtualdesktop-standard.md) for owner decisions and build gates.
Use `host_pool_id`, `workspace_id`, `application_group_id` and `association_id` for the private connectivity and access reviews. Reconcile `host_handover` with actual VM inventory. No host is registered here.

Budget VM uptime, licences, private endpoints, profile storage, backup and telemetry. Stop without a funded test window, eligible users, private connectivity or recovery evidence.

## Testing

Run from this directory using an approved provider mirror or cache.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

Every [mock case](tests/baseline.tftest.hcl) must pass. These tests make no Azure calls.
AVD-STD-006 tests check nominal capacity. AVD-STD-012 checks automatic VM start is off. GR-001 tests check pool and workspace settings. Subnet rejection does not test AVD-STD-001 inbound access.
GR-003 tests check the four tags and reject missing, blank or conflicting keys. The owner verifies actual cost allocation.
See the [standard](../../../../../architecture/standards/virtual-desktop.md) for the remaining operating obligations.
