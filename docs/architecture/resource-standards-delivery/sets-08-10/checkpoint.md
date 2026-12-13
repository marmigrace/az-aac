# Resource standards delivery: Sets 8–10

Status: draft guidance in the canonical catalogue, owner review required. Baseline: `fc0425da9e0a88881bc85d714d604acf152b968a`. Scope: RS-15 to RS-19. RS-20 is not closed.

## Delivery

The owner directed the author to place these standards in `architecture/standards/` rather than candidate staging. Twenty new version 2 YAML files and their corresponding Markdown pages and claims files are included. This is a single draft PR across the three sets because all three change the same coverage and source registers. No existing standards, guardrail definitions, infrastructure, runtime policy, source approvals, priorities or deployment evidence were changed.

| Set | Batches | Standards | Requirements | Must | Should | Sampled claims |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 8 | RS-15, RS-16 | 8 | 97 | 95 | 2 | 17 |
| 9 | RS-17, RS-18 | 8 | 93 | 92 | 1 | 13 |
| 10 | RS-19 | 4 | 45 | 43 | 2 | 7 |
| Total | | 20 | 235 | 230 | 5 | 37 |

Catalogue presence grows from 23 to 43 of 74 entries on the pinned base. Set 3 was merged concurrently and is preserved. Other unmerged delivery PRs are not included. Presence is not acceptance. The resource boundaries and material warnings are in the YAML headers. The companion facts files list unresolved source questions. The `sources_checked` date is the date of sampled author reading only, because the current version 2 schema requires a date. It is not evidence that G1 is complete.

## Validation and evidence

Local candidate validation used the pinned version 2 JSON Schema with jsonschema Draft202012Validator and FormatChecker, plus a local deterministic check for identifiers, ten-topic coverage, checklist code ranges, statement structure, defaults and source references. The first run returned 49 findings. The repaired run returned zero across 20 standards, 235 requirements, 37 claims and 16 defaults. The five compact transfer packets matched their independently calculated 32-bit FNV-1a hashes. Connector read-back parsed all 20 YAML files and checked 235 rows. Markdown pages and shared views reproduce the applicable pinned generator logic using connector-side code. The native Python generators, live claim checker, whole repository offline suite and live Azure checks were not run: the local checkout failed DNS resolution. These are blocking checks before merge. No independent specialist agent runs occurred; all perspectives were performed in one author session.

## RS-20 assurance checkpoint (open)

| Finding | Disposition |
| --- | --- |
| Scope and coverage | Exact 20 names mapped, including the retiring watcher and governance control-plane resources. AI gateway is an APIM profile. Logic Apps Standard and Data Factory share a conditional resource entry. Owner review required. |
| Product evidence | 37 sampled quotes across 25 pages, not exhaustive. Full applicable service guides, security baselines, property values, lifecycle and SKU conditions remain open. No Microsoft requirement is claimed from repository judgement. |
| Implementation traceability | No requirement-specific automatic enforcement or operational proof was established for the new standards. Do not infer that existing GR-001/002/003 checks cover these resources. |
| Cross-resource consistency | Apply base APIM, identity, monitoring, storage and networking standards alongside service-specific requirements. Verify overlap and precedence with Sets 1–7 and actual code before acceptance. |
| Validation | Run the repository's native generators and checks on the exact candidate head. Investigate all differences; do not weaken the check. |
| Independence | Separate source, domain/WAF, security, engineering and design reviewers have not accepted this output. No final quality score assigned. |
| Acceptance | Prior foundation and workflow assurance gates remain open (#194, #195, #191). RS-20 remains open until all sets, dispositions and acceptance gates are complete. |

### Ranked remaining work

1. Check product facts and scope before use, particularly destructive actions, service retirement, SaaS isolation, SQL Arc privileges and AI processing boundaries.
2. Run native generation and validation. Reconcile the complete catalogue against concurrent work.
3. Review service-specific requirements for compound outcomes, supported configuration values, mandatory threat protection, default and exception applicability. Split duplicated controls only after owner review.
4. Record actual implementation gaps for engineering handoff. Do not add speculative Terraform, policy or live test evidence.

Suggested cuts for owner review: combine repeated generic evidence-gap wording only if the schema and generator preserve each row's gap (reduces prose but may hide distinct enforcement gaps); remove duplicated shared control statements only after confirming the base standard applies (reduces drift but may weaken service-specific scope). Neither change has been applied.

## Required checks before acceptance

Run `python3 scripts/check_resource_standards.py --write`, `python3 scripts/check_resource_coverage.py --write`, `python3 scripts/check_resource_standards.py`, `python3 scripts/check_resource_coverage.py`, `python3 scripts/check.py`, and `python3 scripts/check_claims.py architecture/standards/<slug>.md` for every new standard. Record exact outputs and skipped checks. Resolve remaining source and review findings before promoting.
