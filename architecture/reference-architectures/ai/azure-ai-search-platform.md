---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure AI Search technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | AI; data, networking, security and management dependencies |
| Owner | Platform service owner, unverified |
| Last reviewed | 2026-12-08; repository context and source status below |

## Business need and platform outcome

The programme request asks for a reusable search technology platform
(SEA-SRC-001), not a workload-specific retrieval-augmented generation design
or service guide. The recommended outcome is a governed index and query
capability with clear producer, consumer and operator boundaries. The request
describes the programme as approved, but its approval record, scope, sponsor
and measurable outcomes were not provided.

## Applicability and boundaries

Consider this platform for independently managed search indexes and queries
where data owners can define classification, permitted content and access.
Assess alternatives where required isolation, residency, query capability or
data handling cannot be demonstrated. Workload-specific ingestion pipelines,
ranking, application responses and data governance decisions remain external.
Knowledge APIs are an option for assessment, not a committed service.

Assume enterprise identity, connectivity, landing zone, telemetry and source
data services are provided by their owners; none is verified. Required region,
versions, capacity, quotas, data residency and source permissions are unknown.
These material gaps require data and platform owner decisions before a variant
is recommended.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Data producers administer or populate indexes; authorised applications query; operators manage the platform. API versions, access model and eligibility TBD. | Platform, data and consumer owners TBD |
| Variants and prerequisites | Direct index/query and knowledge API paths are candidates, not supported variants. Data ownership, network, identity and classification prerequisites need agreement. | Platform and data owners TBD |
| Expectations | Availability, query latency, freshness, throughput, support, retention, RTO and RPO TBD; no service commitment. | Service owner and agreement unverified |
| Boundaries | Platform recommends service governance; data owners own source and index content and access decisions; consumers own queries and application behaviour. Escalation TBD. | Acceptance unverified |

## Requirements and traceability

Request-derived requirements define scope rather than independently
approved enterprise obligations. Repository guardrails apply within their
scope; acceptance criteria and tests are missing unless stated.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| SEA-SRC-001 | Public-safe programme request, 2026-12-08 | Scope supplied; approval record and requirement version unverified |
| SEA-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository source of truth; scope assessed below |
| SEA-SRC-003 | [Azure AI Search overview](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search) | Opened and checked 2026-12-08: "Azure AI Search is now Foundry IQ", covering classic search and agentic retrieval. Classic search is generally available; agentic retrieval is generally available with some preview capabilities and is region restricted. Feature, region and version support for the chosen configuration remain unverified. |
| SEA-SRC-004 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), 2026-12-07; [AI pattern index](../../patterns/ai/README.md) | ADR Recommended; AI patterns not documented or deployable |
| SEA-SRC-005 | [Reliability in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/en-us/azure/reliability/reliability-foundry-iq) | Checked 2026-12-08: backup, index deletion, replicas and SLA |
| SEA-SRC-006 | [Choose a pricing model and tier](https://learn.microsoft.com/en-us/azure/search/search-sku-tier) | Checked 2026-12-08: Serverless migration and private access limits |

Microsoft states that "Azure AI Search is now **Foundry IQ**" (SEA-SRC-003).
The name covers both classic search and agentic retrieval. Classic search is
generally available. Agentic retrieval is generally available, with some
preview capabilities, and is available only in some regions. Validate the
required capabilities, API version and region before recommending either.

| Requirement ID and source | Acceptance | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- |
| SEA-REQ-001: Define producer, index and query interfaces (001, 003) | Versions, eligibility and acceptance TBD | Contract, SEA-DEC-001; AI pattern missing | Consumer and data owner interface review missing |
| SEA-REQ-002: Control network and source paths (001, 002) | GR-001 applies to connected networks; approved flows TBD | SEA-DEC-002, SEA-DEC-004; network pattern missing | DNS, positive/negative paths and source access tests missing |
| SEA-REQ-003: Protect indexed data, transport and access (002) | GR-002; classification, TLS, keys and authorisation criteria TBD | SEA-DEC-002; security model | Access, encryption and data-isolation evidence missing |
| SEA-REQ-004: Allocate cost metadata (002) | GR-003 keys; approved values TBD | SEA-DEC-003 | Tag and cost reconciliation missing; FinOps owner |
| SEA-REQ-005: Plan availability, index recovery and freshness (001) | SLO, RTO, RPO and freshness TBD | SEA-DEC-003; recovery design missing | Recovery and re-index exercise missing; operations/data owners |
| SEA-REQ-006: Govern scale, cost and operations (001) | Capacity, latency and budget TBD | SEA-DEC-003, SEA-DEC-004; operating model | Representative query/ingest load evidence missing |

Source suffixes refer to SEA-SRC IDs; requirement suffixes below refer to
SEA-REQ IDs. This version 0.1 is the source of its SEA-REQ and SEA-DEC
IDs. Linked files are authoritative for their own IDs; working-tree revision
is unrecorded. No shared machine-readable traceability model or deployment/test
evidence was identified. Repository owner to confirm provenance and revision.
Each requirement maps to a recommended decision above and missing pattern,
deployment, control and test evidence below.

## Platform architecture

### Topology and flows

**Diagram placeholder:** context and logical trust-boundary views
for platform architects, following the [diagram standard](../../diagrams/README.md).
Show external source data and producers, recommended Search service and indexes,
query consumers, operators, identity, network/DNS, telemetry and governance.
Show directional ingestion, query, management and monitoring flows; show the
knowledge interface as an optional unverified variant. Mark every element
recommended or external, region and paths unknown, and none implemented. Do not
place the service in a subnet. Editable source and rendered image are missing;
owner, version and review TBD.

Recommended flows: a producer supplies authorised data to an index through an
agreed interface; a consumer submits queries and receives results; an operator
manages service and index lifecycle; operational signals go to external
monitoring. Source access, content processing, management, query and network
boundaries need separate permissions and assessment. Exact integration,
telemetry contents, regional placement and private paths are unverified.
Existing baseline and target deployment are unknown.

### Components, standards and interfaces

| Building block | Role and requirements | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| Azure AI Search and indexes | Index and query capability, 001, 003, 005–006 | Direct interfaces; versions and limits TBD | Platform owner TBD; SEA-SRC-003 |
| Knowledge API option | Potential alternative interface, 001, 003 | Agentic retrieval has some preview capabilities and region restrictions; required feature, region and version support unverified | Platform owner TBD; SEA-SRC-003 |
| Source data and producers | Provide authorised content, 001–003, 005 | External data contract, freshness and permissions TBD | Data owner TBD |
| Identity, network and DNS | Bound management, data and source access, 002–003 | Enterprise dependencies; feature support and DNS design unverified | Identity and network owners TBD |
| Monitoring and governance | Cost, service and capacity oversight, 004–006 | External telemetry, policy and cost reporting | Operations and governance owners TBD |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and scopes; platform owner defines service boundary | Placement and ownership TBD |
| Identity | Identity owner manages lifecycle; data owner defines authorisation; consumers request access | Supported roles and methods unverified |
| Networking | Network owner provides DNS, routing and controls; source and consumer owners validate paths | Private endpoint, source and public access feature support unverified |
| Governance | Governance owner supplies policies, exception process and tag values | Assignment, scope and authority unverified |
| Monitoring | Monitoring owner provides collection; platform triages service and capacity, data owners triage ingestion and quality | Signals, alert routing and retention TBD |

## Technical design and decisions

All decisions are design-local recommendations, not accepted ADRs. Versions, regions
and data characteristics may change the choice and must be checked.

| Decision ID | Requirements | Recommendation and trade-off | Status / owner |
| --- | --- | --- | --- |
| SEA-DEC-001 | 001, 003 | Assess direct index/query as a bounded base interface; assess knowledge APIs separately. Direct access offers explicit index control; another interface adds dependencies, and some of its capabilities are in preview. | Recommended; platform and data owners TBD |
| SEA-DEC-002 | 002–003 | Assess least privilege and private paths for producers, queries, source access and operators; document public-path exceptions. Isolation adds integration and DNS complexity. | Recommended; security and network owners TBD; ADR-0001 Recommended |
| SEA-DEC-003 | 004–006 | Agree index lifecycle, capacity, cost and recovery with data owners; central service simplifies governance but creates contention and shared failure exposure. | Recommended; service and data owners TBD |
| SEA-DEC-004 | 002, 004, 006 | Choose the pricing model before the private access design. Serverless cannot migrate to or from other pricing tiers and does not support private indexer execution or outbound shared private links (SEA-SRC-006). Use another model where indexers need those private paths. | Recommended; platform, network and FinOps owners TBD |

### Index recovery and availability

The service has no built-in backup and no self-service backup and restore, and
index deletion cannot be undone (SEA-SRC-005). Before production, require
retained source data from which the index can be rebuilt, or a tested export. A
delete lock does not protect indexes. In the Dedicated model, the SLA needs two
replicas for read workloads and three for read-write workloads; the Free tier
has no SLA.

### Alternatives and variants

| Option | IDs | Fit and impact |
| --- | --- | --- |
| Direct indexing and query | 001, 003; DEC-001 | Explicit producer and consumer contracts; data and query owners manage their own integration. |
| Knowledge API option | 001–003; DEC-001–002 | Consider where its verified capabilities meet needs; feature status, version, region, boundaries and extra dependencies must be checked first. |
| Separate service or alternative technology | 002–006; DEC-001–003 | Consider for differing isolation, cost or residency requirements; more operational overhead. No selection made. |

## Security and threat model

No formal threat model or risk acceptance was found; security owner to assess
with platform and data owners. The following mitigations are recommendations.

| Risk / asset and boundary | Requirements and controls | Mitigation / owner | Verification and residual risk |
| --- | --- | --- | --- |
| SEA-T01: unauthorised index administration or query | 002–003; GR-001/002 | Separate producer, consumer and operator permissions and network paths; security and identity owners | Access/denial tests missing; cross-consumer exposure unaccepted |
| SEA-T02: sensitive data, index contents or logs cross privacy/residency boundary | 003; GR-002 | Classify source and index content; review regional handling, retention and permissions; data owner | Data-flow and provider terms review missing; residual residency/privacy risk unaccepted |
| SEA-T03: public or untrusted source content contaminates results | 001, 003; no specific guardrail identified | Data owner reviews provenance, ingestion permission and content lifecycle; consumer treats results as untrusted | Source and result validation missing; injection and misinformation risks unaccepted |
| SEA-T04: index loss, stale data or quota exhaustion | 005–006; no specific guardrail identified | Retain source data or a tested export, since deleted indexes cannot be recovered (SEA-SRC-005); agree refresh and capacity procedures; data and operations owners | Rebuild, freshness and load tests missing; loss and availability risk unaccepted |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–006 | [AI pattern index](../../patterns/ai/README.md): none documented or deployable | No Search golden component or verified variants; platform and engineering owners must define and validate parameters and dependencies. |
| 002–003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md): Recommended | Network design input, not a service pattern or proof of service-specific support. |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. SEA-SRC-003 supports high-level
service scope, not the recommendations below.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005–006; DEC-003 | No built-in backup, so index reconstruction depends on sources and freshness or a tested export; recovery objectives and exercise missing |
| Security | 002–003; DEC-002 | Shared index access and source flows need isolation, privacy and residency verification |
| Cost Optimization | 004, 006; DEC-003 | Shared capacity reduces duplication but complicates cost attribution; budget unknown |
| Operational Excellence | 005–006; DEC-003 | Central operations need source-owner hand-offs, monitoring and index lifecycle runbooks |
| Performance Efficiency | 001, 006; DEC-001, DEC-003 | Ingest/query contention, scale and quota need representative tests; no targets agreed |

See [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars).
Request evidence-verifier review of required feature status, interface versions,
region, networking, identity, quotas, privacy and residency before selection;
no independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Platform responsibility, recommended | Consumer / dependency responsibility and gap |
| --- | --- | --- |
| Onboarding | Validate access, capacity and service prerequisites | Data owner supplies classification, source permissions and index contract; consumer validates query interface. Runbook missing |
| Operations | Monitor service, ingestion failures, capacity, cost and incidents | Data owner monitors quality/freshness; consumer owns query behaviour. Targets and incident routing TBD |
| Change and transition | Assess API, schema, index and dependency changes; plan staged rollout | Data and consumer owners test compatibility, migration and rollback; triggers and approvals TBD. Agree recovery when rollback is not possible |
| Exceptions and deprecation | Record scope, reason, compensating controls, approver, expiry/review and notice | Risk owner explicitly accepts; schedule and approvals missing |
| Offboarding | Revoke access and retire indexes after authorisation | Data owner determines retention, export, deletion and source reconciliation; evidence missing |

## Deployment and guardrails

| Requirements | Pattern / component | Entry point, inputs and evidence |
| --- | --- | --- |
| 001–006 | No documented Search pattern or component; planned Azure OpenAI path in the register is not a Search implementation | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. No runnable root or Terragrunt unit identified. State/backend, versions, inputs, tests and engineering owner TBD; cross-domain composition belongs there, not in sibling modules. |

GR-001 applies to shared/workload networking even though the AI register lists
GR-002 and GR-003. Existing ACR/VNet controls are not assumed to cover Search.

| Requirement / guardrail | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../guardrails/GR-001-network-isolation.md) | Search-specific check not identified | Search-specific policy/test not identified | Definition and live assignment for this scope unverified | Manual flow and DNS review recommended; partial/missing lifecycle coverage; network and policy owners |
| 003 / [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Search-specific check not identified | Search-specific policy/test not identified | Definition and assignment unverified | Encryption, TLS, identity and keys need service-specific evidence; security and policy owners |
| 004 / [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Search-specific check not identified | Search-specific policy/test not identified | Definition and assignment unverified | Taggability, values and allocation need verification; FinOps and policy owners |

No control tests or live assignments were verified; matching names do not
prove coverage. Engineering and policy owners must establish controls, tests
and scope through the repository owner.

## Promotion gates and acceptance

Recommended gates require repository owner agreement; all remain open.

| Gate | Required evidence | Reviewers / outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open issues reviewed | Platform architect and owner; unverified |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted separately | Architecture, security, engineering and operations; no acceptance |
| Deployable | Pattern, root, controls, tests, versions and operating arrangements verified | Engineering, security and operations; no acceptance |
| Environment authorisation | Separately verify actual region, configuration, policy assignments, handover and deployment authority | Environment and service owners; no evidence |

Approval, deployability and deployment are distinct.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source revision.
- [ ] Agree contract, enterprise responsibilities and service expectations.
- [ ] Review threat model, guardrails, residual risks and all five WAF pillars.
- [ ] Verify product features, preview status, versions, region, patterns and control tests.
- [ ] Accept lifecycle, recovery, promotion and environment-specific evidence.

On 2026-12-08, Markdown links in the AI directory were enumerated and their
local targets checked by file or directory views, including the two new README
links. No automated link checker, product tests, Azure operations, rendered
diagrams or formal review were run. Exact tested repository revision is
unrecorded.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| SEA-OPEN-001 | 001–006, DEC-001–003 | Confirm programme approval record, scope, owners, service contract and targets | Programme and platform owners | Agreement and dated review TBD; open |
| SEA-OPEN-002 | 001–003, DEC-001–002, DEC-004 | Verify required classic search and agentic retrieval features, including preview status, by region/version; review networking, identity, quotas, privacy and residency with primary sources and evidence-verifier | Platform and evidence verifier | Source report TBD; open |
| SEA-OPEN-003 | 002–004, T01–T03 | Threat model, source trust, control implementation, tests and risk acceptance | Security, data, engineering and policy owners | Assessment and test evidence TBD; open |
| SEA-OPEN-004 | 005–006, DEC-003 | Agree freshness, source-of-truth, capacity, recovery, cost and deployment/state ownership | Service, data and engineering owners | Runbooks and exercises TBD; open |
| SEA-OPEN-005 | All | Produce and inspect diagram; review sources, links and traceability revision | Architecture owner | Editable/rendered views and review TBD; open |

## Related artefacts and sources

- [AI domain patterns](../../patterns/ai/README.md); no AI service guide or selection guide identified.
- [ADR catalogue](../../adrs/README.md); no accepted Search-specific ADR identified.
- [Guardrails](../../guardrails/); lifecycle gaps above.
- [Azure AI Search overview](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search), checked during authoring 2026-12-08.
- No consuming workload architecture identified; consumers own composition.
