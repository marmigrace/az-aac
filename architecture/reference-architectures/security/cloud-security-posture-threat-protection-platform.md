---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Cloud security posture and threat protection platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Security; governance, management, identity and networking dependencies |
| Owner | Cloud security platform owner recommended; accountability unverified |
| Last reviewed | 2026-12-08; authoring review |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for reusable cloud security posture
and threat protection. This design recommends a platform interface for assessing
posture, receiving protection signals and routing findings to accountable
responders. The intended outcome is actionable visibility and coordinated
response, not a guarantee of threat prevention or compliance. Actual estate,
business outcomes, sponsor, requirements and service targets are unverified.
This is not a workload threat model or incident response design.

## Applicability and boundaries

Use for Azure platform and participating workload scopes where security,
governance and consumers can agree assessment coverage and response ownership.
Other clouds, endpoints and service-specific protection require separate
eligibility and support assessment. This platform does not replace workload
security controls, policy enforcement, identity governance or an incident
response service. Findings and alerts are not proof that every resource,
threat or control is covered.

Assume an existing landing-zone hierarchy, authorised security administrators,
resource inventory and monitoring/response destination. Security and
governance owners must confirm scope, consent, data handling, product support
and operating capacity before onboarding. Baseline coverage and target
configuration are unknown; all components are recommended.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload owners request scope onboarding, posture findings, threat alerts, exception and incident routing; interfaces, versions and eligible resources TBD. | Security platform and consumers; agreement missing. |
| Variants and prerequisites | Posture assessment and workload-protection capabilities considered separately; consumer supplies inventory, scope, owner, classification and response contacts. Coverage, product plans and prerequisites unverified. | Security/governance/consumer owners; support matrix missing. |
| Service expectations | Coverage, assessment freshness, alert delivery, response time, availability, support hours, RTO/RPO and retention TBD. No SLO agreed. | Security operations and consumer owners; agreement missing. |
| Ownership and boundaries | Security platform would manage shared configuration and coverage; workload owners remediate owned resources; incident responders investigate; provider and external service responsibilities require agreement. | Roles and escalation unverified. |

## Requirements and traceability

Programme topics do not establish detailed enterprise requirements. These
are recommended platform requirements except repository guardrails within their
applicable scope. Acceptance, risk appetite and shared machine-readable
traceability model are unverified.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| CSP-SRC-001 | [Programme](../../../TODO.md) and [domain register](../../capabilities/azure-domain-register.yaml) v1. | Repository reviewed 2026-12-08; requirements and estate details unverified. |
| CSP-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository guardrail intent; revision unrecorded. |
| CSP-SRC-003 | [ADR catalogue](../../adrs/README.md) and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), dated 2026-12-07. | Catalogue candidates and network ADR Recommended; no posture or protection ADR accepted. |
| CSP-SRC-004 | [Microsoft Defender for Cloud introduction](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction). | Checked during authoring 2026-12-08 for CSPM and workload protection; no independent evidence-verifier review. Specific plan, coverage, availability, network and security behaviour unverified here. |
| CSP-SRC-005 | [Connect your Azure subscriptions to Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription). | Checked 2026-12-08 for free foundational CSPM, charging triggers and plan scope. |

| Requirement ID | Requirement and source | Target or acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| CSP-REQ-001 | Provide an inventory-linked posture assessment interface for agreed scopes (CSP-SRC-001, 004). | Eligible resources, coverage and freshness TBD. | CSP-DEC-001; no posture pattern identified. | Security/consumer reconcile inventory with assessed scope; missing. |
| CSP-REQ-002 | Provide workload-protection signals and route them to accountable responders (CSP-SRC-001, 004). | Coverage, alert delivery and response targets TBD. | CSP-DEC-001–002; no protection pattern. | Security/operations test representative alert and incident path; missing. |
| CSP-REQ-003 | Protect access, data and relevant network paths (CSP-SRC-002). | GR-001/002 apply to relevant paths and data; scope, baseline and exceptions TBD. | CSP-DEC-003; identity and monitoring dependencies. | Security/network verify permissions, data paths and protection; missing. |
| CSP-REQ-004 | Govern findings, remediation, exceptions and service recovery (CSP-SRC-001, 003). | Ownership, retention, support and recovery targets TBD. | CSP-DEC-002–003; operating model. | Security/consumer exercise remediation, exception and recovery; missing. |
| CSP-REQ-005 | Manage capacity, cost and attribution (CSP-SRC-001–002). | Inventory scale, budget and cost model TBD; GR-003 tags on taggable resources. | CSP-DEC-003; no component. | Security/FinOps review plans, volumes and allocation; missing. |

| Artefact or record | Version and source of truth | Related IDs | Owner and verification |
| --- | --- | --- | --- |
| CSP-REQ-001–005, CSP-DEC-001–003 | This document v0.1; local recommended traceability, not an automated model. Tested revision unverified. | CSP-SRC-001–004; tables below. | Repository/security owners confirm source of truth and acceptance. |
| ADR-0001 and catalogue | CSP-SRC-003; ADR Recommended, catalogue candidates only. | CSP-DEC-003 for relevant network dependencies. | Architecture/security owners; specific posture decision and acceptance missing. |
| GR-001–003 | CSP-SRC-002; revision unrecorded. | CSP-REQ-003, 005; lifecycle table below. | Security/policy owners verify scope and controls. |
| Pattern, deployment and evidence | [Security pattern index](../../patterns/security/README.md) has none documented or deployable; no posture root or evidence identified. | CSP-REQ-001–005. | Engineering/security owners establish versions, tests and provenance. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical trust and responsibility
view for platform architects showing enterprise scope/inventory, recommended
posture assessment and workload-protection capabilities, consumer resources,
identity and management boundary, governance, protected telemetry and
external incident responders. Label assessment, findings, alert,
remediation, change and feedback directions. Distinguish recommended and
external components, and unknown coverage; do not imply active monitoring or
an automatically enforced control. Editable source and render are missing.

Governance supplies authorised scopes and inventory; security configures the
recommended service subject to approvals. Assessment results and protection
signals flow to the agreed security operations interface; responders triage
and route findings to resource owners. Consumers remediate or request a
reviewed exception and return evidence. Privileged operators manage
configuration through an identity boundary, and audit/incident records pass
to a separately owned telemetry boundary. Actual collection mechanism,
coverage, permissions and delivery paths must be verified per resource.

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| Posture and protection service | Candidate for CSP-REQ-001–002, 004–005. | Microsoft Defender for Cloud provides CSPM and workload protection context (CSP-SRC-004); assess each capability and plan independently. | Security platform owner; no deployment or coverage evidence. |
| Inventory and governance | Scope and accountability; CSP-REQ-001, 004–005. | Resource inventory, policy scopes, exception registry and ownership data. Assessment is not enforcement. | Governance/consumer owners; inventory completeness unverified. |
| Identity and protected paths | Management, signal and evidence access; CSP-REQ-003. | Scoped authorisation, transport, storage and GR-001/002 where applicable; service support and access model TBD. | Identity/security/network owners; tests missing. |
| Response and telemetry | Triage, remediation and recovery; CSP-REQ-002–005. | Monitoring, incident queue, retention, evidence exchange and consumer escalation; interfaces and versions TBD. | Security operations/consumers; runbooks missing. |

### Enterprise integration

| Area | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Hierarchy, enrolled scopes, inventory and access. | Governance provides scope; security verifies coverage; consumers identify owners. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only. |
| Identity | Administration, investigation and service access. | Identity supplies grants; security reviews; consumers approve resource access. | Access model and emergency procedure missing. |
| Networking | Management and telemetry paths where relevant. | Network and security validate required flows; GR-001 applies to those paths, not as a blanket control on the posture service. | Path and feature support unverified. |
| Governance | Control scope, exceptions and remediation authority. | Governance owns policy; security triages; resource owners remediate. | Assessment is not policy assignment; operating agreement missing. |
| Monitoring | Findings, alerts, retention, privacy and incident handoff. | Monitoring operates destinations; security responds; consumers support remediation. | Delivery, retention and response tests missing. |

## Technical design and decisions

Microsoft states that Defender for Cloud is expanding to the Defender portal
and lists DevSecOps among its core components (CSP-SRC-004). DevSecOps is not
designed here; confirm which portal operators and responders will use.

All choices are recommended. A consequential posture/protection decision needs
owner review and potentially an ADR; neither the catalogue nor ADR-0001 is
acceptance of it. Exceptions need scope, risk, compensating controls,
accountable approval and review or expiry. None is approved here.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| CSP-DEC-001 | CSP-REQ-001–002, 005 | Start assessment with Defender for Cloud for CSPM and workload protection, based on CSP-SRC-004; assess scope and coverage separately for each. Begin with free foundational CSPM and enable paid plans only after cost approval (CSP-SRC-005). A shared service may simplify oversight but concentrates cost and operating dependency. | Recommended; no plan or selection accepted. | Security architect. |
| CSP-DEC-002 | CSP-REQ-001–002, 004 | Reconcile assessed resources with inventory and assign finding and alert owners; separate detection, policy enforcement, remediation and acceptance. Completeness and triage create ongoing work. | Recommended; no coverage or workflow evidence. | Security operations/governance. |
| CSP-DEC-003 | CSP-REQ-003–005 | Protect access and evidence, agree service recovery, capacity and cost allocation before onboarding. Central telemetry aids response but increases data and service dependencies. | Recommended; GR-001–003 where applicable; settings unverified. | Security/identity/operations/FinOps. |

**Cost warning: enabling Defender plans starts charges (CSP-SRC-005).**

- Foundational CSPM is free.
- Paid plans start charging after the 30-day trial, based on the plans enabled.
- Malware scanning in Defender for Storage is not part of the free trial and is
  charged from the first day.
- A plan enabled on a subscription protects, and can bill for, the other
  resources in that subscription, not only the ones you had in mind. The billing
  effect is an inference from that scope; check current pricing.

Agree the plans, scope, budget and cost owner before enabling them.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared CSPM and protection candidate | CSP-REQ-001–002, 005; CSP-DEC-001 | Assess for shared Azure scopes; central visibility versus shared failure and cost. Plans and capabilities require current verification. |
| Posture-only assessment | CSP-REQ-001, 004; CSP-DEC-001–002 | Where a separately owned protection service exists; simpler scope but detection gaps and handoffs must be documented. |
| Separate specialist or decentralised services | CSP-REQ-001–002, 004; CSP-DEC-001–002 | Where coverage, autonomy or obligations require them; duplicated tooling, inconsistent inventory and integration burden need review. Vendor and feature claims unverified. |
| Manual review | CSP-REQ-001, 004; CSP-DEC-002 | Narrow or unsupported scope; may cover gaps but is slower and cannot imply continuous detection. Define cadence and accountable reviewer. |

## Security and threat model

Assets include inventory, configuration, findings, alerts, evidence and
privileged identities. Trust boundaries include assessed resource scopes,
security management, telemetry and consumer remediation. Security must
complete a formal threat model and risk acceptance; mitigations below are
recommendations.

| Threat / risk ID | Requirements and controls | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| CSP-THR-001: unassessed resources or unsupported threats create blind spots | CSP-REQ-001–002; no specific posture guardrail. | Security/governance reconcile inventory, supported coverage and exclusions. | Inventory reconciliation and representative detection tests missing. | Unknown or unsupported threats remain; risk owner and acceptance unverified. |
| CSP-THR-002: privileged actor disables assessment or changes routing | CSP-REQ-003–004; GR-001/002 for relevant paths and data. | Identity/security restrict privileges, audit changes and review coverage drift. | Access, change and alert tests missing. | Privileged compromise remains; acceptance unverified. |
| CSP-THR-003: sensitive findings or evidence exposed | CSP-REQ-003–004; GR-002. | Security/privacy protect transport and storage, minimise data and restrict access. | Endpoint, access and retention tests missing. | Data exposure and provider dependencies remain; acceptance unverified. |
| CSP-THR-004: alert loss, overload or stalled remediation | CSP-REQ-002, 004–005. | Security operations assign triage, escalation, capacity and recovery ownership. | Delivery, surge and incident exercises missing. | Delayed detection and response remain; acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| CSP-REQ-001–005 | [Security patterns](../../patterns/security/README.md): none documented or deployable. | Platform defines coverage and response contracts. | Security/engineering owners define posture and protection patterns, variants, tests and controls. |
| CSP-REQ-003 | [Identity design](platform-identity-access.md) and [secrets design](secrets-key-management-platform.md), not golden patterns. | Potential access and credential dependencies. | Agreements, service-specific support and implementation unverified. |

## Well-Architected Framework and evidence

Platform lens only, not certification. CSP-SRC-004 supports the limited CSPM
and workload-protection claim; specific coverage and product behaviour need
verification.

| Pillar | Requirement and decision IDs and evidence | Trade-off or gap | Guidance |
| --- | --- | --- | --- |
| Reliability | CSP-REQ-002, 004; CSP-DEC-003. | Alert delivery and response dependencies, recovery and freshness untested. | CSP-SRC-004; availability behaviour unverified. |
| Security | CSP-REQ-001–004; CSP-DEC-001–003; GR-001/002. | Broader visibility versus access and privacy risk; detection is not complete coverage. | CSP-SRC-004; plan-specific controls unverified. |
| Cost Optimization | CSP-REQ-005; CSP-DEC-003; GR-003. | Protection scope, telemetry and operations costs require inventory and budgets. Paid plans charge after the trial; some features charge from the first day. | CSP-SRC-005; pricing amounts unverified. |
| Operational Excellence | CSP-REQ-002, 004; CSP-DEC-002–003. | Central triage needs ownership, response capacity and remediation handoffs. | Runbooks and response targets missing. |
| Performance Efficiency | CSP-REQ-001–002, 005; CSP-DEC-001–003. | Assessment freshness, volume and integrations require measurement. | Product limits and performance unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review scope, inventory, access, protection options, data handling and response routing. | Supply ownership, resources, contacts and remediation authority. | Eligibility, contract and runbook missing. |
| Operations | Reconcile coverage, monitor health and alerts, triage, track remediation, capacity, cost and recovery. | Resource owners investigate and remediate; incident responders coordinate incidents. | Cadence, retention, response targets and exercises missing. |
| Change and transition | Assess scope, feature, interface, version, cost and control changes; stage, communicate and set rollback triggers. | Test affected integrations and migrate ownership. | Baseline and compatibility plan missing; if evidence or configuration cannot be restored, stop and escalate. |
| Exceptions and deprecation | Track risk, compensation, approval and expiry; communicate retirement and support period. | Risk owner accepts exceptions; consumers migrate and close findings. | Approval and notice period unverified. |
| Offboarding | Remove authorised scope access and integrations; retain or dispose of findings under agreed policy. Confirm that plan charges have stopped. | Confirm ownership transfer, remaining coverage and authorisation. | Retention and disposal evidence missing. |

## Deployment and guardrails

| Requirement | Pattern and component | Root / entrypoint | Inputs, version and evidence |
| --- | --- | --- | --- |
| CSP-REQ-001–005 | No posture/protection pattern or golden component identified. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) is not runnable; no capability-specific root or Terragrunt unit identified. | Scope, inventory, plan, identity, interfaces and versions unverified. Engineering/operations must agree protected state, backend, ownership, locking, backup and recovery. |

Keep modules flat and independent and cross-domain composition only in the
reference landing zone. Avoid duplicate state ownership or local-state
fallback. Coordinate implementation through the repository owner.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| CSP-REQ-003, GR-001: relevant network paths | No posture/protection-path check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | [ACR controls](../../../infra/policy-as-code/ACR.md) are ACR-specific, not coverage of these paths. Network/security/policy owners verify flows and commission controls. |
| CSP-REQ-003, GR-002: transport and data | No posture/protection-specific check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | ACR admin controls do not establish TLS or data protection for this capability. Security/policy owners verify actual paths and stores. |
| CSP-REQ-005, GR-003: taggable resources | No posture/protection-resource check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | [VNet](../../../infra/policy-as-code/VNet.md) and [ACR](../../../infra/policy-as-code/ACR.md) checks are resource-scoped partial controls. Governance/policy owners verify tag support, values and allocation. |

No control tests, Azure assignment or enforcement are evidenced here. File
existence is not equivalence; command, result, date and tested revision are
missing. Manual review does not replace the required control lifecycle.

## Promotion gates and acceptance

Example gates, subject to owner agreement, not approvals:

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, contract, sources and risks reviewed. | Security architecture owner; acceptance missing. |
| Architecture approval | Threat model, coverage, choices, exceptions and operational responsibilities accepted separately. | Architecture, security, engineering and operations; all outstanding. |
| Deployable | Pattern, root, controls, tests, versions and response arrangements verified. | Engineering, security and operations; all outstanding. |

Environment-specific deployment authorisation, Azure verification and
operational acceptance are separate; none is recorded.

## Validation checklist

- [ ] Confirm requirements, criteria, source of truth and traceability.
- [ ] Agree contract, inventory, coverage, integration and five pillar trade-offs.
- [ ] Review threat model, residual risks, exceptions and access boundaries.
- [ ] Verify patterns, entrypoints, lifecycle controls and actual Azure scope.
- [ ] Rehearse onboarding, triage, change, recovery and offboarding; obtain separate gate acceptances.
- [ ] Validate links and diagrams, recording revision, commands and evidence.

On 2026-12-08 a manual check matched the relative link targets in
this and its domain index against repository listings; none were
missing. This was not an automated link check; no tested revision or command
is recorded. External links, diagrams, controls and Azure were not tested
during authoring.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| CSP-OPEN-001 | CSP-REQ-001–005 | Baseline, business source, eligible scope, criteria, SLO and ownership unknown. | Repository/security owner. | Confirm contract and dated acceptance; review date TBD. | Open |
| CSP-OPEN-002 | CSP-DEC-001 | Plan, resource and threat coverage, regional availability, prerequisites and feature behaviour unverified. | Security architect / evidence-verifier. | Check current primary sources and compare options; independent verifier not available during authoring. | Open |
| CSP-OPEN-003 | CSP-THR-001–004 | Threat model, detection tests, privacy and residual risk acceptance missing. | Security/privacy/operations owners. | Produce assessment, inventory reconciliation and incident exercises. | Open |
| CSP-OPEN-004 | CSP-REQ-001–005 | Patterns, deployment, control lifecycle, response evidence and gate approvals missing. | Engineering/policy/operations owners. | Supply tested revision, results, assignments and separate acceptance. | Open |
| CSP-OPEN-005 | CSP-REQ-001–005 | Diagram source, render and visual review missing. | Diagram owner. | Produce views to repository standard after boundary decisions. | Open |

## Related artefacts and sources

- [Platform identity](platform-identity-access.md), [secrets and key management](secrets-key-management-platform.md), [network inspection](../networking/network-security-inspection-platform.md).
- [Security patterns](../../patterns/security/README.md), [ADR catalogue](../../adrs/README.md), [domain register](../../capabilities/azure-domain-register.yaml); no posture-specific pattern or accepted ADR identified.
- [Microsoft Defender for Cloud introduction](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction), CSP-SRC-004.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars); framework reference, opened and checked 2026-12-08.
- [CSP-SRC-005] — [Connect your Azure subscriptions to Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription), checked 2026-12-08.
- Workload compositions consuming this platform: none identified.
