# Offline verification of compute and recovery

The starting revision was `e70659cee1b70178e34299d2975d4e451c4d9e47` on 13 December 2026.
The [integration record](integration.md) describes the shared changes following [PR 217](https://github.com/marmigrace/az-aac/pull/217). See the [Azure handover](claude-handover.md) for live prerequisites.
All five Azure exercises remain **NOT RUN**.
These results describe the original batch. See the [later reconciliation](../pattern-delivery/reconciliation.md) for current registrations and technical reviews.

## What was reviewed

The starting point was `main` after [PR 207](https://github.com/marmigrace/az-aac/pull/207).
Open issues, branches and pull requests showed no competing implementation for these five entries.
[Issue 140](https://github.com/marmigrace/az-aac/issues/140) ranks the work. It stays open.
The comparison starts at the merge of PR 217 and includes the six registrations from PR 219. No live deployment or recovery exercise took place.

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

For each of the eight roots in the [integration record](integration.md), start from a fresh copy of this revision.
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

## Repository checks after integration

The [original GitHub run](https://github.com/marmigrace/az-aac/actions/runs/49035972690) on `7b6f05f` passed the Terraform job and 870 Python tests with 397 subtests.
Three checks failed because that revision kept shared files separate. The follow-up adds those records.

The table counts errors from the same scripts on three revisions. The first column uses [the merge of PR 217](https://github.com/marmigrace/az-aac/commit/6633c6d8da0e066ea2ccf98d494b13e0398bb595).
The next uses [the six registrations from PR 219](https://github.com/marmigrace/az-aac/commit/d529529802606eb475d4cb1fa84403725e10ecee).
The last adds the five compute and recovery entries from [issue 220](https://github.com/marmigrace/az-aac/issues/220).

| Check | After PR 217 | With PR 219 | With both integrations |
| --- | ---: | ---: | ---: |
| Guardrail coverage | 50 | 24 | 12 |
| Resource coverage | 43 | 25 | 11 |
| Pattern catalogue | 14 | 8 | 3 |
| Pattern standards | 1 | 7 | 12 |
| Traceability | 0 | 12 | 20 |

All 31 registration errors introduced by PR 217 are resolved. The remaining 26 registration errors concern Container Apps, Azure SQL Database,
Azure Files and API Management from [PR 212](https://github.com/marmigrace/az-aac/pull/212).

The checks now see the five compute and recovery patterns, four modules and four associated runbooks. Each requires review against its standard.
The six services in PR 219 account for a further six pattern reviews and twelve module and runbook reviews.
The pre-existing pattern finding concerns the Container Apps pending entry. Service Bus remains excluded from the pattern check.
Module traceability has no pending exclusions. The base comparison found no removed requirement IDs.
The acceptance menu still lists Key Vault. The review workflow, exclusions, approvals and shared policy code remain unchanged.

The integrated copy passed 17 of 22 standalone checks. The five failing checks are in the table.
Generated standards, links, public safety, documentation, formatting and all 219 OPA tests passed.
The focused tests for the catalogue, coverage, traceability, readback and provider locks passed 157 tests with 45 subtests.

### Reviews outstanding at the original integration

| Service | Pattern | Module and runbook |
| --- | --- | --- |
| Virtual Machines | compute-vm-standard | virtual-machines and virtual-machines-operations |
| VM Scale Sets | compute-vmss-standard | vm-scale-sets and vm-scale-sets-operations |
| Container Instances | containers-containerinstances-standard | container-instances and container-instances-operations |
| Backup | management-backup-standard | backup and backup-operations |
| Site Recovery | management-siterecovery-standard | No module. The exercise runbook needs separate operational review |

### Full local check and environment limits

`python3 scripts/check.py` returned 1 during integration on the base after PR 215.
It reported five pattern reviews and eight traceability reviews, 835 Python passes, 397 passing subtests and 35 provider setup errors.
The host blocked local plugin sockets for existing AKS (8), Key Vault (5), Log Analytics (11), managed identity (6) and PostgreSQL (5) fixtures.
The separate Linux guest ran the eight new Terraform roots without network access.
The hosted run linked above used the original candidate. The integration changes documentation and registers only. No Terraform, policy or test code changed.
Earlier local attempts also found missing rsync, an incomplete runbook link and missing macOS lock checksums. All three were corrected and retested.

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

1. Retire the separate citation list after the register changes merge. This saves duplicate maintenance but loses a compact audit of proposed links.
2. Consolidate repeated example verification commands only if each README remains usable on its own. This saves editing time but makes a copied example harder to operate safely.

No proposed cut has been applied. Resolve the owner decisions and obtain separate live authority through the [deployment handover](claude-handover.md).
