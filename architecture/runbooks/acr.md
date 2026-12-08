---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Container Registry runbook

Maturity: guidance. **No step in this runbook has been tested**, and nothing has been
deployed to Azure. ACR work is partial and not verified end to end.

## Scope

Operation of one registry built from the
[private ACR pattern](../patterns/containers/private-acr.md). Private endpoint,
DNS, routes, identities, role assignments, build, release and runtime are
external dependencies. Requirements are in the
[Container Registry standard](../standards/container-registry.md).

## Roles

Generic roles; no person or team is assigned.

| Role | Responsibility |
| --- | --- |
| Registry operator | Registry configuration, plans, drift and incidents |
| Network owner | Private endpoint, DNS and routes |
| Identity and security owner | Role assignments, access review and exceptions |
| Release owner | Digest, provenance, locks and promotion |
| Approver | Authorises changes; must be agreed before use |

## Prerequisites

- An existing resource group, approved region and approved tag values.
- A protected remote state backend. See the
  [example root guide](../../infra/terraform/examples/container-registry/README.md).
- A least-privilege deployment identity.
- Private endpoint, DNS and client paths supplied by the network owner.
- A client with network line of sight to the registry. Microsoft-hosted Azure
  DevOps agents do not support private endpoints, and `az acr build` does not
  work on this baseline without a dedicated agent pool or a firewall option
  ([private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
- An agreed way to scan images. The baseline also blocks trusted services,
  including Defender for Cloud (same source).

## Protect the registry from deletion

**Deleting the registry deletes its images.** Changing `name`, `location` or
`resource_group_name` replaces the registry. Whether a deleted registry can be
recovered is unverified, so assume it cannot.

The module sets `prevent_destroy`, so Terraform rejects a plan that destroys or
replaces the registry. This has limits:

- `terraform destroy` fails for the registry, including a throwaway test
  registry.
- It does not apply if you remove the module block from your configuration:
  Terraform then plans to destroy the registry.
- It does not stop deletion in the portal, CLI or API.

**The module has no delete lock input, and image locks do not protect the
registry itself.** A lock on the registry
[affects management operations, including deleting the registry](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock).
Our recommendation is a `CanNotDelete` resource lock, applied and owned outside
the module.

To delete the registry on purpose, get approval, export the images you need,
remove the `prevent_destroy` line in a reviewed change, then plan again. A
`CanNotDelete` lock must also be removed by its owner before deletion. See
[deleting or replacing the registry](../../infra/terraform/modules/containers/container-registry/README.md#deleting-or-replacing-the-registry).

## Routine operations

Azure CLI procedures for access, locks and connectivity are not written here.
Take them from the linked Microsoft Learn pages and test them in a
non-production registry first.

### Change the registry

1. Run the local checks in the [ACR control notes](../../infra/policy-as-code/ACR.md).
2. Create a plan as described in the
   [example root guide](../../infra/terraform/examples/container-registry/README.md#approved-deployment).
3. Scan the saved plan with `infra/policy-as-code/acr/scan_plan.py`, passing the
   independently verified `--expected` addresses.
4. Verify the plan's provenance, backend and target subscription yourself. The
   scanner cannot.
5. Obtain approval, then apply that plan only.

### Onboard a consumer

1. Record the consumer, its push or pull need, client network and support
   contact.
2. Identity owner grants least-privilege access. Permissions depend on the
   [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
3. Network owner provides the path and DNS for registry and data endpoints
   ([private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
4. Test permitted access and expected denial.

### Release an image

1. Record the digest and provenance of the tested image.
2. If a copy is needed, stop: the import and copy path is undecided. See the
   [pattern](../patterns/containers/private-acr.md#promotion-gap-for-network-restricted-registries).
3. Lock both the tag and the manifest of approved content
   ([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
4. Deploy by the approved digest where the runtime supports it.

### Periodic review

- Review role assignments and confirm the admin account, anonymous pull and
  public network access remain disabled.
- Review purge tasks and who can run or change them.
  `acr purge --include-locked` can unlock locked artefacts
  ([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
- Compare effective tags with the approved catalogue and cost reports.
- Check for drift with a reviewed plan.

## Monitoring signals to define

No diagnostics, thresholds or alert routes are configured. Owners must define:

- failed authentication and denied access;
- failed pushes and pulls, including DNS and connectivity failures;
- changes to registry configuration, role assignments, locks and purge tasks;
- storage growth, pull demand and any throttling;
- private endpoint connection state;
- cost against budget.

## Failure and recovery

| Symptom | Steps |
| --- | --- |
| Client cannot connect | Check DNS resolution for registry and data endpoints from that network, then endpoint approval and routes. Do not enable public access as a workaround. |
| Pull or push is denied | Check the identity used, the role assignment mode and its assignments. Do not enable the admin account or anonymous pull. |
| Approved image is missing | Stop releases. Preserve audit records. Review purge tasks and recent deletions. Restore only from a source whose digest matches the record. If artefact soft delete was already on, see the note below. |
| Digest does not match | Stop the release and treat it as a security incident until explained. |
| Unauthorised change or suspected compromise | Escalate to the security owner, restrict access and preserve evidence. |
| Region or registry unavailable | No recovery design exists (ACR-REQ-006, 018). Escalate; do not improvise a second state for the same resources. |

Recovery objectives, retention and an image restore source are undefined.

[Artefact soft delete](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy)
is a **preview** feature that can restore deleted artefacts. Its default
retention is 7 days, and it cannot be used with geo-replication or a retention
policy. The module does not set it. Do not plan production recovery around a
preview without an approved decision.

## Rollback

- Application: deploy the previous approved digest. Confirm that it is still
  present and locked.
- Registry configuration: revert the source change, then create, scan and
  approve a new plan. Do not apply a stale plan.
- Do not assume deletion or other destructive changes can be reversed.
- A rollback must not weaken a guardrail. Use the exception process instead.

## Evidence to keep

Keep outside source control, with restricted access: approval, plan scan
result, tested revision, digest and provenance, access and denial test results,
lock and unlock records, access reviews, exceptions and incident notes. Do not
store credentials, identifiers or addresses in this repository.

## Untested items

All of this runbook, including deployment, private access, DNS, identity,
image release, locks, purge review, monitoring, recovery and rollback. No
backend initialisation or Azure Policy assignment has occurred.
