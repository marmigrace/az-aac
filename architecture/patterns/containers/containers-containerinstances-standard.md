---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Run a single Linux job from a private registry

Guidance, version 0.1, 13 December 2026. Proposed owner role is the container platform owner.
**Deployment blocked.** Azure plan, pull, restart and recovery tests are **NOT RUN**.

## Use this pattern?

A restart can erase local files and repeat a failed job. Commit each result once to an external system that rejects duplicate work.

Choose [containers-containerinstances-standard](../../pattern-catalogue.yaml) for one finite task on Azure Container Instances (ACI).
The [module](../../../infra/terraform/modules/containers/container-instances/README.md) requests a private Linux group, one image digest and a user-assigned managed identity.
The fixed request is one virtual processor and 1.5 GB of memory. It declares [private TCP port 443](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-reference-yaml) and mounts no volumes. The job must tolerate downtime and need no inbound listener.

**Resolve two blockers first.** [Microsoft's pull instructions](https://learn.microsoft.com/en-us/azure/container-instances/using-azure-container-registry-mi) require trusted services on Azure Container Registry (ACR).
The [private ACR pattern](private-acr.md) disables that bypass. Do not change it here.
[AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/container_group) warns against a managed identity in a virtual network.
Its [Linux test fixture](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/containers/container_group_resource_test.go#L991) does not prove this private pull.
Obtain a supported deployment route and a separately approved registry variant before attempting the exercise.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Sustained ingress or coordinated scaling is required | One job has no traffic controller | Compare managed hosts in the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) |
| The network requires forced firewall egress | Support remains unresolved for this configuration | Choose a host with an approved inspected route |
| The job needs a shared drive or durable local files | No persistent volume or storage key is supplied | Choose a separate storage design |

Budget processor and memory runtime, retries, idle network infrastructure, registry, logs and external result storage.

### What you supply

Use the [ACI example](../../../infra/terraform/examples/container-instances/README.md) only after both blockers close.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Approved placement, job name and four cost tags | Platform owner |
| `subnet_id` | Same-subscription dedicated delegated subnet, preferably /24 or larger, approved outbound path and denied ingress | Network owner |
| `identity_id` | Existing user-assigned identity with scoped pull rights | Identity owner |
| `registry_server`, `repository`, `image_digest` | Registry host, repository and approved Linux x64 digest | Release owner |
| `bypass_approval_reference`, `support_reference` | Verified GR-001 approval and provider support evidence. Text alone proves neither | Security and engineering owners |
| Deployer identity | Group creation and readback, subnet join, identity assignment and access to state | Access owner |
| State backend | Dedicated key in a protected Azure Storage backend, separate from registry and networking | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Restart or replace a group | [Local state can disappear](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-volume-azure-files) | Store the work key, checkpoint and result externally before acknowledging completion |
| Retry after failure | [Even Never can allow another attempt](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-restart-policy) | Make the result write conditional on the same work key |
| Replace the approved digest | Rollback may fail if the registry purges the previous image | Retain both approved digests and their provenance |

## Logical diagram

Trace the identity and network dependencies required before a group can fetch its image.

![A private group uses a delegated subnet and an external identity. A separate registry path supplies the image.](../../diagrams/containers-containerinstances-standard-logical.drawio.svg)

The registry remains outside the delegated subnet. An approved bypass and successful fresh pull still need separate evidence.
[Editable logical view](../../diagrams/containers-containerinstances-standard-logical.drawio)

## Assumptions, dependencies and constraints

The container can write results through an approved encrypted application interface without a file mount.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Network integration](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-virtual-network-concepts) | Network owner | Verify `Microsoft.ContainerInstance/containerGroups` delegation, free addresses and network address translation (NAT) gateway. Test outbound source and a denied destination |
| Name resolution | Network owner | Use Azure-provided domain name resolution with linked private zones. Prove registry and data endpoint resolution from the group. Never assume inherited settings |
| Private registry | Registry owner | Confirm Premium, separate private endpoint subnet and approved trusted services. Keep public access disabled |
| Pull permissions | Identity owner | Inspect registry permission mode. Use `AcrPull` in legacy mode or scope Container Registry Repository Reader to the repository under attribute-based access control |
| Release | Application owner | Check digest, vulnerability decision, regional availability, quota and peak demand against the fixed request |

## Build it

Set `BACKEND_FILE`, `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the repository. Never publish a plan.

These steps are untested. Stop until engineering confirms support and security approves the registry and egress paths.

1. Verify both approval records, expiry, compensating controls and exact deployment method. A different provider route requires another design review.
2. Open `infra/terraform/examples/container-instances`. Run `terraform init -input=false -backend-config="${BACKEND_FILE:?}"` and `terraform validate` against the authorised isolated backend.
3. Run `terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"`. Inspect `terraform show "${PLAN_FILE:?}"` privately for one group and the approved digest.
4. Reject public addresses, unexpected ports, registry credentials in clear text, unapproved replacements or changes to shared services. Block all inbound traffic including private callers.
5. Run the [saved plan check](#check-the-saved-plan-before-applying-it). Apply only the approved file with `terraform apply "${PLAN_FILE:?}"`. It worked if the group configuration matches. Verify a fresh authenticated pull through group and registry events.
6. Run the [restart and replay exercise](../../runbooks/container-instances-operations.md). Confirm the external result, denied access and alert delivery independently.

### Check the saved plan before applying it

From the example directory, run the [Open Policy Agent check](../../../infra/policy-as-code/opa/container-instances/ACI_STD_004.rego) and review its [tests](../../../infra/policy-as-code/opa/container-instances/ACI_STD_004_test.rego).
It checks one private group. It rejects deletion or replacement of the checked resources.
Stop on any error or denial. A passing check does not cover the other settings.

```sh
set -o pipefail
terraform show -json "${PLAN_FILE:?}" | opa eval --stdin-input --data ../../../policy-as-code/opa/container-instances --fail 'count(data.containerinstances.candidate.deny) = 0'
```

## Requirement inheritance

The [Container Instances standard](../../standards/container-instances.md) applies even while deployment remains blocked.

| ID | Disposition | Reason |
| --- | --- | --- |
| ACI-STD-001 | Inherited | Externalise checkpoints and verify a replacement resumes correctly |
| ACI-STD-002 | Inherited | Verify the supplied subnet's delegation and exclusive use |
| ACI-STD-003 | Inherited | Require the external NAT gateway and verify observed outbound traffic |
| ACI-STD-004 | Inherited | Declare private transport port 443 only. Require no listener and deny all inbound paths |
| ACI-STD-005 | Inherited | Check identity grants and a denied read |
| ACI-STD-006 | Inherited | Block until support, exception and fresh pull evidence exist for release |
| ACI-STD-007 | Inherited | Test certificate validation and encrypted connections to dependencies |
| ACI-STD-008 | Inherited | Use Never and verify success, failure and duplicate suppression |
| ACI-STD-009 | Not applicable | This single task accepts zonal interruption |
| ACI-STD-010 | Inherited | Recreate from the same digest and verify the checkpoint |
| ACI-STD-011 | Inherited | Route late, failed and missing starts to operations |
| ACI-STD-012 | Inherited | Match the vulnerability decision to the deployed digest |
| ACI-STD-013 | Inherited | Check regional support for the Linux x64 image and group |
| ACI-STD-014 | Inherited | Compare the complete digest reference with the release record |
| ACI-STD-015 | Inherited | Measure processor, memory and completion time under peak demand |
| ACI-STD-016 | Inherited | Inspect all four approved tag values at creation |
| ACI-STD-017 | Inherited | Compare running groups with the expected finish time |

## Run it

Operations owns the job schedule and alerts. The workload owner accepts results. Security owns exception expiry.

| Alert | Signal | Note |
| --- | --- | --- |
| Start fails | Group events and registry audit | [Check the pull](../../runbooks/container-instances-operations.md) before retrying |
| Result overdue | Exit status and external checkpoint | A zero exit code alone cannot prove completion |

| Change | How to do it safely |
| --- | --- |
| Replace digest or group | Pause submissions. Preserve the previous digest and verify one result per work key |
| Revoke access | Stop jobs, verify final records and remove only dedicated permissions |

### Well-Architected trade-offs

| Pillar | Choice and consequence |
| --- | --- |
| Reliability | Restartable work requires durable duplicate suppression |
| Security | A narrowly scoped pull identity still requires approval for trusted services |
| Cost Optimization | Include standing gateway and registry costs for brief jobs |
| Operational Excellence | Correlate start, pull, exit and result using one work key |
| Performance Efficiency | Measure peaks before accepting the fixed processor and memory request |

## Gaps and limits

No matching Checkov or Azure Policy rule enforces this profile. The isolated plan check above needs an explicit invocation.

The [control register](../../standards/all-resources/coverage.yaml) has no group-specific GR-001, GR-002 or GR-003 checks.
Registry checks cannot prove group access, encrypted traffic or tags. The complete configuration remains unverified.

## Sources

Use [ACI decisions ACI-DEC-001 to ACI-DEC-005](../../reference-architectures/containers/azure-container-instances-platform.md),
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) and [source evidence](../../../sources/claims/containers-containerinstances-standard.yaml).
Apply [registry](../../standards/container-registry.md), [identity](../../standards/managed-identity.md), [network](../../standards/virtual-network.md),
[private connectivity](../../standards/private-connectivity.md), [NAT](../../standards/nat-gateway.md) and [monitoring](../../standards/azure-monitor.md) standards.
