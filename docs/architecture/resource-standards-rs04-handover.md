# RS-04 data standards handover

Batch RS-04 covers PostgreSQL, Azure SQL (including Managed Instance) and Blob Storage, for [issue 190](https://github.com/marmigrace/az-aac/issues/190) and [issue 191](https://github.com/marmigrace/az-aac/issues/191). Work was done on 12 December 2026 and is a draft for owner review. Nothing here is accepted, approved or tested in Azure.

PR 193 (agent activation) merged while this work was under way. This branch merges the resulting main, including its new Azure SQL module, pattern, runbook and GR-004 and GR-012 checks. The agents and workflow from PR 193 are not yet proved on a real Claude Code workflow runner, so the three standards were produced by separate agent invocations started from one session, using the role briefs in the five agent files.

## What changed

| Standard | Version before | Active IDs before | Rows now | Musts | Shoulds | Facts file |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| PostgreSQL | 1 | 11 | 22 | 15 | 7 | new, 66 claims |
| Azure SQL | 1 | 12 | 30 | 26 | 4 | rewritten, 92 claims |
| Blob Storage | 1 | 11 | 22 | 16 | 6 | new, 44 claims |

Shared files touched: `architecture/standards/README.md` (generated index counts) and `sources/registry.yaml` (nine candidate pages, never approved). Other batches touch the same files, so merge in order and regenerate rather than hand-merge.

## Requirement ID reconciliation

All 34 old IDs are still present and every old `must` is still a `must`. No exception or condition was dropped. The `replaces` field only accepts REQ-style IDs, so splits are recorded in comments and gaps.

| Old ID | Now | New ID for the second outcome |
| --- | --- | --- |
| PG-STD-001 | public access off | PG-STD-012 (no firewall rules) |
| PG-STD-003 | secure transport on | PG-STD-013 (TLS floor) |
| PG-STD-004 | Entra authentication on | PG-STD-014 (password authentication off) |
| PG-STD-010 | backup retention | PG-STD-017 (backup redundancy chosen before creation) |
| BLOB-STD-001 | public access off | BLOB-STD-012 (private endpoint) |
| BLOB-STD-002 | Shared Key off | BLOB-STD-013 (anonymous access) |
| BLOB-STD-003 | secure transfer | BLOB-STD-014 (TLS 1.2) |
| BLOB-STD-005 | blob soft delete | BLOB-STD-015 (container soft delete) |
| BLOB-STD-010 | versioning | BLOB-STD-017 (lifecycle delete of old versions) |
| SQL-STD-001 | Database public access off | SQL-STD-014 to 017 |
| SQL-STD-006 to 010 | kept | SQL-STD-018 to 027 (diagnostics, assessment, alerts, zones, backup, restore) |

Other new rows are all `should` with a `gap`: PG-STD-015, 016, 018 to 022; BLOB-STD-016, 018 to 022; SQL-STD-028 to 031.

## Changes of intent for the owner to confirm

- BLOB-STD-010, 017 and 022 apply only without hierarchical namespace, because Learn says versioning is not supported there. Version 1 had no such condition.
- BLOB-STD-012 carries the same GR-001 exception as BLOB-STD-001, which matches the combined version 1 row. The "diagnostic settings" example was dropped from BLOB-STD-001 because no opened page supports it.
- SQL-STD-004 is still a `must`, now `our-choice`, because Learn both recommends TLS 1.2 and says to set no minimum when client needs are unknown.
- PG-STD-013 is a `must` that sets a TLS 1.2 floor. Learn advises leaving the parameter unset if clients need TLS 1.2. This is a repository choice and is recorded as one.
- SQL-STD-009, SQL-STD-024 and PG-STD-005 have no production scope. The owner decides whether to add a non-production exception.
- Statements were reworded where the checker rejects "Microsoft", "repository" or "Connect".

## Process followed

Separate agent invocations, each a different context from the one before:

1. Evidence research, one agent per resource (Microsoft Learn connector).
2. Authoring, one agent per resource.
3. Factual verification, one agent per resource, reopening every cited page with the Learn connector and comparing every quote.
4. Domain and Well-Architected review, security review and Terraform/policy traceability review, one agent each per resource (12 independent reviews in total with step 3).
5. Repair by fresh authors, then re-review by fresh reviewers.
6. Registration (index and candidate sources), validation runs and a final design review, then a last wording repair.

No author reviewed their own output. All agents ran on Sonnet. No stronger model was needed.

The first reviews found no high findings and about 25 medium findings, all repaired or recorded as owner decisions or engineering handoffs. The last re-reviews gave Blob Storage and PostgreSQL a pass on their own files and Azure SQL one medium (SQL-STD-025 scope), which was widened. The final design review then found three further mediums, which were repaired in a last pass. That last pass was checked only by the generator and by a diff of IDs and levels, not by a fresh reviewer.

## Quality assessment

No numeric score is given. A score cannot override a failed gate, and two gates below are not passed. Before this work the three standards were version 1 with 34 rows and no facts file for PostgreSQL or Blob Storage. After it every row has a verification method and a gap or proof record, all ten topics and all five pillars are addressed or their gap is stated, and no unverified product fact is presented as Microsoft guidance. Performance Efficiency has few or no mapped rows in each standard, and each header says why.

## Validation results

| Command | Result |
| --- | --- |
| `check_claims.py` on the three standard pages | Blocked, exit 1. Every error is "could not read" because the sandbox proxy returns 403 for learn.microsoft.com. There are no "no claim for" or "quote not found" lines, but nothing was fetched, so the script proved nothing. |
| Independent quote checks through the Microsoft Learn connector | 66 + 92 + 44 claim quotes compared with fetched pages by separate verifiers. All quotes were verbatim. A few claims support their text only in part, and these were reworded. Rerun the script where Learn is reachable before accepting. |
| `check_resource_standards.py`, `check_resource_coverage.py`, `check_guardrail_coverage.py` | Pass |
| `check_links.py`, `check_public_safety.py`, `validate_docs.py`, `check_plain_writing.py` | Pass |
| `check_guardrail_coverage.py` | Pass. It required SQL-STD-007 to list all four GR-012 policy files, so they are listed. |
| `check_traceability.py` | Fails, 108 errors. Main passes. |
| `check_pattern_standards.py` | Fails, 114 errors. Main passes. |
| `check.py` | Expected to fail because of the two checks above (run before the merge of main: 455 tests passed, 395 skipped). OPA and Terraform are not installed here, so those checks were skipped. |

The traceability and pattern failures are caused by changed requirement text and IDs: 38 module and 30 runbook rows "new or reworded since reviewed", 74 pattern rows the same and 40 "not recorded", 13 rows with no named test run (BLOB_STD_012, 013, 014, 015, 017; PG_STD_012, 013, 014; SQL_STD_014, 015, 018, 025, 026) and 27 rows the module does not set and no runbook or pattern step cites. Clearing them needs a person other than the author to review and `--accept`, and edits to `infra/` and policy files, which this issue puts out of scope. Nothing was accepted and no check was weakened.

## Engineering handoff, outside this change

- Add test runs named for BLOB-STD-012, 013, 014, 015, 017 and PG-STD-012, 013, 014 in the module tests.
- Update stale old-ID references in `architecture/patterns/data/blob-standard.md`, the Blob and PostgreSQL module READMEs and comments, `infra/policy-as-code/BlobStorage.md` and `PostgreSQL.md`, several reference architectures and `docs/architecture/storage-review.md`.
- Add the new IDs to the GR-001 and GR-002 Azure Policy `requirementIds`, Checkov and OPA metadata (PG-STD-012, 013; BLOB-STD-014).
- Re-key `infra/tests/azure/postgresql-flexible-server/as-built.yaml` to the new IDs and fix its date.
- Refresh `scripts/requirements_reviewed.json` through the accept process.
- Azure SQL now has a SQL Database module, pattern, runbook and the GR-012 assessment guardrail on main. Managed Instance has no module, runbook or policy, no Azure run is recorded, and several `default.input` names in the SQL standard are not module variables (only `backup_retention_days` is). GR-012 checks only Express vulnerability assessment, so `checked_by` on SQL-STD-007 is partial.
- Open items with no evidence: PostgreSQL diagnostics (failed on 12 December, issue 156), whether the Blob trusted-service exception works with public access disabled, Azure Backup behind a network security perimeter, and the PostgreSQL and SQL points listed as unverified in each standard's gaps.

## Dates

`sources_checked` is 12 December 2026 for Azure SQL and Blob Storage, set after independent verifiers opened every cited page. PostgreSQL keeps its earlier date because five cited pages were not fully reopened after repair. The owner must still approve the candidate sources in `sources/registry.yaml`.
