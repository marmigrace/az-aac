---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Microsoft Foundry technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | AI; identity, networking, data, security and management dependencies |
| Owner | Platform service owner, unverified |
| Last reviewed | 2026-12-08; repository context and source status below |

## Business need and platform outcome

The programme request calls for a reusable Foundry technology platform
(FND-SRC-001), not a particular application or retrieval-augmented generation
solution. The recommended outcome is a governed interface for eligible teams to
use model, agent and project capabilities. The programme is described as
approved in the request; its approval record, scope, sponsor and measurable
business outcomes were not provided.

## Applicability and boundaries

Use for teams needing a shared AI capability with agreed identity, data and
operating boundaries. Consider a separate or isolated service where consumers
cannot meet the shared contract or require different residency, model safety
or isolation; the owner must decide. Workload prompts, agents, data, evaluation
and release decisions remain with consumers; this design does not specify a
RAG solution or promise model safety.

Assume enterprise landing zone, identity, network, telemetry, data and cost
services are supplied by their respective owners; availability, compatibility
and ownership are unverified. Region, API versions, eligible models, quota,
privacy, content handling, residency and support obligations are unknown. These
gaps can change the architecture; the platform and data owners must resolve
them before selecting a variant.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised project administrators and application teams; management and model/agent interfaces, subject to feature and API version verification. No published endpoints or versions are agreed. | Platform and consumer owners TBD; no agreement |
| Variants and prerequisites | Model-only and agent-enabled use are options for assessment, not supported offerings. Identity, connectivity, classification, quota and region suitability are prerequisites. | Platform, security and consumer owners TBD |
| Expectations | Availability, latency, throughput, support hours, retention, recovery objectives and capacity allocation TBD. No service commitment. | Service owner and agreement unverified |
| Boundaries | Platform recommends access, lifecycle and telemetry governance; consumers own their application, content and safety evaluation; enterprise teams provide dependencies. Exact hand-offs and escalation TBD. | All acceptance unverified |

## Requirements and traceability

Request-derived requirements describe this design's scope, not independently
approved enterprise obligations. Guardrails are repository requirements subject
to scope and capability. Targets and acceptance evidence are missing unless
stated.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| FND-SRC-001 | Public-safe programme request, 2026-12-08 | Scope supplied; approval record and requirements version unverified |
| FND-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository source of truth; applicability assessed below |
| FND-SRC-003 | [Microsoft Foundry overview](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry) | Checked during authoring 2026-12-08: models, agents and project management; not independent verifier review |
| FND-SRC-004 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), dated 2026-12-07; [AI pattern index](../../patterns/ai/README.md) | ADR Recommended, not accepted; AI patterns not documented or deployable |
| FND-SRC-005 | [Model deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) | Checked 2026-12-08: processing location by deployment type, and restriction with Azure Policy |
| FND-SRC-006 | [Model retirements](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) | Checked 2026-12-08: retired model errors and upgrades at retirement |
| FND-SRC-007 | [Provisioned throughput](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput); [recover or purge deleted resources](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources) | Checked 2026-12-08: provisioned billing while deployed and after resource deletion |

| Requirement ID and source | Acceptance | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- |
| FND-REQ-001: Define model, agent and project consumer interfaces (001, 003) | Interface and eligibility agreement TBD | Contract, FND-DEC-001; AI pattern missing | Consumer compatibility review; no evidence |
| FND-REQ-002: Control network flows (001, 002) | GR-001 applies to connected networks; flow and exception approval TBD | FND-DEC-002; network pattern missing | DNS, reachability and denial tests unverified; network owner |
| FND-REQ-003: Protect data, transport and access (002) | GR-002; classification, TLS and key criteria TBD | FND-DEC-002, security model; pattern missing | Access, encryption and transport verification missing; security owner |
| FND-REQ-004: Allocate cost metadata (002) | GR-003 keys; values TBD | FND-DEC-003; pattern missing | Effective tags and cost reconciliation missing; FinOps owner |
| FND-REQ-005: Plan availability and recovery (001) | SLO, RTO, RPO and retention TBD | FND-DEC-003; recovery design missing | Dependency failure and recovery exercise missing; operations owner |
| FND-REQ-006: Govern capacity, performance and operations (001) | Quota, budget and performance criteria TBD | FND-DEC-003; operating model | Capacity, incident and load evidence missing; service owner |

Source suffixes in the table refer to FND-SRC IDs. This version 0.1 is
the source of its FND-REQ and FND-DEC identifiers; the cited repository files
are authoritative for their own IDs, with working-tree revision unrecorded.
No shared machine-readable traceability model or deployment/test evidence was
identified; repository owner to confirm provenance and revision. Each
requirement maps to a recommended decision above and to missing pattern,
deployment, control and test evidence in the sections below.

## Platform architecture

### Topology and flows

**Diagram placeholder:** context and logical trust-boundary views
for platform architects, following the [diagram standard](../../diagrams/README.md).
Show external consumers and operators; recommended Foundry models, agents and
projects; external identity, network/DNS, data, telemetry and governance;
directional management, inference, agent/tool and telemetry flows. Mark all
elements recommended or external, unknown regions and paths, and no implemented
elements. Show boundaries without placing the service in a subnet. Editable
source and rendered image are missing; diagram owner, version and review TBD.

Recommended flows: a consumer authenticates and calls the selected model or agent
interface; a project operator manages permitted resources; an agent may cross
into external tools or data only under a separately assessed integration; the
platform sends approved operational signals to external monitoring. Identity,
management and data planes, tool destinations and consumer networks are
separate trust boundaries. Exact interfaces, identity support, direction and
content of telemetry, network paths and regional placement are unverified.
Baseline and target deployments are unknown; this is a logical recommendation only.

### Components, standards and interfaces

| Building block | Role and requirement IDs | Interface and dependency | Owner / evidence |
| --- | --- | --- | --- |
| Foundry projects, models and agents | Shared capability, 001, 005–006 | Management and consumer APIs; versions, model and agent availability TBD | Platform owner TBD; FND-SRC-003 |
| Identity and access | Authorise users, workloads and administrators, 002–003 | Enterprise identity, least privilege and lifecycle; supported methods unverified | Identity owner TBD |
| Connectivity | Restrict paths, 002–003 | Network, DNS, approved ingress/egress; service support must be verified | Network owner TBD; GR-001, ADR-0001 Recommended |
| Data and tools | Consumer-owned content and optional external integrations, 001–003 | Contracts, permissions, residency and handling TBD | Consumer and data owners TBD |
| Monitoring and governance | Operations and cost, 004–006 | External logs, alerts, policy and cost reporting; contents and retention TBD | Operations and governance owners TBD |

Requirement suffixes in this and later tables refer to FND-REQ IDs.

### Model deployment, retirement and agent model

- Choosing a region does not by itself control where prompts are processed.
  Data at rest stays in the geography, but inference may not: Global deployment
  types may process in any Azure region (FND-SRC-005). Microsoft suggests
  starting with Global Standard for most workloads. This design does not adopt
  that as a default: the data owner must choose the permitted deployment types
  before a model is deployed. Restrict the others with Azure Policy, as
  FND-SRC-005 describes. No such assignment exists here.
- Requests to a retired model fail with `410 Gone`. Microsoft automatically
  upgrades standard deployments when a model version retires; provisioned
  deployments are not upgraded (FND-SRC-006). Record each model's retirement
  date in the service contract, choose `versionUpgradeOption` for each
  deployment and plan manual migration for provisioned ones. For example,
  gpt-4o `2024-05-13` retires on 14 January 2027.
- Base new work on Foundry projects and Responses API agents. Microsoft focuses
  new investment on Foundry projects in the new portal, and maps the Assistants
  API to the Responses API and hubs to the Foundry resource (FND-SRC-003). The
  Assistants API retirement date is **unverified**.

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and governance scopes; platform owner confirms boundaries | Placement and ownership TBD |
| Identity | Identity owner supplies lifecycle and access; consumers request only needed access | Role and feature support unverified |
| Networking | Network owner supplies DNS, routing and controls; consumers validate their paths | Private connectivity and public access controls unverified for each feature |
| Governance | Governance owner supplies policy, exceptions and tag catalogue; platform documents scope | Assignment and exception authority unverified |
| Monitoring | Monitoring owner supplies collection and routing; platform triages service incidents, consumer triages content and application incidents | Signals, retention and escalation agreement TBD |

## Technical design and decisions

These are design-local recommendations, not accepted ADRs. Service-specific choices
require version, region and feature checks. Shared dependencies can create
common failure and cost domains.

| Decision ID | Requirements | Recommendation and trade-off | Status / owner |
| --- | --- | --- | --- |
| FND-DEC-001 | 001, 003 | Provide a governed shared project/model interface; optionally assess agents. Separate services improve isolation but add management and cost. | Recommended; platform owner TBD |
| FND-DEC-002 | 002–003 | Assess private access and least privilege per flow; public paths only with documented exception. More isolation adds DNS and integration work. ADR-0001 is Recommended and not evidence of support or approval. | Recommended; network and security owners TBD |
| FND-DEC-003 | 004–006 | Establish capacity, cost, monitoring and recovery ownership before onboarding; shared capacity simplifies operation but introduces contention. | Recommended; service and FinOps owners TBD |

### Alternatives and variants

| Option | IDs | Fit and impact |
| --- | --- | --- |
| Model-only | 001, 003; DEC-001 | Narrow interface; fewer integration boundaries, but does not offer agent orchestration. Support unverified. |
| Agent-enabled | 001–003; DEC-001–002 | Where explicitly needed and assessed; adds tool access, content and egress risks. Feature and regional support unverified. |
| Separate platform instance or alternative | 002–006; DEC-001–003 | May suit stronger isolation or differing obligations; adds costs and operating burden. No selection made. |

## Security and threat model

Formal threat model and risk acceptance are missing; security owner to lead
assessment with platform, data and consumer owners. Controls below are
recommendations, not verified mitigation.

| Risk / assets and boundary | Requirements and controls | Mitigation / owner | Verification and residual risk |
| --- | --- | --- | --- |
| FND-T01: unauthorised access to projects and model interfaces | 002–003; GR-001/002 | Separate identities and roles, restrict paths; identity and network owners | Positive and negative access tests missing; privilege and configuration risk unaccepted |
| FND-T02: sensitive prompts, outputs or logs cross privacy/residency boundaries | 003; GR-002 | Classify data, assess retention, region, deployment type and logging before use; data owner | Data-flow and provider terms review missing; residency and privacy unaccepted |
| FND-T03: unsafe model output, prompt injection or agent tool misuse | 001–003; no specific guardrail identified | Consumer evaluates outputs and tool permissions; security reviews egress and human oversight | Adversarial evaluation missing; model safety and external/public content remain risks |
| FND-T04: shared capacity exhaustion or dependency failure | 005–006; no specific guardrail identified | Allocate capacity and plan incident/recovery with owners | Quota, load and recovery evidence missing; availability risk unaccepted |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–006 | [AI pattern index](../../patterns/ai/README.md): none documented or deployable | No golden Foundry component or verified variants. Platform and engineering owners to define and validate dependencies and parameters. |
| 002–003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md): Recommended | Network design input, not a service pattern; private access and DNS support require verification. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. FND-SRC-003 supports the
high-level service scope, not the recommendations below.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005–006; DEC-003 | Shared dependencies and quota contention; recovery and targets unverified |
| Security | 002–003; DEC-002 | Private paths and identity increase complexity; privacy, content safety and isolation evidence missing |
| Cost Optimization | 004, 006; DEC-003 | Shared capacity may improve utilisation but cost allocation and budget unknown |
| Operational Excellence | 005–006; DEC-003 | Central operations simplify support but need agreed incident and change ownership |
| Performance Efficiency | 001, 006; DEC-001, DEC-003 | Model and feature selection affect latency and capacity; representative tests and quotas missing |

See [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars);
no additional product behaviour is asserted from that link. Further product
claims require primary-source verification. Request an evidence-verifier review
of region/version, networking, identity, safety, quotas, privacy and residency
before recommendation; no independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Platform responsibility, recommended | Consumer / dependency responsibility and gap |
| --- | --- | --- |
| Onboarding | Verify prerequisites, access, capacity and contract | Classify inputs, request roles, validate supported interface; agreement and runbook missing |
| Operations | Monitor availability, quota, cost, abuse and dependencies; route incidents and recovery | Consumer owns application safety and incidents; monitoring owner supplies signals. Targets and runbooks TBD |
| Change and transition | Assess model, API and dependency version changes and model retirement dates, communicate and plan staged rollout | Consumer tests compatibility; migration, rollback triggers and approvals TBD. If rollback is unavailable, agree recovery path first |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry and notice | Risk owner accepts explicitly; schedule and approval evidence missing |
| Offboarding | Revoke access. After authorisation, delete model deployments first, then the resource, then purge if authorised; purge is irreversible. Provisioned deployments bill from creation to deletion, even when idle, and continue to bill on a deleted resource until it is purged. Review reservations separately (FND-SRC-007). | Consumer and data owner decide retention, export and disposal; evidence missing |

## Deployment and guardrails

| Requirements | Pattern / component | Entry point, inputs and evidence |
| --- | --- | --- |
| 001–006 | No documented Foundry pattern or component; register lists an Azure OpenAI module path as **planned**, not a Foundry platform implementation | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. No runnable root or Terragrunt unit identified. State/backend, versions, inputs, tests and engineering owner TBD. Cross-domain composition belongs there, not in sibling modules. |

GR-001 applies to shared/workload networking even though the AI register lists
GR-002 and GR-003. Lifecycle mapping is scoped to this platform; existing
unrelated ACR/VNet checks are not assumed to cover Foundry.

| Requirement / guardrail | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../guardrails/GR-001-network-isolation.md) | Foundry-specific check not identified | Foundry-specific policy/test not identified | Definition and live assignment for this scope unverified | Manual flow and DNS review recommended; partial/missing lifecycle coverage; network and policy owners |
| 003 / [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Foundry-specific check not identified | Foundry-specific policy/test not identified | Definition and assignment unverified | Encryption, TLS, identity and keys need service-specific evidence; security and policy owners |
| 004 / [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Foundry-specific check not identified | Foundry-specific policy/test not identified | Definition and assignment unverified | Taggability, values and allocation need verification; FinOps and policy owners |

No control tests or live assignments were verified; matching names would not
prove equivalent coverage. Engineering and policy owners must establish
controls, tests and scope through the repository owner.

## Promotion gates and acceptance

Recommended gates require agreement with the repository owner; all are open.

| Gate | Required evidence | Reviewers / outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open issues reviewed | Platform architect and owner; unverified |
| Architecture approval | Threat model, choices, exceptions and responsibilities accepted separately | Architecture, security, engineering and operations; no acceptance |
| Deployable | Pattern, entrypoint, controls, tests, service version and operating arrangements verified | Engineering, security and operations; no acceptance |
| Environment authorisation | Separately verify actual configuration, assignments, region, operational handover and deployment authority | Environment and service owners; no evidence |

Approval, deployability and deployment are distinct.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source revision.
- [ ] Agree contract, enterprise responsibilities and service expectations.
- [ ] Review threat model, guardrails, residual risks and all five WAF pillars.
- [ ] Verify product features, versions, region, patterns, deployment and control tests.
- [ ] Accept lifecycle, recovery, promotion and environment-specific evidence.

On 2026-12-08, Markdown links in the AI directory were enumerated and their
local targets checked by file or directory views, including the two new README
links. No automated link checker, product tests, Azure operations, rendered
diagrams or formal review were run. Exact tested repository revision is
unrecorded.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| FND-OPEN-001 | 001–006, DEC-001–003 | Confirm programme scope, approval record, owners, contract and targets | Programme and platform owners | Agreement and dated review TBD; open |
| FND-OPEN-002 | 001–003, DEC-001–002 | Verify features, network, identity, region/version, privacy, residency and quotas with primary sources; request evidence-verifier | Platform and evidence verifier | Source report TBD; open |
| FND-OPEN-003 | 002–004, T01–T03 | Threat model, safety, guardrail implementation, tests and risk acceptance | Security, engineering and policy owners | Assessment and test evidence TBD; open |
| FND-OPEN-004 | 005–006, DEC-003 | Confirm capacity, operations, recovery, cost and deployment/state ownership | Service and engineering owners | Runbooks and exercises TBD; open |
| FND-OPEN-005 | All | Produce and inspect diagram; review sources, links and traceability revision | Architecture owner | Editable/rendered views and review TBD; open |

## Related artefacts and sources

- [AI domain patterns](../../patterns/ai/README.md); no AI service guide or selection guide identified.
- [ADR catalogue](../../adrs/README.md); no accepted Foundry-specific ADR identified.
- [Guardrails](../../guardrails/); lifecycle gaps above.
- [Microsoft Foundry overview](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry), checked during authoring 2026-12-08.
- No consuming workload architecture identified; consumers own composition.
