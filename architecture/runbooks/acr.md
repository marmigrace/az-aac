---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Container Registry runbook

The [11 December Azure kit](../../infra/tests/azure/container-registry/evidence-2026-12-11.md)
tested a registry alone. The [diagnostic test](../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md)
stopped before authentication. Log delivery remains open.
These operating procedures still need a rehearsal.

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
| Container platform owner | Consumer contract, capacity and lock authority |
| FinOps owner | Registry cost and budget |
| Governance owner | Tag catalogue |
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
- A build pipeline that can run the Microsoft Defender for Cloud CLI, with a
  connector or token. For agentless scanning, verify that Defender assesses a
  known private digest with trusted-services bypass disabled. See the
  [ACR platform design](../reference-architectures/containers/azure-container-registry-platform.md#effects-of-the-private-baseline).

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
The standard requires a `CanNotDelete` lock on the registry (ACR-STD-007). The
module creates none, so in this repository's design you apply and own it outside
the module. After you create the registry:

1. Have the registry operator put a `CanNotDelete` lock on it.
2. List the locks on the registry. Expected: a lock with level `CanNotDelete`.

To delete the registry on purpose, get approval, export the images you need,
remove the `prevent_destroy` line in a reviewed change, then plan again. A
`CanNotDelete` lock must also be removed by its owner before deletion. See
[deleting or replacing the registry](../../infra/terraform/modules/containers/container-registry/README.md#deleting-or-replacing-the-registry).

## Routine operations

Azure CLI procedures for access, locks and connectivity are not written here.
Take them from the linked Microsoft Learn pages and test them in a
non-production registry first.

### Check encryption and capacity

Do steps 1 and 3 before you create the registry.

**Customer-managed keys must be chosen when the registry is created, and this
module does not support them**
([encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys)).

1. Have the security owner record the encryption-at-rest and key choice against
   your approved baseline (ACR-REQ-003). Expected: service-managed encryption
   meets it. If it does not, do not create the registry from this module.
2. After deployment, have the security owner run
   `az acr encryption show --name <registry>` and compare the result with that
   record (ACR-REQ-003). Expected: no customer-managed key is enabled. If one is,
   stop and investigate. This command and its output are unverified here.
3. Have the container platform owner and consumers record expected demand, with
   capacity, latency and throughput criteria (ACR-REQ-007).
4. Before production use, load-test representative pushes and pulls at the
   expected concurrency (ACR-REQ-007). Expected: results meet the criteria and
   stay within the current
   [tier limits](https://learn.microsoft.com/azure/container-registry/container-registry-skus).
   If not, record the bottleneck and do not accept the registry.

### Send resource logs

1. Have the registry operator send the registry resource logs to your Log
   Analytics workspace (ACR-STD-006). See
   [secure your registry](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry).
2. Push and pull a test image, then query the workspace. Expected: log records
   for both operations. If none arrive, check the log destination and
   categories.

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

1. The container platform owner publishes the consumer contract (ACR-REQ-001).
   It states the interface, inputs, outputs, external dependencies and ownership
   boundaries. Draft it from the
   [platform service contract](../reference-architectures/containers/azure-container-registry-platform.md#platform-service-contract),
   where much is still to be decided. Expected: the consumer can read all five
   items. If any is undecided, the contract is not complete.
2. Record the consumer, its push or pull need, client network and support
   contact.
3. Identity owner grants the build, release or runtime identity no more access
   than its task needs (ACR-REQ-014). Permissions depend on the
   [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
4. Network owner connects the client network through a private endpoint
   (ACR-STD-002), with DNS for registry and data endpoints
   ([private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
5. Resolve the registry and data endpoint names from the client network
   (ACR-REQ-012). Expected: private endpoint addresses. Do this for build,
   release and runtime clients.
6. Test permitted access and expected denial. Expected: the task succeeds and
   access beyond it is denied (ACR-REQ-014).

### Release an image

1. Record the digest and provenance of the tested image (ACR-REQ-005). Expected:
   the release record holds both. Take the digest from the build and push result.
   Compare the scan subject and deployment reference with that digest.
2. In the build pipeline, scan that image with the Microsoft Defender for Cloud
   CLI before release (ACR-STD-009):

   ```bash
   defender scan image "<image-reference>" --defender-output results.sarif
   ```

   Authenticate using a connector or token. Record the scanned image digest,
   scanner version and results with the build. Microsoft documents
   `--defender-break` for critical findings. To enforce the security owner's
   chosen threshold, have the pipeline evaluate the exported findings against
   that rule. Stop on a scan error, a missing or unreadable report, a digest
   mismatch or a finding that breaches the rule. Test both an allowed and a
   blocked release. Only the non-production exception in ACR-STD-009 applies.
   [Microsoft Defender for Cloud CLI reference](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-cli-syntax).
3. If a copy is needed, stop: the import and copy path is undecided. See the
   [pattern](../patterns/containers/private-acr.md#promotion-gap-for-network-restricted-registries).
   Once your organisation approves a copy route, compare the copied image's
   digest with the approved digest (ACR-REQ-015). Continue only if they match.
4. Lock both the tag and the manifest of approved content (ACR-REQ-010,
   [image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
   Expected: both show the intended lock attributes.
5. Deploy by the approved digest where the runtime supports it (ACR-REQ-016).
   Expected: the deployment record shows that digest. Record any client that
   cannot do this, with its owner's decision.

Open: nothing yet shows that released images are rescanned for new
vulnerabilities.

### Periodic review

- Review role assignments against each identity's task (ACR-REQ-014). Confirm
  the admin account, anonymous pull and public network access remain disabled.
- Have the container platform owner and release owner record who may lock,
  unlock, purge and set retention for release content (ACR-REQ-021). Expected:
  the record names a role for all four.
- Review purge tasks and who can run or change them.
  `acr purge --include-locked` can unlock locked artefacts
  ([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
- Have the governance owner compare effective registry tags with the approved
  catalogue (ACR-REQ-011). Expected: every value is in the catalogue.
- Have the FinOps owner reconcile the tag values with cost reporting
  (ACR-REQ-022). Expected: registry cost is attributed to those values.
- Have the FinOps owner compare registry cost with the agreed budget
  (ACR-REQ-019). Expected: cost is within it. No budget is set here, so agree
  one first.
- Check for drift with a reviewed plan.

## Protect and recover release content

The registry operator and release owner record their target times and the
approved recovery source before starting. Use the [private access checks](../../docs/architecture/network-foundations/private-connectivity-checks.md)
to verify the client path. Keep all raw results outside the repository.

### Set recovery objectives, ACR-REQ-006

1. List the release digests required by running workloads and rollback plans. Owners agree time to restore usable pulls, tolerable loss and the recovery source for each set.
2. Compare the source inventory and age with those objectives. If there is no independent source for a required digest, record a recovery gap and escalate before retiring the original.
3. Record the target and accountable approver. A completed deployment alone cannot set or meet the target.

### Verify transport, ACR-REQ-013

1. Obtain the approved transport baseline. Test the registry and data endpoints from each authorised build, release and runtime network.
2. Record the negotiated protocol, certificate trust and hostname match without recording credentials. Fail on an unexpected target, untrusted chain or weaker transport. Preserve the failing layer and notify its owner.
3. Demonstrate a permitted pull by digest and an expected denial with a different test identity. Record authorisation results separately from transport results.

### Review retention, ACR-REQ-017

1. The release owner approves the retention period and lists protected production, rollback and investigation digests. Compare them to the actual inventory, locks and any purge schedules.
2. Review proposed removals without deleting anything. Stop if a protected digest, its evidence or the last recovery copy is at risk. Escalate any mismatch for a separate decision.
3. Record the comparison and next review date. A registry resource lock alone does not meet the evidence requirement for individual release artefacts.

### Rehearse recovery, ACR-REQ-018

1. Select a known test digest and an approved, independent recovery copy. Preserve the source. Record the start time, revision and expected provenance.
2. From an authorised private client, copy the release by digest to an isolated target. Include every required platform manifest, signature and attestation.
3. Read the destination digest and verify it against the approved record. Check the platform list and provenance. Stop on any mismatch or missing content.
4. Restore the intended access. Lock the tag and manifest and check both protections. Confirm a permitted pull, an unauthorised denial and receipt of the matching diagnostic event. Measure time to a usable pull and compare recovered content age to the agreed objective.
5. Compare restored releases and elapsed time with both recovery objectives. Stop handback on failure. Obtain workload owner confirmation. Keep sanitised evidence and remove only confirmed disposable test resources under separate authorisation. Confirm remaining cost and access.

## Checks for other standard lines

Run these before production use, then at periodic review. None has been run.
Record each result. If one differs, tell the role in the Who column and stop the
release it affects.

| ID | Who | Check | Expected |
| --- | --- | --- | --- |
| ACR-STD-010 | Build owner | Release an image with a finding at or above the security owner's severity | The release is blocked |
| ACR-STD-011 | Build owner | Read the release record | It holds the digest, scanner version and findings for the deployed digest |
| ACR-STD-012 | Release owner | Read the release approval | It names the approver, decision and digest, and the deployed digest matches |
| ACR-STD-013 | Build owner | Release with the scanner failing, then with the report missing | Both releases are blocked |
| ACR-STD-014 | Build owner | Keep dated records of the two blocked tests (a finding above the threshold, the scanner unavailable) and one allowed release | All three results are on record |
| ACR-STD-015 | Registry operator | Read the allow trusted services setting | Off, unless a trusted service in use needs it. This module sets `None` |
| ACR-STD-016 | Registry operator | `az acr show --name <registry> --query roleAssignmentMode` | The mode is recorded |
| ACR-STD-017 | Identity owner | Review who can list the repository catalog, including through `AcrPull` | Each identity has a recorded need |
| ACR-STD-018 | Identity owner | Review who holds Container Registry Data Importer and Data Reader | Each identity has a recorded import task |
| ACR-STD-019 | Identity owner | As the runtime identity, pull an approved repository, pull another repository, then push | The first succeeds. The other two are denied. Record the date |
| ACR-STD-020 | Registry owner | Test every pulling and pushing client with registry-scoped tokens, then read the authentication-as-ARM policy | Disabled, or the client that needs it is recorded |
| ACR-STD-021 | Registry operator | Before creation, check the region against the Azure list of regions with availability zones | The region is listed |
| ACR-STD-022 | Security owner | Read the Defender for Containers plan and its registry access setting. Check that a known image is assessed | The plan and registry access are on. If the image is not assessed, record the risk |
| ACR-STD-023 | Monitoring owner | Review the Service Health alert rule and the registry availability metric alert rule | Both exist and reach a watched action group |
| ACR-STD-024 | Service owner | Confirm that the workload need not pull or push during a regional outage | Recorded. If it must, this pattern does not fit |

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
| Region or registry unavailable | Escalate to the service owner. Use only a rehearsed recovery path with a verified source. Do not create a second state for the same resources. |

The adopting team must agree recovery objectives, retention and an image restore source.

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

The kit did not rehearse this runbook. Verify the target backend and policy
assignments. Test private access, release, locking, purge safeguards,
diagnostics, recovery and rollback before operational handover.
