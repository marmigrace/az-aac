---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Regional traffic management platform

This is a design for spreading traffic across backends in one Azure region. It
is guidance only. Nothing here has been built or tested.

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
| Sources | Microsoft Learn pages read on 2026-12-08. The repository claim check has not been run. |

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
| RT-REQ-005 (RT-SRC-002) | Establish operations and implementation evidence (RT-DEC-003). | Engineering and operations establish a versioned pattern, tests and runbooks. All missing. |

RT-DEC-001 to RT-DEC-003 are recommendations in this design, not accepted
architecture decision records (ADRs).
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended. It is relevant to network dependencies and does not approve
ingress. The source of truth for implementations and tests, revisions and
acceptance are unverified.

## Platform architecture and decisions

**Diagram placeholder:** create editable logical and trust-boundary views. Show
clients, regional frontend, gateway or load balancer, backends, health probes,
management, telemetry, DNS and certificate dependencies. Label what is
recommended, what is external and each trust crossing. No figure or visual
review exists.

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

- It needs the Network Isolated deployment tier or a feature registration.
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
   Vault and the identity has its secret role or Get secret permission.
4. Create the gateway with its frontend, listeners, rules, backend pool, backend
   settings and health probe. Done when:
   - the gateway reports a successful state
   - a client receives the expected certificate
   - backend health shows **Healthy**
   - a client request succeeds.
5. Attach a WAF policy with the latest Default Rule Set (DRS). That was
   [DRS 2.2](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/application-gateway-crs-rulegroups-rules)
   when read. Older Core Rule Set (CRS) versions are legacy.
6. Turn on [logs and alerts](#logs-and-alerts). Done when a test request appears
   in the access log.
7. Tune, then set WAF to **Prevention** mode. Done when a safe test attack
   returns 403 and normal requests still succeed.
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
2. Add an NSG on the backend subnet or network interface. Standard Load Balancer
   is closed to inbound connections by default. Traffic is blocked where neither
   has an NSG. Done when only the agreed client sources and ports are allowed.
3. Keep probes allowed. IPv4 probes come from `168.63.129.16`, covered by the
   `AzureLoadBalancer` service tag. An explicit deny rule can override the
   default allow. Allow the probe in the guest firewall too.
4. Create the frontend (internal and zone redundant where the region supports
   it), backend pool with at least two instances, probe and rules. Prefer an HTTP
   or HTTPS probe that reflects application health. Done when the health probe
   status metric shows every instance up and a client connects.
5. Choose an outbound method. An inbound rule does not provide outbound access.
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

A backend pool configured by IP address uses default outbound access, because of
a known issue. Microsoft advises a NAT gateway for those backends.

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
- Give it the **Key Vault Secrets User** role on the vault, or the Get secret
  permission under access policies.
- Reference the secret without a version, so renewal is picked up. The gateway
  polls every four hours.
- Use a PFX certificate with an exportable private key. This integration does
  not support certificates validated by a hardware security module.
- Alert on Key Vault errors. If the gateway cannot read the certificate, it
  disables the listener.
- Recommendation: keep private keys out of Terraform variables and state.
- Check network and DNS access from the gateway to a restricted vault.

To encrypt to the backend, use HTTPS in the backend settings. A backend
certificate from a private authority or self-signed needs its root certificate
uploaded to the gateway. The host name must match the certificate. Otherwise the
backend can be marked unhealthy
([TLS overview](https://learn.microsoft.com/azure/application-gateway/ssl-overview)).

With Load Balancer, TLS passes through. The backend team owns certificates.

### Capacity, recovery and alerts

| Topic | What to decide |
| --- | --- |
| Gateway scale | Set minimum and maximum instance counts. Autoscaling takes about three to five minutes. The maximum can be up to 125, if the subnet has room. Values are adopter inputs. |
| Outbound ports | Source network address translation (SNAT) ports can run out, on the gateway to backends and on load-balanced outbound traffic. Size and alert for it. |
| Zone loss | Deploy zone redundant where the region supports it. Test it. |
| Region loss | Both designs are regional. Cross-region failover is outside this design and is a gap. |
| Rebuild | No rebuild runbook or recovery target exists. Include certificates, identity, WAF policy and DNS records. |

#### Logs and alerts

Create diagnostic settings. The adopter supplies the destination, retention and
access control. Logs can hold client IP addresses and request data, so treat
them as sensitive.

| Service | Collect | Alert at least on |
| --- | --- | --- |
| Application Gateway | Access log, WAF firewall log and metrics | Unhealthy host count, failed requests, 4xx and 5xx responses, response time, capacity, and the Advisor Key Vault recommendation |
| Standard Load Balancer | Metrics and health event logs | Data path availability, health probe status, and for public frontends SNAT failed connections and used ports |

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
| Application Gateway hourly fixed charge. It applies even with a minimum instance count of 0. It excludes the public IP address. | Fixed while running. A stopped gateway does not incur gateway cost. |
| Application Gateway reserved capacity units, 10 for each instance in the minimum instance count | Fixed while running. Higher with a higher minimum. |
| Application Gateway consumed capacity units above the reserved amount, bandwidth, WAF tier | Capacity and bandwidth are usage based. Confirm how the WAF tier changes both rates. |
| Load Balancer rules and data processed | Rules follow configuration. Data is usage based. |
| Public IP addresses, DDoS protection, NAT gateway | Charging model not checked here. |
| Log ingestion and retention | Usage based. |

## Pattern, deployment and guardrail gaps

The [pattern catalogue](../../pattern-catalogue.md) lists
`networking-loadbalancing-regional` as planned. No regional gateway or load
balancer pattern, runnable entrypoint, state owner, version or test evidence
exists. No Application Gateway or Load Balancer resource standard exists.

The [VNet pattern](../../patterns/networking/virtual-network.md) is a buildable
network dependency, not an ingress implementation. The
[virtual network standard](../../standards/virtual-network.md) also applies to
that dependency. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding. Engineering and the repository owner must coordinate
implementation. Cross-domain composition belongs there, not in sibling modules.

| Trace | Checkov | OPA and tests | Azure Policy and assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| RT-REQ-002, GR-001 | None for either service. | None. | No definition. Live assignment unverified. | Network and policy verify actual flows and exceptions. |
| RT-REQ-002, GR-002 | None for either service. | None. | No definition. Live assignment unverified. | Security and policy verify both transport legs and certificate ownership. |
| RT-REQ-004, GR-003 | None for either service. | None. | No definition. Live assignment unverified. | Governance and policy verify tag support and effective allocation. |

No check, live assignment or enforcement is implied.

## Operations, gates and open items

| Stage | What happens |
| --- | --- |
| Onboarding | Platform reviews exposure, routes and capacity. Consumer supplies backends and tests. |
| Operations | Platform monitors probes, WAF, certificates, capacity and incident routing. Consumer repairs application health. Operations owns the response to health failures. |
| Change | Both test configuration, certificates and compatibility, set rollback triggers and allow for DNS propagation. |
| Exceptions | Each needs a risk owner, compensating controls, approval and expiry. |
| Offboarding | Authorised removal of routes, access, certificates and logs under agreed retention. |

Runbooks and agreements are missing.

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
| RT-OPEN-002 | Product behaviour, combinations, SKUs, limits and regional availability remain unverified for the intended context. The network owner verifies them. A person runs the source check. |
| RT-OPEN-003 | Security and consumer complete the threat model, flow, certificate, WAF and failure tests, and accept residual risks. |
| RT-OPEN-004 | Engineering, policy and operations establish the pattern, control lifecycle, deployment, tests, diagrams and separate gate evidence. |
| RT-OPEN-005 | Engineering verifies that the virtual network module, which turns default outbound access off, works for a gateway subnet. Unverified. |

Drafting read the source guides, template, existing edge design, guardrails and
pattern inventory. No automated product check, control test, deployment or Azure
verification was performed.

### Validation checklist

- [ ] Agree requirements, service contract, owners and acceptance criteria.
- [ ] Review threats, security boundaries, WAF rules and exceptions.
- [ ] Exercise health, failover, access and capacity with representative clients.
- [ ] Verify sources, implementation, controls, diagram and gate evidence.
