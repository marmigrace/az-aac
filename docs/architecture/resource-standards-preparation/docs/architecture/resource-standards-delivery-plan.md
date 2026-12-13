# Resource standards delivery programme

Status: proposed, prepared for owner intake and review. Repository baseline: `e8b24597c974d216d879eb4db74388e7e02356df`, 12 December 2026. This plan does not approve Azure configuration, replace the resource register or change its priority values.

## Objective and scope

Assess every registered AZ-AAC resource entry. Author or re-review each applicable resource standard using the existing version 2 template, schema, generation scripts and evidence convention. A standard specifies one verifiable outcome per requirement. It is not a reference architecture, an implementation pattern, a deployment, a regulatory certification or a claim of production readiness.

Baseline from `architecture/resource-coverage.yaml`: 74 entries, 15 existing standards, 43 deployable entries without a standard and 16 other entries without a standard. The last group uses `deployable: false` in the test-kit model. That flag does not decide whether a service needs a standard. Some of these entries have real tenant-level, subscription-level, SaaS or Arc resources. Some entries are composite design topics. Some overlap existing standards. Assess all of them and document the applicable boundary.

Do not target 74 YAML files irrespective of scope. Target 74 accounted-for entries, with a verified standard, an explicitly accepted reference to other standards, an approved scope-decomposition follow-up, or an approved reason that no standard applies. A blocked or unresolved disposition remains open. Do not count a no-standard disposition as a written standard.

Review the selected reference architecture's claims and decisions first, carrying forward the applicable Batch 27 consistency and evidence findings. Do not mark Batch 27 complete on the strength of this programme. Reconcile architecture conflicts before turning a recommendation into a requirement.

## Execution sets

Use exact resource names from the resource register. The first four batches cover all 15 existing standards. Preserve existing IDs, exceptions, intent and references. Migrate version 1 only after comparing each old outcome with the candidate version 2 row. Do not rewrite existing version 2 standards merely to change their format. The remaining resource batches assess all 59 entries without standards.

| Set | Batch | Focus | Resource register names |
| --- | --- | --- | --- |
| 1 | RS-01 | Foundation pilot | Virtual Network (hub-spoke landing zone); Hub-spoke platform; Identity and access (incl. managed identities); Secrets and keys (Key Vault) |
| 1 | RS-02 | Existing platform baseline | Log Analytics workspace; Azure Monitor (incl. Application Insights); Container Registry; Kubernetes Service (AKS) |
| 2 | RS-03 | Existing integration baseline | Event Hubs; Service Bus; API Management; Container Apps |
| 2 | RS-04 | Existing data baseline | PostgreSQL; Azure SQL (incl. Managed Instance); Blob Storage |
| 3 | RS-05 | Network security and private access | Network security and inspection (incl. NSG); Private connectivity (Private Link, DNS); Bastion; NAT Gateway |
| 3 | RS-06 | Network connectivity | Hybrid connectivity (incl. ExpressRoute); Edge traffic management; Regional traffic management; Virtual WAN |
| 4 | RS-07 | Security capabilities | DDoS Protection; Defender for Cloud; Entra External ID |
| 4 | RS-08 | Management and recovery | Network Watcher; Automation; Backup; Site Recovery |
| 5 | RS-09 | Application hosting | App Service; Functions; Container Instances; GitHub Container Registry |
| 5 | RS-10 | Integration | Event Grid; API Center; App Configuration; Application communication |
| 6 | RS-11 | Database services | MySQL; Managed Redis; Database Migration Service; SQL Server and Oracle on VMs |
| 6 | RS-12 | Storage | Azure Files; Data Lake Storage; Managed Disks; Elastic SAN |
| 7 | RS-13 | Specialist storage and data | Container Storage; NetApp Files; Managed Lustre; Data Explorer |
| 7 | RS-14 | Compute | Virtual Machines; VM Scale Sets; VM Image Builder; Arc-enabled servers |
| 8 | RS-15 | Specialist compute | Virtual Desktop; Batch; DevTest Labs; Chaos Studio |
| 8 | RS-16 | Enterprise data | Databricks; Fabric; Oracle Database@Azure; SQL Server enabled by Arc |
| 9 | RS-17 | AI platform | Microsoft Foundry; AI Search; AI gateway; AI services |
| 9 | RS-18 | Platform capabilities and transition | Workflow and data movement (Logic Apps, Data Factory); Power Platform; Portal dashboards; Database watcher (retiring) |
| 10 | RS-19 | Governance | ARM and Bicep deployment; Azure Policy; Cost Management; Management groups and subscriptions |
| 10 | RS-20 | Final independent assurance | Review the complete resulting standards inventory, dispositions, evidence, implementation boundaries and open gaps. No new resource entry. |

At most four entries per resource batch and two batches per set. One reviewed issue or approved bundle, one branch, one consolidated draft PR per set. Start with RS-01 as a pilot. Pause before RS-02 until the real Claude workflow and the pilot quality gates are proved. Run read-only reviews in parallel. Serialize authoring and shared registration to avoid overlapping YAML and generated-page edits. Do not start a second delivery set until the previous set's required checks and owner merge are complete. If a complex composite topic exceeds the reviewable size, hold it and propose a split for owner approval instead of silently widening scope. Preserve the register's existing order and priorities.

## Scope disposition before writing

- Existing resource standard: read YAML, generated page, facts, current reference architecture, matching code, guardrails, runbooks and tests. Preserve the existing filename and IDs. Compare old and candidate outcomes. No weakening without explicit owner decision.
- New resource: confirm the actual service/resource types, applicability, tier, region and lifecycle. A row grouping several service types needs an agreed coverage decision before writing. Do not make all conditions universal.
- Non-kit entry: independently assess tenant/subscription/SaaS resource requirements. Do not infer non-applicability from `deployable: false`. Use an existing standard only where its scope genuinely covers the resource, and keep that decision explicit.
- Retiring service: verify current lifecycle notice and assess transition-only controls. Do not promote it as a new deployment default.
- Conceptual topic: record the resource-level standards it depends on or why no resource is provisioned. Obtain owner approval for any no-standard or reuse disposition. Do not make up a standard.
- An unresolved scope, unsupported product fact or missing approval blocks the affected batch. Do not register partial work as complete.

## Agent roster and responsibilities

| Role | Agent | Responsibility |
| --- | --- | --- |
| Programme coordinator | Existing `architecture-delivery-coordinator` | Scope, intake, exact batch membership, independent handoffs, findings reconciliation, stop/continue gate, owner review. No authoring. |
| Research and independent fact assurance | Existing `evidence-verifier`, fresh instances | Open primary sources, record actual quotes and exact conditions. Research first, independently reopen the source pages after writing. No editing. |
| Standards author | New `resource-standard-author` | Author or convert only the allocated YAML and facts; generate its Markdown with the existing generator. Preserve IDs, defaults, exceptions and gaps. |
| Domain/WAF reviewer | New `resource-standard-domain-reviewer` | Expert review of the assigned technology and all five WAF pillars; challenge applicability, destructive changes, service variants and omissions. |
| Security specialist | Existing `security-policy-reviewer` | Read-only check of security outcomes, least privilege, exception scope and actual guardrail coverage. Do not run commands in this stage. |
| Engineering traceability reviewer | New `resource-standard-implementation-reviewer` | Read the actual Terraform, patterns, guardrails, tests and runbooks. Check `set_by`, `checked_by`, `proven_by` and `gap` without inventing implementation. Also checks scope and stable IDs. |
| Validation runner | New `resource-standard-validation-runner` | Run explicit, read-only checks. Record exact command, exit status, skipped checks and evidence. No source approval or edits. |
| Serial registrar | New `resource-standard-registrar` | Update the two canonical registers from verified outputs, regenerate shared pages, record scope dispositions and run the final checks. No authoring or accepting requirements. |
| Final independent reviewer | Existing `design-reviewer` | Cross-resource consistency, plain writing, reader usefulness and remaining gaps. Owner alone accepts and merges. |

The domain reviewer uses the assigned Azure service as its area of expertise and examines security, reliability, cost, operations and performance separately. Use a fresh focused reviewer for difficult networking, data protection, identity, platform lifecycle, performance or cost questions where the core panel cannot resolve the evidence. Do not add permanent agents for every SKU. The writer and every acceptance reviewer must be different agent invocations, with no self-approval. Model selection alone is not evidence of expertise. Use Sonnet for the routine specialist stages, escalate contradictions or high-risk irreversible changes to a stronger available reviewer when needed. Do not assume a paid model is available or run open-ended research loops.

## Standard authoring contract

Use `template/resource-standard-template.yaml` and `schemas/resource-standard.schema.json` without introducing a competing format. Consider network, identity, encryption, resilience, recovery, monitoring, threat, lifecycle, change and cost. Each topic has applicable requirements or a justified not-applicable entry, never both. Use one outcome per stable ID. Every line has an actionable verification method, applies-to condition where needed, rationale, level, source/basis and WAF mapping. Preserve old IDs and their intent. A new `must` is a minimum for every applicable production instance; a `should` permits a recorded reason to differ. Optional service advice goes in the existing Microsoft recommendations block where appropriate. Do not force a fixed regional design, budget, performance or recovery target onto every adopter. Explicitly distinguish proposed defaults, mandatory repository choices and documented Azure defaults.

All implementation links must be grounded in the file and relevant code, not merely a similarly named guardrail or test. Where implementation, runtime enforcement or operational evidence is missing, state it with `gap`. A standard can be complete as guidance while engineering gaps remain open. Do not mark a resource deployed, an exception approved or a control tested simply because a file exists. Existing live evidence must retain its tested revision, scope and date.

## Evidence and factual quality protocol

1. Identify all factual product claims, including limits, region/tier conditions, names, defaults, previews, retirements, data loss, forced replacement, permissions and network exceptions. Reuse the existing registry where possible.
2. Open the current Microsoft Learn service guide (if available), relevant product security/reliability/best-practice and API documentation, security baseline and five WAF checklists. Use primary publisher pages for any optional NIST, CIS, MCSB or APRA mapping. Do not rely on a search snippet, other AI output, an old source date or an unverified URL. Preserve qualifiers and source date where visible. Do not copy licensed benchmark text.
3. Maintain a compact evidence packet with claim, exact URL, short verbatim supporting quotation, section, access date, applicable SKU/region/version and verdict. Quotes must support the actual proposition. If a source conflicts, record both sources and the unresolved condition. A quote match alone proves text presence, not correctness, completeness or applicability.
4. Write the facts file `sources/claims/<slug>.yaml` in the existing format. Every displayed Microsoft Learn link except WAF code links needs a claim record. Default sources also need evidence quoting the value. Distinguish repository choices from recommendations and product facts. Reopen and verify any claim changed in repair. Do not set or advance `sources_checked` without a successful full applicable-source review.
5. Independently verify the actual candidate, including wording, source coverage, missing material recommendations, WAF fit, exception conditions, generated page and actual traceability. A failed lookup, absent reviewer response, incomplete result or unsupported material claim is a blocking finding. No silent exclusions or fabricated citations.

## Stage gates

| Gate | Evidence required | Stop condition |
| --- | --- | --- |
| G0 Scope | Exact registry row, old IDs, agreed variant and disposition | Ambiguous resource boundary or unapproved no-standard outcome |
| G1 Source evidence | Current primary-source packet and review of applicable WAF and product sources | Missing sources, unresolved material contradiction, wrong SKU or preview status |
| G2 Authoring | Schema-valid YAML, generated page, facts file, atomic outcomes and stable IDs | Unsupported requirement, changed intent, missing topic or unsafe default |
| G3 Independent reviews | Separate source, domain/WAF, security and engineering review responses | Any unresolved finding, absent reviewer or unverified material fact |
| G4 Validation | Real command outputs for generation, claim and standards checks; all targeted checks pass | Nonzero exit, missing tool, unexpected shared-file error or skipped applicable check |
| G5 Serial registration | Correct coverage/source register updates, generated outputs and full offline checks | Missing/failed registrar output, incomplete resource batch, invalid register or failed check |
| G6 Acceptance | Final independent review and green CI on the exact candidate head; owner reviews and merges | No independent acceptance, red/unknown checks, unresolved risk or unapproved scope |

Run the existing `resource-standard` workflow only after the candidate orchestration and pilot are validated. For one resource batch, supply the exact registry names. For parallel research across batches, use the existing `register: false` handoff only when all local authoring scopes are disjoint. `READY_TO_REGISTER` is not complete. A serial coordinator must validate the whole set before registration. A `COMPLETE` workflow status is limited to verified generation/registration and offline checks, never independent owner acceptance or live implementation proof.

## Quality assessment

Assess each candidate before and after repair against the same rubric. Score only demonstrated criteria. Use `not assessed` when evidence is absent and do not roll an unassessed dimension into a fabricated overall percentage. A score cannot override a stop condition.

| Dimension | Weight | Passing evidence |
| --- | ---: | --- |
| Product factual accuracy and source coverage | 30 | Every material statement supported in context; no unverified material claims |
| Requirements and applicability | 20 | Atomic, testable, stable IDs, explicit conditions and exceptions, ten topics assessed |
| Security and resilience | 15 | Correct fail-closed controls, data loss warnings, least privilege and recovery |
| WAF and design trade-offs | 10 | All five pillars assessed, accurate checklist mapping and honest gaps |
| Implementation and validation traceability | 15 | Actual matching code/controls/tests read, missing proof labelled honestly |
| Plain writing and maintainability | 10 | Generated pages current, clear rationale/verification, no contradictory or duplicate rows |

Proposed release threshold: at least 90/100, all dimensions assessed, zero unresolved high/medium findings and all mandatory gates passed. Low-risk implementation gaps may be explicitly accepted as guidance gaps, not as missing factual evidence. An unresolved review finding does not disappear merely because a score is high. The author cannot assign final acceptance.

## Commands and outputs

Use the existing repository scripts from the repository root. During per-resource authoring:

```sh
python3 scripts/check_resource_standards.py --write <slug>
python3 scripts/check_claims.py architecture/standards/<slug>.md
```

After the entire set passes review, the registrar updates `architecture/resource-coverage.yaml` and `sources/registry.yaml` (candidate entries only, actual checked dates). Regenerate, do not hand-edit generated pages:

```sh
python3 scripts/check_resource_standards.py --write
python3 scripts/check_resource_coverage.py --write
python3 scripts/check_resource_standards.py
python3 scripts/check_resource_coverage.py
python3 scripts/check_links.py
python3 scripts/check_public_safety.py
python3 scripts/validate_docs.py
python3 scripts/check_plain_writing.py
python3 scripts/check.py
```

Run claim verification for each changed standard explicitly. `check.py` excludes network-dependent claims and live Azure checks. Capture its skips separately; no green result can replace source verification. Re-read affected patterns and module/runbook acceptance records when requirements change; do not accept reviews or hide pending checks. Run no Azure deployment, destructive command, policy assignment or billing change. Do not modify validators, CI or repository settings to get a pass.

Each set produces source YAML, generated Markdown, facts files, register changes, findings/evidence checkpoint and engineering gap handoff. Record per-resource disposition, baseline revision, changed paths, source coverage, actual tests and results, score or not assessed, reviewer responses, unresolved issues and exact head revision in the PR. Raise one owner-reviewed intake issue per set, following the existing linked-issue process. Close it only after verified delivery. Do not create extra tickets for every row. Track engineering work separately after standard approval, using actual uncovered requirements rather than invented features.

## Definition of done for the programme

Every registered entry has an independently reviewed standard or approved disposition. Version migrations preserve requirement intent and existing identifiers. All product evidence is current and reviewed, generated documents and canonical registers match, and mandatory checks pass. Report the number of applicable standards separately from the number of assessed entries. Identify unresolved source, architecture, policy, deployment and operations gaps without conflating them. RS-20 compares across all standards, reviews shared guardrails and exceptions, and hands the ranked implementation backlog to the engineering owner. Do not describe untested infrastructure as production-ready.
