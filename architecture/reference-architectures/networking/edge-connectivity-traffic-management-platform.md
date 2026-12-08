---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Edge connectivity and traffic management platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Networking; security, management and governance dependencies |
| Owner | Network platform owner recommended; accountability unverified |
| Last reviewed | 2026-12-08; authoring review |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for a reusable edge connectivity and
traffic-management platform. This design recommends a shared interface for
eligible consumers to expose and manage traffic across an edge-to-origin
boundary. Its intended outcome is a controlled, observable service; actual
business outcomes, estate, sponsor, service targets and approval are
unverified. This is not an application, API or workload design.

## Applicability and boundaries

Consider this platform for globally distributed HTTP traffic. Other protocols,
regional-only traffic and other global routing approaches require separate
assessment. Origin applications, application authorisation, data and
workload-specific routing remain with consumers; DNS delegation, certificates,
origin connectivity, identity, security, monitoring and incident management
are shared dependencies. A public edge does not imply that origins must be
public or that private origins are supported for a particular choice.

Assume consumers can nominate traffic, origin owners and an approved exposure
and data classification. The network owner must confirm these inputs,
available capacity, regional and feature support, origin access and the
operating model before onboarding. Current baseline and target configuration
are unknown; all components below are recommended, not evidence of deployment.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request an HTTP edge endpoint, domain, traffic and origin configuration, changes and incident support. API versions, ownership and supported clients are TBD. | Network platform and consumers; agreement missing. |
| Variants and prerequisites | Global HTTP candidate; regional or non-HTTP alternatives assessed separately. Consumer supplies domains, origin ownership, flow and protection needs, volume and health expectations. | Network, DNS and security owners; support matrix unverified. |
| Service expectations | Availability, latency, throughput, support hours, RTO/RPO and change lead time are TBD. No SLO agreed. | Platform and consumer owners; acceptance missing. |
| Ownership and boundaries | Platform recommends to operate shared edge configuration and telemetry; consumer owns origin health, application controls and tests; DNS, identity, security and provider duties require agreement. | Roles and escalation unverified. |

## Requirements and traceability

The programme names a capability, not detailed enterprise requirements. The
following are recommended design requirements, except the repository guardrail
intent within its stated scope. Acceptance criteria and approvals are missing.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| EDGE-SRC-001 | [Programme](../../../TODO.md) and [domain register](../../capabilities/azure-domain-register.yaml) v1. | Repository reviewed 2026-12-08; detailed requirements and estate unverified. |
| EDGE-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository guardrail intent; revision unrecorded. |
| EDGE-SRC-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), dated 2026-12-07; [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md). | ADR Recommended; guide explicitly excludes global balancing pending architecture review. |
| EDGE-SRC-004 | [Azure Front Door overview](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview). | Opened and checked 2026-12-08 for global edge HTTP traffic. No tier, region, origin-network or specific security capability is established by this design. |

| Requirement ID | Requirement and source | Target or acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| EDGE-REQ-001 | Offer a controlled edge interface for eligible traffic (EDGE-SRC-001, 004). | Eligible traffic, API version and onboarding criteria TBD. | EDGE-DEC-001; no edge pattern. | Network/consumer review and request tests; missing. |
| EDGE-REQ-002 | Limit approved edge-to-origin and management paths (EDGE-SRC-002). | GR-001 flow and exception intent; actual paths TBD. | EDGE-DEC-002; VNet dependency only. | Network/security test permitted, denied and bypass paths; missing. |
| EDGE-REQ-003 | Protect transport and retained data (EDGE-SRC-002). | GR-002 approved baseline and exceptions; exact endpoints and criteria TBD. | EDGE-DEC-002; certificates and protected telemetry. | Security/consumer verify each path, encryption and renewal; missing. |
| EDGE-REQ-004 | Operate, observe and recover the shared interface (EDGE-SRC-001). | SLO, support, retention, recovery and health criteria TBD. | EDGE-DEC-003; no operations pattern. | Operations/consumer exercise failure and recovery; missing. |
| EDGE-REQ-005 | Plan traffic capacity, performance and attributable cost (EDGE-SRC-001–002). | Traffic profile, latency and budget TBD; GR-003 tags where supported. | EDGE-DEC-003; no edge component. | Network/FinOps benchmark and reconcile; missing. |

| Artefact or record | Version and source of truth | Related IDs | Owner and verification |
| --- | --- | --- | --- |
| EDGE-REQ-001–005, EDGE-DEC-001–003 | This document v0.1; recommended local traceability. Shared machine-readable model and tested revision unverified. | EDGE-SRC-001–004; tables below. | Repository/network owners confirm provenance and acceptance. |
| ADR-0001 | EDGE-SRC-003; Recommended, not an edge decision. | EDGE-DEC-002; private access conditional on support. | Architecture/network owners; acceptance missing. |
| GR-001–003 | EDGE-SRC-002; revision unrecorded. | EDGE-REQ-002–003, 005; lifecycle table below. | Security/policy owners; actual scope and enforcement missing. |
| VNet pattern and implementation | [Pattern](../../patterns/networking/virtual-network.md) v0.1, buildable; [module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [single-service root](../../../infra/terraform/examples/virtual-network/README.md) exist. | EDGE-REQ-002 dependency only, not edge implementation. | Engineering/repository owners record tested revision. |
| Edge pattern, deployment and evidence | None identified; source of truth, versions and evidence unverified. | EDGE-REQ-001–005. | Engineering and network owners to establish. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical context and trust-boundary
view for platform architects. Show external clients and DNS, recommended global
HTTP edge, optional separately assessed regional ingress, consumer-owned
origins, identity/control plane, certificate dependency and monitoring.
Label request and response directions, transport, ownership and external
dependencies; distinguish recommended elements and unknown origin paths from
implemented ones. No editable source or render exists; visual review pending.

Clients resolve an agreed name and send HTTP traffic to the recommended edge.
The edge forwards eligible requests to consumer-owned origins through a path
that must be selected and verified; responses return to clients. Operators
submit and approve configuration through a separately authorised management
boundary. Health, security and access signals are recommended to flow to
monitoring and incident responders. DNS and certificate changes cross
independently owned boundaries. Actual DNS, origin isolation, paths and
failover behaviour remain unverified.

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| Global HTTP edge | Candidate for EDGE-REQ-001, 004–005. | Azure Front Door is a community starting point for global HTTP traffic (EDGE-SRC-004), not a universal or Microsoft-mandated selection. Verify current SKU, feature, region and limits. | Network owner; no deployment. |
| DNS, domains and certificates | Consumer-facing names and protected transport; EDGE-REQ-001, 003–004. | Domain authority, certificate issuance, renewal and approved TLS baseline; behaviour and versions TBD. | DNS/security/consumer owners; tests missing. |
| Origin and network boundary | Approved paths and origin health; EDGE-REQ-002–004. | Origin protocol, reachability, authentication and bypass controls require explicit design. [Inspection design](network-security-inspection-platform.md) and [private connectivity design](private-service-connectivity-platform.md) are dependencies, not proof of support. | Network/consumer/security; path evidence missing. |
| Control and telemetry | Configuration, access, health, alerts and attribution; EDGE-REQ-002–005. | Identity, monitoring, retention and GR-003 tag support to verify. | Operations/governance; integrations unverified. |

### Enterprise integration

| Area | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, scope, quota and shared dependencies. | Enterprise provides scope; network platform manages the edge. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only. |
| Identity | Management and emergency access. | Identity owner supplies grants; platform reviews; consumers own origin access. | Access matrix and tests missing. |
| Networking | DNS delegation, approved ingress, origin paths and return flows. | Network/DNS teams and consumer agree paths and validate reachability. | Public exposure, private support and bypass tests missing. |
| Governance | GR-001–003, exceptions and tag allocation. | Security and governance review; consumers document exposure and data. | Scope, exceptions and assignment unverified. |
| Monitoring | Health, configuration changes, security events and incident routing. | Monitoring provides collection; platform and consumers triage. | Coverage, retention and support agreements missing. |

## Technical design and decisions

All decisions are recommendations; decision-makers and any consequential ADR are
unconfirmed. The [ADR catalogue](../../adrs/README.md) includes candidates but
does not decide this service. Confirm the choice with the owner before
committing consumers. Exceptions require scope, rationale, risk,
compensating controls, accountable approval and review or expiry; none is
approved here.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| EDGE-DEC-001 | EDGE-REQ-001, 004–005 | Start global HTTP assessment with Azure Front Door, supported at this broad level by EDGE-SRC-004; compare alternatives against protocol, locality and operations. Shared edge simplifies a common interface but concentrates dependency. | Recommended; no SKU or service selection accepted. | Network architect. |
| EDGE-DEC-002 | EDGE-REQ-002–003 | Define each edge, origin and management trust boundary; protect transport and control origin bypass, with approved exceptions. Private access is conditional on verified compatibility. | Recommended; GR-001/002 and Recommended ADR-0001; implementation missing. | Network/security/consumer owners. |
| EDGE-DEC-003 | EDGE-REQ-004–005 | Agree health, recovery, telemetry, capacity and cost ownership before onboarding. More shared operations and monitoring increase cost and coordination. | Recommended; targets and evidence missing. | Operations/network/FinOps. |

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Global HTTP edge candidate | EDGE-REQ-001, 004–005; EDGE-DEC-001 | Global HTTP use; shared control and failure domain. Product features, limits and pricing need verification. |
| Regional application ingress | EDGE-REQ-001–002; EDGE-DEC-001–002 | Region-local needs may not justify global edge; assess origin exposure and operating duplication separately. Product capabilities unverified. |
| DNS-based or other global traffic approach | EDGE-REQ-001, 004; EDGE-DEC-001 | Assess where protocol, routing or client behaviour differs; DNS caching, failure semantics and feature support require primary-source and empirical verification. |
| Non-HTTP connectivity | EDGE-REQ-001; EDGE-DEC-001 | Separate architecture review and product selection; do not assume Front Door supports the required traffic. |

## Security and threat model

Assets include domains, certificates, configuration, traffic, origin services
and telemetry. Trust boundaries are client-to-edge, edge-to-origin, operator
control plane and telemetry destination. Security must produce a formal
threat model; the following are recommendations, not accepted residual risks.

| Threat / risk ID | Requirements and controls | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| EDGE-THR-001: direct origin bypass or unauthorised traffic | EDGE-REQ-002; GR-001. | Network/consumer restrict and document paths and validate independently. | Allowed, denied and bypass tests missing. | Exposure and service support unknown; risk owner and acceptance unverified. |
| EDGE-THR-002: certificate, domain or privileged configuration compromise | EDGE-REQ-002–003; GR-001/002. | Security/DNS owners review access, renewal and change alerts. | Domain, access and renewal tests missing. | Misissuance or privileged compromise remains; acceptance unverified. |
| EDGE-THR-003: outage, overload or lost telemetry | EDGE-REQ-004–005. | Operations/consumer agree health, capacity, incident routing and recovery. | Load, failure and alert exercises missing. | Shared dependency and detection gaps remain; acceptance unverified. |
| EDGE-THR-004: sensitive traffic or logs exposed | EDGE-REQ-003–004; GR-002. | Security/consumer protect transport and stored records; minimise and restrict logs. | Endpoint, access and retention tests missing. | Data exposure remains; privacy/risk owner and acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| EDGE-REQ-001, 003–005 | No edge, certificate or traffic-management golden pattern identified. | Platform owns cross-component contract. | Network/engineering owners define variants, controls and tests. |
| EDGE-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md) is buildable. | Potential network dependency only, not an edge, route, origin isolation or DNS solution. | Origin topology and actual controls unverified. |

## Well-Architected Framework and evidence

Platform lens only, not certification. EDGE-SRC-004 supports the limited
global HTTP claim; product-specific resilience, security, cost and scale
behaviour require further verification.

| Pillar | Requirement and decision IDs and evidence | Trade-off or gap | Guidance |
| --- | --- | --- | --- |
| Reliability | EDGE-REQ-004, EDGE-DEC-003. | Edge, DNS and origin failures and recovery targets untested. | EDGE-SRC-004; failover behaviour unverified. |
| Security | EDGE-REQ-002–003, EDGE-DEC-002; GR-001/002. | Exposure versus reachability; security feature and origin support unverified. | EDGE-SRC-004; no protection assurance. |
| Cost Optimization | EDGE-REQ-005, EDGE-DEC-003; GR-003. | Shared traffic, logging and allocation require measured costs. | Pricing unverified. |
| Operational Excellence | EDGE-REQ-004, EDGE-DEC-003. | Central change and incident coordination adds dependency. | Runbooks and ownership missing. |
| Performance Efficiency | EDGE-REQ-005, EDGE-DEC-001. | Traffic mix, origin latency and limits require testing. | EDGE-SRC-004; capacity and limits unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review traffic, domain, origin paths, capacity, security and support request. | Supply ownership, certificates or delegation as agreed; test allowed and denied flows. | Contract and onboarding runbook missing. |
| Operations | Monitor health, changes, incidents, certificate expiry, capacity and cost; coordinate recovery. | Maintain origin health and application controls; DNS/security owners operate their dependencies. | Alert routing, support and recovery exercises missing. |
| Change and transition | Assess affected clients, interfaces, versions, DNS, certificates and controls; stage changes and set rollback triggers. | Test compatibility and migration; DNS owner reviews propagation. | Baseline, migration and rollback plan missing; if rollback is unsafe, stop and escalate. |
| Exceptions and deprecation | Track approval, expiry, notice and affected consumers. | Risk owner accepts exceptions; consumers migrate. | No approval or notice period agreed. |
| Offboarding | Remove authorised configurations and access; manage domain, certificates and logs under agreed retention. | Confirm dependencies and ownership transfer; authorise retirement. | Disposal and retention evidence missing. |

## Deployment and guardrails

| Requirement | Pattern and component | Root / entrypoint | Inputs, version and evidence |
| --- | --- | --- | --- |
| EDGE-REQ-002 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md); no Terragrunt unit implemented. | Resource group, approved address allocation and tags; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root. No test run or revision recorded here; engineering owner. |
| EDGE-REQ-001–005 | No edge pattern or component identified. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) is not runnable. | Scope, domains, paths, versions and operator inputs unverified. Engineering and operations must agree protected backend, state ownership, locking, backup and recovery. |

Modules remain flat and independent; cross-domain composition belongs only in
the reference landing zone. Avoid duplicate state ownership and local-state
fallback. Coordinate implementation with the repository owner.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| EDGE-REQ-002, GR-001: controlled paths | No edge-path check identified. | No edge-path policy or test identified. | No edge-path definition or assignment evidence identified. | [ACR controls](../../../infra/policy-as-code/ACR.md) are resource-specific, not origin-path coverage. Network/policy owners test flows and commission controls. |
| EDGE-REQ-003, GR-002: encryption and TLS | No edge-specific check identified. | No edge-specific policy or test identified. | No relevant edge definition or assignment evidence identified. | ACR admin checks do not prove TLS; security/policy owners test actual endpoints and retained data. |
| EDGE-REQ-005, GR-003: taggable resources | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [VNet rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified. | VNet-only partial coverage, not edge resources; [limitations](../../../infra/policy-as-code/VNet.md). Confirm tag support and allocation; governance/policy owners. |

No control tests, Azure assignment or enforcement are evidenced here; file
existence is not equivalence. Command, result, date and tested revision are
missing. Manual review does not replace the required control lifecycle.

## Promotion gates and acceptance

Example gates, subject to owner agreement, not approvals:

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, interface, requirements and open risks reviewed. | Network architecture owner; acceptance missing. |
| Architecture approval | Threat model, choices, exceptions, contracts and responsibilities accepted separately. | Architecture, security, engineering and operations; all outstanding. |
| Deployable | Pattern, root, controls, tests, versions and operational arrangements verified. | Engineering, security and operations; all outstanding. |

Environment-specific deployment authorisation, Azure verification and
operational acceptance are separate; none is recorded.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source of truth.
- [ ] Agree contracts, integrations, ownership and all five pillar trade-offs.
- [ ] Review threat model, controls, residual risks and exceptions.
- [ ] Verify patterns, entrypoints, lifecycle controls and actual Azure scope.
- [ ] Rehearse onboarding, change, recovery and offboarding; obtain separate gate acceptances.
- [ ] Validate links and diagrams, recording revision, commands and evidence.

On 2026-12-08 a manual check matched the relative link targets in
this and its domain index against repository listings; none were
missing. This was not an automated link check; no tested revision or command
is recorded. Cited Microsoft Learn pages were opened and checked 2026-12-08.
Diagrams, controls and Azure were not tested.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| EDGE-OPEN-001 | EDGE-REQ-001–005 | Baseline, business source, criteria, SLO and ownership unknown. | Repository/network owner. | Confirm contract and dated acceptance; review date TBD. | Open |
| EDGE-OPEN-002 | EDGE-DEC-001–002 | Product features, availability, tier, origin connectivity and non-HTTP options unverified. | Network architect / evidence-verifier. | Primary sources opened and checked 2026-12-08; compare options and test behaviour and limits. | Open |
| EDGE-OPEN-003 | EDGE-THR-001–004 | Threat model, tested paths and residual risk acceptance missing. | Security/network/consumer owners. | Produce assessment and representative positive/negative tests. | Open |
| EDGE-OPEN-004 | EDGE-REQ-001–005 | Pattern, deployment, control lifecycle, operational evidence and gate approvals missing. | Engineering/policy/operations owners. | Supply revision, test results, assignments and separate acceptance. | Open |
| EDGE-OPEN-005 | EDGE-REQ-001–005 | Diagram source, render and visual review missing. | Diagram owner. | Produce views to repository standard after boundary decisions. | Open |

## Related artefacts and sources

- [Hub-and-spoke platform](hub-spoke-platform.md), [network inspection](network-security-inspection-platform.md) and [network selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
- [Patterns](../../patterns/networking/README.md), [ADR catalogue](../../adrs/README.md), [domain register](../../capabilities/azure-domain-register.yaml); no edge-specific pattern or accepted ADR identified.
- [Azure Front Door overview](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview), EDGE-SRC-004.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars); framework reference, opened and checked 2026-12-08.
- Front Door [WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview),
  [Private Link](https://learn.microsoft.com/en-us/azure/frontdoor/private-link)
  and [classic retirement](https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq),
  used in the exception candidate design below.
- Workload compositions consuming this platform: none identified.

## Exception candidate design: Front Door and Traffic Manager

The 2026-12-08 selection request adds both candidates for architecture
review, not default selection or approval. The networking guide explicitly
excludes global load balancing from its default scope. EDGE-REQ-001–005 and
the existing contract, threats, operations and gates apply to these variants;
DNS and non-HTTP consumers below extend, but do not replace, that contract.
Consumers must provide DNS authority, origin endpoints, protocol, health
semantics, traffic profile and recovery requirements. Service targets,
support boundaries and variant eligibility remain unagreed.

| Candidate | Recommended service-specific design and trade-off |
| --- | --- |
| Azure Front Door | Global HTTP(S) reverse-proxy candidate: configure routes, origin groups and health probes, domain and certificates; assess WAF policy and origin access restrictions. The edge-to-origin path and any private-origin option must be checked for the chosen SKU and origin. Prevent direct-origin bypass separately; WAF does not replace origin authorisation. Origin health, TLS, caching and rule changes need consumer tests. [Front Door overview](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview) and [Front Door WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview). |
| Azure Traffic Manager | DNS-based candidate: configure a profile, routing method, endpoint names and probes; clients connect to the selected endpoint rather than sending application traffic through Traffic Manager. It is not a reverse proxy, TLS terminator or WAF. DNS caching and client behaviour affect failover, so TTL is not a guaranteed recovery time. Endpoint protection and TLS remain with the workload. [Traffic Manager overview](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-overview) and [how Traffic Manager works](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works). |

**Tier matters.** Front Door Standard supports only custom WAF rules, so it gets
no managed rule sets
([Front Door WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview)).
Private Link connections to origins are available in Front Door Premium only
([Front Door Private Link](https://learn.microsoft.com/en-us/azure/frontdoor/private-link)).
For private origins, also plan for these (same page):

- public and private origins cannot be mixed in one origin group;
- each private endpoint connection needs manual approval;
- a rate limit of 7,200 requests per second applies, stated per Front Door
  profile; check its exact scope against expected load.

Front Door (classic) retires on 31 March 2027
([classic retirement FAQ](https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq)).
Use only Standard or Premium for new designs, and plan migration of any classic
profile before that date.

The linked pages were opened and checked 2026-12-08. Behaviour in the intended
context, including routing methods, probes, limits, origin support and
regional availability, remains **unverified** and untested; see
EDGE-OPEN-002.

Recommended decision EDGE-DEC-004 (EDGE-REQ-001–005): compare proxy versus DNS
routing using protocol, edge inspection, DNS behaviour, origin isolation,
latency and failure tests. Neither is approved. For Traffic Manager, add DNS
authority, resolver caches and direct endpoint paths to the diagram
placeholder and threat model; test DNS answers and actual client reconnection
under endpoint failure. For Front Door, test rule matching, WAF false positives,
origin bypass and both TLS legs. Consumers operate origins; network platform
recommends profile/edge and probe operations; DNS and security own their
respective dependencies. All ownership, threat acceptance and runbooks remain
unverified.

Five-pillar variant review: **Reliability**—probe health and DNS cache delay
must be tested, not treated as an RTO; **Security**—WAF and origin restriction
are independent, while DNS routing provides neither; **Cost
Optimization**—compare requests, traffic, probes, logging and operations;
**Operational Excellence**—coordinate DNS, certificates, endpoint changes
and incident escalation; **Performance Efficiency**—benchmark edge-to-origin
latency versus direct endpoints and cache effects. EDGE-OPEN-003/004 cover
tests, service-specific Checkov/OPA/Azure Policy lifecycle, actual
assignments, pattern, deployment and operational evidence, none of which is
established by this extension.
