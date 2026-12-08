---
type: reference-architecture
maturity: guidance
sources_checked: null  # the date the cited pages were last checked
review_by: '2000-01-01'  # replace: usually six months after the check
---

# <Azure technology platform or capability reference design>

> Template: replace prompts with public-safe, verified content. This design
> describes a reusable Azure technology capability for platform architects:
> its services, infrastructure building blocks, standards, interfaces and
> operating boundaries. It is not a complete workload architecture.
> Application, data and business concerns are context or dependencies, not
> full designs here. This technology architecture viewpoint is informed by
> TOGAF concepts; it is not a claim of conformance or certification. Adjust
> relative links for the destination and link only existing paths. Mark
> missing sources, targets and evidence **unverified**; do not infer
> approval or readiness.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance / buildable / verified; match front matter |
| Version | <Version> |
| Domain | <Primary technology domain and related domains> |
| Owner | <Accountable platform role or unverified> |
| Last reviewed | <YYYY-MM-DD> |

Set the front matter `maturity` field to one level:

- **guidance**: written from Microsoft guidance, with `sources_checked`.
- **buildable**: Terraform, a deployment entrypoint and automated controls
  exist.
- **verified**: tested in Azure, with `verified_on` and `evidence`.

## Data loss and one-way choices

<Say this before any design detail. List every action or setting that deletes
data, replaces a resource or cannot be changed later, what is lost, and how to
avoid it. Write "none found" with what you checked, never leave it out.>

| Choice or action | What happens | How to avoid or recover |
| --- | --- | --- |
| <Setting or action> | <Data loss, replacement or lock-in, with its source> | <Check before applying> |

## Problem

<State the problem the platform capability addresses, in generic terms, who
has it and the source. Do not describe the solution here. Describe
application, data and business context only as dependencies or constraints.>

## Drivers

<List what forces a response, such as requirements, guardrails, constraints or
risks. Give each a source or mark it unverified.>

| Driver | Source | Status |
| --- | --- | --- |
| <Driver> | <Source ID or link> | <Agreed, recommended or unverified> |

## Benefits

<State the expected outcomes for platform consumers and operators. These are
expectations until measured. Name the owner of each target, or mark it TBD.>

## Scope

### Applicability

<State when the capability fits and when it does not. Identify prerequisites,
assumptions and constraints, their impact, owner and verification action.>

### Inclusions

<List what this design covers: services, interfaces and responsibilities.>

### Exclusions

<List what this design does not cover and who covers it. Distinguish shared
platform responsibility from workload composition and workload decisions.>

### Backlog

<List known work that is wanted but not yet designed. A backlog entry is not a
commitment; mark priority and date TBD unless agreed.>

| Backlog item | Related IDs | Owner and priority |
| --- | --- | --- |
| <Item> | <Requirement or open item IDs> | <Role and priority, or TBD> |

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | <Eligible consumers, offered interfaces and their versions; excluded uses> | <Platform and consumer roles; source or unverified> |
| Variants and prerequisites | <Supported variants, dependencies and consumer-provided inputs; otherwise unverified> | <Role and evidence or unverified> |
| Service expectations | <Agreed SLOs or other measurable availability, support and recovery expectations; TBD if not agreed> | <Accountable role and agreement or unverified> |
| Ownership and boundaries | <Platform, consumer and external-provider responsibilities, including support and escalation boundaries> | <Roles and agreement or unverified> |

<A recommended interface or target is not an implemented service commitment.
Record missing contract decisions and their impact in open items.>

## Requirements and traceability

Assign stable IDs to requirements and sources within the document; retain
them when wording changes. Reuse existing identifiers for linked artefacts;
record versions or revisions, provenance and the agreed source of truth.
These are shared architecture model and traceability prompts, not a claim
that a schema, shared model or automation exists. Use an existing model if
available; otherwise record the gap and owner. Cite public-safe sources or
describe them without reproducing restricted content. Do not invent
requirements or approvals.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| <SRC-001> | <Public link or generic description; otherwise unverified> | <Status, date or action> |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| <REQ-001> | <Capability, reliability, security, performance, cost or operation; source ID> | <Criterion or unverified> | <Component, decision ID and existing pattern link or gap> | <Method, evidence link or unverified; owner> |

<Cover the relevant requirements for availability and recovery, security and
compliance, performance and scale, cost, operations and consumer interfaces.
Record missing criteria and evidence in open items.>

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and existing links | Owner and verification |
| --- | --- | --- | --- | --- |
| <Requirement, decision, pattern, deployment, guardrail, test or evidence ID> | <Version, revision or unverified> | <Origin, authoritative record and link or unverified> | <Upstream and downstream IDs and links or gap> | <Role, verification date or action> |

<Trace each requirement through its design decisions, patterns, deployment
components, applicable guardrails, tests and evidence. Record missing links,
versions, sources of truth and conflicting records as gaps; do not treat a
link or identifier as proof of implementation, enforcement or approval.>

## Diagrams

<Follow the [diagram standard](../architecture/diagrams/README.md). Keep
editable source in `architecture/diagrams/`. Give each view a title, maturity,
legend, related links and short text description. Show recommended, external and
implemented elements distinctly, label single-direction arrows and mark trust
boundaries. Do not include real identifiers or addresses.>

### Context and logical view

<Required. Show consumers, platform services, external dependencies and trust
boundaries. Describe the direction and purpose of consumer, data, management
and control flows, and the trust transitions.>

### Deployment view

<Required. Show where resources are placed (scopes, regions, networks), the
deployment path and state. Do not place a PaaS service inside a subnet because
its private endpoint is there. Mark unknown placement TBD.>

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| <DEC-001> | <IDs> | <Choice and alternatives; link an existing ADR if available> | <Recommended, accepted or unverified; evidence and date> | <Role or unverified> |

Use the [ADR catalogue](../architecture/standards/decisions/README.md) to identify existing
records and candidates; create an ADR for a consequential choice when
appropriate. Link its stable ID and actual status, accountable decision-maker,
acceptance evidence and review date or gap. A candidate or Recommended ADR is
not an accepted decision. Trace the decision to its requirements, selected
patterns, applicable guardrail lifecycle controls, deployment entrypoints,
tests, evidence and operational owner using the tables in this template.
Mark missing links, implementation and evidence as gaps.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| <Option> | <IDs> | <Condition> | <Trade-off and evidence or unverified> |

Distinguish recommendations from accepted decisions. Record exceptions separately
with scope, rationale, risk, compensating controls, owner, review or expiry
date and approval evidence. Missing approval is unverified.

## Platform design

<Choose the subsections that matter for this technology, for example tiers,
networking, identity, data protection, scaling, recovery, release and
observability. State each fact once, here, and link to it elsewhere. For each
subsection give the design response to the requirements, limits, dependencies
and sources. Say whether each statement is verified product behaviour, a
recommendation or an assumption. Cover applicable standards and
interoperability. Describe the baseline, target and gaps where evidenced;
otherwise mark them unverified. Leave component settings to patterns,
service behaviour detail to resource standards, and application and data design
to their owners.>

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| <Component> | <Capability and IDs> | <Contract, version or constraint; link existing guidance> | <Role and evidence or unverified> |

### <Technology-specific design topic>

<One subsection per chosen topic.>

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | <Placement, shared services and environment prerequisites> | <Owners and boundary> | <Existing guidance or unverified> |
| Identity | <Access, identity lifecycle and trust dependencies> | <Owners and boundary> | <Existing guidance or unverified> |
| Networking | <Connectivity, name resolution and network boundaries> | <Owners and boundary> | <Existing guidance or unverified> |
| Governance | <Standards, policy scopes, exceptions and control dependencies> | <Owners and boundary> | <Existing guidance or unverified> |
| Monitoring | <Telemetry, alerting, incident routing and retention dependencies> | <Owners and boundary> | <Existing guidance or unverified> |

<Separate operator-provided enterprise dependencies from implemented
capabilities. Record assumptions, compatibility constraints, verification
actions and unresolved integration ownership.>

## Security and threat model

<Identify assets, trust boundaries, flows and assumptions; link the existing
threat model or record the missing assessment and owner. Trace relevant
threats to security requirements, mitigations and applicable guardrails.
Record residual risk, its owner and acceptance evidence or an open item.
Policy files alone do not constitute a security review.>

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| <Threat and affected assets or flow> | <IDs and existing links or gap> | <Control, scope and role or unverified> | <Verification method and evidence or unverified> | <Risk, owner and acceptance evidence or unverified> |

## Patterns

Select reusable service-level patterns from the
[pattern index](../architecture/patterns/README.md). The platform design
owns capability requirements, cross-component choices and platform-level
validation. Each pattern owns its service-level golden component, parameter
constraints, dependencies and guardrail mapping. Workload teams separately
compose and validate their workloads against the platform interfaces.

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| <Existing pattern link and maturity, or none available> | <Links to Platform design subsections> | <IDs> | <Constraints, operator inputs, gap and owner> |

A guidance-only pattern (no Terraform yet) is not deployable. Verify its implementation,
tests and guardrail lifecycle evidence before relying on it.

## Well-Architected Framework and evidence

Assess the platform capability against each pillar, not a complete workload.
Link relevant primary Microsoft Learn service documentation and distinguish
verified product behaviour from design recommendations. Record evidence,
trade-offs and gaps; request evidence verification where behaviour is uncertain.
This assessment is not a compliance certification.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | <IDs and evidence> | <Gap or trade-off> | <Existing link or unverified> |
| Security | <IDs and evidence> | <Gap or trade-off> | <Existing link or unverified> |
| Cost Optimization | <IDs and evidence> | <Gap or trade-off> | <Existing link or unverified> |
| Operational Excellence | <IDs and evidence> | <Gap or trade-off> | <Existing link or unverified> |
| Performance Efficiency | <IDs and evidence> | <Gap or trade-off> | <Existing link or unverified> |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | <Prerequisites, interface, access and acceptance> | <Inputs, ownership and validation> | <Runbook or unverified> |
| Operations | <Monitoring, incident response, maintenance, recovery, capacity and cost> | <Escalation and workload responsibilities> | <Runbook, service targets or unverified> |
| Change and transition | <Impact assessment, compatibility, versioning, migration, rollout, rollback and communication> | <Adoption, dependency and testing responsibilities> | <Plan, approval or unverified> |
| Exceptions and deprecation | <Exception review and expiry; deprecation notice, support period and retirement> | <Risk acceptance, migration and dependency owners> | <Decision, schedule or unverified> |
| Offboarding | <Access removal, retention or disposal and resource retirement> | <Handover and authorisation> | <Evidence or unverified> |

<Record support boundaries, ownership, service expectations, limitations and
operational acceptance. Assess change impact on consumers, interfaces,
versions, dependencies, controls and evidence. Document compatibility and
migration plans, rollback triggers and recovery procedures, owners and
verification; identify when rollback is not possible. Do not imply handover,
deployment or retirement is approved without evidence.>

## Deployment and guardrails

<Identify existing deployment roots and components, prerequisites, operator
inputs, versions, state/backend ownership and transition dependencies. Do not
include credentials, real identifiers or private addresses. Modules are not
deployment roots. Keep Terraform modules flat and independent; modules must
not call sibling modules. Compose across domains only in
`infra/terraform/environments/reference-landing-zone/` when available.
Terragrunt must not bypass that boundary. Route implementation gaps to owners.
Where a pattern already records entrypoint or control detail, link to it and
record only the platform-level gaps.>

| Requirement ID | Pattern and component | Deployment root or Terragrunt entrypoint | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| <ID> | <Existing links or gap> | <Existing link or unverified> | <Constraints and operator inputs> | <Evidence or unverified; owner> |

<Map each applicable guardrail's stable ID and intent to its lifecycle
controls, here or by link to the pattern mapping. Record actual scope, manual
or partial coverage, missing controls and test evidence including revision,
command, result and date where available. File existence is not proof of
equivalent coverage or enforcement; distinguish local checks from live Azure
assignment and verification.>

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| <IDs and intent> | <Link and result or unverified> | <Links and results or unverified> | <Link and assignment evidence or unverified> | <Scope, evidence and owner> |

## Promotion gates and acceptance

<Agree gates, names, decision rights and evidence with the repository owner and
accountable reviewers. The following progression is an example, subject to
owner agreement, and is separate from the `maturity` field. Capture each
reviewer's acceptance or outstanding action and dated evidence; a missing
acceptance remains unverified.>

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Review readiness | <Are scope, sources, requirements, contract, assumptions, traceability and open risks documented for review?> | <Owner and review evidence or gap> |
| Architecture approval | <Have architecture, security, engineering and operations reviewers accepted the design and their responsibilities, including threat model, trade-offs and exceptions?> | <Each responsible role, decision and dated evidence or gap> |
| Deployable | <Are the selected implementation, entrypoint, prerequisites, tests, guardrails, operational arrangements and version-specific evidence adequate for the intended use?> | <Engineering, security and operations roles and evidence or gap> |

<Architecture approval does not prove implementation or deployment;
deployability does not prove deployment, live control assignment or
operational acceptance in a particular environment. Record any separately
required environment-specific deployment verification and authorisation with
its owner and evidence. Do not require a live deployment in every environment
as a prerequisite for architectural approval or general deployability.>

## Validation checklist

- [ ] Trace each requirement to a design response, acceptance criteria and
  evidence, including versions and sources of truth, or record the gap and owner.
- [ ] Review the service contract and enterprise integration dependencies with
  their responsible owners; record missing targets and agreements.
- [ ] Review the threat model, control ownership, tests and residual risks, or
  record gaps and owners.
- [ ] Review diagrams, platform interfaces, trust boundaries, integration flows
  and operational responsibilities for the intended environment; record any
  separately required environment-specific verification.
- [ ] Review all WAF pillars, trade-offs and primary sources; record gaps.
- [ ] Verify selected patterns, deployment entrypoints, dependencies, tests
  and guardrail lifecycle coverage; distinguish local and live evidence.
- [ ] Validate onboarding, transition, recovery and offboarding arrangements
  with responsible owners; record outstanding approvals.
- [ ] Record agreed promotion gates, separate reviewer acceptances and evidence;
  distinguish architecture approval, deployability and environment verification.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| <OPEN-001> | <IDs> | <Missing source, target, decision, implementation or control> | <Role or unverified> | <Action, expected evidence and review date or unverified> | <Open or closed with evidence> |

## Related artefacts and sources

- Resource standards: <Existing links or gaps>
- Applicable service patterns: <Existing links or gaps>
- Technology selection guides: <Existing links or gaps>
- ADRs and guardrails: <Stable identifiers and existing links or gaps>
- Workload compositions consuming the platform: <Existing links or gaps>
- [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
- <Relevant primary Microsoft Learn service documentation>
