# Offline results for six connectivity, desktop and AI candidates

The [combined review](../pattern-delivery/reconciliation.md) follows these original integration results.

**Azure tests NOT RUN.** No Azure login, state connection, live plan, deployment, failure injection or spend.
Keep live approval, release order and human review open. Use the [deployment handover](claude-handover.md) only after the blockers below are resolved.

Reviewed on 13 December 2026 against [main at e70659cee1b70178e34299d2975d4e451c4d9e47](https://github.com/marmigrace/az-aac/commit/e70659cee1b70178e34299d2975d4e451c4d9e47).
Refreshed the branch base and repeated the integration checks against [de647189398a4c76c1209929c90ec5eae9fa126f](https://github.com/marmigrace/az-aac/commit/de647189398a4c76c1209929c90ec5eae9fa126f) after the foundation changes merged. The [brief](../pattern-delivery/az-aac-03-connectivity-ai.md) matches the original.
[Issue #210](https://github.com/marmigrace/az-aac/issues/210) covers these files. [Issue #140](https://github.com/marmigrace/az-aac/issues/140) remains a separate ranking decision.
The branch review found foundation and workload changes outside these six service paths. This draft takes no dependency on an unmerged implementation.

## Integrated revision

The repair follows the [network component merge](https://github.com/marmigrace/az-aac/commit/9b136bb2b0da8fd016acb394c03439b95767da81) and [PR #214](https://github.com/marmigrace/az-aac/pull/214).
The new entries resolve all 50 registration findings for the six services. The combined repository still has findings from the workload batch. The [original Terraform job](https://github.com/marmigrace/az-aac/actions/runs/49032860095/job/150820727784) passed all 98 original mocks.
The revised suite adds two VPN subscription checks and a provider subscription mismatch check for the gateway policy.
Four additional local plans tested the gateway condition with Terraform's built-in `terraform_data` resource and a synthetic provider subscription.
Matching IDs and mixed case passed. A different subscription and a malformed service ID failed as expected.
These cases test expression behaviour only. Use the follow-up PR checks for native results on the exact repair commit.

## What ran locally

Each row includes one module and one example. The format and initialisation columns give passing roots.
The native column counts mock runs written, **all blocked locally**. Input tests use a separate provider-free copy and cannot demonstrate resource plans.

| Pattern | Requirement IDs | Format | Init | Native mocks blocked | Input cases passed | Azure |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hybrid](../../../architecture/patterns/networking/hybrid-standard.md) | 15 | 2 | 2 | 14 | 11 | NOT RUN |
| [Edge](../../../architecture/patterns/networking/edge-global.md) | 15 | 2 | 2 | 16 | 12 | NOT RUN |
| [Desktop](../../../architecture/patterns/compute/virtualdesktop-standard.md) | 12 | 2 | 2 | 16 | 12 | NOT RUN |
| [Foundry](../../../architecture/patterns/ai/foundry-standard.md) | 12 | 2 | 2 | 19 | 13 | NOT RUN |
| [Search](../../../architecture/patterns/ai/search-standard.md) | 13 | 2 | 2 | 16 | 13 | NOT RUN |
| [AI gateway](../../../architecture/patterns/ai/gateway-standard.md) | 12 | 2 | 2 | 20 | 13 | NOT RUN |
| **Total** | **79** | **12** | **12** | **101** | **74** | **NOT RUN** |

Terraform 1.17.3 used AzureRM 4.81.0 from a local mirror. The six examples use read-only locks.
Each isolated copy passed `terraform fmt -check -recursive` and `terraform init -backend=false -input=false` with exit 0.
Module initialisation produced local mirror checksum warnings. No generated module lock is included.
Every `terraform validate` and `terraform test` returned 1. The AzureRM process could not open its local Unix socket.
The repeat run hit the same restriction. TFLint 0.61.0 also returned 1 at plugin initialisation for all 12 roots.
Run all three checks again in an environment where provider processes can start. Check the exact commit and the CI job steps before relying on a remote result.

## Other checks

| Check | Outcome and limit |
| --- | --- |
| `scripts/check_claims.py` | Exit 0 for the six patterns, six runbooks and [source review](evidence-review.md). The six pattern files carry 42 excerpts and the review carries 56. A later combined fetch was blocked. A local cross-check mapped the original 82 Learn references in 29 Markdown files to the claim records. The check verifies matching text. Human interpretation and candidate approval remain open. |
| Requirement review | The repository parsers found every primary ID exactly once in its pattern, a procedure for each and planned-value assertions for all 16 configured aspects. See the [trace](requirements.md). No statement of execution follows from the parse. |
| Drawings | Six editable sources and six SVGs inspected. Compared labels, icons and five relationships per diagram. No shared diagram changed. |
| Provider-free checks | Exit 0 for the 74 variable cases, seven Terraform policy renders and seven gateway XML tests. Verified inheritance order, identity, rate, quota, fixed route, header removal and metric shape. Runtime policy effects remain open. |
| Checkov and policy JSON | Exit 0 for seven focused tests plus four CLI subtests. The whole Checkov directory passed 98 tests and 269 subtests. Azure Policy checks cover definition structure only. |
| OPA 1.23.0 | Exit 0 for 10 new tests and 173 repository tests including the new ones. GR-001 covers public access on the two AI resources only. See the [coverage gaps](register-changes.yaml). |
| Read-back | Exit 0 against synthetic valid, missing and wrong values on 20 fields. Seven requirements have limited configuration checks. The other 72 rows record manual evidence or exclusions. All API policy checks need separate evidence. |
| Azure harness | The 347 stub tests passed after installing the missing rsync tool locally. They exercise the existing harness. No new service has a live kit. |
| Documents | Links, public safety, document structure, plain writing and Markdown lint passed. |

## Repository check at PR 219

The [first repository run](https://github.com/marmigrace/az-aac/actions/runs/49032860095/job/150820728143) passed 872 tests, 398 subtests and 173 OPA tests. It failed on the three missing registrations.
The follow-up uses [main at 287ae91](https://github.com/marmigrace/az-aac/commit/287ae91851182251bb84e140ca455f4098c6b24b) after the separate workload batch and the original six candidates merged.
The table counts findings before and after this repair. Counts on different rows may concern the same files.

| Check | Main | With repair | Findings left |
| --- | ---: | ---: | --- |
| Guardrail coverage | 38 | 12 | Four workload modules still need their guardrail mappings. |
| Resource coverage | 29 | 11 | The separate workload batch has unregistered artefacts. |
| Pattern catalogue | 9 | 3 | SQL Database, Azure Files and API Management. |
| Generated standards | 0 | 0 | The generated pages match their sources. |
| Pattern standards | 1 | 7 | The existing Container Apps pending-list issue and six newly visible independent reviews. |
| Traceability | 0 | 12 | Six module reviews and six runbook reviews become visible after registration. |

Before registration, the pattern and traceability checks could not see the six candidates.
After registration only the [independent reviews](shared-changes.md#review-required-before-merge) remain for this batch.
All five checks with findings return 1. The standards generator check returns 0.
Check the separate workload registration with its owner. Do not accept unrelated changes in this repair.
Service Bus remains on the pattern pending list. No module is excluded from traceability.

The local `scripts/check.py` repeat exited 1 on the five checks above. Its offline subset passed 397 Python tests, 138 subtests and 173 OPA tests.
Existing fixtures for AKS, Key Vault, Log Analytics, managed identity and PostgreSQL need a registry download.
The Checkov directory and two long harness stub suites ran separately in the original checks. The complete PR run is authoritative for the submitted revision.
The review menu still lists Key Vault and omits the 18 current items. The older proof warnings relate to other services.

## Repeat the focused checks

Use a clean checkout, the repository Python requirements, Terraform and OPA. Inspect the synthetic fixtures first. Use the native commands in the [handover](claude-handover.md) in both roots for every service.
These additional commands run from the repository root. The last two require access to public sources or module registries. The input helper extracts only the variable contract and the XML helper evaluates the gateway locals without a provider.

```sh
checks=docs/architecture/connectivity-desktop-ai/checks
python3 "$checks/wave_inputs.py" . "$(mktemp -d)"
python3 "$checks/policy_render.py" .
python3 "$checks/readback.py"
python3 infra/terraform/modules/ai/ai-gateway/tests/check_policy.py -v
python3 -m pytest -q infra/policy-as-code/checkov
opa test infra/policy-as-code/opa
python3 scripts/check_claims.py docs/architecture/connectivity-desktop-ai/evidence-review.md
python3 scripts/check.py
```

## Review findings and repairs

The platform architect and Terraform engineer worked in two waves. A separate reviewer checked product support, safety and operations.
The engineer also reviewed the AI implementation, and the coordinator compared the resulting code with the standards, evidence and runbooks.
The final reviewer rechecked the handover against all six sets of outputs. These checks do not replace owner acceptance.

| Finding | Repair and verification |
| --- | --- |
| An existing API could be addressed using an unintended provider subscription. | The module checks the AzureRM provider subscription against the service ID before managing the child policy. Added a plan expected to fail on mismatch. |
| A lab subnet or public address could come from a different subscription. | Checked all three IDs against the requested subscription. Both new rejection cases passed the provider-free test. |
| Foundry change approval, cost allocation and gateway telemetry had overstated automation. | Kept the implementation evidence and assigned approval, cost attribution and complete performance monitoring to owners. |
| An optional model plan could be mistaken for a deployed model. | Added a separate saved-plan approval, apply and read-back before any funded inference. The default path ends without deploying a model. |
| A gateway could be mistaken for a tested connection. | Restricted the drill to two healthy tunnels on one authorised connection. Added immediate containment for unexpected reachability. Rechecked the runbook against the pattern. |
| DNS targets could refer back to the profile. | Rejected a direct loop, reran the input case and separated incident diagnosis from an approved failover exercise. Indirect loops still need DNS evidence. |
| A desktop host list could imply live capacity. | Exposed the nominal capacity after one host loss and kept registration, licences, login, profile continuity and recovery as owner tests. |
| A single-character project and invalid example location could slip through review. | Corrected validation and repeated the input cases. Kept the model opt-in and recorded the separate instant model access risk. |
| A rejected record could be mistaken for a throttling test. | Separated access, rebuild and alert tests. Specified the same three synthetic records and exact results before and after rebuild. |
| Gateway inheritance or caller headers could defeat local controls. | Checked base placement and six header removals in rendered XML. Require independent denial on failure and separate effective policy and log inspection. |
| Local Checkov discovery and register-only checks could miss controls. | Fixed discovery, ran the CLI cases and validated the integrated guardrail and resource registers. Kept the review failures visible. |

## Optional simplifications for the owner

1. Share the two Checkov fixture builders to reduce duplicate setup. A shared fixture could mask service-specific differences and would require coordinated ownership.
2. Remove the desktop association ID output if operators do not use it. This shortens the public interface but removes a potential reconciliation key.

Neither change is included.
