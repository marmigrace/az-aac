---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Edge connectivity and traffic management platform

This design helps a platform team offer one shared way to send global traffic to
workload teams' services. It compares Azure Front Door and Azure Traffic
Manager. The [priority routing pattern](../../patterns/networking/edge-global.md)
covers Traffic Manager only. Neither option has approval or live proof.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Traffic Manager example only. No live proof. |
| Version | 0.1 |
| Domain | Networking, with security, management and governance dependencies |
| Owner | Network platform owner recommended. Accountability unverified |
| Last reviewed | 2026-12-08, authoring review |

## Start here

Use this design if your users are spread globally and reach services you run.
For traffic that stays in one region, start with the
[regional traffic management design](regional-traffic-management-platform.md).

Terms used here:

- **Origin:** a consumer's service that receives the traffic. An **origin
  group** is a set of origins that share traffic.
- **Health probe:** a test request that checks whether an origin or endpoint
  can serve.
- **Reverse proxy:** a service that receives the client's request and forwards
  it to the origin.
- **WAF:** web application firewall. It inspects web requests against rules.
- **TLS:** Transport Layer Security, which encrypts traffic. Behind a proxy
  there are two connections to protect: client to edge, and edge to origin.
- **SLO, RTO, RPO:** service level objective, recovery time objective and
  recovery point objective.

### Choose a service

Azure Front Door is a global HTTP and HTTPS reverse proxy
([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-front-door)).
Azure Traffic Manager answers DNS (Domain Name System) queries, and clients
then connect to the endpoint directly. It is not a proxy
([how it works](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works)).

| Your need | Candidate to assess | What rules it out |
| --- | --- | --- |
| Global HTTP(S), custom WAF rules are enough, public origins | Front Door Standard | You need managed WAF rule sets or Private Link to origins |
| Global HTTP(S) with managed WAF rule sets or private origins | Front Door Premium | For private origins, an origin type that is [not supported](#front-door-tier-limits). An unlisted Private Link region does not rule it out, but assess the added latency |
| Global routing by DNS, including protocols other than HTTP(S) | Traffic Manager | Endpoints that are not internet-facing, or you need a proxy, TLS termination or a WAF |
| Traffic within one region | [Regional ingress](regional-traffic-management-platform.md) | You need global routing |

Traffic Manager cannot route to endpoints inside a private network, or for users
who make DNS requests from such networks
([Traffic Manager FAQ](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-faqs#what-types-of-traffic-can-be-routed-using-traffic-manager)).
The [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
leaves global load balancing out of its default scope. It needs an architecture
review. Front Door and Traffic Manager were added on 2026-12-08 as candidates for
that review, not as a default selection or approval. The requirements, contract,
threats, operations and gates in this document apply to both.

### Onboard traffic

Apply the [edge traffic standard](../../standards/edge-traffic-management.md)
to the selected service. The [Traffic Manager example](../../../infra/terraform/examples/edge-traffic-management/README.md)
sets priorities and probes for two public test sites.
Both site owners must approve the probes before deployment, even without a customer DNS change.
The [runbook](../../runbooks/edge-traffic-management.md) covers site checks, failover and rollback.
Front Door, origin protection, certificates, shared DNS changes and live tests remain separate.

1. Gather the consumer's inputs: domains, DNS authority, origin endpoints and
   owners, protocol, health test, traffic volume, traffic flows, protection
   needs, data classification, exposure and recovery needs. You are done when each has a named supplier.
2. Choose a candidate and tier from the table above. Record the reason against
   EDGE-DEC-004 and EDGE-DEC-005.
3. Agree work and approvals with the DNS, security and origin owners. You are
   done when each owner is named.
4. Decide how consumers share the edge (EDGE-DEC-006) and what happens if the
   edge fails (EDGE-DEC-007).
5. Build the configuration, origin restriction, logs and WAF policy in a
   non-production scope that your organisation supplies.
6. Run the checks below. Record the command, result, date and revision.

| Check | Applies to | It worked if |
| --- | --- | --- |
| Send a request through the edge name | Front Door | The expected origin answers |
| Send a request straight to the origin | Front Door | The origin refuses it |
| Send a request through a second authorised test profile | Front Door with public origins | The origin rejects the other profile's `X-Azure-FDID`. Confirm the request reached the header check |
| Fail the probe on one origin or endpoint, leaving another healthy | Both | New traffic moves to the healthy one. For Traffic Manager, health checks must be enabled, not set to Always serve traffic. Check DNS answers and real client reconnection. Geographic routing is the exception: no other endpoint is selected, so Microsoft recommends nested profiles with more than one endpoint ([routing methods](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring#traffic-routing-methods)). Subnet routing is also an exception: a client mapped to an unhealthy endpoint gets NXDOMAIN (no such domain), not another endpoint ([Traffic Manager FAQ](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-faqs#how-can-i-specify-a-fallback-endpoint-when-using-subnet-routing)) |
| Check the certificate on client-to-edge and edge-to-origin connections | Front Door | Both are valid and meet your TLS baseline |
| Check the certificate on each endpoint | Traffic Manager | Valid. Traffic Manager's HTTPS probe does not validate certificates ([monitoring](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring)) |
| Send a request that a WAF rule should block, then normal requests | Front Door with WAF | The first is blocked in Prevention mode, the others pass, and both appear in logs |

### Test failure and recovery

Use an uncached path so the test reaches the origin. Confirm the request in
the origin logs. For new Front Door profiles, the default
[probe method](https://learn.microsoft.com/en-us/azure/frontdoor/health-probes)
is HEAD. The origin must return HTTP 200. A redirect or a method the origin
rejects can mark a working service unhealthy.

Test one failure first. Then test total failure in isolation. If all probes
in a Front Door origin group fail, Front Door sends requests to all origins in turn
([Front Door health probes](https://learn.microsoft.com/en-us/azure/frontdoor/health-probes#complete-health-probe-failure)).

When all eligible Traffic Manager endpoints are degraded,
[Traffic Manager can still return them](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring).
A failing health check cannot isolate an unsafe endpoint. Record which
endpoint answers, the time to recover and when existing clients reconnect.
Check DNS responses separately from successful application requests.

### Protect personalised responses

Keep caching off for authenticated and user-specific routes. Set
`Cache-Control: private, no-store` on sensitive responses. An
`Authorization` header alone cannot prevent caching if the response
explicitly permits it. See [Front Door caching](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-caching).

For EDGE-REQ-002 and EDGE-REQ-003, request the same URL with two test
identities, then without a session. Verify each response contains only
the data that caller may see. Repeat after changing a cache or routing rule.

## Business need and platform outcome

The [programme](../../../COVERAGE.md) calls for a reusable edge connectivity and
traffic-management platform. This design recommends a shared interface for
eligible consumers to expose and manage traffic between the edge and their
origins. The intended outcome is a controlled, observable service.

Actual business outcomes, estate, sponsor, service targets and approval are
unverified. This is not an application, API or workload design.

## Applicability and boundaries

Consider this platform for globally distributed HTTP traffic. Other protocols,
regional-only traffic and other global routing approaches require separate
assessment.

- Consumers keep origin applications, application authorisation, data and
  workload-specific routing.
- DNS delegation, certificates, origin connectivity, identity, security,
  monitoring and incident management are shared dependencies.
- A public edge does not mean origins must be public. It also does not mean a
  particular choice supports private origins.
- Volumetric network protection design is in the
  [DDoS (distributed denial of service) protection design](ddos-protection-platform.md).

This design assumes consumers can nominate traffic, origin owners and an
approved exposure and data classification. Before onboarding, the network owner
must confirm:

- those inputs
- available capacity
- regional and feature support
- origin access
- the operating model.

The current and target configurations are unknown. All components below are
recommended. None is evidence of deployment.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request an edge endpoint or DNS routing profile, domain, traffic and origin configuration, changes and incident support. API versions, ownership and supported clients are TBD. | Network platform and consumers. Agreement missing. |
| Variants and prerequisites | Global HTTP candidate. Assess regional or non-HTTP alternatives separately. Consumer supplies the inputs in [Onboard traffic](#onboard-traffic). | Network, DNS and security owners. Support matrix unverified. |
| Service expectations | Availability, latency, throughput, support hours, RTO/RPO and change lead time are TBD. No SLO agreed. Support boundaries and variant eligibility are not agreed. | Platform and consumer owners. Acceptance missing. |
| Ownership and boundaries | Recommended: the platform operates shared edge configuration, probes and telemetry. The consumer owns origin health, application controls and tests. DNS, identity, security and provider duties need agreement. | Roles and escalation unverified. |

## Requirements and traceability

The programme names a capability, not detailed enterprise requirements. The
requirements below are recommended, except the repository guardrail intent
within its stated scope. Acceptance criteria and approvals are missing.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| EDGE-SRC-001 | [Programme](../../../COVERAGE.md). | Repository reviewed 2026-12-08. Detailed requirements and estate unverified. |
| EDGE-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository guardrail intent. Revision unrecorded. |
| EDGE-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (architecture decision record), dated 2026-12-07, and the [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md). | ADR Recommended. The guide explicitly excludes global balancing pending architecture review. |
| EDGE-SRC-004 | [Azure Front Door overview](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview). | Read 2026-12-08 for global HTTP traffic. [Tier limits](#front-door-tier-limits) are cited separately. Behaviour and regional availability for your use are untested. |
| EDGE-SRC-005 | Other Microsoft Learn pages cited inline and listed in [Related artefacts and sources](#related-artefacts-and-sources). | Read 2026-12-08. No claim check recorded. |

| Requirement ID | Requirement and source | Target or acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| EDGE-REQ-001 | Offer a controlled edge interface for eligible traffic (EDGE-SRC-001, 004). | Eligible traffic, API version and onboarding criteria TBD. | EDGE-DEC-001, 004. [Traffic Manager pattern](../../patterns/networking/edge-global.md) for direct site access. | Network and consumer review and request tests. Missing. |
| EDGE-REQ-002 | Limit approved edge-to-origin and management paths (EDGE-SRC-002). | GR-001 flow and exception intent. Actual paths TBD. | EDGE-DEC-002. VNet (virtual network) dependency only. | Network and security test permitted, denied and bypass paths. Missing. |
| EDGE-REQ-003 | Protect transport and retained data (EDGE-SRC-002). | GR-002 approved baseline and exceptions. Exact endpoints and criteria TBD. | EDGE-DEC-002. Certificates and protected telemetry. | Security and consumer verify each path, encryption and renewal. Missing. |
| EDGE-REQ-004 | Operate, observe and recover the shared interface (EDGE-SRC-001). | SLO, support, retention, recovery and health criteria TBD. | EDGE-DEC-003, 007. [DNS failover rehearsal](../../runbooks/edge-traffic-management.md#rehearse-failover). | Operations and consumer exercise failure and recovery. Missing. |
| EDGE-REQ-005 | Plan traffic capacity, performance and attributable cost (EDGE-SRC-001, 002). | Traffic profile, latency and budget TBD. GR-003 tags where supported. | EDGE-DEC-003, 005, 006. Measure probe traffic, DNS queries and standby site costs for the DNS variant. | Network and FinOps (cloud financial management) benchmark and reconcile. Missing. |

| Artefact or record | Version and source of truth | Related IDs | Owner and verification |
| --- | --- | --- | --- |
| EDGE-REQ-001–005, EDGE-DEC-001–007 | This document v0.1, recommended local traceability. Shared machine-readable model and tested revision unverified. | EDGE-SRC-001–005 and tables below. | Repository and network owners confirm provenance and acceptance. |
| ADR-0001 | EDGE-SRC-003. Recommended, not an edge decision. | EDGE-DEC-002. Private access conditional on support. | Architecture and network owners. Acceptance missing. |
| GR-001–003 | EDGE-SRC-002. Revision unrecorded. | EDGE-REQ-002, 003, 005 and the lifecycle table below. | Security and policy owners. Actual scope and enforcement missing. |
| VNet pattern, standard and implementation | [Pattern](../../patterns/networking/virtual-network.md) v0.1, buildable. [Standard](../../standards/virtual-network.md). [Module](../../../infra/terraform/modules/networking/virtual-network/README.md) and [single-service root](../../../infra/terraform/examples/virtual-network/README.md) exist. | EDGE-REQ-002 dependency only, not edge implementation. | Engineering and repository owners record the tested revision. |
| Edge pattern, standard, deployment and evidence | The [pattern catalogue](../../pattern-catalogue.md) links `networking-edge-global` to the [edge standard](../../standards/edge-traffic-management.md) through the DNS pattern. | EDGE-REQ-001–005. | Network and site owners must test probe behaviour, certificate renewal, direct access and recovery. |

## Platform architecture

### Topology and flows

The two services put the client connection on different paths. These examples use HTTPS.

![Front Door proxies requests to an origin. With Traffic Manager, the client connects directly to the endpoint selected through DNS.](../../diagrams/edge-request-paths.drawio.svg)

With Front Door, verify the origin accepts only the intended edge path. With Traffic Manager, secure each endpoint for direct access.

[Edit the logical view in draw.io](../../diagrams/edge-request-paths.drawio). Design example, 12 December 2026.

**Front Door flow.** Clients resolve the service name and connect over HTTPS.
For an uncached request, Front Door forwards the request to the origin over a separate connection. Front Door can reuse existing origin connections.
Use HTTPS on both legs. Verify the origin certificate and the return path.

**Traffic Manager flow.** Clients resolve the name, Traffic Manager chooses an
endpoint, and clients connect to it directly. Application traffic does not pass
through Traffic Manager.

**Management flow.** Operators submit and approve configuration through a
separately authorised boundary. Health, security and access signals should flow
to monitoring and incident responders. DNS and certificate changes cross
independently owned boundaries. Actual DNS, origin isolation, paths and failover
behaviour remain unverified.

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| Global HTTP edge | Candidate for EDGE-REQ-001, 004, 005. | Azure Front Door is this repository's suggested starting point for global HTTP traffic (EDGE-SRC-004). It is not a universal or Microsoft-mandated selection. Configure routes, origin groups, health probes, domain and certificates. Check the edge-to-origin path and any private-origin option for the chosen tier and origin. Verify current tier, feature, region and limits. | Network owner. No deployment. |
| DNS-based routing | Alternative for EDGE-REQ-001, 004. | The example selects priority routing, two external endpoints and an HTTPS readiness probe. | Network and DNS owners. No live deployment. |
| DNS, domains and certificates | Consumer-facing names and protected transport. EDGE-REQ-001, 003, 004. | Domain authority, certificate issue and renewal, and approved TLS baseline. Behaviour and versions TBD. | DNS, security and consumer owners. Tests missing. |
| Origin and network boundary | Approved paths and origin health. EDGE-REQ-002–004. | Origin protocol, reachability, authentication and [bypass controls](#stop-traffic-bypassing-the-edge) need explicit design. The [inspection design](network-security-inspection-platform.md) and [private connectivity design](private-service-connectivity-platform.md) are dependencies, not proof of support. | Network, consumer and security. Path evidence missing. |
| Control and telemetry | Configuration, access, health, alerts and attribution. EDGE-REQ-002–005. | Identity, [logs and signals](#logs-and-signals), retention and GR-003 tag support to verify. | Operations and governance. Integrations unverified. |

### Enterprise integration

| Area | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement, scope, quota and shared dependencies. | Enterprise provides scope. Network platform manages the edge. | [Landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) covers virtual networks and peering only. |
| Identity | Management and emergency access. | Identity owner supplies grants, platform reviews them, and consumers own origin access. | Access matrix and tests missing. |
| Networking | DNS delegation, approved ingress, origin paths and return flows. | Network and DNS teams and the consumer agree paths and validate reachability. | Public exposure, private support and bypass tests missing. |
| Governance | GR-001–003, exceptions and tag allocation. | Security and governance review. Consumers document exposure and data. | Scope, exceptions and assignment unverified. |
| Monitoring | Health, configuration changes, security events and incident routing. | Monitoring team provides collection. Platform and consumers triage. | Coverage, retention and support agreements missing. |

## Technical design and decisions

All decisions are recommendations. Decision-makers and any consequential ADR are
unconfirmed. The [ADR catalogue](../../standards/decisions/README.md) includes
candidates but does not decide this service. Confirm each choice with the owner
before committing consumers.

An exception needs scope, rationale, risk, compensating controls, accountable
approval and a review or expiry date. None is approved here.

| Decision ID | Requirements | Recommendation and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| EDGE-DEC-001 | EDGE-REQ-001, 004, 005 | Start the global HTTP assessment with Azure Front Door (EDGE-SRC-004). Compare alternatives on protocol, locality and operations. A shared edge gives one interface but concentrates dependency. Check [tier limits](#front-door-tier-limits). | Recommended. No tier or service selection accepted. | Network architect. |
| EDGE-DEC-002 | EDGE-REQ-002, 003 | Define each edge, origin and management trust boundary. Protect transport and [stop origin bypass](#stop-traffic-bypassing-the-edge), with approved exceptions. Private access depends on verified compatibility. | Recommended, from GR-001, GR-002 and the Recommended ADR-0001. Implementation missing. | Network, security and consumer owners. |
| EDGE-DEC-003 | EDGE-REQ-004, 005 | Agree health, recovery, telemetry, capacity and cost ownership before onboarding. More shared operations and monitoring increase cost and coordination. | Recommended. Targets and evidence missing. | Operations, network and FinOps. |
| EDGE-DEC-004 | EDGE-REQ-001–005 | Choose proxy (Front Door) or DNS routing (Traffic Manager). Compare protocol, edge inspection, DNS behaviour, origin isolation, latency and failure tests. | Recommended comparison. Neither is approved. | Network architect. |
| EDGE-DEC-005 | EDGE-REQ-002, 005 | For Front Door, choose Standard or Premium. Managed WAF rule sets or Private Link force Premium, which has a higher base fee. | Adopter decision. Open. | Network, security and FinOps. |
| EDGE-DEC-006 | EDGE-REQ-001, 002, 004, 005 | Choose how consumers [share profiles and WAF policies](#share-the-edge-between-consumers). | Adopter decision. Open. | Network and security architects. |
| EDGE-DEC-007 | EDGE-REQ-004 | [Accept an edge outage or build a fallback path](#plan-for-failure-of-the-edge). | Adopter decision. Open. | Network, operations and consumer owners. |

### Front Door tier limits

- Standard supports only custom WAF rules, so it gets no managed rule sets
  ([Front Door WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview)).
- Private Link connections to origins are available in Premium only
  ([Front Door Private Link](https://learn.microsoft.com/en-us/azure/frontdoor/private-link)).

For private origins, plan for these limits from the same
[Private Link page](https://learn.microsoft.com/en-us/azure/frontdoor/private-link):

- Only listed origin types are supported. Check yours.
- App Service slots and Static Web Apps are not supported.
- Private Link is offered only in listed regions. If your origin's region is not
  listed, the next nearest region adds latency.
- You cannot mix public and private origins in one origin group.
- You must approve the private endpoint connection before traffic can pass.
- Front Door does not support mutual TLS on connections to origins.
- Each Front Door regional cluster allows 7,200 requests per second per Front
  Door profile. Above that, it returns HTTP `429 Too Many Requests`.
- If you expect more than that, Microsoft recommends multiple origins, each with
  a different Private Link region.

Front Door (classic) retires on 31 March 2027
([classic retirement FAQ](https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq)).
It already does not support new profiles, new domain onboarding or managed
certificates. Use only Standard or Premium for new designs. Migrate any classic
profile now. A completed migration cannot be rolled back.

Consumers must test origin health, TLS, caching and rule changes.

### Stop traffic bypassing the edge

The origin must still authorise requests. Traffic sent straight to an origin
also skips the WAF
([secure your origins](https://learn.microsoft.com/en-us/azure/frontdoor/origin-security)).

- **Premium with Private Link:** also configure the origin to refuse traffic
  that does not arrive through Private Link.
- **Public origins:** use both controls below. The IP filter alone is not enough,
  because other Azure customers' Front Door traffic uses the same addresses.
  1. Accept traffic only from the `AzureFrontDoor.Backend` service tag, plus the
     Azure infrastructure addresses the page lists. Do not hard-code Front Door
     IP addresses.
  2. Reject requests whose `X-Azure-FDID` header does not match your Front Door
     profile's identifier.
- **Traffic Manager:** it provides no path restriction. Clients reach the
  endpoint directly, so the workload owns endpoint protection and TLS.

### Share the edge between consumers

This repository does not choose a topology. Decide it for each environment and
trust level.

| Choice | Pick it when | Cost of the choice |
| --- | --- | --- |
| One shared profile for several consumers | Consumers share a trust level and a change process | A profile-wide mistake or limit can affect all of them |
| Separate profiles | Environments, trust levels or consumers need isolation | Each profile has its own base fee and private endpoint approvals |

WAF policies can attach to a profile, domain or route, and the most specific one
applies. Microsoft suggests a profile baseline, with narrower policies only
where protection differs
([Front Door WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview)).
A narrower policy replaces the baseline for those requests, so name who may
create or change each one.

Before onboarding, check consumer numbers against current
[service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits#azure-front-door-standard-and-premium-service-limits)
and the [routing limit](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-routing-limits)
for each profile.

### WAF mode

Prevention mode is the target. Use Detection mode only for a time-limited tuning
period, with an end date your organisation sets. Detection mode logs matches but
does not block. If you are under attack or imminent threat, Microsoft says you
might deploy in Prevention mode immediately, which can block legitimate traffic
([WAF FAQ](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/waf-faq)).

### Logs and signals

For Front Door, turn on diagnostic settings for access, WAF and health probe
logs
([secure Front Door](https://learn.microsoft.com/en-us/azure/frontdoor/secure-front-door#logging-and-monitoring)).
Restrict who can read them and set retention. At minimum, alert on origin
health, error rate and latency. For Traffic Manager, monitor endpoint health
status. Thresholds, destinations and responders are adopter inputs.

### Plan for failure of the edge

Front Door is a potential single point of failure. The
[Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-front-door#reliability)
says to consider redundant routing only for mission-critical workloads with very
low tolerance of outage, because it can be complex and costly.

Record one of these as the adopter's decision:

- **Accept the outage.** Clients cannot reach the application while the service
  is down. Name who accepts this.
- **Build a fallback path.** Microsoft describes
  [manual failover with Traffic Manager](https://learn.microsoft.com/en-us/azure/frontdoor/high-availability)
  to Application Gateway or another content delivery network. A fallback opens a
  second route to the origins. Origins restricted to Front Door will refuse it
  unless you design for it. Give the fallback equal protection, and test it.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Global HTTP edge candidate (Front Door) | EDGE-REQ-001, 004, 005. EDGE-DEC-001 | Global HTTP use, with a shared control and failure domain. Check features, limits and pricing for your use. |
| [Regional application ingress](regional-traffic-management-platform.md) | EDGE-REQ-001, 002. EDGE-DEC-001, 002 | Region-local needs may not justify a global edge. Assess origin exposure and duplicated operations separately. Product capabilities unverified here. |
| DNS-based global routing (Traffic Manager) | EDGE-REQ-001, 004. EDGE-DEC-004 | Not a reverse proxy, TLS terminator or WAF. DNS caching and client behaviour affect failover, so time to live (TTL) is not a guaranteed recovery time. |
| Other non-HTTP connectivity | EDGE-REQ-001. EDGE-DEC-001 | Needs separate architecture review and product selection. Do not assume Front Door supports the traffic. |

## Security and threat model

Assets include domains, certificates, configuration, traffic, origin services
and telemetry. For Traffic Manager, they also include DNS authority and resolver
caches. Trust boundaries are client to edge, edge to origin, client to endpoint
(Traffic Manager), the operator control plane and the telemetry destination.
Security must produce a formal threat model. The rows below are
recommendations, not accepted residual risks.

| Threat or risk ID | Requirements and controls | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| EDGE-THR-001: direct origin bypass or unauthorised traffic | EDGE-REQ-002. GR-001. | Network and consumer apply [bypass controls](#stop-traffic-bypassing-the-edge), document paths and validate independently. | Allowed, denied and bypass tests missing. | Exposure and service support unknown. Risk owner and acceptance unverified. |
| EDGE-THR-002: certificate, domain or privileged configuration compromise | EDGE-REQ-002, 003. GR-001, GR-002. | Security and DNS owners review access, renewal and change alerts. | Domain, access and renewal tests missing. | Misissue or privileged compromise remains. Acceptance unverified. |
| EDGE-THR-003: outage, overload or lost telemetry | EDGE-REQ-004, 005. | Operations and consumer agree [signals](#logs-and-signals), capacity, incident routing and [recovery](#plan-for-failure-of-the-edge). | Load, failure and alert exercises missing. | Shared dependency and detection gaps remain. Acceptance unverified. |
| EDGE-THR-004: sensitive traffic or logs exposed | EDGE-REQ-003, 004. GR-002. | Security and consumer protect transport and stored records, and minimise and restrict logs. | Endpoint, access and retention tests missing. | Data exposure remains. Privacy or risk owner and acceptance unverified. |
| EDGE-THR-005: subdomain takeover through a DNS record left pointing at a deleted resource | EDGE-REQ-002, 004. | DNS owner removes or repoints records before deletion and checks for dangling records on a set schedule. | Dangling-record check missing. | Missed records remain exposed. Acceptance unverified. |
| EDGE-THR-006: attack on a Traffic Manager endpoint's direct path | EDGE-REQ-002, 003. GR-001, GR-002. | Consumer and security protect each internet-facing endpoint. Traffic Manager adds no WAF. | Endpoint tests missing. | Exposure remains. Acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| EDGE-REQ-001, 003–005 | [Traffic Manager priority routing](../../patterns/networking/edge-global.md), offline guidance. | Clients connect directly to each site. The platform owns the routing profile. | Site owners provide access controls, certificate renewal, cache controls and safe write handling. Use a separate design for a proxy. |
| EDGE-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md) is buildable. | Possible network dependency only. It does not provide an edge, route, origin isolation or DNS solution. | Origin topology and actual controls unverified. |

## Well-Architected Framework and evidence

This is a platform view only, not certification. Microsoft publishes a
[Front Door service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-front-door).
No full assessment against it is recorded. No pillar behaviour has been tested.

| Pillar | Requirement and decision IDs | Trade-off or gap | What to test or price |
| --- | --- | --- | --- |
| Reliability | EDGE-REQ-004. EDGE-DEC-003, 007. | Edge, DNS and origin failures and recovery targets untested. | Probe failover and DNS cache delay. Do not treat TTL as an RTO. |
| Security | EDGE-REQ-002, 003. EDGE-DEC-002. GR-001, GR-002. | Exposure against reachability. WAF and origin restriction are separate controls. DNS routing provides neither. | WAF false positives, rule matching, origin bypass and TLS. No protection assurance. |
| Cost Optimization | EDGE-REQ-005. EDGE-DEC-003, 005, 006. GR-003. | Shared traffic, logging and allocation need measured costs. | Front Door base fee per profile, requests and data transfer by tier ([billing](https://learn.microsoft.com/en-us/azure/frontdoor/understanding-pricing)), any WAF charges (that page shows no extra charge for custom rules, or for Premium managed rules), probes, logging, operations and any fallback path. |
| Operational Excellence | EDGE-REQ-004. EDGE-DEC-003. | Central change and incident coordination adds dependency. | Coordinate DNS, certificate and endpoint changes and escalation. Agree incident ownership and rehearse the [Traffic Manager runbook](../../runbooks/edge-traffic-management.md). |
| Performance Efficiency | EDGE-REQ-005. EDGE-DEC-001, 004. | Traffic mix, origin latency and limits untested. | Benchmark edge-to-origin latency against direct endpoints, with cache effects. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review traffic, domain, origin paths, capacity, security and support request. | Supply ownership, and certificates or delegation as agreed. Test allowed and denied flows. | [Steps above](#onboard-traffic). Agree the contract and confirm [site prerequisites](../../runbooks/edge-traffic-management.md#prerequisites). |
| Operations | Monitor health, changes, incidents, certificate expiry, capacity and cost. Coordinate recovery. | Maintain origin health and application controls. DNS and security owners operate their dependencies. | Alert routing, support and recovery exercises missing. |
| Change and transition | Assess affected clients, interfaces, versions, DNS, certificates and controls. Stage changes and set rollback triggers. | Test compatibility and migration. DNS owner reviews propagation. | Baseline, migration and rollback plan missing. If rollback is unsafe, stop and escalate. |
| Exceptions and deprecation | Track approval, expiry, notice and affected consumers. | Risk owner accepts exceptions. Consumers migrate. | No approval or notice period agreed. |
| Offboarding | Follow the order below. | Confirm dependencies and ownership transfer, and authorise retirement. | Disposal and retention evidence missing. |

Offboard in this order. Deleting first can leave a DNS name that someone else can
[take over](https://learn.microsoft.com/en-us/azure/security/fundamentals/subdomain-takeover).

1. Remove or repoint the CNAME (canonical name) or alias records that point at
   the Front Door endpoint or Traffic Manager profile or endpoint. Remove
   validation records too. It worked if the names no longer resolve to it.
2. Delete the configuration and access that you are authorised to remove.
   Deleting a Front Door profile also deletes its private endpoints.
3. Keep or dispose of domains, certificates and logs under agreed retention.

## Deployment and guardrails

| Requirement | Pattern and component | Root or entrypoint | Inputs, version and evidence |
| --- | --- | --- | --- |
| EDGE-REQ-002 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), network dependency only. | [Single-service root](../../../infra/terraform/examples/virtual-network/README.md). | Resource group, approved address allocation and tags. Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root. No test run or revision recorded here. Engineering owner. |
| EDGE-REQ-001–005 | [Traffic Manager module](../../../infra/terraform/modules/networking/edge-traffic-management/README.md) | [Isolated example](../../../infra/terraform/examples/edge-traffic-management/README.md) and [mock tests](../../../infra/terraform/modules/networking/edge-traffic-management/tests/baseline.tftest.hcl) | Terraform `>= 1.11, < 2.0`, AzureRM 4.81.0. Supply a dedicated group, name, tags, two approved hostnames and a probe path. Verify live behaviour separately. |

The [hub-and-spoke test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
covered peering only. Engineering and operations must agree protected backend storage,
state ownership, locking, backup and recovery.

Modules remain flat and independent. Cross-domain composition belongs only in
the reference landing zone. Avoid duplicate state ownership and local-state
fallback. Coordinate implementation with the repository owner.

| Requirement and guardrail | Checkov | OPA (Open Policy Agent) and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| EDGE-REQ-002, GR-001: controlled paths | No edge-path check identified. | No edge-path policy or test identified. | No edge-path definition or assignment evidence identified. | [ACR (Azure Container Registry) controls](../../../infra/policy-as-code/ACR.md) are resource-specific, not origin-path coverage. [VNet subnet controls](../../../infra/policy-as-code/VNet.md) cover the VNet dependency only, not edge-to-origin paths. Network and policy owners test flows and commission controls. |
| EDGE-REQ-003, GR-002: encryption and TLS | No edge-specific check identified. | No edge-specific policy or test identified. | No relevant edge definition or assignment evidence identified. | ACR admin checks do not prove TLS. Security and policy owners test actual endpoints and retained data. |
| EDGE-REQ-005, GR-003: taggable resources | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [tests](../../../infra/policy-as-code/checkov/vnet/tests/test_vnet.py). | [VNet rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego). | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json). Assignment unverified. | VNet-only partial coverage, not edge resources. See [limitations](../../../infra/policy-as-code/VNet.md). Governance and policy owners confirm tag support and allocation. |

[Offline checks](../../../docs/architecture/connectivity-desktop-ai/validation.md)
cover routing configuration. Edge-specific guardrail tests, live assignments and enforcement
remain unverified. Record the command, result, date and tested revision for each control.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/edge-traffic-management.md), [profile](../../patterns/networking/edge-global.md) and [runbook](../../runbooks/edge-traffic-management.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | EDGE-STD-005 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | EDGE-STD-005 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | EDGE-STD-007 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | EDGE-STD-010 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | EDGE-STD-009 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | EDGE-STD-011, EDGE-STD-013 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | EDGE-STD-012 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | EDGE-STD-014 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | EDGE-STD-008, EDGE-STD-010, EDGE-STD-014 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and acceptance

These are example gates, subject to owner agreement. They are not approvals.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, interface, requirements and open risks reviewed. | Network architecture owner. Acceptance missing. |
| Architecture approval | Threat model, choices, exceptions, contracts and responsibilities accepted separately. | Architecture, security, engineering and operations. All outstanding. |
| Deployable | Pattern, root, controls, tests, versions and operational arrangements verified. | Engineering, security and operations. All outstanding. |

Environment-specific deployment authorisation, Azure verification and
operational acceptance are separate. None is recorded.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source of truth.
- [ ] Agree contracts, integrations, ownership and all five pillar trade-offs.
- [ ] Review threat model, controls, residual risks and exceptions.
- [ ] Verify patterns, entrypoints, lifecycle controls and actual Azure scope.
- [ ] Run the [onboarding checks](#onboard-traffic) and record the evidence.
- [ ] Rehearse onboarding, change, recovery and offboarding. Obtain separate gate acceptances.
- [ ] Validate links and diagrams, recording revision, commands and evidence.

On 2026-12-08 a manual check matched the relative link targets in this document
and its domain index against repository listings. None were missing. This was not
an automated link check, and no tested revision or command is recorded.

Cited Microsoft Learn pages were read on 2026-12-08 during authoring. No claim
check is recorded, so `sources_checked` is not set. The logical view compares request paths. The controls and Azure deployment still need testing.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| EDGE-OPEN-001 | EDGE-REQ-001–005 | Baseline, business source, criteria, SLO and ownership unknown. | Repository and network owner. | Confirm contract and dated acceptance. Review date TBD. | Open |
| EDGE-OPEN-002 | EDGE-DEC-001, 002, 004–007 | Tier, WAF and Private Link limits are cited. Still unverified: routing methods, probes, origin support and regional availability for the intended use, and non-HTTP options other than Traffic Manager. | Network architect and evidence verifier. | Compare options and test behaviour and limits. | Open |
| EDGE-OPEN-003 | EDGE-THR-001–006 | Threat model, tested paths and residual risk acceptance missing. | Security, network and consumer owners. | Produce assessment and representative positive and negative tests. | Open |
| EDGE-OPEN-004 | EDGE-REQ-001–005 | Verify the DNS pattern and deployed paths. Edge-specific Checkov, OPA and Azure Policy checks, operational evidence and approvals remain open. | Engineering, policy and operations owners. | Supply revision, test results, assignments and separate acceptance. | Open |
| EDGE-OPEN-005 | EDGE-REQ-001–005 | Deployment boundaries depend on the chosen origin path. | Diagram owner. | Verify the deployed path and update the logical view after selecting the origin. | Open |

## Related artefacts and sources

Repository:

- [Regional traffic management](regional-traffic-management-platform.md),
  [DDoS protection](ddos-protection-platform.md),
  [hub-and-spoke platform](hub-spoke-platform.md),
  [network inspection](network-security-inspection-platform.md) and
  [network selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
- [Patterns](../../patterns/networking/README.md),
  [pattern catalogue](../../pattern-catalogue.md) and
  [ADR catalogue](../../standards/decisions/README.md). No accepted edge ADR identified.
- [Traffic Manager runbook](../../runbooks/edge-traffic-management.md) and
  [test handover](../../../docs/architecture/connectivity-desktop-ai/claude-handover.md#edge-traffic-management).
- Workload compositions consuming this platform: none identified.

Microsoft Learn:

- [Azure Front Door overview](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview) (EDGE-SRC-004).
- [Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
  and [Front Door service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-front-door).
- Front Door [WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview),
  [Private Link](https://learn.microsoft.com/en-us/azure/frontdoor/private-link),
  [origin security](https://learn.microsoft.com/en-us/azure/frontdoor/origin-security),
  [security and logging](https://learn.microsoft.com/en-us/azure/frontdoor/secure-front-door),
  [health probes](https://learn.microsoft.com/en-us/azure/frontdoor/health-probes),
  [high availability](https://learn.microsoft.com/en-us/azure/frontdoor/high-availability),
  [billing](https://learn.microsoft.com/en-us/azure/frontdoor/understanding-pricing),
  [routing limits](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-routing-limits)
  and [classic retirement](https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq).
- Traffic Manager [overview](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-overview),
  [how it works](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works),
  [monitoring](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring)
  and [FAQ](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-faqs).
- [Prevent subdomain takeover](https://learn.microsoft.com/en-us/azure/security/fundamentals/subdomain-takeover).

## Source verification boundary

The [RA claim record](../../../sources/claims/edge-connectivity-traffic-management-platform.yaml) records the independent product-source review and unresolved conditions for this architecture.
The [standard claim record](../../../sources/claims/edge-traffic-management.yaml) has a separate scope.
The review remains partial. The companion record identifies unsupported or conflicting evidence.
Native quotation retrieval was unavailable. A successful native quotation check is not claimed.
Source support, quotation matching, architecture approval and live verification are separate.
Keep the source-check date unset while the recorded verification gaps remain.
