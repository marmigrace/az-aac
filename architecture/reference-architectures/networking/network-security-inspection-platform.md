---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Network security and inspection platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Networking; security, management and governance dependencies |
| Owner | Network security platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; authoring repository review |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for a reusable network security and
inspection capability. This design recommends an interface for controlled network
paths, policy and operational evidence across platform and consumer trust
boundaries. It is not a workload security design. Business sponsor, actual
estate, requirements and accepted enterprise targets are unverified. No live
environment, deployment or testing is documented here.

## Applicability and boundaries

Use for traffic crossing boundaries where approved flows require network
controls or inspection. A local rule or direct path may be appropriate where
central inspection is not required and the owner agrees. This does not
select an ingress product, design application-layer authorisation, replace
endpoint security or promise inspection of encrypted payloads. Application,
identity and data protection remain with their owners. See
[hub-and-spoke](hub-spoke-platform.md), [private service connectivity and DNS](private-service-connectivity-platform.md)
and [hybrid connectivity](hybrid-connectivity-platform.md) for adjoining designs.

Assume a network owner can supply a flow inventory, effective routes and
return paths; security can define inspection scope and an operations team can
manage policy and alerts. Missing flows, incompatible routing, SKU features
or unassigned ownership block design acceptance. No real addresses are used.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended flow onboarding, policy request, inspection-path and incident interfaces; eligibility and versions TBD. | Network/security and consumer owners; agreement unverified. |
| Variants and prerequisites | Central or distributed controls, and direct paths where justified; approved flow matrix, route design and feature compatibility required. | Network/security owners; supported variants unverified. |
| Service expectations | Availability, throughput, latency, logging, support hours and recovery targets TBD; no SLO agreed. | Platform and consumer owners unconfirmed. |
| Ownership and boundaries | Platform would operate shared policy and inspection; consumer owns workload controls and service authorisation; security owns risk review. | Responsibility split and escalation unverified. |

## Requirements and traceability

These are responses to programme and repository controls, not accepted
enterprise requirements. Acceptance criteria and the canonical shared
machine-readable traceability model are unverified; repository owner to confirm.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| NSI-SRC-001 | [Programme](../../../TODO.md), network security and inspection topic | Repository, 2026-12-08; detailed requirements unverified. |
| NSI-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability below. |
| NSI-SRC-003 | [Register](../../capabilities/azure-domain-register.yaml) v1 and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) | ADR Recommended, 2026-12-07; no inspection product selected. |
| NSI-SRC-004 | [Azure Firewall overview](https://learn.microsoft.com/en-us/azure/firewall/overview) | Opened and checked 2026-12-08 for stateful firewall and SKUs. SKU-specific capabilities and coverage are not established here. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| NSI-REQ-001 | Provide an inspection and policy interface for agreed paths (NSI-SRC-001, 003). | Eligibility, inspection scope and contract TBD. | NSI-DEC-001; [VNet pattern](../../patterns/networking/virtual-network.md) is a dependency only. | Network/security: validate path inventory and inspection visibility; missing. |
| NSI-REQ-002 | Limit ingress, egress and inter-segment flows (NSI-SRC-002). | GR-001 approved flows and exceptions; actual matrix TBD. | NSI-DEC-002; routing and rules. | Network/security: test permitted, denied, bypass and return paths; missing. |
| NSI-REQ-003 | Protect transport, management and retained data (NSI-SRC-002). | GR-002 approved transport and data protection; TLS baseline and exceptions TBD. | NSI-DEC-003; endpoint and identity dependencies. | Security/consumer: test endpoints, access and telemetry protection; missing. |
| NSI-REQ-004 | Operate and recover inspection safely (NSI-SRC-001). | SLO, support, retention and recovery targets TBD. | NSI-DEC-004; operating model. | Operations: failure, alert and restoration exercises missing. |
| NSI-REQ-005 | Manage capacity, cost and attribution (NSI-SRC-001–002). | Traffic, headroom and budget TBD; GR-003 tags where supported. | NSI-DEC-004; no inspection pattern identified. | Network/FinOps: measure and reconcile allocation; evidence missing. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- | --- |
| NSI-REQ-001–005, NSI-DEC-001–004 | Design 0.1 | This document; programme and guardrails above; approval record unknown. | Requirements, decisions and lifecycle tables. | Network security owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended; does not select a firewall. | NSI-DEC-001–002. | Architecture owner; acceptance missing. |
| VNet pattern and component | Pattern 0.1; working revision unknown. | [Pattern](../../patterns/networking/virtual-network.md), buildable; [module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | NSI-REQ-001; no inspection integration. | Repository/engineering owners record tested revision. |
| GR-001–003 | Guardrail files; revision unknown. | Intent is in NSI-SRC-002; [VNet control notes](../../../infra/policy-as-code/VNet.md) are partial and separate. | NSI-REQ-002–003, 005. | Policy owner to record applicable scope and evidence. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** show external, hybrid and consumer
boundaries, shared hub, optional inspection service, separately controlled
spokes, DNS, management and telemetry. Label inbound, outbound,
inter-segment, private-service and return flows; distinguish recommended
inspection paths, direct paths, external dependencies and trust transitions.
Do not imply all traffic crosses the firewall. Editable source and render are
missing.

Consumers submit source, destination, protocol, direction, sensitivity,
expected volume and required inspection for each flow. Network and security
owners design both directions, including route selection, rule order,
alternate paths and failure behaviour. For inbound, outbound, spoke-to-spoke,
hybrid and private-service paths, independently establish whether inspection
is required and actually traversed. A firewall's presence does not establish
coverage. Operators manage policy through scoped control-plane access;
telemetry follows its own protected path. Existing Azure baseline is unknown;
the target is only a recommendation.

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Inspection service | Candidate stateful filtering; NSI-REQ-001–002, 004–005. | Azure Firewall is a candidate with SKUs (NSI-SRC-004); actual feature, region and capacity selection unverified. | Network/security owners; no deployment. |
| Routes and segment rules | Direct approved paths to required controls; NSI-REQ-001–002. | Flow matrix, effective forward/return routes, rule and exception ownership. | Network/consumer owners; no path evidence. |
| Encryption and identity | Protect paths, management and retained data; NSI-REQ-003. | GR-002; TLS inspection, if recommended, needs separate security, privacy, certificate and compatibility decisions. | Security/identity/consumer owners; settings unverified. |
| Telemetry and tags | Detect changes, support incidents and attribution; NSI-REQ-004–005. | Protected logging, retention, alert routing and GR-003 values. | Operations/governance owners; integration unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, quotas and protected state. | Enterprise supplies scope; platform manages shared controls. | [Scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only. |
| Identity | Management and emergency access. | Identity team supplies scoped roles; platform reviews; consumer owns workload identity. | Assignments and access tests missing. |
| Networking | Route, DNS, hybrid, egress and private-service paths. | Network supplies path inventory; consumers approve flows and validate clients. | Effective routes and bypass evidence missing. |
| Governance | GR-001–003, policy scopes and exceptions. | Governance/security review controls; consumers document impact. | Coverage and assignment unverified. |
| Monitoring | Inspection logs, alerts, retention and incidents. | Operations supplies collection and escalation; security and consumers triage. | Telemetry, privacy and support agreement missing. |

## Network security groups

A [network security group (NSG)](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
filters inbound and outbound traffic for Azure resources in virtual networks.
It is the distributed segment control to consider alongside, or instead of,
central inspection (NSI-DEC-002). Microsoft's overview states:

- Rules have priorities from 100 to 4096. Lower numbers are processed first,
  and processing stops at the first match.
- NSGs are stateful. Rule changes affect new connections only.
- Default rules allow traffic within the virtual network, inbound from the
  Azure load balancer and outbound to the internet, then deny the rest. You
  cannot remove them, but higher-priority rules can override them.
- Service tags and application security groups reduce explicit address lists.
- Azure Virtual Network Manager security admin rules are evaluated before NSG
  rules. An "Always allow" admin rule sends traffic straight to the resource,
  bypassing conflicting NSG rules, including denies. Include admin rules in
  every flow review.
- NSG flow logs retire on 30 September 2027. New NSG flow logs can no longer be
  created, and after retirement Azure deletes existing NSG flow log resources.
  Use virtual network flow logs
  (see [Network Watcher](../management/network-watcher-platform.md)).

Recommended: define rules from the approved flow matrix, deny what is not
required, name an owner for each NSG and exception, and check service port
requirements before applying an NSG to a service subnet. An NSG is not payload
inspection. Effective rules and enforcement here are unverified.

## Technical design and decisions

All decisions are recommended, with accountable decision-makers unconfirmed.
Review consequential placement, inspection and failure-mode choices for a
future ADR; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md)
is Recommended, not an accepted inspection decision.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NSI-DEC-001 | NSI-REQ-001, 004–005 | Consider a shared stateful firewall where required paths can be routed through it; central policy reduces duplication but concentrates failure and capacity. | Recommended; NSI-SRC-004; selection and coverage unverified. | Network/security. |
| NSI-DEC-002 | NSI-REQ-001–002 | Classify every flow and explicitly design routing, rules, return and bypass handling. | Recommended; GR-001; actual paths unverified. | Network/security. |
| NSI-DEC-003 | NSI-REQ-003 | Require approved transport and separately decide whether any decryption is justified; encryption protects content but may limit payload inspection. | Recommended; GR-002; feature and privacy evidence missing. | Security/privacy/consumer. |
| NSI-DEC-004 | NSI-REQ-004–005 | Establish monitoring, failure behaviour, capacity and shared-cost allocation before service adoption. | Recommended; targets and evidence missing. | Operations/network/FinOps. |

Exceptions need scope, risk, compensating controls, accountable approver,
review or expiry and evidence; none is approved here.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Shared stateful firewall | NSI-REQ-001–002, 004–005; NSI-DEC-001–002 | Shared inspection is required and supported routes exist. | Central policy and telemetry; shared failure, latency and route complexity. Candidate Azure Firewall behaviour limited to NSI-SRC-004. |
| Distributed segment controls | NSI-REQ-001–002; NSI-DEC-002 | Local isolation or ownership better fits the flow. | Less central dependency but more policy coordination and drift risk. |
| Direct path with exception | NSI-REQ-002; NSI-DEC-002 | Central inspection not required or justified exception approved. | Reduced inspection visibility; retain required controls and approval. |
| Decryption for selected flows | NSI-REQ-003; NSI-DEC-003 | Security and privacy owners approve a supported, necessary use. | Certificate lifecycle, confidentiality and compatibility impact; feature support unverified. |

## Security and threat model

Assets include traffic, rule and route configuration, credentials and logs.
Boundaries include external/hybrid-to-hub, hub-to-spoke, spoke-to-spoke,
private-service, management and telemetry flows. No formal threat model or
risk acceptance was identified; security owner to lead one.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| NSI-THR-001: bypass or asymmetric route evades inspection | NSI-REQ-001–002; [GR-001](../../guardrails/GR-001-network-isolation.md) | Network/security map forward, return and alternative paths and validate effective rules. | Allowed, denied and bypass tests missing. | Unseen paths remain possible; owner and acceptance unverified. |
| NSI-THR-002: excessive rule or privileged change enables lateral access | NSI-REQ-002–003; GR-001, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Security/identity review least-privilege access, rule changes and logging. | Negative rule, access and drift tests missing. | Compromise and unlogged change risk; acceptance unverified. |
| NSI-THR-003: inspection outage or saturation disrupts consumers | NSI-REQ-004–005 | Operations/network assess dependencies, failure behaviour, capacity and recovery. | Load and restoration exercises missing. | Fail-open/closed behaviour not assumed; risk owner and acceptance unverified. |
| NSI-THR-004: sensitive payload or logs exposed | NSI-REQ-003–004; GR-002 | Security/privacy owners review decryption, log minimisation, access and retention. | Transport, access and retention tests missing. | Privacy and visibility trade-off; acceptance unverified. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| NSI-REQ-001–002 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. | One VNet and its listed subnets only; creates no rules, routes or inspection. | Address capacity, supplied security groups and external controls. |
| NSI-REQ-001–005 | No firewall, route integration or inspection pattern identified; [security patterns](../../patterns/security/README.md) have none deployable. | Platform owns path and operating integration. | Engineering/security owners define component, variants, tests and lifecycle. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. NSI-SRC-004 supports the
limited product claims above; the following choices are local recommendations.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | NSI-REQ-004, NSI-DEC-004. | Shared failure domain; failover and recovery unverified. | NSI-SRC-004; specific resilience behaviour unverified. |
| Security | NSI-REQ-002–003, NSI-DEC-002–003; GR-001/002. | Inspect required paths without assuming decryption or universal coverage. | NSI-SRC-004; feature scope unverified. |
| Cost Optimization | NSI-REQ-005, NSI-DEC-004; GR-003. | SKU, traffic, logging and shared charges require measurement and allocation. | Pricing unverified. |
| Operational Excellence | NSI-REQ-004, NSI-DEC-004. | Rule review, alert triage and ownership require sustained operation. | NSI-SRC-004 for service context; runbooks missing. |
| Performance Efficiency | NSI-REQ-005, NSI-DEC-001. | Inspection may add latency and bottlenecks; benchmark actual flows. | SKU limits and region support unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review flow, route, policy, telemetry and capacity requests. | Consumer supplies approved needs and representative test points; security assesses risk. | Contract and onboarding runbook missing. |
| Operations | Monitor path health, rules, alerts and capacity; coordinate incidents and recovery. | Consumers report impact; security triages and approves policy. | Alerts, support hours and recovery exercises missing. |
| Change and transition | Assess affected flows, policy versions, interfaces and dependencies; stage changes and set rollback triggers. | Consumers test permitted and denied paths; security reviews. | Compatibility, migration and rollback feasibility unverified; stop and escalate if unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Risk owner accepts exceptions; consumers migrate. | Approval, notice and support period missing. |
| Offboarding | Remove authorised rules, routes and access; handle logs and state under retention rules. | Consumer confirms dependencies removed; security reviews retained evidence. | Disposal and handover evidence missing. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root or Terragrunt entrypoint | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| NSI-REQ-001, 005 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md); no Terragrunt unit identified. | Existing resource group, approved address allocation and tags; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; tested revision unknown. | Source exists; no tests run here; engineering owner. |
| NSI-REQ-001–005 | Firewall, route, policy and telemetry integration components not established. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md), not deployable. | Approved scope, flow matrix and protected backend; state owner, locking, backup and recovery TBD. | No integration deployment or evidence; engineering/operations owners. |

Cross-domain composition belongs only in the reference landing zone; modules
remain flat without sibling calls. Avoid local-state fallback or duplicate
resource ownership. Coordinate implementation with the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| NSI-REQ-002, GR-001: controlled paths | No inspection-path check identified. | No inspection-path rule/test identified. | Applicable definition and assignment unverified. | Manual end-to-end path verification needed; network/policy owners. |
| NSI-REQ-003, GR-002: encryption | No inspection-path transport check identified. | No inspection-path transport rule/test identified. | Applicable definition and assignment unverified. | Verify actual endpoints and retained data; security/policy owners. |
| NSI-REQ-005, GR-003: tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified. | VNet-only partial checks; [notes](../../../infra/policy-as-code/VNet.md); inspection-resource coverage missing. Policy/governance owners. |

File existence is not proof of equivalent coverage, successful tests, Azure
assignment or enforcement. Command, result, date and revision are missing.

## Promotion gates and acceptance

Gates and decision rights are recommended, subject to repository owner agreement.
Independent reviews are separate; no acceptance is recorded.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source, requirements, contract and open risks ready for review? | Network security architect and repository owner; unverified. |
| Architecture approval | Threat model, alternatives, exceptions and ownership reviewed independently? | Architecture, security, engineering and operations reviewers; each acceptance missing. |
| Deployable | Component, root, tests, lifecycle controls and runbooks evidenced at a named revision? | Engineering, security and operations reviewers; each acceptance missing. |
| Environment verification | Separately authorised checks of effective routes, bypass, inspection and operations in the intended environment. | Environment owner and operators; authorisation and evidence missing. Not a prerequisite for general architecture approval. |

## Validation checklist

- [ ] Confirm requirements, owners, service contract, targets and source of truth.
- [ ] Review all paths, encryption, threat model, exceptions and five pillars.
- [ ] Verify implementation, controls, versioned tests and operational lifecycle.
- [ ] Obtain separate reviewer decisions and any environment authorisation.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| NSI-OPEN-001 | NSI-REQ-001, 004–005 | Contract, inspection scope, targets and accountable owners unknown. | Network/security/repository owners | Agree requirements and decision rights; dated agreement missing. | Open |
| NSI-OPEN-002 | NSI-DEC-001–003, GR-001–002 | Paths, product features, decryption, threat model and residual risk unverified. | Network/security/privacy owners | Review each path; request `evidence-verifier` for uncertain product behaviour and retain assessment. | Open |
| NSI-OPEN-003 | NSI-REQ-001–005, GR-001–003 | Inspection patterns, implementation, lifecycle controls and tests missing. | Engineering/policy owners via repository owner | Define contracts and record versioned results and coverage. | Open |
| NSI-OPEN-004 | NSI-DEC-004 | Operations, recovery, cost allocation and independent reviews missing. | Operations/FinOps/architecture owners | Agree runbooks, evidence and promotion gates. | Open |

## Related artefacts and sources

- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md);
  [networking patterns](../../patterns/networking/README.md);
  [ADR catalogue](../../adrs/README.md). Inspection-specific service guide
  and pattern are gaps.
- [Older workload design](hub-spoke-landing-zone.md) is not this platform
  design. Related platform designs are linked under boundaries.
- Microsoft Learn: NSI-SRC-004 above; [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
  linked for context. Opened and checked 2026-12-08; behaviour and limits
  unverified.
