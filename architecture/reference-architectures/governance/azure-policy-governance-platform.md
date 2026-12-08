---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Policy governance platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Governance; security, identity, networking and management dependencies |
| Owner | Policy platform owner, unassigned |
| Last reviewed | Repository context 2026-12-08; no independent review |

## Business need and platform outcome

The approved programme requests a reusable Azure Policy governance capability
(POL-SRC-001). This design recommends a shared service for defining, assigning,
reviewing and reporting governance controls. It is not a workload design or
an assertion that policy provides complete compliance. The estate, sponsor,
existing controls, business outcomes and target state are unverified.

## Applicability and boundaries

Use for Azure resource governance where scope owners and control intent can be
agreed. Azure Policy is not a replacement for identity authorisation, network
controls, pre-deployment checks or security review. Non-Azure assets,
workload-specific design and implementation of policy-as-code are outside this
platform. Policy operations depend on separately supplied hierarchy, identity,
connectivity, telemetry and change processes. Their availability, service
limits, regional applicability, version compatibility and ownership require
verification. No existing environment or target deployment is evidenced.

### Platform service contract

| Element | Recommended interface or gap | Owner and evidence |
| --- | --- | --- |
| Consumers | Platform and workload owners request control coverage, review compliance and raise exceptions; operators manage definitions and assignments. Portal/API/tool versions and eligibility are TBD. | Policy and consumer owners; agreement missing. |
| Variants and prerequisites | Shared baseline with scoped variants, or delegated controls, are options. Consumers provide resource inventory, scope, control needs and contacts; hierarchy and access are external. | Governance and landing-zone owners; capability and scope unverified. |
| Expectations | Coverage, compliance freshness, availability, incident response, recovery, support hours and exception review targets are TBD. | Service owner; no agreement. |
| Responsibilities | Platform recommends control lifecycle and reporting; scope owners validate impact and remediate resources; identity, security and operations provide dependencies. Provider escalation is TBD. | Roles recommended, not assigned. |

## Requirements and traceability

Requirements are design needs derived from the programme, not approved
enterprise requirements. Acceptance criteria, authority and control scope need
owner agreement.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| POL-SRC-001 | [Programme](../../../TODO.md) and task request | Programme agreed for delivery 2026-12-08; request is not a versioned requirements record. |
| POL-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [governance patterns](../../patterns/governance/README.md) | Planned module paths; no governance pattern. |
| POL-SRC-003 | [Guardrails GR-001, GR-002 and GR-003](../../guardrails/) | Repository requirements; service and resource applicability must be assessed. |
| POL-SRC-004 | [Azure Policy overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview) | Checked during authoring on 2026-12-08; definitions, assignments, compliance, deny inheritance and definition updates. No independent verifier review. |
| POL-SRC-005 | [Azure Blueprints overview](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview) | Checked 2026-12-08 for the retirement date. |

| Requirement | Source and design response | Acceptance and validation gap |
| --- | --- | --- |
| POL-REQ-001 | Offer scoped control definitions, assignments and compliance visibility (001, 004); POL-DEC-001. | Scope, effects and consumers TBD; review inventory and representative evaluation with policy owner. |
| POL-REQ-002 | Protect management and evidence paths (001, 003); POL-DEC-002, GR-001/002 conditionally. | Access and path criteria TBD; security and network owners test allow/deny and flows. |
| POL-REQ-003 | Operate, recover and change the service (001); POL-DEC-003. | Recovery, availability and response targets TBD; operations to exercise recovery and routing. |
| POL-REQ-004 | Manage evaluation scale and platform cost (001, 003); POL-DEC-004, GR-003 where applicable. | Coverage, capacity and cost criteria TBD; owners assess limits, test and reconcile. |
| POL-REQ-005 | Trace guardrails, exceptions and evidence (001–003); POL-DEC-005. | Control equivalence, acceptance and evidence TBD; engineering and security review. |

Source numbers in the table abbreviate the `POL-SRC-` IDs. All requirements
map to the pattern and deployment gaps below.

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| POL-REQ-001–005 and POL-DEC-001–005 | This design v0.1; enterprise authority and canonical record unverified. | Platform owner to agree criteria and decision rights. |
| Pattern and component | POL-SRC-002 register v1; planned policy-guardrails path, no pattern. | All requirements; engineering to identify version and implementation. |
| GR-001–003 and control files | POL-SRC-003 and [control inventory](../../../infra/policy-as-code/README.md); working-tree revision unverified. | POL-REQ-002/004/005; policy owner to verify applicability and coverage. |
| Deployment, tests and evidence | No policy platform deployment root, tested revision or results identified. | All requirements; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance
and revisions; links and IDs are not evidence of approval or enforcement.

## Platform architecture

### Topology and flows

**Diagram placeholders:** a context/control-flow view for platform architects
and a separate deployment view once scopes and placement are known. Show
external hierarchy, users, identity and telemetry, recommended policy service,
scope and trust boundaries, flows and status. Editable source and rendered
figure are missing; no visual inspection has occurred.

Recommended logical flow: authorised operators cross the identity boundary to
manage definitions and scope assignments. Resource owners submit resources
within governed scopes; Azure Policy evaluates against assigned definitions
and reports compliance to authorised reviewers (POL-SRC-004). Owners
investigate results, agree exceptions and remediate through separately
controlled processes. Policy configuration and evidence cross an operational
boundary to change and incident systems; exact integration and data paths are
unverified. Nothing here establishes a live assignment or complete coverage.

### Components, standards and interfaces

| Building block | Role and requirement | Interface, dependency and owner gap |
| --- | --- | --- |
| Definitions and assignments | Express and scope controls, POL-REQ-001/005. | Azure Policy management interfaces; versions, effects, supported scope and control mapping to be verified by policy owner. |
| Compliance view | Review evaluation, POL-REQ-001/003. | Authorised reporting and inventory; freshness, interpretation and operational workflow TBD. |
| Control catalogue and exception record | Recommended traceability, POL-REQ-005. | Versioned repository and owner-approved process; catalogue authority, exception mechanism and evidence TBD. |
| Identity, telemetry and deployment | External dependencies, POL-REQ-002–004. | Access, monitoring, protected state and change tooling; enterprise owners and compatibility TBD. |

### Enterprise integration

| Area | Boundary and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Hierarchy owner supplies scopes and inventory; policy owner recommends assignment boundaries; resource owners assess impact. | Placement, inherited coverage and scope access unverified. |
| Identity | Identity owner supplies administrative and reviewer access; policy owner defines role needs. | Privilege, lifecycle, emergency access and review unverified. |
| Networking | Network owner supplies operator and evidence paths; policy owner documents flows. | GR-001 applies to relevant networks and supported dependencies, not automatically to every management endpoint; service support unverified. |
| Governance | Security and governance owners agree controls, effects, exemptions and escalation; consumers own resource remediation. | Exception authority and coverage unverified. |
| Monitoring | Operations supplies incident and telemetry integration; platform owner defines signals. | Routing, retention and monitoring capability unverified. |

## Technical design and decisions

All decisions below are community recommendations, not Microsoft mandates or accepted
ADRs. The [ADR catalogue](../../adrs/README.md) identifies policy, hierarchy
and identity decisions as candidates; no governance ADR is recorded.
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended
and relevant only to applicable network dependencies, not an accepted
organisation-wide topology.

| Decision | Requirements | Recommendation, rationale and trade-off | Owner and status |
| --- | --- | --- | --- |
| POL-DEC-001 | 001/005 | Version control intent and select scope and effect per control; start with limited observation and expand only after impact review. Safer rollout trades speed for feedback. Azure effect and scope behaviour must be verified. | Policy and governance owners; recommended. |
| POL-DEC-002 | 002 | Separate change, review and resource-owner access; protect evidence and paths. More roles add administration. | Security and identity owners; recommended. |
| POL-DEC-003 | 003 | Keep recoverable definitions, assignment inventory and operating procedures; test restoration before reliance. Restoring definitions alone may not restore assignment state. | Operations owner; recommended. |
| POL-DEC-004 | 004 | Assess scope, evaluation load and supporting-service costs before expansion; maintain capacity headroom only when agreed. | Platform and finance owners; recommended, limits unverified. |
| POL-DEC-005 | 005 | Pair policy with pre-deployment and manual evidence; independently review control coverage and exceptions. Multiple checks add maintenance. | Engineering and security owners; recommended. |

Requirement numbers abbreviate `POL-REQ-` IDs. Exception records should
include scope, rationale, risk, compensating controls, owner, approval evidence
and review or expiry; no exception is approved here.

### Alternatives and variants

| Option | Requirement and decision | Fit and trade-off |
| --- | --- | --- |
| Shared baseline plus scoped variants | POL-REQ-001/005, POL-DEC-001 | Recommended starting point for common governance; scope mistakes can have broad impact. |
| Delegated scope-specific controls | POL-REQ-001/005, POL-DEC-001 | Supports distinct ownership; risks duplication and inconsistent coverage. |
| Manual review only | POL-REQ-001/005, POL-DEC-005 | Useful for unsupported or narrow controls; weaker repeatability and slower feedback, not a substitute for agreed automated controls. |

Two behaviours limit these variants (POL-SRC-004):

- Azure Policy is an explicit deny system. An assignment at a child scope cannot
  relax a deny inherited from a parent. To vary it, exclude or exempt the child
  management group or subscription at the parent assignment, and record that as
  an exception.
- Assignments always use the latest state of their definition or initiative.
  Editing a definition affects every assignment of it at once. Recommended: trial
  a change as a separate definition on a limited scope before editing one in use.

Azure Blueprints
[retires on 31 January 2027](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview)
(POL-SRC-005). Estates that assign policy through it must export and migrate
first; follow the dated steps in
[Azure Blueprints migration](../management/arm-bicep-deployment-platform.md#azure-blueprints-migration).

## Security and threat model

No threat model or risk acceptance is evidenced. Security owner to assess
assets (definitions, assignment scope, compliance results and exception
records), identity, management and reporting boundaries, and external flows.

| Risk | Requirement and control | Recommended mitigation and owner | Evidence and residual risk |
| --- | --- | --- | --- |
| POL-RISK-001: unauthorised assignment change or scope bypass | POL-REQ-002/005; GR-001/002 as applicable | Least privilege, independent change review and inventory reconciliation; identity and policy owners. | Access and drift tests missing; privileged misuse remains, acceptance unverified. |
| POL-RISK-002: misleading compliance or unmanaged resources | POL-REQ-001/005; GR-001–003 by resource | Compare inventory, scope, control intent and results; policy and resource owners. | Coverage, evaluation and exception tests missing; gaps may remain undetected. |
| POL-RISK-003: exposure or loss of evidence | POL-REQ-002/003; GR-001/002 for selected storage and paths | Restrict access, protect transport and storage, exercise recovery; security and operations owners. | Controls and recovery evidence missing; residual risk owner and acceptance TBD. |

## Pattern selection

The [governance pattern catalogue](../../patterns/governance/README.md) has no
documented or deployable patterns. POL-REQ-001–005 therefore have no selected
golden component. The policy-guardrails module is planned in POL-SRC-002;
engineering must define scope, inputs, tests and compatibility before use.

## Well-Architected Framework and evidence

Platform lens only, not certification. POL-SRC-004 supports the stated core
Policy capability, not the recommendations below. Other product behaviour,
limits and availability require primary-source verification. The
[Microsoft WAF pillar overview](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
is a framework reference; it was opened and checked 2026-12-08.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | POL-REQ-003, POL-DEC-003 | Recoverable configuration reduces change risk; recovery sequence and targets untested. |
| Security | POL-REQ-002/005, POL-DEC-002/005 | Separation reduces privilege exposure but increases access administration; threat review missing. |
| Cost Optimization | POL-REQ-004, POL-DEC-004 | Shared governance reduces duplicated effort; supporting services and review effort need costing. |
| Operational Excellence | POL-REQ-001/003/005, POL-DEC-001/003/005 | Staged changes reduce disruption but delay broad coverage; runbooks and ownership missing. |
| Performance Efficiency | POL-REQ-004, POL-DEC-004 | Scope and result volumes require measured capacity; limits and freshness unverified. |

No Policy-specific service guide is identified in the [service guide index](../../service-guides/README.md).

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility; gap |
| --- | --- | --- |
| Onboarding | Inventory scope and controls, agree access and test representative resources. | Scope owner supplies inventory and contacts; acceptance and runbook missing. |
| Operations | Review results, failed changes, drift, capacity and incident routing. | Resource owner investigates and remediates; telemetry, support and escalation targets missing. |
| Change and recovery | Assess effect and scope impact; version changes, test staged rollout and rollback; preserve prior configuration and assignment inventory. | Consumers test impact; operations verify restore and communicate. Some effects or remediation may have lasting changes requiring separate recovery; procedures unverified. |
| Exceptions and deprecation | Record risk, compensating controls, expiry and decision; notify and plan replacement before retirement. | Risk owner approves; consumers migrate. Authority, notice period and evidence missing. |
| Offboarding | Remove authorised access and scoped configuration only after impact and retention review. | Scope and records owners authorise handover and disposal; evidence missing. |

## Deployment and guardrails

No runnable governance root or Terragrunt unit was identified. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is a scaffold, not deployable. POL-SRC-002 lists a planned flat
`policy-guardrails` module; it is not an entrypoint. Cross-domain composition
belongs in the landing zone. Provider versions, inputs, state/backend ownership,
dependency ordering and migration are unverified; engineering owner to define
and test them. All POL-REQ-001–005 depend on this gap.

Guardrails are conditional on resources and paths actually in scope; mapping
them to a policy platform does not mean each Azure Policy service endpoint
supports configurable networking or encryption. The table shows ACR and VNet
examples only. The [coverage register](../../guardrails/coverage.yaml) also
records AKS, PostgreSQL flexible server and Event Hubs controls. All are
partial, resource-specific and not controls for this recommended service.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| POL-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) network paths | [ACR public-access check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); assignment unverified. | ACR public access only; no end-to-end network, DNS or this platform coverage. Network and policy owners to assess. |
| POL-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); assignment unverified. | Admin-account aspect only; not a TLS or encryption check. Security and policy owners to assess actual paths. |
| POL-REQ-004/005; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | [ACR](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [VNet](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) | [ACR](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego); [VNet](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego) | [ACR](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json), [VNet](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignments unverified. | Presence checks only; values and attribution not assured. Finance, engineering and policy owners to assess applicable resources. |

See [ACR limitations](../../../infra/policy-as-code/ACR.md) and
[VNet limitations](../../../infra/policy-as-code/VNet.md): casing, whitespace,
unknown inputs and Azure evaluation differ. Definitions are not assignments;
custom evaluation is unverified in Azure. This ran no control tests;
revision, command, date and result evidence are missing. Engineering owns
shift-left implementation and tests; policy owner owns definition and
environment-specific assignment evidence.

## Promotion gates and acceptance

Recommended gates, subject to repository owner agreement; no acceptance recorded.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, traceability, contract and risks complete enough for review. | Platform architect and owner; pending. |
| Architecture approval | Threat model, alternatives, exceptions, responsibilities and agreed criteria. | Architecture, security, engineering and operations each accept separately; pending. |
| Deployable | Versioned entrypoint, test results, guardrail coverage, runbooks and support arrangements. | Engineering, security and operations; pending. |
| Environment verification | Separately authorise deployment and verify scoped assignments, actual evaluation, remediation and operational handover. | Environment, policy and operations owners; pending. |

Architecture approval is not deployability; deployability is not live
assignment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, source of truth, measurable service contract and owners.
- [ ] Review boundaries, threats, residual risks, WAF trade-offs and sources.
- [ ] Verify patterns, entrypoints, controls, test revision and live scope.
- [ ] Exercise onboarding, change, recovery, exceptions and offboarding.
- [ ] Record separate promotion decisions and environment evidence.

On 2026-12-08 relative links were extracted with repository search
and manually matched their destinations against file and directory listings;
no missing destination was found. All five pillar headings were checked by
search. No automated link checker, control tests, Azure operation or
independent review was run; tested revision is unverified.

## Open items

| ID | Related IDs | Gap and action | Recommended owner | Status |
| --- | --- | --- | --- | --- |
| POL-OPEN-001 | POL-REQ-001–005 | Agree estate, scopes, targets, service contract and decision rights; supply dated source and approval. | Repository and platform owners | Open |
| POL-OPEN-002 | POL-DEC-001/003/005 | Confirm policy effects, evaluation, scale, remediation, recovery and availability with current primary sources; request evidence-verifier review. | Policy owner and evidence verifier | Open |
| POL-OPEN-003 | POL-REQ-002/005; GR-001–003 | Complete threat model, lifecycle coverage, exceptions and tests; obtain separate acceptance. | Security, engineering and policy owners | Open |
| POL-OPEN-004 | POL-REQ-003/004 | Define integration, state, operating runbooks, costs and diagram views; validate with dependency owners. | Operations and engineering owners | Open |

## Related artefacts and sources

Sources and traceability are listed above. [Pattern index](../../patterns/README.md);
[technology selection guides](../../tech-select-guide/README.md) contain no
identified Policy-specific guide. Workload compositions and a Policy service
guide are not identified. No Azure operations or independent review are
claimed.
