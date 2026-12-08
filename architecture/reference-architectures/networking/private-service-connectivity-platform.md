---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private service connectivity and DNS platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not verified end-to-end |
| Version | 0.1 |
| Domain | Networking; security, governance and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository review and Microsoft source opened and checked |

## Business need and platform outcome

The [programme](../../../TODO.md) requests reusable private service
connectivity and DNS. The recommended platform outcome is an agreed path and
name-resolution interface between eligible consumer networks and supported
services. It is not a workload application, data design or evidence that any
consumer can connect. Business sponsor and measurable outcomes are unverified.

## Applicability and boundaries

Use when consumers require private access to a service and the service, region,
endpoint type and client network support the chosen design. This platform
recommends endpoint lifecycle and DNS integration; service authentication,
authorisation, data protection and workload composition remain with service
and consumer owners. Hybrid connectivity, full DNS product selection, ingress
and application design are outside scope.

Assume an approved network path, address capacity, endpoint approval and
service-specific DNS requirements can be supplied. The platform and service
owners must confirm support, quotas, ownership and regional availability
before onboarding. Unsupported private access or necessary public access
needs a documented exception, not an assumed workaround.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended eligible client networks, service names, endpoint requests, DNS resolution and approval hand-off; versions and eligibility TBD. | Network, DNS, service and consumer owners; agreement unverified. |
| Variants and prerequisites | Endpoint in a shared or consumer network; DNS zones, links and forwarding according to actual service and client design. Address capacity, routes and endpoint approval required. | Network and service owners; supported variants unverified. |
| Service expectations | Availability, DNS response, support, capacity, RTO, RPO and recovery targets TBD; no commitment. | Owners and agreement unverified. |
| Ownership and boundaries | Platform would operate agreed endpoint and DNS components; service owner controls service access and public setting; consumer verifies client behaviour. | Actual split, escalation and service-level agreements TBD. |

## Requirements and traceability

These requirements are scoped to this and existing guardrails, not
invented enterprise approvals. Acceptance criteria, source-of-truth ownership
and a shared machine-readable traceability model are unverified.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| PSC-SRC-001 | [Programme](../../../TODO.md), private connectivity and DNS topic. | Repository, 2026-12-08; business requirements unverified. |
| PSC-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Existing repository requirements; applicability assessed here. |
| PSC-SRC-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), [workload design](hub-spoke-landing-zone.md), [networking register](../../capabilities/azure-domain-register.yaml). | ADR Recommended, 2026-12-07; design 0.1 and register v1; not acceptance or deployment evidence. |
| PSC-SRC-004 | [Microsoft private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration). | Opened and checked 2026-12-08; supports private endpoint DNS and peered-network design with caveats. |
| PSC-SRC-005 | [Microsoft private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns). | Opened and checked 2026-12-08 for zone sharing and `NXDOMAIN` behaviour. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design, decision and pattern links | Validation and evidence |
| --- | --- | --- | --- | --- |
| PSC-REQ-001 | Provide private endpoint and DNS interface for eligible clients (PSC-SRC-001, 003). | Service/region support, onboarding and resolution criteria TBD. | PSC-DEC-001–002; no endpoint/DNS pattern exists. | Test names and connections from each representative client network; evidence missing; network/service owners. |
| PSC-REQ-002 | Control private and public paths, including exceptions (PSC-SRC-002). | GR-001 approved flow matrix; private endpoints and public disablement default where supported; approvals TBD. | PSC-DEC-001; endpoint and public setting are separate. | Verify endpoint approval, expected denials and actual public setting; unverified; security/service owners. |
| PSC-REQ-003 | Protect data and identities on service paths (PSC-SRC-002). | GR-002 approved encrypted transport and authorisation; service criteria TBD. | PSC-DEC-001; service identity external. | Test TLS or approved transport and denied identity; missing; service/security owners. |
| PSC-REQ-004 | Maintain reliable DNS and endpoint lifecycle (PSC-SRC-001). | SLO, RTO, RPO, change and recovery criteria TBD. | PSC-DEC-002; operating model. | DNS failure, restoration and endpoint change tests missing; DNS/operations owners. |
| PSC-REQ-005 | Manage resource cost, capacity and scale (PSC-SRC-001–002). | GR-003 tag keys where supported; approved values, traffic and budget TBD. | PSC-DEC-003. | Verify effective tags, limits, resolution performance and cost; no evidence; governance/network owners. |

| Artefact or record and stable ID | Version or revision | Provenance and source of truth | Related IDs and existing links | Owner and verification |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–005, PSC-DEC-001–003 | This design 0.1 | Request and repository guardrails; approved requirements record unverified. | See requirements and lifecycle mappings. | Network owner to confirm. |
| ADR-0001 | 2026-12-07 | [ADR](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. | PSC-DEC-001–002; decision owner unconfirmed. | Architecture owner to review. |
| Endpoint/DNS pattern and module | Register v1 identifies planned path. | [Networking patterns](../../patterns/networking/README.md); no endpoint/DNS pattern or implementation identified. | PSC-REQ-001–002, 004. | Engineering and repository owners to agree boundary and version. |
| VNet dependency | Pattern 0.1, buildable; [module source](../../../infra/terraform/modules/networking/virtual-network/README.md) and [root](../../../infra/terraform/examples/virtual-network/README.md) exist. | Not verified end to end; revision and tests unverified. | PSC-REQ-001; the module creates no endpoint or DNS. | Repository/engineering owners record tested revision. |
| GR-001–003 and control/test evidence | Repository guardrails; working-tree revision unverified. | [VNet control notes](../../../infra/policy-as-code/VNet.md) are partial, not endpoint/DNS controls. | PSC-REQ-002–003, 005. | Policy owner to establish applicable coverage, command, date and revision. |

## Platform architecture

### Topology and flows

**Diagram placeholder — private connectivity and DNS logical
view, design.** Show consumer and peered networks, a separately placed private
endpoint, DNS zone/resolution path and optional forwarding, external service,
management/approval flows and trust boundaries. Distinguish shared and
consumer ownership, recommendations and external dependencies. Editable source and
render are missing; do not put the service itself inside the endpoint subnet.

The Microsoft source checked during authoring discusses private endpoint DNS
integration and peered networks, including caveats. Local design must evaluate
those caveats for the chosen service and resolver rather than assuming one DNS
zone or forwarding configuration fits all services or clients.

1. Consumer resolves the normal service name via its configured resolver;
   the intended DNS chain and private answer must be established and tested.
2. Consumer sends traffic over an approved network path to the endpoint; the
   endpoint connection requires the relevant service-side approval. The
   service separately authenticates and authorises the caller.
3. Operators manage endpoint, DNS records/links and service settings through
   scoped management interfaces. Monitoring and policy are external
   dependencies, not implicit results of endpoint creation.

Private endpoint placement is a network interface decision, not a statement
that the target service is deployed into that subnet. A private endpoint is
not a service endpoint; this selects neither service endpoints nor
public endpoints as equivalents. Endpoint creation alone does not prove DNS
resolution, path reachability, service authorisation or disabled public
access. No integrated baseline, endpoint deployment or tested connectivity is
evidenced.

For each service, the DNS owner should inventory the client-facing names,
service-specific private zone and record requirements, endpoint lifecycle,
zone ownership and every resolver hop. For Azure clients, assess zone links
and custom resolver forwarding; for external clients, assess the conditional
forwarding path into Azure. Confirm the correct forwarding zone and record
behaviour against the selected service's current documentation. Avoid
assuming that peering alone supplies name resolution.

Microsoft documents these rules and behaviours:

- Point conditional forwarders at the recommended public zone name, for example
  `database.windows.net`, not `privatelink.database.windows.net`
  (PSC-SRC-004).
- Do not share a private DNS zone linked to one Azure service with private
  endpoints of a different Azure service. Doing so deletes the initial A record
  (PSC-SRC-005).
- A linked private zone can answer `NXDOMAIN` for a resource whose private
  endpoint is registered elsewhere, because the zone holds no record for it
  (PSC-SRC-005). Inventory such resources before linking a zone. Assess the
  fallback to internet option for this case; its conditions were not checked
  here.

Review competing endpoint records, record deletion on endpoint changes, and
clients needing both private and public destinations. A private zone without an
appropriate record can affect resolution; public fallback, record lifecycle and
cross-network behaviour are service- and configuration-dependent and unverified
here. Test answers, negative responses and recovery from every relevant
resolver context before relying on a shared zone. The checks in this paragraph
are local design checks, not claims that one particular DNS configuration is
universally correct.

### Azure DNS Private Resolver

[Azure DNS Private Resolver](https://learn.microsoft.com/azure/dns/dns-private-resolver-overview)
is a managed service for DNS resolution between Azure virtual networks and
on-premises environments, without running custom DNS servers. Microsoft states:

- An inbound endpoint gives on-premises or other private clients an IP address
  to forward queries to, for example to resolve Azure private DNS zones.
- An outbound endpoint and a forwarding ruleset send matching queries from
  linked virtual networks to other DNS servers. The longest suffix match wins.
- Resolution between Azure and on-premises needs ExpressRoute or a VPN.
- Each endpoint needs its own delegated subnet, from /28 to /24.
- A resolver uses one virtual network in its own region. Encrypted virtual
  networks, IPv6-enabled subnets and ExpressRoute FastPath are not supported.

Recommended: consider it where hybrid or conditional forwarding is needed,
instead of self-managed DNS servers. Agree DNS ownership, endpoint placement,
regional failover and forwarding loops before use. Limits, regions and cost
need checking. No resolver is deployed or implemented in this repository.

### Components, standards and interfaces

| Building block or service | Platform role and requirement IDs | Interface, standard or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Private endpoint | Recommended private path; PSC-REQ-001–003 | Service-specific resource, subresource, network placement and connection approval; service capability must be checked. | Network/service owners; no component or deployment evidence. |
| DNS zones, links and resolver | Resolve intended service names; PSC-REQ-001, 004–005 | Service-specific zone/record and client resolution path; forwarding and on-premises dependencies where applicable. | DNS owner; PSC-SRC-004, configuration unverified. |
| Service public setting and identity | Restrict alternate paths and authorise callers; PSC-REQ-002–003 | Separate service configuration and roles; endpoint does not supply these. | Service and identity owners; configuration unverified. |
| Connectivity, telemetry and tags | Provide route, operations and attribution; PSC-REQ-001, 004–005 | [Hub platform](hub-spoke-platform.md), monitoring and governance dependencies. | Network/operations/governance owners; integration unverified. |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Endpoint placement, scope, region and address capacity | Enterprise supplies approved scope; network owner plans placement; service owner approves. | [Landing-zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md); no composition. |
| Identity | Endpoint management and service authorisation | Identity team provides scoped access; service owner approves permissions; consumer uses authorised identity. | Access and approval evidence missing. |
| Networking | Routes, peering and client resolution | Network/DNS teams provide agreed path; consumers verify from each client context. | Connectivity and effective resolution unverified. |
| Governance | GR-001–003, policy and exceptions | Governance/security review control scope; service owner records any public access exception. | No live assignment or exception evidence. |
| Monitoring | Endpoint state, DNS failures and escalation | Operations defines signals and recovery; service and consumer teams report impact. | Monitoring, retention and on-call unverified. |

## Technical design and decisions

The [workload design](hub-spoke-landing-zone.md) describes workload
composition; this owns the shared endpoint and DNS contract.
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) remains
Recommended. Its private-access and public-disablement defaults are local
guardrail recommendations, not universal Microsoft product requirements.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| PSC-DEC-001 | PSC-REQ-001–003 | Default to private endpoints for supported services and disable public access where configurable, with separately approved exceptions. Private connectivity adds endpoint and operational costs; service authorisation remains required. | Recommended; ADR-0001 and GR-001/002; actual service support and settings unverified. | Network, service and security owners unconfirmed. |
| PSC-DEC-002 | PSC-REQ-001, 004 | Design DNS with endpoint placement and every intended client resolution path. Shared DNS reduces duplication but increases blast radius and change coordination. | Recommended; PSC-SRC-004; no chosen resolver or tested records. | DNS/network owners unconfirmed. |
| PSC-DEC-003 | PSC-REQ-004–005 | Measure DNS and endpoint capacity, monitor changes, tag supported resources and allocate shared costs. | Recommended; GR-003; targets and evidence missing. | Operations/FinOps owners unconfirmed. |

Any exception must identify scope, reason, risk, compensating controls,
approver, review or expiry and approval evidence; no exception is approved.
For service-specific DNS and public-access behaviour, obtain current primary
source verification before design; PSC-SRC-004 does not prove universal
service behaviour.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Endpoint in shared network | PSC-REQ-001, 004; PSC-DEC-002 | Shared operational ownership and approved client paths. | Central dependency; routing, DNS and blast radius need testing. |
| Endpoint in consumer network | PSC-REQ-001, 004; PSC-DEC-002 | Consumer isolation or ownership needs. | More distributed endpoints and lifecycle work; DNS coordination still required. |
| Public access by exception | PSC-REQ-002; PSC-DEC-001 | Private path unsupported or justified. | Additional exposure; compensating controls and formal approval required. |
| Service endpoint or other connectivity | PSC-REQ-001–002; PSC-DEC-001 | Service-specific requirements favour another design. | Different security and DNS model; assess primary service documentation and guardrail exception, not an interchangeable endpoint. |

## Security and threat model

Assets include DNS records, endpoint connections, service data paths and
management permissions. Boundaries include client-to-resolver,
client-to-endpoint, endpoint-to-service and operator-to-management. A formal
threat assessment and accepted residual risks were not identified.

| Threat or risk ID | Requirement and control or guardrail IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| PSC-THR-001: wrong DNS answer or stale record directs clients incorrectly | PSC-REQ-001, 004; [GR-001](../../guardrails/GR-001-network-isolation.md) | DNS owner controls records, links and change review; consumer validates intended resolution. | Test each resolver/client path, negative answers and recovery; evidence missing. | Stale or conflicting records; acceptance unverified. |
| PSC-THR-002: unintended public or unauthorised service path | PSC-REQ-002–003; GR-001, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Service/security owners review endpoint approval, public setting, identity and transport independently. | Test approved/denied connections, public exposure and authorisation; missing. | Service-specific bypass risk; acceptance unverified. |
| PSC-THR-003: DNS or endpoint failure affects multiple consumers | PSC-REQ-004–005 | Operations owner assesses shared dependencies, capacity and recovery. | Failure, restoration and load exercises missing. | Recovery risk and owner acceptance unverified. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies, parameters, variant or gap |
| --- | --- | --- | --- |
| PSC-REQ-001–002, 004 | No private endpoint/DNS pattern identified; register path planned. | Platform owns integration, resolution and end-to-end tests. | Define service/subresource, endpoint placement, DNS ownership and approval with engineering owner. |
| PSC-REQ-001 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable. | Network dependency only: one VNet and its listed subnets; no endpoint, DNS or connectivity. | Address capacity, supplied security groups and separate network controls. |
| PSC-REQ-003, 005 | No generic service authorisation, DNS operation or endpoint cost pattern identified. | Service and governance dependencies remain external. | Confirm service-specific controls, telemetry and allocation. |

## Well-Architected Framework and evidence

This is a platform design lens, not certification. PSC-SRC-004 was checked
during authoring for DNS integration context; recommendations and targets
below are local recommendations.

| Pillar | Requirement and decision IDs, and evidence | Trade-off or gap | Related service guidance |
| --- | --- | --- | --- |
| Reliability | PSC-REQ-004, PSC-DEC-002; PSC-SRC-004. | Shared DNS failure domain; recovery and targets unverified. | [Private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration). |
| Security | PSC-REQ-002–003, PSC-DEC-001; GR-001/002. | Private connectivity does not replace identity, encryption or public-setting review; tests missing. | PSC-SRC-004 for DNS; service-specific security claims unverified. |
| Cost Optimization | PSC-REQ-005, PSC-DEC-003; GR-003. | Shared versus distributed endpoint cost and attribution unmeasured. | Pricing and service limits unverified. |
| Operational Excellence | PSC-REQ-004, PSC-DEC-002; operating model. | Record and endpoint lifecycle spans teams; runbooks missing. | PSC-SRC-004 for DNS integration context. |
| Performance Efficiency | PSC-REQ-005, PSC-DEC-003. | DNS and network path capacity depend on client and service; no benchmark. | Regional support and limits unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review placement, address capacity, DNS path and endpoint lifecycle. | Service owner confirms support, connection approval and public setting; consumer provides names and representative clients. | Contract and positive/negative tests unverified. |
| Operations | Monitor endpoint state, DNS and changes; restore shared components. | Service owner handles service access; consumer reports impact and tests recovery. | SLOs, alert routes and runbooks missing. |
| Change and transition | Inventory affected clients and records, assess compatibility, stage changes and set rollback triggers. | Consumers test resolution and access; service owner approves changes. | Migration and rollback feasibility unverified; stop and escalate if reversal is unsafe. |
| Exceptions and deprecation | Track approval, expiry, notice and dependency inventory. | Accountable owner accepts risk; consumers migrate. | Approvals, notice and support period missing. |
| Offboarding | Remove authorised links, records and endpoints only after dependency review; retain or dispose records as agreed. | Service and consumer owners confirm no remaining dependency and authorise removal. | Evidence and retention policy unverified. |

## Deployment and guardrails

| Requirement ID | Pattern and component | Deployment root or Terragrunt entrypoint | Inputs, dependencies and version | Validation evidence, status and owner |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–005 | Endpoint/DNS module and pattern not identified; register names a planned path. | No runnable endpoint/DNS root identified; [landing-zone composition](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold. | Service support, endpoint approval, DNS, routes, identity, region, tags and protected state required; versions TBD. | No local integration tests or Azure deployment evidence; engineering owner. |
| PSC-REQ-001 | [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md), separate dependency only. | [Single-service VNet root](../../../infra/terraform/examples/virtual-network/README.md); no VNet Terragrunt unit identified. | IPv4 address space, resource group, region and tags; Terraform 1.9+, AzAPI 2.x and AzureRM 4.x per root; protected backend required. | Not verified end to end; no connectivity evidence; engineering owner. |

Modules are flat, do not call siblings, and cross-domain composition belongs
only in the reference landing zone. Agree backend ownership, locking,
recovery and state migration before use; do not use a local-state fallback or
let multiple states manage one resource. Coordinate implementation through
the repository owner.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, evidence, gap and owner |
| --- | --- | --- | --- | --- |
| PSC-REQ-001–002, GR-001: private paths and DNS | No generic endpoint/DNS check identified. | No generic endpoint/DNS policy/test identified. | Generic definition and assignment not established. | ACR-specific checks do not prove other service coverage; network/policy owners test actual paths, DNS and public setting. |
| PSC-REQ-003, GR-002: encrypted transport | No generic endpoint/DNS transport check identified. | No generic endpoint/DNS transport policy/test identified. | Service-specific definition and assignment unverified. | Verify actual service transport and identity; security/policy owners. |
| PSC-REQ-005, GR-003: tag metadata | Endpoint/DNS-specific check not identified; [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) is VNet-only. | Endpoint/DNS-specific policy/test not identified; VNet [rule](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [test](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego) are partial. | Endpoint/DNS definition and assignment unverified; [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json) defaults to Audit and assignment is unverified. | VNet checks do not cover endpoint/DNS resources or prove approved values/cost allocation; [notes](../../../infra/policy-as-code/VNet.md). No tests run here; policy/governance owners. |

Control files are neither test evidence nor proof of equivalent scope, live
assignment or enforcement. Service-specific exceptions and non-taggable
resource attribution need separate review.

## Promotion gates and acceptance

These gates are examples subject to repository-owner agreement, not approved
governance statuses.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Are scope, requirements, service contract, sources and gaps reviewable? | Network/architecture owners; review unverified. |
| Architecture approval | Are DNS, service, security, operations and residual risks accepted? | Architecture, security, service and operations reviewers; approvals missing. |
| Deployable | Are implementations, dependencies, tests, controls and runbooks verified? | Engineering, security and operations reviewers; evidence missing. |

Approval, deployability and separately authorised environment verification
are distinct. Architecture approval does not require deployment in every
environment and does not prove a working endpoint.

## Validation checklist

- [ ] Confirm service support, sources, owners, measurable criteria and contract.
- [ ] Review endpoint placement, client DNS paths, controls and threat model.
- [ ] Test approved and denied access, DNS answers, public setting and service identity after authorisation.
- [ ] Assess all WAF pillars, capacity, cost, recovery and service-specific limits.
- [ ] Verify implementation and guardrail lifecycle tests at a recorded revision.
- [ ] Agree change, rollback, offboarding and separate promotion reviews.

## Open items

| Item ID | Related requirement, decision or guardrail ID | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| PSC-OPEN-001 | PSC-REQ-001, PSC-DEC-001–002 | No agreed service contract, endpoint placement, DNS ownership or client inventory. | Network/DNS/service owners | Agree variants, interface and acceptance with consumers; date TBD. | Open |
| PSC-OPEN-002 | PSC-REQ-002–003, GR-001–002 | Service support, public settings, transport, identity and exceptions not verified. | Service/security owners | Verify primary service sources and test permitted and denied paths after authorisation. | Open |
| PSC-OPEN-003 | PSC-REQ-001–005, GR-001–003 | Endpoint/DNS pattern, deployment and full lifecycle controls missing. | Repository, engineering and policy owners | Implement and test within role boundaries; revision/date TBD. | Open |
| PSC-OPEN-004 | PSC-REQ-004–005 | DNS recovery, monitoring, cost and capacity targets unagreed. | DNS/operations/FinOps owners | Exercise failure, restoration and allocation after agreement; evidence TBD. | Open |
| PSC-OPEN-005 | PSC-SRC-004 | Source opened and checked 2026-12-08; service-specific caveats and limits remain unverified. | Evidence verifier/network owner | Check chosen service behaviour and limits; date TBD. | Open |

## Related artefacts and sources

- [Domain register](../../capabilities/azure-domain-register.yaml);
  [hub platform](hub-spoke-platform.md); [workload design](hub-spoke-landing-zone.md).
- [Networking pattern index](../../patterns/networking/README.md);
  [VNet pattern](../../patterns/networking/virtual-network.md);
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
  does not select private endpoint/DNS products; no dedicated service guide identified.
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md);
  [GR-001](../../guardrails/GR-001-network-isolation.md),
  [GR-002](../../guardrails/GR-002-encryption-and-tls.md),
  [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- Microsoft Learn: [private endpoint DNS integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration)
  and [private endpoint DNS](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns),
  opened and checked 2026-12-08; behaviour untested and limits unverified.
