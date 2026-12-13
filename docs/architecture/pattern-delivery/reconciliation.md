# Independent review and Azure handover

**Azure tests have not run for these 15 services.** Keep the examples at guidance maturity.
A technical review records what a requirement asks for. Only the owner can authorise a deployment, change access or accept risk.

[Issue 222](https://github.com/marmigrace/az-aac/issues/222) reconciles three batches. The comparison starts at
[the merge of PR 221](https://github.com/marmigrace/az-aac/commit/0d64bd1ed279efb61252d7b7f2b7c0a93565acb0).
For any later exercise, use the reviewed revision that includes issue 222 and the API Management subnet check.
Record that commit and the date with the private test results.

## What the reviewers checked

One independent reviewer checked each of the three batches against its resource standards. They checked inheritance, conditions, exclusions, module settings, test assertions and operational steps.
They rechecked the corrections before the coordinator recorded the [wording comparisons](../../../scripts/requirements_reviewed.json).

| Batch | Patterns | Module paths | Runbook paths | Requirements in patterns | Module settings traced to tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Workloads](https://github.com/marmigrace/az-aac/pull/212) | 4 | 4 | 4 | 55 | 31 |
| [Connectivity, desktop and AI](../connectivity-desktop-ai/shared-changes.md) | 6 | 6 | 6 | 79 | 16 |
| [Compute and recovery](../compute-recovery/integration.md) | 5 | 4 | 4 | 82 | 21 |
| Total | 15 | 14 | 14 | 216 | 68 |

The register now covers 43 additional paths. The four workload registrations exposed 12 of them.
The 14 runbooks cite 200 requirements. The reviewer also checked all 16 [Site Recovery requirements in the runbook](../../../architecture/runbooks/site-recovery-operations.md).
Site Recovery has no module, so the script records only its pattern.

- The [guardrail register](../../../architecture/standards/all-resources/coverage.yaml) records 12 gaps for the four workload modules.
  None has a dedicated set of Checkov, Open Policy Agent and Azure Policy controls for GR-001, GR-002 or GR-003.
  Blob controls can match storage account settings. File endpoint, mount and client checks remain separate.
- The four [reference architectures](../../../architecture/reference-architectures/) have 95 selected source excerpts.
  Quote matching covers the linked pages. Product review remains partial. Existing source approvals and dates are unchanged.
- The scripts track requirement wording. Recheck changes to implementation and instructions even when the wording has stayed the same.
  At this revision, Service Bus still had 12 unresolved requirements. The [next delivery](completion.md) records all 12 and removes the exclusion.

## Workload evidence and decisions

The mock runs used Terraform 1.17.3 and AzureRM 4.81.0 in a Linux guest without a network adapter.
Initialisation with the backend disabled and validation succeeded in all eight directories. Each test ran a mock plan.

| Pattern and example | Module tests | Example tests | Boundary to resolve before live use |
| --- | ---: | ---: | --- |
| [Container Apps](../../../architecture/patterns/containers/containerapps-standard.md) · [Example](../../../infra/terraform/examples/container-apps/README.md) | 24 | 2 | Use a private endpoint with public access disabled. Check private DNS, registry access, peer settings and the image health listeners |
| [SQL Database](../../../architecture/patterns/data/azuresql-standard.md) · [Example](../../../infra/terraform/examples/azure-sql/README.md) | 21 | 2 | Justify General Purpose and Proxy against the design recommendations. Agree recovery targets and retention. Exclude Managed Instance |
| [Azure Files](../../../architecture/patterns/data/files-standard.md) · [Example](../../../infra/terraform/examples/azure-files/README.md) | 21 | 2 | One classic SMB share with account key access disabled. Prove a separate protected copy. Stop if the workload requires Azure Backup with this configuration |
| [API Management](../../../architecture/patterns/integration/apim-standard.md) · [Example](../../../infra/terraform/examples/api-management/README.md) | 15 | 3 | Use a new internal Developer service for testing. Verify subnet region, name resolution, management access, firewall decisions and backend permissions separately |

The API Management example accepted a subnet in another subscription.
The new test failed before the fix, then passed alongside both previous tests. It compares subscription IDs. The network owner still checks region and subnet suitability.

Four named checks supply evidence for only part of a workload requirement.
SQL-STD-007 still needs Defender coverage and an alert recipient. APIM-STD-004 still needs an actual authenticated backend request.
AFS-STD-014 needs proof of alert delivery. AFS-STD-018 needs measured demand and cost.
The register keeps these with the operator.

## Recheck the reviewed revision

Start from a clean checkout with the repository tools installed. Check the output for skipped tools, warnings and exclusions.

```sh
python3 scripts/check.py
python3 scripts/pending_reviews.py
```

The second command lists any paths that need another comparison. The workflow menu can lag that list.
Check all three generated registers again after any concurrent merge. Keep policy gaps and live proof separate.

## Claude handover after reset

1. Confirm the approved service, [network dependencies](../network-foundations/README.md), shared budget remaining, isolated scope, stop time and rollback owner.
   Check existing permissions with the access owner. Stop if access, cost, recovery arrangements or earlier batch evidence is missing.
2. Choose one service. Verify the mock tests and repeat the module and example checks before using a separate authorised checkout.
   Use private state and synthetic inputs. Never use the example identifiers as deployment inputs.
3. Inspect the proposed changes with the owner. Stop on unexpected costs, replacement, deletion or changes to shared resources.
   Obtain approval for the exact plan and separate authority for restores, failure exercises or access changes.
4. Record the actual resource settings and test both an allowed and a denied operation. Check alert receipt, failure behaviour and recovery independently.
   Use the service procedure below. Do not infer application success from resource creation.
5. Stop on a mismatch. Preserve private evidence, remove only authorised test assets and verify retained data, ongoing charges and shared dependencies.
   Return sanitised results, elapsed times, residual costs, blockers and the next owner. Keep credentials, identifiers, plans and raw logs out of Git.

| Service | Procedure and evidence to return |
| --- | --- |
| Container Apps | [Revision rollback](../../../architecture/runbooks/container-apps.md). Compare the serving digest and revision, authorised and denied responses, probe results and both log streams |
| SQL Database | [Point-in-time restore](../../../architecture/runbooks/azure-sql.md). Compare the synthetic record on a new target, database grants, audit events, point age and restore time |
| Azure Files | [File recovery](../../../architecture/runbooks/azure-files.md). Compare file hash, owner, permissions and denied access after restoring an overwritten file to an isolated location |
| API Management | [Gateway and backend checks](../../../architecture/runbooks/api-management.md). Prove client and backend denial separately. Confirm the exact service ID and separate API owner before any AI policy attachment |
| Compute and recovery | [Five service procedures](../compute-recovery/claude-handover.md). Keep Backup and zonal Site Recovery on different sources. Site Recovery remains design only |
| Connectivity, desktop and AI | [Six service procedures](../connectivity-desktop-ai/claude-handover.md). Respect the limits of each component and prove the client path separately |
