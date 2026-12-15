# RS-02 implementation and acceptance report

This report covers the draft change for issue #191, batch RS-02: Log Analytics workspace, Azure Monitor, Container Registry and Kubernetes Service (AKS). It states what changed, what was checked and what is still open. It is a candidate for owner review. It does not accept, approve or register anything as verified. It is based on `main` at `d7a556f`, which includes the merged activation change #193. The `resource-standard` workflow and agents from #193 have not run on a real Claude Code runtime, so every agent run below was a separate agent invocation, not the workflow.

## Result in one paragraph

All four standards are now version 2 with a claims file. No requirement ID was removed, renumbered or weakened, and the five Container Registry replacement aliases are intact. 49 new requirement IDs were added. The independent assurance verdict is **not accepted**: no high findings remain, but the 90 target and the no-open-medium rule are not met. Several open items are owner decisions. `check_claims.py` could not run here because the sandbox proxy blocks `learn.microsoft.com`.

## Requirement ID reconciliation

Counts are every row with an `id`, including Microsoft recommendation rows. Scripted from `git show main:<file>` against the working tree. Main's own edits to these four standards after the work began (test evidence, gaps, proof links and claims) were merged in by separate merge agents and checked by an independent merge reviewer.

| Standard | Version | IDs before | IDs after | Missing | New IDs | Aliases intact |
| --- | --- | ---: | ---: | --- | --- | --- |
| log-analytics | 2 to 2 | 28 | 31 | none | LAW-STD-029 to 031 | not applicable |
| azure-monitor | 2 to 2 | 23 | 28 | none | AZMON-STD-024 to 028 | not applicable |
| container-registry | 1 to 2 | 72 | 87 | none | ACR-STD-010 to 024 | yes (REQ-002, 004, 008, 009, 020) |
| aks | 1 to 2 | 90 | 116 | none | AKS-STD-012 to 037 | not applicable |

ACR-STD-009 was split: its scanning, approval and blocking outcomes are now ACR-STD-009 to 014. AKS-STD-001 to 006, 010 and 011 were split into the rows listed in the AKS standard's gap fields. The full old-to-new tables are in the author reports kept with the review record.

## Independent agent runs

Every role ran as a separate agent invocation (Sonnet). No agent approved its own output.

| Step | Runs | Outcome |
| --- | --- | --- |
| Evidence research | 4 | Packets with verbatim quotes. Preflight RS02-01 to 07 re-checked, all confirmed or qualified. |
| Authoring and migration | 4 | Two version 1 conversions, two targeted version 2 strengthenings. |
| Factual verification | 4 | Every quote re-fetched through the Microsoft Learn connector. |
| Domain and Well-Architected review | 1 | Scores 86, 72, 77, 62 before repair. One high (AKS missing topics) and several mediums. |
| Security and policy review | 1 | No high. Two mediums, both fixed. |
| Terraform and policy traceability review | 1 | Three highs (dropped source link, runbook overclaims, stale references), all fixed or recorded. |
| Repair (two rounds) | 8 | Each finding verified before editing. Rejected findings carry a reason. |
| Re-verification | 4 | 0 high. Mediums repaired in round 2. |
| Final assurance | 1 | Verdict: not accepted (see below). Run on the pre-merge version. |
| Merge onto main | 4 + 1 reviewer | Reviewer found 0 high and 2 medium (lost AKS `unverified` list, AKS-STD-006 verify contradicting its gap). Both fixed. |

Round 2 quotes (Log Analytics C99 to C127, Azure Monitor C46 to C51, Container Registry C78 to C84, AKS C63 to C69) were checked by the repairing agent against fully fetched pages. The final assurance agent re-fetched three of them. The rest have not had a second independent check.

## Quality assessment

Estimates against the delivery plan rubric. The before scores describe the version at the base revision, which had no claims file.

| Standard | Before | After |
| --- | ---: | ---: |
| log-analytics | about 60 | 88 |
| azure-monitor | about 52 | 80 |
| container-registry | about 45 | 85 |
| aks | about 35 | 82 |

A score does not override a failed gate. The target of 90 is not met.

## Commands and exit codes

Run from the repository root in the sandbox on this branch.

| Command | Exit |
| --- | ---: |
| `python3 scripts/check_resource_standards.py` | 0 |
| `python3 scripts/check_plain_writing.py` | 0 |
| `python3 scripts/check_public_safety.py` | 0 |
| `python3 scripts/check_resource_coverage.py` | 0 |
| `python3 scripts/check_links.py` | 0 |
| `python3 scripts/validate_docs.py` | 0 |
| `python3 -m pytest -q scripts/tests` | 0 (1020 passed, 21 skipped) |
| `python3 scripts/check_claims.py architecture/standards/<slug>.md` (each of four) | 1 |
| `python3 scripts/check_traceability.py` | 1 (130 errors) |
| `python3 scripts/check_pattern_standards.py` | 1 (168 errors) |
| `python3 scripts/check.py` | 1 |

- **check_claims**: every error is "could not read learn.microsoft.com" (proxy 403). Nothing else fails. This gate is **not passed** and must be re-run where Learn is reachable. Quotes were instead checked by hand against pages fetched through the Microsoft Learn connector, which is not the repository gate.
- **check_traceability and check_pattern_standards**: both passed on `main`. The new errors are expected. Changed or new requirements make the existing pattern, module and runbook reviews stale ("new or reworded since reviewed", "not recorded") and name tests that do not exist yet. The scripts say never to add a PENDING entry, and issue #191 says not to mark stale reviews as accepted, so none were. A person must review those downstream documents and run `--accept`.
- **check.py**: also fails in the sandbox because `checkov` is not installed (the Checkov tests cannot be collected) and `opa` and `terraform` are missing. On `main` the only failing group is the Checkov tests, for the same reason.

## Open items for the owner

1. AZMON-STD-001 stays `should`, but Microsoft requires the trusted-services bypass when virtual networks are enabled. Raise it to a conditional `must`?
2. AKS-STD-020 (supported version) was raised from `should` to `must`. This changes intent and needs approval.
3. AKS-STD-015 and 016 keep the repository baseline of 3 system and 2 user nodes. The service guide and baseline say 2 per user pool, and the compute decision tree says 3. Keep, or raise?
4. Five AKS `must` rows (001, 013, 015, 016, 020) apply to every cluster, as version 1 did. Microsoft's pages scope some of them to production.
5. ACR-STD-022 (Defender for Containers plan, `must`) cannot take effect on this registry while the module sets `network_rule_bypass_option = "None"` (ACR-STD-015). Learn pages disagree on whether a network-restricted registry can be scanned.
6. ACR-STD-004 says no exception, but portal deploys to some services need the admin account. Grant an exception?
7. AZMON-STD-011 and LAW-STD-029 have the same outcome. Keep both or cut one?
8. LAW-STD-029 and 030 are `should`. LAW-STD-029 could be `must`.
9. Application Insights has no network, lock or tag rows (AZMON-STD-026 gap).
10. `sources_checked` and `review_by` are not advanced. The ACR and AKS version 2 files carry the existing 2026-12-08 date because the schema requires one. No source was approved. New pages are candidates only.

## Follow-ups outside this change

- Pattern inheritance rows: private-aks, central-monitoring, private-log-analytics-workspace, then independent review and `check_pattern_standards.py --accept`.
- Runbook steps citing new IDs (aks, log-analytics, azure-monitor, acr) and independent `check_traceability.py --accept` for the AKS, Log Analytics and diagnostic-setting modules.
- Module tests named per ID (AKS_STD_013, 015 to 019, 022, 025, 036 and others), and `as-built.yaml` entries for AKS-STD-012 to 037, ACR-STD-010 to 024 and LAW-STD-029 to 031. Move the audit-admin step from AKS-STD-006 to AKS-STD-023 in the AKS test kit.
- `AKS_STD_005.rego` and the as-built check accept `Unmanaged`, which AKS-STD-019 now rejects.
- Reference architectures and the ACR release document still use the old meaning of ACR-STD-009.
- Update `scripts/requirements_reviewed.json` through the review process, not by hand.
- Logged diagnostics evidence stays as recorded: AKS proves only AKSAuditAdmin delivery on one cluster, and ACR diagnostics are BLOCKED.

## Shared files touched

`architecture/standards/README.md` (regenerated index), the four standards with their generated pages and claims files, and two test files, `scripts/tests/test_control_mappings.py` and `scripts/tests/test_check_resource_standards.py`. The tests read the Container Registry standard by position as version 1 (`musts`) and failed on the version 2 conversion. They now look rows up by ID and keep their assertions, with two exceptions to review: the version 1 alias projection case is skipped because no live version 1 example of that standard remains, and the version 2 page has no "Checkov and OPA (plan)" label for ACR-STD-004 and 005, so that test checks the named proof files instead. Adding that label to the version 2 generator is a follow-up. `architecture/resource-coverage.yaml` and `COVERAGE.md` were not changed (`check_resource_coverage.py` passes). RS-01, RS-03 and RS-04 branches also regenerate the README, so merge in order and regenerate it with `python3 scripts/check_resource_standards.py --write` after each merge.
