---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Hub-and-spoke networking platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not verified end-to-end. Networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | Networking; security, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository review and Microsoft source opened and checked |

## Business need and platform outcome

The [programme](../../../TODO.md) requests a reusable hub-and-spoke platform
capability. The intended outcome is a shared connectivity contract for
separately managed consumer networks, not a workload solution or a promise of
connectivity. Business sponsor, targets and acceptance are unverified.

## Applicability and boundaries

Use where multiple networks need shared services and a team can operate the
shared dependency. Isolated networks may be simpler where sharing is not
needed. This reference recommends a regional hub and consumer spokes; it does
not specify applications, hybrid, ingress, firewall product, multi-region
recovery or workload-level network design. Private endpoints and DNS are
covered by the [companion platform design](private-service-connectivity-platform.md).

Assume the network owner can reserve non-overlapping address space, including
growth and connected networks, and that consumers supply approved flows and
capacity demands. Landing-zone, identity and monitoring owners must supply
their dependencies. Regions, quotas, address allocation, ownership and
service support are unverified; failure to confirm them blocks a reliable
deployment design.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended spoke onboarding, peering and documented route/flow exchange; interface versions and eligible consumers TBD. | Network and consumer owners; agreement unverified. |
| Variants and prerequisites | Regional hub; optional shared connectivity or inspection. Reserved addresses, approved region, identity and flow matrix required; supported variants TBD. | Network owner; inputs unverified. |
| Service expectations | Availability, support hours, latency, throughput, RTO, RPO and change notice TBD; no service commitment. | Platform owner and consumer agreement unverified. |
| Ownership and boundaries | Platform would operate hub and agreed shared paths; consumers own spoke requirements and workload controls; enterprise teams supply identity, governance and telemetry. | Accountable teams and escalation unverified. |

## Requirements and traceability

The following are design-scoped responses to the request and existing
guardrails, not newly approved enterprise requirements. Acceptance criteria
are TBD unless explicitly stated. No shared machine-readable traceability model
was identified; the repository owner should confirm the source of truth.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| HSN-SRC-001 | [Programme](../../../TODO.md), first networking topic and platform viewpoint | Repository, 2026-12-08; business requirements unverified. |
| HSN-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here. |
| HSN-SRC-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and [workload design](hub-spoke-landing-zone.md) | Recommended ADR dated 2026-12-07; design 0.1, not acceptance. |
| HSN-SRC-004 | [Microsoft hub-spoke topology](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke) | Opened and checked 2026-12-08; describes regional hubs, spokes, central shared services and optional connectivity, not automatic transitive connectivity. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| HSN-REQ-001 | Offer a bounded shared-network interface (HSN-SRC-001, 003). | Consumer contract and topology approval TBD. | HSN-DEC-001; [VNet pattern](../../patterns/networking/virtual-network.md). | Consumer onboarding and peering tests unverified; network owner. |
| HSN-REQ-002 | Limit ingress, egress and inter-segment paths to documented needs (HSN-SRC-002). | GR-001 flow matrix and permitted/denied paths; actual approvals TBD. | HSN-DEC-002; separately managed routes and rules. | Test both directions, including bypass; network and security owners; no evidence. |
| HSN-REQ-003 | Protect applicable transport and account for shared resources (HSN-SRC-002). | GR-002 approved transport; GR-003 four tag keys, approved values TBD. | HSN-DEC-002, HSN-DEC-003; VNet pattern. | TLS, effective tags and allocation unverified; security and governance owners. |
| HSN-REQ-004 | Operate and recover shared connectivity (HSN-SRC-001). | SLO, support and recovery targets TBD. | HSN-DEC-001; operating model. | Failure and restoration exercises unverified; operations owner. |
| HSN-REQ-005 | Manage capacity, performance and cost (HSN-SRC-001). | Traffic, latency, headroom and budget TBD. | HSN-DEC-003. | Load and cost measurements missing; network and FinOps owners. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and existing links | Owner and verification |
| --- | --- | --- | --- | --- |
| HSN-REQ-001–005 and HSN-DEC-001–003 | This design 0.1 | Request and guardrails above; approval and canonical requirements record unverified. | See requirements and deployment tables. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR record](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended; decision-maker and acceptance unverified. | HSN-DEC-001–002; not an accepted decision. | Architecture owner to review. |
| VNet pattern and implementation | Pattern 0.1; working-tree revision unverified. | [Pattern](../../patterns/networking/virtual-network.md), buildable; [module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [single-service root](../../../infra/terraform/examples/virtual-network/README.md) exist. | HSN-REQ-001, 003; no end-to-end topology. | Repository and engineering owners record tested revision. |
| GR-001–003 and test evidence | Guardrail files and [VNet control notes](../../../infra/policy-as-code/VNet.md); revisions unverified. | Guardrails are intent; code and any local test results are separate evidence. | HSN-REQ-002–003; lifecycle table below. | Policy owner to test and record command, date and revision. |

## Platform architecture

### Topology and flows

**Diagram placeholder — logical hub-and-spoke view, design.** Show
regional platform hub, separately owned spokes, optional external connectivity
and inspection, management plane, DNS dependency, trust boundaries, directional
flows and recommended versus external elements. Editable source and render are
missing. Do not depict an external service as inside a subnet.

The Microsoft source checked during authoring describes regional hubs and spokes
with central shared services and optional network connectivity. The local
recommendation is to start with this topology where shared operation is
justified. Peering or a shared hub does not automatically make spoke-to-spoke
traffic transitive or authorised. Explicitly design a permitted path and its
forward and return routes; validate it and denied alternatives.

1. A consumer requests a spoke connection and supplies boundaries, address
   allocation, required destinations, protocols and support contacts.
2. The platform operator configures only the agreed peering, routing and
   security dependencies; optional inspection and egress need explicit
   selection. DNS and private service flows are external interfaces.
3. Authorised operators change management resources; monitoring and
   governance consume separately configured signals. These control flows
   have their own identity and network boundaries.

The repository contains a single-VNet component, not evidence of an existing
hub, peering, security controls or integrated baseline. The target is recommended;
Azure deployment and tested connectivity are unverified.

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Hub and spoke VNets | Shared and consumer network boundaries; HSN-REQ-001–002 | Address plan, subnets and separate peering; [VNet pattern](../../patterns/networking/virtual-network.md) covers only one VNet and its subnets. | Network owner recommended; integrated design unverified. |
| Routing, rules and optional inspection | Govern paths; HSN-REQ-002–004 | Approved flow matrix, forward/return routes, rule and egress ownership. | Network and security owners; implementation unverified. |
| DNS and private endpoints | External service connectivity; HSN-REQ-001–002 | [Companion design](private-service-connectivity-platform.md); service owner and client resolution dependencies. | Network and service owners; no tested integration. |
| Identity, telemetry and cost | Access and operation; HSN-REQ-003–005 | Scoped management access, alerts, tags and allocation. | Enterprise owners; contracts unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, resource groups and state | Enterprise supplies scope; platform manages shared resources; consumer supplies spoke needs. | [Composition scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md); no deployment. |
| Identity | Management and operational access | Identity team supplies access; platform and consumers review roles. | Assignments and tests unverified. |
| Networking | Address plan, DNS, paths and external connections | Network team reserves space and shared paths; consumers approve flows. | Route, DNS and reachability evidence missing. |
| Governance | GR-001–003, policy scopes and exceptions | Governance and security owners review; consumers document needs. | Control coverage and assignments incomplete. |
| Monitoring | Signals, retention, alerting and incidents | Operations supplies monitoring; consumers supply escalation and impact. | Service levels and runbooks TBD. |

## Technical design and decisions

These are recommendations for review, not accepted decisions. Reconcile this
platform view with the [existing workload design](hub-spoke-landing-zone.md):
that composes workload concerns, while this document owns shared
interfaces and platform validation. Neither supersedes ADR-0001.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| HSN-DEC-001 | HSN-REQ-001, 004 | Regional hub for shared services and separate spokes where appropriate; reduces duplication but introduces shared failures. | Recommended; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; HSN-SRC-004. | Network/architecture owners unconfirmed. |
| HSN-DEC-002 | HSN-REQ-002–003 | Explicit paths, rules and encrypted transport; optional inspection only when required. More control adds operational complexity and possible latency. | Recommended; GR-001/002; no path evidence. | Network/security owners unconfirmed. |
| HSN-DEC-003 | HSN-REQ-003–005 | Plan address and shared-service capacity, apply cost metadata and measure usage. Headroom costs money; no fixed SKU or target. | Recommended; GR-003; measurements missing. | Network/FinOps owners unconfirmed. |

Exceptions require scope, reason, risk, compensating controls, accountable
approver, review or expiry and evidence; none is approved here.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Independent networks | HSN-REQ-001, HSN-DEC-001 | Little shared connectivity. | Less common failure exposure; duplicates shared operations. |
| Hub with explicit inspection or hybrid connection | HSN-REQ-002, 004, HSN-DEC-002 | Approved requirements demand it. | Extra dependency, cost and route complexity; product and capacity unverified. |
| Multiple regional hubs | HSN-REQ-004, HSN-DEC-001 | Recovery or locality needs justify it. | Inter-region dependencies and recovery design require a separate decision and test. |

## Security and threat model

Assets include address plans, routes, management permissions and consumer
traffic. Trust boundaries are operator-to-management, hub-to-spoke,
spoke-to-spoke and external-to-platform. No formal threat model or risk
acceptance was identified; security owner to lead assessment.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| HSN-THR-001: unintended lateral or egress path | HSN-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | Network/security owners design explicit rules and routes, including return paths. | Allowed, denied and bypass tests unverified. | Residual exposure and acceptance unverified. |
| HSN-THR-002: privileged change or traffic disclosure | HSN-REQ-003, GR-001 and [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Identity owner scopes management access; consumers protect transport; monitor changes. | Access and transport tests unverified. | Owners and acceptance unverified. |
| HSN-THR-003: shared hub failure or saturation | HSN-REQ-004–005 | Network operations assesses capacity, dependencies and recovery. | Load, failure and restoration tests missing. | Recovery risk and acceptance unverified. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| HSN-REQ-001–003 | [VNet golden component](../../patterns/networking/virtual-network.md), buildable. | One VNet and its listed subnets, not a hub-spoke deployment. | IPv4 address space, tags, existing resource group and supplied security groups; peering, routes and rules external. |
| HSN-REQ-002, 004 | No existing routing, inspection or hub-spoke component pattern identified. | Platform owns path and recovery integration. | Network/engineering owners must define contracts, controls and tests. |
| HSN-REQ-005 | No shared capacity or cost pattern identified. | Platform measures and allocates shared usage. | FinOps and operations owners to agree measures and evidence. |

## Well-Architected Framework and evidence

Assessment is a design lens, not certification. Microsoft source HSN-SRC-004
supports the hub-spoke context; the following choices and gaps are local
recommendations, not Microsoft mandates.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | HSN-REQ-004, HSN-DEC-001; HSN-SRC-004. | Shared failure domains; recovery targets and tests missing. | [Hub-spoke](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke). |
| Security | HSN-REQ-002–003, HSN-DEC-002; GR-001/002. | More controls and inspection increase complexity; tests missing. | HSN-SRC-004; flow controls are local guardrails. |
| Cost Optimization | HSN-REQ-003, 005, HSN-DEC-003; GR-003. | Shared charges need allocation; budgets TBD. | No separately verified service pricing guidance. |
| Operational Excellence | HSN-REQ-004, HSN-DEC-001; contract above. | Central team and incident hand-offs unconfirmed. | HSN-SRC-004; only a [VNet runbook](../../runbooks/virtual-network.md) exists, none for hub-spoke operation. |
| Performance Efficiency | HSN-REQ-005, HSN-DEC-003. | Shared paths may bottleneck; measure latency and capacity. | Service limits and regional availability unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review address, flow, access and connectivity requests. | Provide approved needs, owners and representative test clients. | Contract, criteria and runbook unverified. |
| Operations | Monitor routes, rules, capacity and incidents; coordinate recovery. | Report impact, maintain workload flows and validate recovery. | Alerts, support hours, recovery exercise and handover missing. |
| Change and transition | Assess affected consumers, interfaces, control drift and versions; communicate, stage and define rollback triggers. | Review dependencies and test paths. | Migration, rollback feasibility and approval unverified; stop and escalate if rollback is unsafe. |
| Exceptions and deprecation | Record approvals, review dates and recommended retirement notice. | Accept risk through accountable authority and migrate. | No exception, schedule or support period agreed. |
| Offboarding | Remove approved connectivity and access; review retained records and state. | Authorise removal and confirm dependencies are gone. | Disposal, evidence and ownership unverified. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root or Terragrunt entrypoint | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| HSN-REQ-001, 003 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md); one VNet and its listed subnets only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md); no VNet Terragrunt unit identified. | Existing resource group, IPv4 allocation, region, tags, authorised identity and protected backend; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; tested revision unverified. | Source exists; local test results not verified during authoring; Azure unverified. Engineering owner. |
| HSN-REQ-002, 004–005 | Hub integration, routes, rules, monitoring and recovery components not established. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. | Operators must agree state ownership, locking, backup, no local-state fallback and no duplicate resource management. | No integration deployment or tests; engineering and operations owners. |

Cross-domain composition belongs only in the reference landing zone; modules
remain flat and do not call siblings. Coordinate implementation and policy
gaps through the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| HSN-REQ-002, GR-001: approved isolation | No VNet flow check identified. | No VNet flow policy/test identified. | No applicable VNet flow definition or assignment established. | Manual end-to-end flow tests required; policy and network owners. |
| HSN-REQ-003, GR-002: encrypted paths | No VNet transport check identified. | No VNet transport policy/test identified. | Definition and assignment for actual paths unverified. | VNet alone does not configure TLS; security and policy owners verify dependent services. |
| HSN-REQ-003, GR-003: tag metadata | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified, default Audit. | Partial VNet-only non-empty checks; whitespace, approved values and attribution gaps; [notes](../../../infra/policy-as-code/VNet.md). No test run or revision established here; policy/governance owners. |

Files do not prove equivalent coverage, successful tests, Azure assignment or
enforcement. Other resources and live effects require separate validation.

## Promotion gates and acceptance

These are example gates, not an agreed status model; repository owner to agree
decision rights and evidence.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, traceability, contract and risks ready for review? | Network/architecture owners; review unverified. |
| Architecture approval | Threat model, ADR, security, operations and exceptions accepted? | Architecture, security, engineering and operations; all approvals missing. |
| Deployable | Components, controls, tests, versions and runbooks verified? | Engineering, security and operations; evidence missing. |

Architecture approval, general deployability and environment-specific
deployment authorisation are separate. No live deployment is required merely
to approve architecture; environment connectivity needs separately authorised
verification.

## Validation checklist

- [ ] Confirm requirements, measurable criteria, sources and decision owners.
- [ ] Agree contract, enterprise dependencies and all WAF trade-offs.
- [ ] Review threat model, flow matrix, controls and residual risk.
- [ ] Test the pattern, implementation and controls at a recorded revision.
- [ ] Agree operations, migration, rollback, recovery and offboarding.
- [ ] Obtain separate gate reviews and, if authorised, test permitted and denied paths in Azure.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| HSN-OPEN-001 | HSN-REQ-001–005, HSN-DEC-001 | Ownership, contract, flow requirements and targets not agreed. | Network and repository owners | Review with consumers; dated agreement TBD. | Open |
| HSN-OPEN-002 | HSN-DEC-001–002 | ADR Recommended, not Accepted; no tested revision recorded for the buildable VNet pattern. | Architecture and engineering owners | Review the ADR and record a tested revision; approval TBD. | Open |
| HSN-OPEN-003 | HSN-REQ-002–003, GR-001–003 | Partial controls; no live assignment or integrated flow evidence. | Policy and security owners | Test lifecycle and approved/denied flows after authorisation; evidence TBD. | Open |
| HSN-OPEN-004 | HSN-REQ-004–005 | Recovery, monitoring, capacity and cost ownership unverified. | Operations and FinOps owners | Set targets and exercise restoration; evidence TBD. | Open |
| HSN-OPEN-005 | HSN-SRC-004 | Source opened and checked 2026-12-08; limits and product behaviour unverified. | Evidence verifier/network owner | Check regional limits and behaviour before use; date TBD. | Open |

## Related artefacts and sources

- [Networking domain register](../../capabilities/azure-domain-register.yaml);
  [workload design](hub-spoke-landing-zone.md);
  [private connectivity platform](private-service-connectivity-platform.md).
- [VNet runbook](../../runbooks/virtual-network.md),
  [sample workload design](../../workload-designs/virtual-network-sample.md) and
  [requirement register](../../requirements/vnet.yaml).
- [VNet pattern](../../patterns/networking/virtual-network.md);
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
  covers ingress options, not a hub selection decision; no networking service guide identified.
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md);
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- Microsoft Learn: [hub-spoke topology](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke),
  opened and checked 2026-12-08; behaviour and limits unverified.
