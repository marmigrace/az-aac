# Offline results for six connectivity, desktop and AI candidates

**Draft only. Azure tests NOT RUN.** No Azure login, state connection, live plan, deployment, failure injection or spend.
Keep live approval, release order and human review open. Use the [deployment handover](claude-handover.md) only after the blockers below are resolved.

Reviewed on 13 December 2026 against [main at e70659cee1b70178e34299d2975d4e451c4d9e47](https://github.com/marmigrace/az-aac/commit/e70659cee1b70178e34299d2975d4e451c4d9e47).
Refreshed the branch base and repeated the integration checks against [de647189398a4c76c1209929c90ec5eae9fa126f](https://github.com/marmigrace/az-aac/commit/de647189398a4c76c1209929c90ec5eae9fa126f) after the foundation changes merged. The [brief](../pattern-delivery/az-aac-03-connectivity-ai.md) matches the original.
[Issue #210](https://github.com/marmigrace/az-aac/issues/210) covers these files. [Issue #140](https://github.com/marmigrace/az-aac/issues/140) remains a separate ranking decision.
The branch review found foundation and workload changes outside these six service paths. This draft takes no dependency on an unmerged implementation.

## What ran locally

Each row includes one module and one example. The format and initialisation columns give passing roots.
The native column counts mock runs written, **all blocked locally**. Input tests use a separate provider-free copy and cannot demonstrate resource plans.

| Pattern | Requirement IDs | Format | Init | Native mocks blocked | Input cases passed | Azure |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hybrid](../../../architecture/patterns/networking/hybrid-standard.md) | 15 | 2 | 2 | 12 | 9 | NOT RUN |
| [Edge](../../../architecture/patterns/networking/edge-global.md) | 15 | 2 | 2 | 16 | 12 | NOT RUN |
| [Desktop](../../../architecture/patterns/compute/virtualdesktop-standard.md) | 12 | 2 | 2 | 16 | 12 | NOT RUN |
| [Foundry](../../../architecture/patterns/ai/foundry-standard.md) | 12 | 2 | 2 | 19 | 13 | NOT RUN |
| [Search](../../../architecture/patterns/ai/search-standard.md) | 13 | 2 | 2 | 16 | 13 | NOT RUN |
| [AI gateway](../../../architecture/patterns/ai/gateway-standard.md) | 12 | 2 | 2 | 19 | 13 | NOT RUN |
| **Total** | **79** | **12** | **12** | **98** | **72** | **NOT RUN** |

Terraform 1.17.3 used AzureRM 4.81.0 from a local mirror. The six examples use read-only locks.
Each isolated copy passed `terraform fmt -check -recursive` and `terraform init -backend=false -input=false` with exit 0.
Module initialisation produced local mirror checksum warnings. No generated module lock is included.
Every `terraform validate` and `terraform test` returned 1. The AzureRM process could not open its local Unix socket.
The repeat run hit the same restriction. TFLint 0.61.0 also returned 1 at plugin initialisation for all 12 roots.
Run all three checks again in an environment where provider processes can start. Check the exact commit and the CI job steps before relying on a remote result.

## Other checks

| Check | Outcome and limit |
| --- | --- |
| `scripts/check_claims.py` | Exit 0 for the six patterns, six runbooks and [source review](evidence-review.md). The six pattern files carry 42 excerpts and the review carries 56. A later combined fetch was blocked. A local cross-check mapped all 82 Learn page references in the 29 changed Markdown files to the claim records. The check verifies matching text. Human interpretation and candidate approval remain open. |
| Requirement review | The repository parsers found every primary ID exactly once in its pattern, a procedure for each and planned-value assertions for all 19 proposed settings. See the [trace](requirements.md). No statement of execution follows from the parse. |
| Drawings | Six editable sources and six SVGs inspected. Compared labels, icons and five relationships per diagram. No shared diagram changed. |
| Provider-free checks | Exit 0 for the 72 variable cases, seven Terraform policy renders and six gateway XML tests. Verified inheritance order, identity, rate, quota, fixed route, header removal and metric shape. Runtime policy effects remain open. |
| Checkov and policy JSON | Exit 0 for seven focused tests plus four CLI subtests. The whole Checkov directory passed 98 tests and 269 subtests. Azure Policy checks cover definition structure only. |
| OPA 1.23.0 | Exit 0 for 10 new tests and 173 repository tests including the new ones. GR-001 covers public access on the two AI resources only. See the [coverage gaps](register-changes.yaml). |
| Read-back | Exit 0 against synthetic valid, missing and wrong values on 20 fields. Seven requirements have limited configuration checks. The other 72 rows record manual evidence or exclusions. All API policy checks need separate evidence. |
| Azure harness | The 347 stub tests passed after installing the missing rsync tool locally. They exercise the existing harness. No new service has a live kit. |
| Documents | Links, public safety, document structure, plain writing and Markdown lint passed. |

## Why the repository check is red

The base run of `python3 scripts/check.py` returned 1 with 478 passes, 347 skips before rsync was available and 35 existing provider setup errors.
The unrestricted candidate rerun stopped during pytest. Its registry lookup for existing module tests was blocked. There is no final exit code for that attempt.
For the local-only repeat, pytest omitted the five existing Terraform plan fixtures that initialise external modules. These account for 35 tests across AKS, Key Vault, Log Analytics, managed identity and PostgreSQL.
The Checkov directory and both stub suites ran separately as reported above. The remaining 387 tests and 128 subtests passed on the initial revision.
After the refresh, this same group passed 392 tests and 129 subtests. The 11 foundation DNS input checks also passed separately.
The offline repeat returned 1 for the three missing shared registrations below. The repository scripts and test configuration are unchanged.

| Repository script | Draft exit | Result with proposed changes in a disposable copy |
| --- | ---: | --- |
| `check_guardrail_coverage.py` | 1 | 0 after adding 18 service controls and linking the eight previously unregistered files. |
| `check_resource_coverage.py` | 1 | 0 after registering 18 candidate paths. |
| `check_pattern_catalogue.py` | 1 | 0 after linking six patterns. |
| `check_resource_standards.py` | 0 | 0 after regenerating the affected pages. |
| `check_pattern_standards.py` | 0 | 1 for six missing pattern reviews. The draft check alone missed all six. |
| `check_traceability.py` | 0 | 1 for six missing module reviews and six missing runbook reviews. The draft check alone missed all 12. |

The trial regenerated the catalogue, standards and resource coverage outputs in a separate copy. No review record, exclusion, acceptance workflow or shared register was changed in this draft.
The first run excluded the virtual network, private ACR, Container Apps and Service Bus patterns and the virtual network and container registry modules.
After the refresh, only the Container Apps and Service Bus patterns remain on the existing pending list. No module is excluded.
The existing Key Vault review menu warning and older proof warnings remain outside this change.
Follow the [integration notes](shared-changes.md) before running the full suite again.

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
| A gateway could be mistaken for a tested connection. | Restricted the drill to two healthy tunnels on one authorised connection. Added immediate containment for unexpected reachability. Rechecked the runbook against the pattern. |
| DNS targets could refer back to the profile. | Rejected a direct loop, reran the input case and separated incident diagnosis from an approved failover exercise. Indirect loops still need DNS evidence. |
| A desktop host list could imply live capacity. | Exposed the nominal capacity after one host loss and kept registration, licences, login, profile continuity and recovery as owner tests. |
| A single-character project and invalid example location could slip through review. | Corrected validation and repeated the input cases. Kept the model opt-in and recorded the separate instant model access risk. |
| A rejected record could be mistaken for a throttling test. | Separated access, rebuild and alert tests. Specified the same three synthetic records and exact results before and after rebuild. |
| Gateway inheritance or caller headers could defeat local controls. | Checked base placement and six header removals in rendered XML. Require independent denial on failure and separate effective policy and log inspection. |
| Local Checkov discovery and register-only checks could miss controls. | Fixed discovery, ran the CLI cases and tested proposed coverage in a separate copy. Kept the review failures visible. |

## Optional simplifications for the owner

1. Share the two Checkov fixture builders to reduce duplicate setup. A shared fixture could mask service-specific differences and would require coordinated ownership.
2. Remove the desktop association ID output if operators do not use it. This shortens the public interface but removes a potential reconciliation key.

Neither change is included.
