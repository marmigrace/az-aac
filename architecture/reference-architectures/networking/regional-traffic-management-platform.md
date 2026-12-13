---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Regional traffic management platform

This is a design for spreading traffic across backends in one Azure region. It
is guidance only. Candidate private Load Balancer code and mock tests exist,
while nothing here has been tested in Azure.

- **Use it if** you need regional entry for web traffic, or for internal TCP
  (Transmission Control Protocol) or UDP (User Datagram Protocol) traffic.
- **Do not use it for** routing across regions or Kubernetes ingress.
- **Decide** which [service](#which-service), whether the frontend is internal
  or public, and who owns certificates, firewall rules and backends.
- **Next**, answer the inputs in the
  [service contract](#business-need-scope-and-contract). Then follow the build
  path for your service.
- **Check first:** a restrictive network rule or a default route can break the
  service. Read [rules you must keep](#rules-you-must-keep-application-gateway)
  for the gateway, or the
  [Load Balancer build path](#build-path-standard-load-balancer).

## Which service

Check the rows in order. Stop at the first one that matches.

| Traffic | Choose |
| --- | --- |
| Routing across regions or a content delivery network | Stop. Take it to architecture review. See the [edge platform](edge-connectivity-traffic-management-platform.md). |
| HTTP or HTTPS web or API traffic, from the internet or internal | Application Gateway WAF v2. WAF means web application firewall. |
| Internet traffic that is not web or API | Stop. Take it to architecture review. |
| Internal TCP or UDP that needs regional load distribution | Standard Load Balancer |
| Anything else | Stop. Take it to architecture review. |

This follows the
[networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md).
A public Load Balancer frontend for non-web traffic is not a default. It needs
that architecture review first. Using both services in one path needs its own
end-to-end justification.

## Document information

| Field | Value |
| --- | --- |
| Version | Design 0.1, 2026-12-08 |
| Domain | Networking, with security and management dependencies |
| Audience | Platform architects |
| Status | A recommendation, not a deployment or approval |
| Accountable owner and baseline deployment | Unverified |
| Sources | Product-source review on 2026-12-13 opened all 19 original pages and four supplemental pages. Native quotation retrieval failed. See the [verification boundary](#source-verification-boundary). |

## Business need, scope and contract

Workload teams need a regional front door with health checks, so that one failed
backend does not take the application down.

Global routing and Kubernetes ingress are outside this regional design. Global
exception candidates are assessed in the
[edge platform](edge-connectivity-traffic-management-platform.md). Workload
owners keep responsibility for application authentication and backend design.

| Contract element | Recommendation and gaps |
| --- | --- |
| Consumers and interfaces | Workload teams request regional listeners, backend pools and health checks. Clients use the agreed HTTP(S) or TCP/UDP interface. API versions and eligible consumers are unagreed. |
| Variants | Application Gateway WAF v2 for HTTP(S). Standard Load Balancer for internal TCP/UDP. |
| Inputs the adopter supplies | Region, subnets, ports, exposure, backend ownership, health path, certificate, outbound method, capacity, log destination and retention, and recovery needs. Verify SKU (product tier), zones, protocol and region support. |
| Expectations | Availability, latency, throughput, support hours and recovery targets are unverified. No service commitment is made. |
| Responsibilities | The network platform team recommends configuration and monitoring. The consumer operates backends and says what healthy means. Security, DNS (Domain Name System), certificate and landing-zone teams supply dependencies. Actual owners and escalation are unagreed. |

## Requirements and traceability

| Source ID | Source |
| --- | --- |
| RT-SRC-001 | [Networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md). It is a selection source, not a workload requirements baseline. |
| RT-SRC-002 | The "Regional traffic management" row in the [resource coverage register](../../../COVERAGE.md). It asks for design coverage of both services, not for deployment. |
| RT-SRC-003 | Repository guardrails [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). |

Acceptance criteria, source revisions and a shared traceability model are
unverified.

The requirements below are recommended from RT-SRC-001 to RT-SRC-003. They are
not agreed workload requirements.

| ID and source | Requirement and recommended design decision | Validation and owner |
| --- | --- | --- |
| RT-REQ-001 (RT-SRC-001, RT-SRC-002) | Separate web inspection from regional transport distribution (RT-DEC-001). | Consumer tests protocol, routes and feature compatibility. Evidence absent. |
| RT-REQ-002 (RT-SRC-003) | Restrict paths and protect transport (RT-DEC-002, GR-001, GR-002). | Network and security test allowed, denied and bypass paths, TLS (Transport Layer Security) and renewal. Evidence missing. |
| RT-REQ-003 (RT-SRC-001, RT-SRC-002) | Design health and recovery around backend failure (RT-DEC-003). | Consumer and operations agree failure scenarios and test them. Targets missing. |
| RT-REQ-004 (RT-SRC-003) | Plan capacity and cost allocation (RT-DEC-003, GR-003). | Network and finance load test, and verify tags and cost. Evidence missing. |
| RT-REQ-005 (RT-SRC-002) | Establish operations and implementation evidence (RT-DEC-003). | Candidate [pattern](../../patterns/networking/loadbalancing-regional.md), mock tests and [runbook](../../runbooks/regional-traffic-management-operations.md) exist for private Load Balancer. Application Gateway code and Azure tests remain missing. |

RT-DEC-001 to RT-DEC-003 are recommendations in this design, not accepted
architecture decision records (ADRs).
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended. It is relevant to network dependencies and does not approve
ingress. The source of truth for implementations and tests, revisions and
acceptance are unverified.

## Platform architecture and decisions

The choice of frontend determines where the client TLS session ends.

![Application Gateway opens a second HTTPS connection. Standard Load Balancer distributes a TCP flow without terminating TLS.](../../diagrams/regional-ingress-paths.drawio.svg)

For the gateway path, test both certificates and the backend hostname. For the load balancer path, test TLS at the application.

[Edit the logical view in draw.io](../../diagrams/regional-ingress-paths.drawio). Design example, 12 December 2026.

1. Clients resolve an agreed name and reach the regional frontend.
2. The gateway or load balancer forwards traffic to consumer backends.
3. Health probes check backends separately from client traffic.
4. Operators change configuration through a privileged control plane.
5. Logs and metrics go to enterprise monitoring.

Network and DNS teams provide connectivity and name resolution. Security
provides certificate and access standards. Governance provides policy scope and
tag values. No actual topology or integration is evidenced.

### Decisions

| ID | Decision | Behaviour is untested |
| --- | --- | --- |
| RT-DEC-001 | Application Gateway WAF v2 for HTTP(S). Standard Load Balancer for internal TCP/UDP. See [which service](#which-service). | They are alternatives, not interchangeable controls. |
| RT-DEC-002 | Prefer an internal frontend. Document the allowed paths for either choice and restrict direct access that bypasses the frontend. A public frontend also needs a written justification and a DDoS (distributed denial-of-service) protection decision. | See [DDoS Protection platform](ddos-protection-platform.md). |
| RT-DEC-003 | Choose zone and capacity options for the region. Test probe failure, backend drain, scale and recovery. | Health probes cannot detect every application failure. |

GR-001 prefers private endpoints only where the service supports them. Public
exposure or unsupported controls need documented approval, compensating controls
and an expiry date. GR-002 applies to both client and backend paths. Network and
security owners verify this.

### Application Gateway WAF v2

Application Gateway handles listeners, host and path rules, backend settings,
probes and TLS termination. It can encrypt again to the backend. See the
[gateway overview](https://learn.microsoft.com/azure/application-gateway/overview)
and
[WAF overview](https://learn.microsoft.com/azure/web-application-firewall/ag/ag-overview).

- The gateway also has a
  [TCP/TLS proxy](https://learn.microsoft.com/en-us/azure/application-gateway/tcp-tls-proxy-overview).
  WAF does **not** inspect traffic on those listeners. The gateway is not a UDP
  load balancer.
- WAF checks the initial WebSocket upgrade request, but not the messages after
  it. The application must validate and authorise those messages
  ([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-application-gateway)).

#### Rules you must keep (Application Gateway)

These apply to a standard deployment. Source:
[infrastructure configuration](https://learn.microsoft.com/en-us/azure/application-gateway/configuration-infrastructure).

| Area | Rule |
| --- | --- |
| Subnet | Dedicated to application gateways. No other resource type. Do not use `GatewaySubnet`. |
| Subnet size | A `/24` is recommended for v2. It must hold the maximum instance count, any private frontend address and five Azure reserved addresses. |
| Inbound | Allow client sources to the listener ports. Allow the `GatewayManager` service tag to ports 65200-65535. |
| Inbound probes | Allow the `AzureLoadBalancer` service tag. Do not override it with a deny rule. |
| Platform ports | Do not block TCP 65502 and 54321 or UDP 12345. |
| Outbound | Do not deny outbound traffic, including to the internet. |
| Routes | A `0.0.0.0/0` route through a virtual appliance, hub or on-premises is **not supported**. This includes one learned through BGP (Border Gateway Protocol). |
| DNS | A custom DNS server must also resolve public internet names. |

A network security group (NSG) can block all other inbound traffic. The
repository
[virtual network pattern](../../patterns/networking/virtual-network.md) requires
an NSG on this subnet, so include these rules in it. A hub-and-spoke design often
adds a default route to a firewall. Check the gateway subnet before you attach
one. Microsoft also recommends no user-defined routes on this subnet, because
they can break backend health, logs and metrics.

[Private deployment](https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-private-deployment)
(network isolation) relaxes the NSG and route rules:

- For this WAF v2 design, use the Network Isolated deployment tier or the network isolation feature registration. The [Accelerated preview tier](https://learn.microsoft.com/en-us/azure/application-gateway/deployment-tier) does not currently support WAF.
- The subnet must be delegated to `Microsoft.Network/applicationGateways`.
- The only required NSG rule is inbound from `AzureLoadBalancer`. Client and
  backend traffic still need to be allowed if you add deny rules.
- A private-only frontend cannot reach the internet by itself. Add an outbound
  path for public backends, certificate revocation checks or a public Key Vault.
- A private-only frontend does not support Private Link configuration.
- A backend or Key Vault private endpoint reached over global virtual network
  peering is not supported. Traffic is dropped.

A standard v2 deployment needs a public frontend IP configuration. If the
gateway must be private only, use private deployment.

#### Build path: Application Gateway

Record each result as evidence. No step here has been run.

1. Agree the inputs. Done when each has a named owner.
2. Create the subnet, NSG and any route table from the rules above. Done when
   they exist and match the rules table.
3. Create the certificate and identity (see
   [certificates](#certificates-and-tls)). Done when the certificate is in Key
   Vault and the identity can read the secret using its assigned role.
4. Create the gateway with its frontend, listeners, rules, backend pool, backend
   settings and health probe. Done when:
   - the gateway reports a successful state
   - a client receives the expected certificate
   - backend health shows **Healthy**
   - a client request succeeds.

   The [default probe](https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-probe-overview)
   accepts HTTP 200 to 399. A redirect to a sign-in page can mask an outage.
   For a named HTTPS site, attach a custom probe to its backend settings.
   Use the site's host name for the Host header and TLS Server Name Indication.
   Choose a readiness path and require HTTP 200.
5. Attach a WAF policy with the latest Default Rule Set (DRS). That was
   [DRS 2.2](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/application-gateway-crs-rulegroups-rules)
   when read. Older Core Rule Set (CRS) versions are legacy.
6. Turn on [logs and alerts](#logs-and-alerts). Done when a test request appears
   in the access log.
7. Tune, then set WAF to **Prevention** mode. Use a safe test request
   that should trigger a block. Check the configured response, matching WAF
   log and a successful normal request. A single managed rule match can
   contribute to an anomaly score without triggering a block.
8. Run the [acceptance tests](#acceptance-tests).

**Detection mode logs threats but does not block them.** Require Prevention mode
before production exposure. Microsoft advises a short Detection period in
production to tune a new WAF. Allow that only as an approved exception with a
named owner and an end date.

Keep exclusions and exceptions narrow. Consider rate-limit rules. Set the latest
predefined TLS policy. Clients and backends must use TLS 1.2 or higher.

### Standard Load Balancer

Standard Load Balancer distributes TCP and UDP flows using a frontend, rules, a
backend pool and a health probe. It does **not** terminate TLS or provide a web
firewall. Applications must protect their own protocol and credentials. See the
[Load Balancer overview](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview).

#### Build path: Standard Load Balancer

Record each result as evidence. No step here has been run.

1. Agree the inputs. Done when each has a named owner.
2. Associate an NSG with the backend subnet (VNET-STD-002). A network
   interface rule alone cannot meet the subnet requirement. If both scopes
   have rules, check the effective permissions. Test that only the agreed
   client sources and ports can reach the application.
3. Keep probes allowed. IPv4 probes come from `168.63.129.16`, covered by the
   `AzureLoadBalancer` service tag. An explicit deny rule can override the
   default allow. Allow the probe in the guest firewall too.
4. Create the frontend (internal and zone redundant where the region supports
   it), backend pool with at least two instances, probe and rules. Prefer an HTTP
   or HTTPS probe that reflects application health. Done when the health probe
   status metric shows every instance up and a client connects. Load Balancer
   [HTTP and HTTPS probes](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview)
   require HTTP 200. A redirect fails the probe.
5. If outbound access is needed, choose an explicit method. Check the source address
   from each backend against the destination's allow list. If outbound
   access is prohibited, verify that a test connection fails.
6. Turn on [logs and alerts](#logs-and-alerts).
7. Run the [acceptance tests](#acceptance-tests). Check the backend return path
   and zone behaviour separately.

For outbound access, new virtual networks created with API versions released
after 31 March 2026 use private subnets by default. Backends there need an
[explicit outbound method](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
to reach public endpoints:

- a NAT (network address translation) gateway, which Microsoft recommends for
  most cases. See [NAT Gateway platform](nat-gateway-platform.md).
- outbound rules on a Standard **public** load balancer. An internal load
  balancer does not support them.
- a public IP address on the network interface.
- a route to a firewall or network appliance.

Check two settings before relying on that design (RT-REQ-002).

- A public load-balancing rule can provide
  [implicit outbound source network address translation (SNAT)](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-outbound-connections).
  To use an [outbound rule](https://learn.microsoft.com/en-us/azure/load-balancer/outbound-rules)
  on the same frontend address, set `disableOutboundSnat` to `true` on
  the load-balancing rule.
- Microsoft documents [default outbound access for IP-based pools](https://learn.microsoft.com/en-us/azure/load-balancer/backend-pool-management).
  Prefer network interface membership. Check the actual subnet, effective
  routes and observed traffic before claiming that internet access is blocked.

If non-web traffic needs inspection, the
[service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-load-balancer)
suggests an internal load balancer with traffic routed through Azure Firewall.
See [network security inspection](network-security-inspection-platform.md).

When all probes fail, no new flows reach the pool. Established TCP flows can
continue when the pool has more than one instance. UDP flows end
([health probes](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview)).

### Certificates and TLS

For Application Gateway, keep listener certificates in Azure Key Vault
([Key Vault certificates](https://learn.microsoft.com/en-us/azure/application-gateway/key-vault-certs)):

- Use a user-assigned managed identity. A gateway can use only one.
- Give it the **Key Vault Secrets User** role on the vault under
  [KV-STD-004](../../standards/key-vault.md), which requires Azure role-based
  access control. A legacy vault using access policies needs Get secret
  permission instead and falls outside that standard.
- Reference the secret without a version, so renewal is picked up. The gateway
  polls every four hours.
- Use a PFX certificate with an exportable private key. This integration does
  not support certificates validated by a hardware security module.
- Alert on Key Vault errors. If the gateway cannot read the certificate, it
  disables the listener.
- Recommendation: keep private keys out of Terraform variables and state.
- For a vault with a private endpoint, link the private DNS zone
  `privatelink.vaultcore.azure.net` containing its record to the gateway's
  virtual network, even with custom DNS. Verify private resolution and test
  renewal with the gateway identity.

To encrypt to the backend, use HTTPS in the backend settings. A backend
certificate from a private authority or self-signed needs its root certificate
uploaded to the gateway. The host name must match the certificate. Otherwise the
backend can be marked unhealthy
([TLS overview](https://learn.microsoft.com/azure/application-gateway/ssl-overview)).

With Load Balancer, TLS passes through. The backend team owns certificates.

### Capacity, recovery and alerts

| Topic | What to decide |
| --- | --- |
| Gateway scale | Set minimum and maximum instance counts. [New instances](https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-autoscaling-zone-redundant) can take three to five minutes on Standard and Network Isolated deployments. The autoscale maximum defaults to 10. Allow enough addresses for the configured maximum, up to 125. Values are adopter inputs. |
| Outbound ports | SNAT ports can run out, on the gateway to backends and on load-balanced outbound traffic. Size and alert for it. |
| Zone loss | Deploy zone redundant where the region supports it. Test it. |
| Region loss | Both designs are regional. Cross-region failover is outside this design and is a gap. |
| Rebuild | A candidate runbook exists. Recovery targets and rehearsal results remain missing. Include certificates, identity, WAF policy and DNS records. |

#### Logs and alerts

Create diagnostic settings. The adopter supplies the destination, retention and
access control. Logs can hold client IP addresses and request data, so treat
them as sensitive.

| Service | Collect | Alert at least on |
| --- | --- | --- |
| Application Gateway | Access log, WAF firewall log and metrics | Unhealthy host count, failed requests, 4xx and 5xx responses, response time, capacity, and the Advisor Key Vault recommendation |
| Standard Load Balancer | Metrics and health event logs | [Data path availability, health probe status, and for public frontends SNAT failed connections and used ports](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-standard-diagnostics) |

Also alert on activity log changes to the frontend, rules, NSG and WAF policy.
Thresholds are adopter inputs.

### Acceptance tests

| Test | Passes when |
| --- | --- |
| Normal request or connection | It succeeds through the frontend. |
| Direct request to a backend (gateway only) | It is blocked. |
| Stop one backend | The probe marks it down and new traffic still succeeds. |
| Denied source or port | It is refused. |
| WAF test attack (gateway only) | It is blocked and logged. |
| Certificate renewal (gateway only) | The new version is served without a listener outage. |
| Expected peak load | Agreed latency and throughput targets are met. Targets are not yet set. |

For Load Balancer, an NSG that allows client sources does not by itself stop
those clients reaching a backend IP directly. NSG rules consider the originating
and destination computers, not the load balancer
([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-load-balancer)).
This is a gap under RT-RISK-001. Test that sources and ports you have not agreed
are refused at the backend IP.

## Security and threats

The assets are client traffic, backend services, certificates and configuration.
The client-to-frontend, frontend-to-backend, probe and management paths cross
trust boundaries. Security must complete a formal threat model.

| Risk | Mitigation and trace | Missing evidence and residual risk |
| --- | --- | --- |
| RT-RISK-001: direct backend bypass or exposed ports | RT-REQ-002, GR-001. Network and consumer restrict paths. | Negative and bypass tests and accepted residual risk absent. With Load Balancer, allowed clients can still reach a backend IP directly unless another control stops them. None is designed here. |
| RT-RISK-002: TLS or certificate failure | RT-REQ-002, GR-002. Security owns certificate lifecycle and endpoint baseline. | Client and backend TLS and renewal tests absent. |
| RT-RISK-003: false health, WAF false positives, or WAF left in Detection mode | RT-REQ-001, RT-REQ-003. Consumer validates probes. Security tunes policy and enforces Prevention mode. | Load, failure and rule tests absent. Outages or missed attacks remain. |
| RT-RISK-004: a privileged or mistaken change disables WAF or exposes a listener | RT-REQ-002, RT-REQ-005. Scope roles to the resource, separate WAF policy ownership, alert on activity log changes and review access. | Role model, owners and access review absent. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | RT-REQ-003: zone choices, health and backend recovery require failure tests. A healthy probe is not an end-to-end service level objective (SLO). |
| Security | RT-REQ-002: WAF adds web inspection, not identity or backend isolation. Rule tuning and bypass tests remain. |
| Cost Optimization | RT-REQ-004: see the drivers below. Redundancy costs more. |
| Operational Excellence | RT-REQ-005: probes, rules, certificates and escalation need change control and runbooks. |
| Performance Efficiency | RT-REQ-004: benchmark connections, throughput and latency under representative load. Inspection and TLS can add overhead. |

Prices are unverified. Estimate them for your region. Gateway charges are
described in
[Application Gateway pricing](https://learn.microsoft.com/azure/application-gateway/understanding-pricing).

| Cost driver | Fixed or usage based |
| --- | --- |
| Application Gateway hourly fixed charge. It applies even with a minimum instance count of 0. It excludes the public IP address. | Fixed while running. A [stopped gateway](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-application-gateway#cost-optimization) does not incur gateway cost. |
| Application Gateway reserved capacity units, 10 for each instance in the minimum instance count | Fixed while running. Higher with a higher minimum. |
| Application Gateway consumed capacity units above the reserved amount, bandwidth, WAF tier | Capacity and bandwidth are usage based. Confirm how the WAF tier changes both rates. |
| [Load Balancer rules and data processed](https://azure.microsoft.com/en-us/pricing/details/load-balancer/) | Configured load-balancing and outbound rules are charged. Inbound NAT rules are free. Data is usage based. |
| Public IP addresses, DDoS protection, NAT gateway | Charging model not checked here. |
| Log ingestion and retention | Usage based. |

## Pattern, deployment and guardrail gaps

[Profile](../../patterns/networking/loadbalancing-regional.md), [standard](../../standards/regional-traffic-management.md), [module](../../../infra/terraform/modules/networking/regional-traffic-management/README.md), [example](../../../infra/terraform/examples/regional-traffic-management/README.md) and [runbook](../../runbooks/regional-traffic-management-operations.md) exist.

The delivered profile creates an internal Standard Load Balancer for TCP 443, with a backend pool, TCP probe and rule.
Network owners supply backend membership, rules and routes. Application Gateway and web application firewall variants remain outside this module.

[Named mock assertions](../../../infra/terraform/modules/networking/regional-traffic-management/tests/baseline.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

The [VNet pattern](../../patterns/networking/virtual-network.md) is a buildable
network dependency. The [module](../../../infra/terraform/modules/networking/virtual-network/main.tf)
passes the subnet delegation, route table and NSG references to the underlying
module. The [virtual network standard](../../standards/virtual-network.md)
requires a subnet NSG and disables default outbound access within its scope
(VNET-STD-002 and VNET-STD-003). GR-001 checks those settings. Verify the
actual outbound method and test permitted and denied paths separately
(VNET-REQ-009 and VNET-REQ-011).

The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
builds networks and peerings. The [Azure test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md)
covered neither service. Keep cross-domain composition in that root.

| Trace | Checkov | OPA and tests | Azure Policy and assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| RT-REQ-002, GR-001 | None for either service. | None. | No definition. Live assignment unverified. | Network and policy verify actual flows and exceptions. |
| RT-REQ-002, GR-002 | None for either service. | None. | No definition. Live assignment unverified. | Security and policy verify both transport legs and certificate ownership. |
| RT-REQ-004, GR-003 | None for either service. | None. | No definition. Live assignment unverified. | Governance and policy verify tag support and effective allocation. |

No check, live assignment or enforcement is implied.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/regional-traffic-management.md), [profile](../../patterns/networking/loadbalancing-regional.md) and [runbook](../../runbooks/regional-traffic-management-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | RT-STD-005 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | RT-STD-003, RT-STD-005 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | RT-STD-006, RT-STD-015 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | RT-STD-011 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | RT-STD-010 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | RT-STD-012, RT-STD-014 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | RT-STD-015 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | RT-STD-015 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | RT-STD-008, RT-STD-011, RT-STD-015 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Operations, gates and open items

| Stage | What happens |
| --- | --- |
| Onboarding | Platform reviews exposure, routes and capacity. Consumer supplies backends and tests. |
| Operations | Platform monitors probes, WAF, certificates, capacity and incident routing. Consumer repairs application health. Operations owns the response to health failures. |
| Change | Both test configuration, certificates and compatibility, set rollback triggers and allow for DNS propagation. |
| Exceptions | Each needs a risk owner, compensating controls, approval and expiry. |
| Offboarding | Authorised removal of routes, access, certificates and logs under agreed retention. |

The linked runbook covers the internal TCP profile. Rehearsal results and operating agreements remain missing.

Recommended gates:

1. Design review by the network owner.
2. Architecture approval by architecture, security, engineering and operations.
3. Deployability review by engineering, security and operations, with pattern,
   tests and runbooks.

Separate environment authorisation and live verification are required when
appropriate. All reviewers, outcomes and evidence remain unverified.

| Open item | Owner and action |
| --- | --- |
| RT-OPEN-001 | Network and consumers agree requirements, contract, SLOs, region and owners. |
| RT-OPEN-002 | Product-source support was reviewed on 2026-12-13. The network owner still verifies combinations, SKUs, limits and regional availability for the intended context. Native quotation retrieval needs a successful rerun. |
| RT-OPEN-003 | Security and consumer complete the threat model, flow, certificate, WAF and failure tests, and accept residual risks. |
| RT-OPEN-004 | Engineering, policy and operations verify the existing TCP profile and establish separate Application Gateway and live acceptance evidence. |
| RT-OPEN-005 | Engineering verifies that the virtual network module, which turns default outbound access off, works for a gateway subnet. Unverified. |

Drafting read the source guides, template, existing edge design, guardrails and
pattern inventory. No automated product check, control test, deployment or Azure
verification was performed.

### Validation checklist

- [ ] Agree requirements, service contract, owners and acceptance criteria.
- [ ] Review threats, security boundaries, WAF rules and exceptions.
- [ ] Exercise health, failover, access and capacity with representative clients.
- [ ] Verify sources, implementation, controls, diagram and gate evidence.

## Source verification boundary

The [RA claim record](../../../sources/claims/regional-traffic-management-platform.yaml) records the independent product-source review and unresolved conditions for this architecture.
The [standard claim record](../../../sources/claims/regional-traffic-management.yaml) has a separate scope.
All 19 originally cited pages and four supplemental pages were opened and reviewed on 13 December 2026.
Native quotation retrieval was unavailable. A successful native quotation check is not claimed.
Source support, quotation matching, architecture approval and live verification are separate.
