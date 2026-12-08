---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Hybrid connectivity platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Networking; security, management and governance dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; authoring repository review |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for a reusable hybrid connectivity
capability. This design recommends a platform interface between external networks
and Azure consumer networks, not a workload solution or a service commitment.
Business sponsor, actual estate, requirements and accepted enterprise targets
are unverified. No live environment, deployment or testing is documented here.

## Applicability and boundaries

Use when a consumer needs an approved path between Azure and an external
network and the provider and platform teams can operate it. Isolated workloads
without this need may not warrant a shared connection. Application protocols,
external network design, edge ingress and service-specific DNS are dependencies,
not designed here. See [hub-and-spoke](hub-spoke-platform.md),
[private service connectivity and DNS](private-service-connectivity-platform.md)
and [network security and inspection](network-security-inspection-platform.md)
for adjoining boundaries.

Assume the network owner can reserve non-overlapping address space and that
external owners supply routes, approved flows and provider contacts. The
landing-zone, identity, security and monitoring services are operator-provided
dependencies. Overlap, unavailable regions, provider coverage or missing
ownership can block onboarding; the network owner must confirm each. No real
addresses are specified.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended connection requests, route and flow exchange, DNS hand-off and incident escalation; eligibility and interface versions TBD. | Network, consumer and external network owners; agreement unverified. |
| Variants and prerequisites | Candidate VPN, provider connection or combined paths; region, connectivity, address plan, encryption and route policy must be assessed separately. | Network and provider owners; supported variants unverified. |
| Service expectations | Availability, latency, throughput, support hours, RTO, RPO and change notice TBD; no SLO agreed. | Platform and consumer owners unconfirmed. |
| Ownership and boundaries | Platform would operate Azure-side components; external/provider teams own their segments, consumers own workload flows and validation. | Escalation and accountability unverified. |

## Requirements and traceability

These are responses to the programme and repository controls, not
accepted enterprise requirements. Acceptance criteria and a canonical shared
machine-readable traceability model are unverified; repository owner to confirm.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| HYC-SRC-001 | [Programme](../../../TODO.md), hybrid topic | Repository, 2026-12-08; detailed requirements unverified. |
| HYC-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability below. |
| HYC-SRC-003 | [Register](../../capabilities/azure-domain-register.yaml) v1 and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) | ADR Recommended, 2026-12-07; neither confirms hybrid implementation. |
| HYC-SRC-004 | [VPN Gateway overview](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpngateways) | Opened and checked 2026-12-08 for encrypted VPN. |
| HYC-SRC-005 | [ExpressRoute introduction](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-introduction) | Opened and checked 2026-12-08 for private connection via provider. Private connectivity does not establish encryption. |
| HYC-SRC-006 | [ExpressRoute encryption](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption) | Opened and checked 2026-12-08: ExpressRoute traffic is not encrypted by default. |
| HYC-SRC-007 | [Basic public IP upgrade guidance](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-basic-upgrade-guidance) | Opened and checked 2026-12-08 for required VPN Gateway migration. |
| HYC-SRC-008 | [VPN Gateway what's new](https://learn.microsoft.com/en-us/azure/vpn-gateway/whats-new) | Opened and checked 2026-12-08 for retirement dates. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| HYC-REQ-001 | Offer a bounded hybrid interface (HYC-SRC-001, 003). | Eligibility and contract TBD. | HYC-DEC-001; [VNet pattern](../../patterns/networking/virtual-network.md) is a dependency only. | Network owner: verify provider hand-off and connectivity; evidence missing. |
| HYC-REQ-002 | Restrict paths to approved flows (HYC-SRC-002). | GR-001 flow approvals; actual matrix TBD. | HYC-DEC-002; inspection companion. | Network/security: test forward, return, denied and bypass paths; missing. |
| HYC-REQ-003 | Protect transit and operational data (HYC-SRC-002). | GR-002 approved encrypted transport and applicable data protection; baseline and exceptions TBD. | HYC-DEC-003; endpoint and key ownership external. | Security/consumer: verify each segment and endpoint; missing. |
| HYC-REQ-004 | Operate and recover the shared connection (HYC-SRC-001). | SLO, support and recovery criteria TBD. | HYC-DEC-004; operations below. | Operations/provider: failure and restoration exercises missing. |
| HYC-REQ-005 | Manage capacity, cost and allocation (HYC-SRC-001, 002). | Traffic, headroom and budget TBD; GR-003 tags where supported. | HYC-DEC-004; no hybrid pattern identified. | Network/FinOps: measure and reconcile allocation; evidence missing. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- | --- |
| HYC-REQ-001–005, HYC-DEC-001–004 | Design 0.1 | This document; programme and guardrails above; approval record unknown. | Requirements, decisions and lifecycle tables. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended; does not decide hybrid transport. | HYC-DEC-001–002. | Architecture owner; acceptance missing. |
| VNet pattern and component | Pattern 0.1; working revision unknown. | [Pattern](../../patterns/networking/virtual-network.md), buildable; [module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | HYC-REQ-001; no gateway integration. | Repository/engineering owners record tested revision. |
| GR-001–003 | Guardrail files; revision unknown. | Intent is in HYC-SRC-002; [VNet control notes](../../../infra/policy-as-code/VNet.md) are partial and separate. | HYC-REQ-002–003, 005. | Policy owner to record applicable scope and evidence. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** show external network and provider
boundaries, candidate VPN or provider connection, Azure gateway and hub,
consumer spokes, optional separately owned inspection, DNS and management
flows, direction and return paths. Mark every Azure building block recommended,
external dependencies separately owned and all uninspected paths explicit.
Editable source and render are missing.

External clients and services cross an external trust boundary via an agreed
transport into the platform network and onward to authorised consumers; return
traffic needs its own route and control review. Operators use separately scoped
management access; monitoring and DNS are separate flows. Route advertisement,
propagation, filtering, precedence, asymmetric routing and failure modes need
environment-specific design and verification, not inference from connectivity.
VPN encryption and ExpressRoute provider connectivity are distinct capabilities
(HYC-SRC-004–005). ExpressRoute traffic is not encrypted by default
(HYC-SRC-006), so GR-002 needs an explicit encryption design on that path.
The options to assess are IPsec over ExpressRoute private peering and MACsec.
MACsec is available only on ExpressRoute Direct, not on provider circuits
(HYC-SRC-006). Neither option proves endpoint authorisation or end-to-end
encryption. Existing Azure baseline is unknown; the target is only a recommendation.

### VPN Gateway retirements and migrations

- VpnGw1 to VpnGw5 are due for migration and should not be used to create new
  VPN gateways (HYC-SRC-004).
- Microsoft lists legacy SKU retirement in June 2026, non-AZ SKU retirement in
  September 2026, and retirement of the Linux VPN client on 31 August 2026
  (HYC-SRC-008).
- VPN Gateway migration from Basic public IP addresses is required
  (HYC-SRC-007).

**Recommended:** create new VPN gateways with AZ SKUs. Inventory existing
gateways, their SKUs, public IP SKUs and Linux clients, and confirm migration
status and impact before any change.

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| VPN gateway or provider connection | Candidate hybrid transport; HYC-REQ-001, 004–005. | Provider hand-off, selected gateway and regional/SKU support; VPN configuration and compatibility need verification. | Network/provider owners; HYC-SRC-004–005, design unverified. |
| Hub, routes and inspection | Controlled path to consumers; HYC-REQ-001–002. | Approved flows, route exchange and return paths; [hub design](hub-spoke-platform.md) and [inspection design](network-security-inspection-platform.md). | Network/security owners; no path evidence. |
| Encryption and identity | Protect traffic and management; HYC-REQ-003. | Approved encrypted transport, key/certificate lifecycle, scoped access; workload endpoints remain consumer-owned. | Security/identity/consumer owners; GR-002, settings unverified. |
| DNS, telemetry and tags | Resolution, operation and cost attribution; HYC-REQ-001, 004–005. | [DNS design](private-service-connectivity-platform.md), incident destination and GR-003 values. | DNS/operations/governance owners; integration unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, region, quotas and protected state. | Enterprise supplies scope; network team owns shared components. | [Scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only. |
| Identity | Management and emergency access. | Identity team grants scoped access; platform reviews; consumers own workload identity. | Role and access reviews missing. |
| Networking | Provider hand-off, address inventory, routes, DNS and inspection. | Network/provider teams supply paths; consumers approve flows. | Route, DNS, overlap and provider checks missing. |
| Governance | GR-001–003, policy scope and exceptions. | Security/governance review; consumer supplies impact and authorisation. | Coverage and assignment unverified. |
| Monitoring | Connection, routing, capacity and incident signals. | Operations supplies collection and escalation; provider and consumer supply contacts. | Retention, alerts and support agreement missing. |

## Technical design and decisions

All decisions are recommended, with accountable decision-makers unconfirmed.
Review consequential transport, routing and encryption choices for a future
ADR; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is
Recommended, not an accepted hybrid decision.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| HYC-DEC-001 | HYC-REQ-001, 004–005 | Select VPN or provider connection against requirements rather than mandate one; shared transport reduces duplication but couples consumers. | Recommended; HYC-SRC-004–005; capacity and availability unverified. | Network/architecture. |
| HYC-DEC-002 | HYC-REQ-001–002 | Explicit route and flow policy, including return and alternate paths; control increases coordination and complexity. | Recommended; GR-001. | Network/security. |
| HYC-DEC-003 | HYC-REQ-003 | Verify encryption separately on every relevant segment and endpoint; private provider connectivity alone is not encryption. Additional encryption adds key management and possible overhead. | Recommended; GR-002, HYC-SRC-004–005. | Security/consumer. |
| HYC-DEC-004 | HYC-REQ-004–005 | Assess independent failure domains, provider support, capacity and shared charges before choosing redundancy. | Recommended; targets and evidence missing. | Operations/network/FinOps. |

Exceptions need scope, risk, compensating controls, accountable approver,
review or expiry and evidence; none is approved here.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Encrypted VPN | HYC-REQ-001, 003; HYC-DEC-001, 003 | Encrypted tunnel suits connectivity and performance needs. | Key lifecycle and path capacity need verification; HYC-SRC-004. |
| ExpressRoute provider connection | HYC-REQ-001, 003–005; HYC-DEC-001, 003–004 | Provider connectivity suits agreed coverage and traffic needs. | Provider dependency and cost; not encrypted by default, so design and verify encryption separately (IPsec over private peering; MACsec on ExpressRoute Direct only); HYC-SRC-005–006. |
| Combined paths | HYC-REQ-004–005; HYC-DEC-004 | Recovery needs justify additional paths. | Added cost and route/failover complexity; independence and failover behaviour unverified. |
| No shared hybrid path | HYC-REQ-001; HYC-DEC-001 | No approved external connectivity need. | Avoids shared dependency; consumers cannot assume hybrid access. |

## Security and threat model

Assets include traffic, routes, credentials, connection configuration and
telemetry. Boundaries include external network/provider, Azure hub/consumer,
management and resolver paths. No formal threat model or risk acceptance was
identified; security owner to lead one.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| HYC-THR-001: route leak or bypass exposes a consumer | HYC-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) | Network/security review route exchange, segmentation and inspection coverage. | Allowed, denied, alternate and return path tests missing. | External network risk; owner and acceptance unverified. |
| HYC-THR-002: traffic disclosure or compromised management | HYC-REQ-003; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Security/identity owners verify encrypted segments, scoped access and key lifecycle. | Protocol, access and rotation tests missing. | Endpoint and provider risk; acceptance unverified. |
| HYC-THR-003: provider or shared gateway failure | HYC-REQ-004–005 | Network/operations map dependencies and recovery. | Provider failover and restoration exercises missing. | Common failure risk; owner and acceptance unverified. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| HYC-REQ-001–003 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. | One VNet and its listed subnets only; no hybrid path. | Reserve addresses and separately design gateways, routes and rules. |
| HYC-REQ-001, 004–005 | No hybrid gateway, provider or failover pattern identified. | Platform owns end-to-end integration. | Engineering/network owners define component, variants, tests and operational contract. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. Sources support only the
claims recorded above; recommendations are local.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | HYC-REQ-004, HYC-DEC-004. | Redundancy adds cost; independent failure domains and recovery unverified. | HYC-SRC-004–005; specific failover behaviour unverified. |
| Security | HYC-REQ-002–003, HYC-DEC-002–003; GR-001/002. | Encryption and inspection increase operational burden; test all segments. | HYC-SRC-004–005. |
| Cost Optimization | HYC-REQ-005, HYC-DEC-004; GR-003. | Provider and shared charges require allocation; pricing unknown. | Service pricing unverified. |
| Operational Excellence | HYC-REQ-004, HYC-DEC-004. | Multi-party escalation, change and runbooks not agreed. | HYC-SRC-004–005 for transport context. |
| Performance Efficiency | HYC-REQ-005, HYC-DEC-001. | Encryption and inspection may add latency; measure representative traffic. | SKU limits and region support unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review address, flow, route, encryption and capacity requests. | External/provider and consumer owners supply contacts, approved needs and representative test points. | Contract and onboarding runbook missing. |
| Operations | Monitor connection, routes and capacity; coordinate incidents and recovery. | Provider handles its segment; consumers validate workload recovery. | Alerts, support hours and exercises missing. |
| Change and transition | Assess affected routes, versions, interfaces and controls; stage changes and set rollback triggers. | Provider and consumers test and approve dependencies. | Migration and rollback feasibility unverified; stop and escalate if unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Risk owner accepts exceptions; consumers migrate. | Approval, notice and support period missing. |
| Offboarding | Remove authorised routes, access and connection; handle records and state under retention rules. | Consumer/provider confirm dependencies removed. | Disposal and handover evidence missing. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root or Terragrunt entrypoint | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| HYC-REQ-001, 005 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md); no Terragrunt unit identified. | Existing resource group, approved address allocation and tags; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; tested revision unknown. | Source exists; no tests run here; engineering owner. |
| HYC-REQ-001–005 | Hybrid gateway, routes and integrated monitoring components not established. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md), not deployable. | Approved scope, provider hand-off and protected backend; state owner, locking, backup and recovery TBD. | No integration deployment or evidence; engineering/operations owners. |

Cross-domain composition belongs only in the reference landing zone; modules
remain flat without sibling calls. Avoid local-state fallback or duplicate
resource ownership. Coordinate implementation with the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| HYC-REQ-002, GR-001: controlled paths | No hybrid flow check identified. | No hybrid flow rule/test identified. | Applicable definition and assignment unverified. | Manual path verification needed; network/policy owners. |
| HYC-REQ-003, GR-002: encryption | No hybrid transport check identified. | No hybrid transport rule/test identified. | Applicable definition and assignment unverified. | Verify actual segments and endpoints; security/policy owners. |
| HYC-REQ-005, GR-003: tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [Rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified. | VNet-only partial checks; [notes](../../../infra/policy-as-code/VNet.md); gateway/provider coverage missing. Policy/governance owners. |

File existence is not proof of equivalent coverage, successful tests, Azure
assignment or enforcement. Command, result, date and revision are missing.

## Promotion gates and acceptance

Gates and decision rights are recommended, subject to repository owner agreement.
Independent reviews are separate; no acceptance is recorded.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source, requirements, contract and open risks ready for review? | Network architect and repository owner; unverified. |
| Architecture approval | Threat model, alternatives, exceptions and ownership reviewed independently? | Architecture, security, engineering and operations reviewers; each acceptance missing. |
| Deployable | Component, root, tests, lifecycle controls and runbooks evidenced at a named revision? | Engineering, security and operations reviewers; each acceptance missing. |
| Environment verification | Separately authorised checks of provider, paths, encryption and operations in the intended environment. | Environment owner and operators; authorisation and evidence missing. Not a prerequisite for general architecture approval. |

## Validation checklist

- [ ] Confirm requirements, owners, service contract, targets and source of truth.
- [ ] Review paths, encryption, threat model, exceptions and all five pillars.
- [ ] Verify implementation, controls, versioned tests and operational lifecycle.
- [ ] Obtain separate reviewer decisions and any environment authorisation.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| HYC-OPEN-001 | HYC-REQ-001, 004–005 | Contract, provider, region, targets and accountable owners unknown. | Network/repository owners | Agree requirements and decision rights; dated agreement missing. | Open |
| HYC-OPEN-002 | HYC-DEC-002–003, GR-001–002 | Routes, encryption boundaries, threat model and residual risk unverified. | Network/security owners | Review each path; request `evidence-verifier` for uncertain product behaviour and retain assessment. | Open |
| HYC-OPEN-003 | HYC-REQ-001–005, GR-001–003 | Hybrid patterns, implementation, lifecycle controls and tests missing. | Engineering/policy owners via repository owner | Define contracts and record versioned results and coverage. | Open |
| HYC-OPEN-004 | HYC-DEC-004 | Operations, recovery, cost allocation and independent reviews missing. | Operations/FinOps/architecture owners | Agree runbooks, evidence and promotion gates. | Open |

## Related artefacts and sources

- [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md);
  [networking patterns](../../patterns/networking/README.md);
  [ADR catalogue](../../adrs/README.md). Hybrid-specific service guide and
  pattern are gaps.
- [Older workload design](hub-spoke-landing-zone.md) is not this platform
  design. Related platform designs are linked under boundaries.
- Microsoft Learn: HYC-SRC-004–008 above; [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
  linked for context. Opened and checked 2026-12-08; behaviour and limits
  unverified.
