---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Publish a pooled desktop through Azure Virtual Desktop

Guidance, version 0.1, 13 December 2026. Desktop platform owner.
Catalogue `compute-virtualdesktop-standard`. Azure plan, deployment and session tests **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/compute/virtual-desktop/) creates a pooled host pool,
a desktop application group, a workspace and their association. Breadth-first placement
spreads sessions across available hosts. The pool and workspace disable public access.
The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
and [desktop design](../../reference-architectures/compute/azure-virtual-desktop-platform.md)
describe the choice between shared and dedicated hosts.

**Draining a host leaves existing sessions active. Removing it too soon can lose unsaved work.**
The [host owner](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience)
supplies virtual machines, images, registration and recovery. Terraform here grants no users access and creates no hosts or profile stores.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Users need local changes to persist on a specific machine | A new connection may use another host | Assess personal desktops and individual machine recovery. |
| Clients cannot reach private service endpoints | Workspace feed and remote sessions require private connectivity | Establish approved network access before onboarding. |

Estimate licences, running hosts, spare capacity, disks, profile storage, private endpoints, backup and logs.
Stop without confirmed user rights, a funded restore test or a supported identity and profile combination.

### What you supply

Use the [desktop example](../../../infra/terraform/examples/virtual-desktop/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Isolated scope, supported region, naming stem and allocation tags | Platform owner |
| `host_subnet_id`, `session_host_ids` | One approved subnet and at least two distinct host resource IDs for the handover | Network and compute owners |
| `max_sessions`, `required_sessions` | Tested limit per host and pool demand that fits after losing one host | Desktop owner |
| Deployer identity | Manage host pools, desktop groups, workspaces and associations in the test group | Access owner |
| State backend | Protected `azurerm` container and dedicated state key, separate from hosts and profiles | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Incompatible [deployment scopes](https://learn.microsoft.com/en-us/azure/virtual-desktop/deploy-azure-virtual-desktop) | A pool's scope cannot change in place | Confirm provider behaviour and compatible workspace, pool and group scope before creation. Stop if uncertain. |
| Change names, group, region or [pool type](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/virtual_desktop_host_pool) | Replacement can break feeds and host registration. | Stage compatible resources and verify a test session before retiring the original. |
| Delete the shared discovery workspace | Feed discovery fails across workspaces | Keep the empty discovery workspace outside this root and its cleanup. |
| Replace hosts or change profile format | Active sessions and incompatible profiles may be lost | Drain to zero sessions, back up profiles and restore a test copy with the previous image. |

## Logical diagram

Desktop operators can distinguish publishing a desktop from running a session.
[Editable drawing](../../diagrams/compute-virtualdesktop-standard-logical.drawio), guidance 0.1, desktop platform owner.

![The workspace publishes the desktop group for a pooled host pool. External hosts connect to the service and profile store.](../../diagrams/compute-virtualdesktop-standard-logical.drawio.svg)

The host and subnet identifiers describe a handover. They cannot prove host placement, registration, entitlement or profile access.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Private connectivity](../../standards/private-connectivity.md) and [virtual network](../../standards/virtual-network.md) | Network team | Check private name resolution for shared `global`, workspace `feed` and pool `connection` from intended clients and hosts. |
| [Virtual machines](../../standards/virtual-machines.md) and [image build](../../standards/vm-image-builder.md) | Compute team | Verify actual subnet, image, join, agent, zone distribution and outbound dependencies against inventory. |
| Profile storage and [backup](../../standards/backup.md) | Storage and identity teams | Confirm directory support, permissions and recoverability. Apply [Azure Files](../../standards/azure-files.md) if selected. |

The [discovery workspace](https://learn.microsoft.com/en-us/azure/virtual-desktop/private-link-overview)
remains publicly reachable. Obtain a GR-001 exception with compensating controls, owner and expiry before use.
Keep it separate from the workspace in this example.

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Reserve one host's capacity. Check shared profile and identity failures separately. |
| Security | Require multifactor authentication and private sessions. Test blocked clients and unauthorised users. |
| Cost Optimization | Compare occupied seats with powered-on hosts before changing the scaling schedule. |
| Operational Excellence | Roll images through a test host first. Retain the prior image until profile checks pass. |
| Performance Efficiency | Measure peak sign-in time and application responsiveness with one host unavailable. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service’s settings and saved plan.
These steps are untested in Azure. Use a separately authorised lab with synthetic profiles.

1. Confirm licensing, deployment scope and the host inventory. Verify `(host count - 1) × max_sessions >= required_sessions` against measured capacity.
2. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` in the example with private backend settings. Verify the dedicated key.
3. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Expect only the four control-plane resources. Reject public access, grants, registration tokens or host changes.
4. Apply the approved file with `terraform apply "$LAB_DIR/lab.plan"`. Match the pool, group and workspace IDs to the handover.
5. Have the network owner connect the private endpoints. Have the compute owner register supported hosts securely outside state. Confirm agent health and outbound reachability.
6. Have the identity owner assign an approved group and enforce multifactor authentication. Test a successful launch and refusal for both an unassigned user and a blocked device.
7. Save a synthetic marker, sign out and reconnect on another host. Check marker integrity, permissions and permitted device redirections.

## Requirement inheritance

The [Virtual Desktop standard](../../standards/virtual-desktop.md) covers the service including externally supplied hosts.
Inherited tasks need evidence from each responsible team.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| AVD-STD-001 | Inherited | Require no public host address. Inspect effective rules and test external remote desktop denial. [Reverse Connect](https://learn.microsoft.com/en-us/azure/virtual-desktop/security-recommendations) needs no inbound internet port. |
| AVD-STD-002 | Inherited | Allow only approved outbound dependencies. Test agent, identity, name resolution, profiles and a denied destination. |
| AVD-STD-003 | Inherited | Compare desktop assignments with approved identity groups. Check refusal for an unassigned account. |
| AVD-STD-004 | Inherited | Review Conditional Access, sign-in evidence and emergency access exceptions with the identity owner. |
| AVD-STD-005 | Inherited | Confirm disk and profile encryption, key custody and recovery access before loading user data. |
| AVD-STD-006 | Inherited | Check pooled placement and the session limit in the plan. Load test with one host unavailable. |
| AVD-STD-007 | Inherited | Restore a profile separately. Verify sign-in, access rights, marker and elapsed time against loss and recovery targets. |
| AVD-STD-008 | Inherited | Collect connection diagnostics and host health centrally. Confirm an operator receives a test alert. |
| AVD-STD-009 | Inherited | Verify endpoint protection on every eligible host and confirm a test event reaches security operations. |
| AVD-STD-010 | Inherited | Check supported operating systems, images, clients and agents against current lifecycle dates before rollout. |
| AVD-STD-011 | Inherited | Confirm drain state and zero remaining sessions before maintenance. Record the change window. |
| AVD-STD-012 | Inherited | Record licence eligibility, allocation, utilisation thresholds and the minimum healthy host schedule. |

## Run it

Desktop operations coordinates recovery with storage and compute. Use the [desktop runbook](../../runbooks/virtual-desktop.md).
Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Launch fails | Sign-in, connection and agent events | Separate identity rejection from missing private resolution or unhealthy hosts. |
| User receives an empty profile | Profile attach and file access logs | Stop further writes. Keep the original and test a restored copy. |

| Change | How to do it safely |
| --- | --- |
| Patch a host | Check spare capacity. Enable [drain mode](https://learn.microsoft.com/en-us/azure/virtual-desktop/drain-mode), wait for sign-out, replace and test. Restore the prior image if checks fail. |
| Retire the pool | Withdraw assignments, drain all hosts and obtain profile retention sign-off. Have the network owner retire dedicated endpoints before removing the pool and workspace. Preserve shared discovery. |

## Gaps and limits

Host capacity, placement and profile recovery need live proof. The [guardrail register](../../standards/all-resources/coverage.yaml)
gives no desktop-specific Checkov, OPA or Azure Policy proof for GR-001 access, GR-002 encryption or GR-003 tags.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and the
[evidence record](../../../sources/claims/virtualdesktop-standard.yaml) identify network assumptions and unresolved product checks.
