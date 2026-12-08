---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Regional traffic management platform

## Document information

Design 0.1, 2026-12-08. Domain: networking; security and management
dependencies. Accountable owner and baseline deployment: unverified. This
is a recommendation for platform architects, not a deployment or approval.

## Business need, scope and contract

The [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
identifies regional Application Gateway with WAF for web ingress and Standard
Load Balancer for regional TCP or UDP distribution (RT-SRC-001). The request
of 2026-12-08 selects both for reference-architecture coverage
(RT-SRC-002), not for deployment. Global routing and Kubernetes ingress are
outside this regional design; global exception candidates are assessed in
the [edge platform](edge-connectivity-traffic-management-platform.md).
Workload owners retain application authentication and backend design.

| Contract element | Recommendation and gaps |
| --- | --- |
| Consumers and interfaces | Workload teams request regional listeners, backend pools and health checks; clients use the agreed HTTP(S) or TCP/UDP interface. API versions and eligible consumers are unagreed. |
| Variants and inputs | Application Gateway WAF v2 for HTTP(S); Standard Load Balancer for TCP/UDP. Application Gateway needs its own subnet; Standard Load Balancer needs network security group rules that allow the traffic. Supply region, subnets, ports, exposure, backend ownership, health path, certificate, capacity and recovery needs. Verify SKU, zones, protocol and region support. |
| Expectations | Availability, latency, throughput, support hours and recovery targets are unverified; no service commitment is made. |
| Responsibilities | Network platform recommends configuration and monitoring; consumer operates backends and supplies health semantics; security, DNS, certificate and landing-zone teams supply dependencies. Actual owners and escalation are unagreed. |

## Requirements and traceability

Requirements are recommended from RT-SRC-001/002 and repository guardrails
RT-SRC-003: [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). The guide is a
selection source, not a workload requirements baseline. Acceptance criteria,
source revisions and a shared traceability model are unverified.

| ID and source | Requirement and recommended design decision | Validation and owner |
| --- | --- | --- |
| RT-REQ-001; 001/002 | Separate web inspection from regional transport distribution; RT-DEC-001. | Consumer tests protocol, routes and feature compatibility; evidence absent. |
| RT-REQ-002; 003 | Restrict paths and protect transport; RT-DEC-002, GR-001/002. | Network/security test allowed, denied and bypass paths, TLS and renewal; missing. |
| RT-REQ-003; 001/002 | Design health and recovery around backend failure; RT-DEC-003. | Consumer and operations agree failure scenarios and test; targets missing. |
| RT-REQ-004; 003 | Plan capacity and allocation; RT-DEC-003, GR-003. | Network/finance load test, verify tags and cost; missing. |
| RT-REQ-005; 002 | Establish operations and implementation evidence; RT-DEC-003. | Engineering/operations establish versioned pattern, tests and runbooks; missing. |

RT-DEC-001–003 are recommendations in this design, not accepted ADRs.
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is
Recommended and is relevant to network dependencies, not an ingress approval.
Source of truth for implementations and tests, revisions and acceptance are
unverified.

## Platform architecture and decisions

**Diagram placeholder:** create editable logical and trust-boundary views
showing clients, regional frontend, gateway or load balancer, backends,
health probes, management, telemetry, DNS and certificate dependencies.
Label recommended, external and trust crossings; no figure or visual review exists.

Clients resolve an agreed name and reach the chosen regional frontend;
gateway or load balancer forwards to consumer backends. Health probes flow to
backends separately from client traffic. Operators use a privileged control
plane; logs and metrics flow to enterprise monitoring. Network and DNS teams
provide connectivity and name resolution, security provides certificate and
access standards, and governance provides policy scope and tag values.
No actual topology or integration is evidenced.

| ID | Choice and service-specific design; sources opened and checked 2026-12-08, behaviour untested |
| --- | --- |
| RT-DEC-001 | Recommend Application Gateway WAF v2 for HTTP(S): plan listeners, host/path rules, backend HTTP settings, probes, TLS termination and, where required, re-encryption. Associate a WAF policy and tune rules using logs and controlled tests before enforcement. WAF does not protect the gateway's TCP/TLS proxy; it is not a UDP load balancer. The gateway requires its own subnet, which cannot contain other resource types. Confirm the [gateway overview](https://learn.microsoft.com/azure/application-gateway/overview), [WAF overview](https://learn.microsoft.com/azure/web-application-firewall/ag/ag-overview) and [TCP/TLS proxy](https://learn.microsoft.com/en-us/azure/application-gateway/tcp-tls-proxy-overview). |
| RT-DEC-001 | Recommend Standard Load Balancer for regional Layer 4 TCP/UDP, using frontend, rule, backend pool and health probe. It is closed to inbound connections by default: allow the required traffic with a network security group on the backend subnet or network interface, because traffic is blocked where neither has one. It does not terminate TLS or provide a web firewall; applications must protect their own protocol and credentials. Validate probe protocol, backend return path, outbound connectivity and zone design separately; do not assume an inbound rule supplies outbound access. See [Load Balancer overview](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview). |
| RT-DEC-002 | Choose internal or justified public frontend, document allowed paths and restrict direct backend bypass. GR-001 private-endpoint default applies only where supported; public exposure or unsupported controls need documented approval, compensating controls and expiry. GR-002 applies to client and backend paths; pass-through does not remove backend TLS responsibility. Network and security owners to verify. |
| RT-DEC-003 | Select zone and capacity options against regional availability; test probe failure, backend drain, scale and recovery. WAF inspection, additional instances and logs add cost; health probes cannot detect every application failure. Consumer defines meaningful health and operations owns response. |

These are alternatives, not interchangeable controls: choose the regional
gateway for web routing and inspection, or the load balancer for transport
traffic; a composition requires separate end-to-end justification. Source URLs
above were opened and checked 2026-12-08. Behaviour, combinations, limits and
regional availability remain unverified for the intended context.

## Security and threats

Assets are client traffic, backend services, certificates and configuration.
Client-to-frontend, frontend-to-backend, probe and management paths cross
trust boundaries. Security must complete a formal threat model.

| Risk | Mitigation and trace | Missing evidence and residual risk |
| --- | --- | --- |
| RT-RISK-001: direct backend bypass or exposed ports | RT-REQ-002, GR-001; network and consumer restrict paths. | Negative/bypass tests and accepted residual risk absent. |
| RT-RISK-002: TLS or certificate failure | RT-REQ-002, GR-002; security owns certificate lifecycle and endpoint baseline. | Client/backend TLS and renewal tests absent. |
| RT-RISK-003: false health or WAF false positives | RT-REQ-001/003; consumer validates probe semantics and security tunes policy. | Load, failure and rule tests absent; outages or missed attacks remain. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | RT-REQ-003: zone choices, health and backend recovery require failure tests; a healthy probe is not an end-to-end SLO. |
| Security | RT-REQ-002: WAF adds web inspection, not identity or backend isolation; rule tuning and origin bypass tests remain. |
| Cost Optimization | RT-REQ-004: gateway capacity, WAF, traffic and telemetry need pricing and allocation review; redundancy costs more. |
| Operational Excellence | RT-REQ-005: probes, rules, certificates and escalation need change control and runbooks. |
| Performance Efficiency | RT-REQ-004: benchmark connections, throughput and latency under representative load; inspection and TLS can add overhead. |

## Pattern, deployment and guardrail gaps

The [VNet pattern](../../patterns/networking/virtual-network.md) is a buildable
network dependency, not an ingress implementation. No regional gateway or
load-balancer golden pattern, runnable entrypoint, state owner, version or
test evidence has been established here. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding. Engineering and repository owner must coordinate
implementation; cross-domain composition belongs there, not in sibling
modules.

| Trace | Checkov | OPA and tests | Azure Policy and assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| RT-REQ-002, GR-001 | Service-specific coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Network/policy verify actual flows and exceptions. |
| RT-REQ-002, GR-002 | Service-specific coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Security/policy verify both transport legs and certificate ownership. |
| RT-REQ-004, GR-003 | Service-specific coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Governance/policy verify tag support and effective allocation. |

No check, live assignment or enforcement is implied.

## Operations, gates and open items

Onboarding: platform reviews exposure, routes and capacity; consumer supplies
backends and tests. Operations: platform monitors probes, WAF, certificates,
capacity and incident routing; consumer repairs application health.
Change: jointly test config, certificates and compatibility, set rollback
triggers and account for DNS propagation. Exceptions require risk owner,
compensating controls, approval and expiry. Offboarding requires authorised
removal of routes, access, certificates and logs under agreed retention.
Runbooks and agreements are missing.

Recommended gates: design review by network owner; architecture approval by
architecture, security, engineering and operations; deployability review by
engineering, security and operations with pattern, tests and runbooks.
Separate environment authorisation and live verification are required when
appropriate. All reviewers, outcomes and evidence remain unverified.

| Open item | Owner and action |
| --- | --- |
| RT-OPEN-001 | Network and consumers agree requirements, contract, SLOs, region and owners. |
| RT-OPEN-002 | Cited sources opened and checked 2026-12-08; network owner verifies product behaviour, SKUs, limits and regional availability. |
| RT-OPEN-003 | Security and consumer complete threat model, flow, certificate, WAF and failure tests and accept residual risks. |
| RT-OPEN-004 | Engineering/policy/operations establish pattern, control lifecycle, deployment, tests, diagrams and separate gate evidence. |

Drafting validation: source guides, template, existing edge design,
guardrails and pattern inventory were read. Cited external sources were opened
and checked 2026-12-08. No automated check, control test, deployment or Azure
verification was performed.

### Validation checklist

- [ ] Agree requirements, service contract, owners and acceptance criteria.
- [ ] Review threats, security boundaries, WAF rules and exceptions.
- [ ] Exercise health, failover, access and capacity with representative clients.
- [ ] Verify sources, implementation, controls, diagram and gate evidence.
