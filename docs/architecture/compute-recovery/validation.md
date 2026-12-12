# Offline verification of compute and recovery

The starting revision was `e70659cee1b70178e34299d2975d4e451c4d9e47` on 13 December 2026.
The [integration steps](integration.md) and [Azure handover](claude-handover.md) are separate.
All five Azure exercises remain **NOT RUN**.

## What was reviewed

The starting point was `main` after [PR 207](https://github.com/marmigrace/az-aac/pull/207).
Open issues, branches and pull requests showed no competing implementation for these five entries.
[Issue 140](https://github.com/marmigrace/az-aac/issues/140) ranks the work. It stays open.
The changes are isolated from the other delivery groups. No deployment, recovery, purchase or publication is implied by these results.

A platform architect wrote the patterns and procedures in two groups. The Terraform engineer built the compute modules,
examples and readback fixtures. The coordinator built the Backup component, diagrams, policy checks and handover.
A separate reviewer challenged product sources, failure cases, diagrams, permissions, protection and plan checks.
The architect and engineer also checked policy commands, Backup and the handover. These reviews leave formal acceptance with the repository reviewers.

## Per-service results

The two Terraform columns count successful mock plan runs. GET counts are partial configuration comparisons on synthetic responses.
An unchecked ID needs other evidence. The final row has no approved architecture for a live exercise.

| Service | Primary IDs | Module | Example | OPA tests | GET partial | GET unchecked | Azure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Virtual Machines](../../../architecture/patterns/compute/compute-vm-standard.md) | 16 | 19 | 2 | 10 | 5 | 11 | NOT RUN |
| [VM Scale Sets](../../../architecture/patterns/compute/compute-vmss-standard.md) | 15 | 24 | 2 | 10 | 7 | 8 | NOT RUN |
| [Container Instances](../../../architecture/patterns/containers/containers-containerinstances-standard.md) | 17 | 19 | 2 | 10 | 6 | 11 | NOT RUN |
| [Backup](../../../architecture/patterns/management/management-backup-standard.md) | 18 | 12 | 2 | 16 | 3 | 15 | NOT RUN |
| [Site Recovery](../../../architecture/patterns/management/management-siterecovery-standard.md) | 16 | N/A | N/A | N/A | N/A | 16 | NOT RUN |
| Total | 82 | 74 | 8 | 46 | 21 | 61 | NOT RUN |

## Verification method

Inspected all eight test files for `mock_provider "azurerm"`, plan-only commands and absence of live setup or state dependencies.
Ran the tests on Linux x86-64 with Terraform 1.17.3 and the pinned AzureRM 4.81.0 provider from a local mirror.
The host blocked the Unix sockets Terraform uses for plugins. A local Linux guest with no network adapter ran the CLI and provider together.
The guest used clean copies of the modules, example configuration and tests. No Azure session, remote backend, external state, live plan, apply or destroy was used.

For each of the eight roots in the [integration list](integration.md), start from a fresh copy of this revision.
Run the following from that root with the provider available. Inspect any changes to tests before running them.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
tflint
```

| Offline check | Exit | Result and limits |
| --- | ---: | --- |
| Format, backend-disabled init, validate and mock tests | 0 | Eight roots passed each step. All 82 runs passed. No mock result establishes product support |
| TFLint 0.66.0 | 0 | Eight roots passed on the corrected configurations |
| Example locks | 0 | Four read-only initialisations passed on Linux amd64. Signed checksums cover Linux and macOS on amd64 and arm64. No other platform was executed |
| OPA 1.23.0 | 0 | Strict compilation and 46 scoped tests passed, with 209 tests passing across the complete OPA tree |
| Mapping, reader and lock tests | 0 | 100 candidate mapping cases, nine existing reader tests and the lock-file test passed, with 29 subtests |
| `scripts/check_claims.py` | 0 | Each of the five patterns and five runbooks passed separately. Source checks do not grant approval |
| Diagram checks | 0 | Five editable diagrams, five SVGs, matching embedded XML and 125 labels. Reviewed rendered boundaries and connectors |
| Direct requirement checks | 0 | Exactly one inheritance row per primary ID. Each has an operating reference. The 26 proposed module settings have named test coverage |

Run these from the repository root in the prepared Python environment.

```sh
set -eu
opa check --strict infra/policy-as-code/opa/{virtual-machines,vm-scale-sets,container-instances,backup}
opa test --strict-builtin-errors infra/policy-as-code/opa/{virtual-machines,vm-scale-sets,container-instances,backup}
opa test infra/policy-as-code/opa
python3 -m pytest -q docs/architecture/compute-recovery/as-built/test_candidate_mappings.py \
  scripts/tests/test_check_as_built.py scripts/tests/test_provider_lock_files.py
```

Use Bash for the path lists. For each example, inspect `terraform test -json -verbose` in the isolated copy.
Pass the `test_plan` object from the valid run to the matching package in the [handover](claude-handover.md).
All four valid mock plans passed. All four invalid subscription runs produced incomplete plans and were rejected.
A wrong package or missing resource must stop the command.
Do not store real plan JSON in Git.

## Repository gates

The isolated branch intentionally omits the shared registers. The disposable copy combined only the proposed edits for these five entries with the starting revision.
Both use the original review and pending lists. The second column below shows the exit code for the isolated candidate.

| Script under `scripts/` | Exit | Disposable copy | What the result covers |
| --- | ---: | ---: | --- |
| `check_resource_standards.py` | 0 | 0 | Generated pages and requirement format |
| `check_guardrail_coverage.py` | 1 | 0 | Twelve missing entries. The proposal records the gaps, without granting coverage |
| `check_resource_coverage.py` | 1 | 0 | Five patterns, five runbooks and four module registrations needed |
| `check_pattern_catalogue.py` | 1 | 0 | Five missing pattern links |
| `check_pattern_standards.py` | 0 | 1 | Existing register misses all five. The combined copy checks them and requires five wording reviews |
| `check_traceability.py` | 0 | 1 | Existing register misses the four new modules. The combined copy requires four module and four runbook reviews |
| `check_links.py`, `validate_docs.py` | 0 | 0 | Local document links and document structure |

The final Markdown lint run checked all 21 new Markdown files. Plain writing and public safety passed.
The existing pattern exclusions are `networking/virtual-network`, `containers/private-acr`, `containers/containerapps-standard` and
`integration/servicebus-standard`. Traceability excludes the existing `networking/virtual-network` and `containers/container-registry` modules.
No exclusion, acceptance, workflow, guardrail or approval record changed.

**The full repository check failed with exit 1.** The first run preceded the final recovery files and lacked rsync.
It reported 478 passes, 347 skips, four lock failures and 35 setup errors. Installed rsync for the rerun and resolved the missing link.
The full rerun of `python3 scripts/check.py` with six local pytest workers reported 825 passes, 387 passing subtests,
four lock failures and 35 setup errors. The three register checks above also failed.
The four lock failures were corrected afterwards and the affected tests passed. There is no full green run.

The 35 setup errors occurred while starting provider plugins in the existing AKS (8), Key Vault (5), Log Analytics (11),
managed identity (6) and PostgreSQL (5) plan fixtures. Rerun the full suite on a host that permits local provider sockets.
The existing proof-history check skipped a shallow checkout. After fetching history, it returned 0 with 14 warnings on older proofs.
The existing Key Vault review menu also warns about a mismatch. Leave both with their owners.

## Findings and repairs

| Finding | Repair and remaining boundary |
| --- | --- |
| A secondary VM IP configuration could expose the host, and the provider can omit inbound NAT associations | Test all IP configurations and reject public addresses. The network owner must inspect actual NAT rules and frontends before use |
| A Flexible member can look like a standalone VM | Check the full source ID and vault region. Require a separate membership check in the handover |
| Container support and registry references were only input checks | Require two non-blank resource preconditions. Reran lint and mock plans. The owner must check each reference and authorise any exception |
| A plan could retain daily points while losing other protection | Deny shorter snapshot retention, unexplained period changes, replacement, deletion and unknown retention. Test both old and new policies |
| Malformed plans or a wrong OPA package could hide missing controls | Require complete resource changes and a defined zero-denial query. Independent probes covered 42 normal and adverse cases and 107 malformed inputs |
| Example locks lacked macOS checksums | Regenerated all four locks from signed packages. Reran the platform test and read-only init |
| Parallel guests exceeded available memory | Repeated the interrupted tests in a single network-isolated guest. Discarded incomplete runs |

## Possible reductions for owner review

1. After authorised integration, retire the separate citation list once the register holds all paths. This saves duplicate maintenance but loses a compact audit of proposed links.
2. Consolidate repeated example verification commands only if each README remains usable on its own. This saves editing time but makes a copied example harder to operate safely.

No proposed cut has been applied. Resolve the owner decisions and obtain separate live authority through the [deployment handover](claude-handover.md).
