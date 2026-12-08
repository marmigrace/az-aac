---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure DDoS Protection platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; no end-to-end implementation or Azure verification |
| Version | 0.1 |
| Domain | Networking and security; governance and management dependencies |
| Owner | Network or security platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; Microsoft Learn sources checked on that date |

## Business need and platform outcome

Internet-facing workloads can be made unavailable by distributed
denial-of-service (DDoS) attacks. This design describes a shared capability
that decides which public IP addresses are protected, who pays, what is
monitored and how the organisation responds. Sponsor, targets and acceptance
are inputs from the adopting organisation.

## Applicability and boundaries

Azure DDoS Protection protects at network layers 3 and 4. Layer 7 needs a web
application firewall (WAF) ([D-OVER]). It is designed for services deployed in
a virtual network; other services get infrastructure protection ([D-OVER]).
Infrastructure protection is free, but its threshold is higher than most
applications can handle and it gives no telemetry or alerting ([D-FAQ]).

| Not covered or limited | Behaviour |
| --- | --- |
| Azure Virtual WAN | Not supported. Hub public IPs, including a secured hub firewall, cannot be protected ([D-REF], [D-SKU], [D-SEC]). |
| Multitenant PaaS and some API Management modes | Not supported ([D-REF]). See conflicts below for API Management. |
| NAT Gateway | The Standard SKU is not supported; StandardV2 support is in preview ([D-REF]). |
| Classic (RDFE) virtual machines | Not supported ([D-SKU]). |
| A single VM behind a public IP | Supported but not recommended ([D-FAQ]). |
| Manual IP allow or block lists | Not offered ([D-FAQ]). |
| Azure Front Door | Has its own platform-level protection ([D-REF]). |
| On-premises backends | Protected only through public endpoints in Azure ([D-FAQ]). |

This design excludes WAF rule design, application scaling and the edge choice;
see [edge connectivity](edge-connectivity-traffic-management-platform.md) and
[regional traffic management](regional-traffic-management-platform.md).

Tier, plan owner subscription, regions, thresholds, alert recipients,
availability targets and risk acceptance are adopter inputs.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended: association of a virtual network (Network Protection) or enablement on a public IP (IP Protection), with alerts and a response route. | Platform and workload owners; unverified. |
| Variants and prerequisites | Network Protection or IP Protection; public IPs of supported types in Azure Resource Manager virtual networks. | Platform owner; inventory missing. |
| Service expectations | Response times, support hours and recovery targets TBD. | No commitment. |
| Ownership and boundaries | Platform owns plan, policy, alert standard and escalation; workload teams own application resilience, WAF settings and their public IP inventory. | Agreement unverified. |

## Requirements and traceability

These are design-scoped responses to the request and existing guardrails, not
approved enterprise requirements. No requirement register exists for DDoS
Protection under `architecture/requirements/`.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| DDOS-SRC-001 | Request for a reusable DDoS Protection platform design | Business requirements unverified. |
| DDOS-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; neither requires DDoS Protection by name. |
| DDOS-SRC-003 | Microsoft Learn pages listed under [sources](#related-artefacts-and-sources) | Checked 2026-12-08; not tested in Azure. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DDOS-REQ-001 | Know and protect every in-scope public IP (DDOS-SRC-001, GR-001 exposure approval). | Inventory with protected or accepted-risk status. | DDOS-DEC-001, 002. | Policy compliance and inventory review; none yet. |
| DDOS-REQ-002 | Detect and alert on attacks (DDOS-SRC-001). | Recipients and response time TBD. | DDOS-DEC-003. | Alert test and approved simulation; none yet. |
| DDOS-REQ-003 | Respond to and recover from attacks (DDOS-SRC-001). | RTO and escalation TBD. | DDOS-DEC-003, 004. | Exercise missing. |
| DDOS-REQ-004 | Control plan changes and access to attack data (DDOS-SRC-002). | Role and access review. | DDOS-DEC-001. | Access evidence missing. |
| DDOS-REQ-005 | Control and allocate cost (DDOS-SRC-002). | Budget and allocation TBD; GR-003 tag keys. | DDOS-DEC-001, 005. | Billing review missing. |

## Platform architecture

### Topology and flows

Editable source: [logical view](../../diagrams/ddos-protection-platform-logical.mmd)
and [deployment view](../../diagrams/ddos-protection-platform-deployment.mmd).
No rendered image exists and neither view has been visually checked.

The logical view shows internet traffic reaching protected public IPs, then a
WAF where the workload is a web application. Metrics, logs and alerts go to
operations. The deployment view shows one plan associated with virtual networks
in several subscriptions, and a Virtual WAN hub outside protection.

- Network Protection is enabled for each virtual network; IP Protection for
  each public IP ([D-REF]).
- One plan can serve many subscriptions and regions in one tenant ([D-OVER]).
- No application or resource changes are needed ([D-OVER]).
- Protected types include public IPs on virtual machines, Load Balancer,
  Application Gateway, API Management (Premium), Bastion, Azure Firewall, NVAs,
  Service Fabric, VPN Gateway and bring-your-own IP ranges ([D-REF]). A public
  IP prefix on a public load balancer frontend is supported with Network
  Protection ([D-SKU]).
- VPN gateways are protected, but adaptive tuning is not supported for them
  ([D-SKU]).

Placement by topology (recommendations):

- [Self-managed hub-spoke](hub-spoke-platform.md): associate the hub virtual
  network to cover firewall and Bastion public IPs ([D-REF]). Associate every
  spoke that has public IPs as well, because Microsoft says to protect every
  supported public IP ([D-SEC]).
- [Virtual WAN](virtual-wan-platform.md): associate spoke or perimeter virtual
  networks ([V-ARCH], [V-WAF]). The hub itself cannot be protected. This design
  recommends placing internet ingress in protected spokes, and the risk owner
  must decide whether remaining hub public IPs are acceptable.
- Web workloads: use DDoS Protection with a WAF ([D-REF]).

### Tiers

| Aspect | Network Protection | IP Protection |
| --- | --- | --- |
| Unit | Plan associated with virtual networks ([D-OVER]) | Pay per protected IP; no plan ([D-OVER]) |
| Rapid Response, cost protection, WAF discount | Included ([D-SKU]) | Not included ([D-SKU]) |
| Cost | Fixed monthly plan covering up to 100 public IPs, then overage ([D-FAQ], [D-PERM]) | Per protected IP ([D-SKU]) |

Microsoft's cost guidance is that IP Protection is cheaper below 15 public IPs
and Network Protection above 15 ([D-FAQ]). Features can outweigh the count.
Confirm current prices; the pricing page was not checked.

No maximum number of plans or other service quota was found in the checked
sources. Do not read that as no limit.

### Mitigation thresholds and scaling

- Thresholds are tuned automatically for each public IP, with three policies:
  TCP SYN, TCP and UDP ([D-FEAT]).
- Custom policy is generally available. Inbound packets-per-second ranges are:
  TCP 50,000 to 2,000,000; UDP 20,000 to 200,000; TCP SYN 1,000 to 100,000
  ([D-CUST]).
- A custom threshold turns off auto-tuning for that protocol. The association
  does not move to a replacement public IP ([D-CUST]).
- Custom policy is limited to virtual machines, scale sets, AKS, Standard Load
  Balancer, Azure Firewall, Bastion and Application Gateway ([D-CUST]). VPN
  Gateway is not among them.
- This design recommends auto-tuning unless measured traffic justifies a custom
  value. Thresholds are adopter inputs.
- Mitigation might not start instantly ([D-FAQ]). Microsoft recommends designing
  applications to scale out and autoscale to absorb traffic that gets through
  ([D-BP], [D-SEC]).

### Network, identity and change constraints

- Public IPs in Azure Resource Manager virtual networks are the protected
  resource type ([D-FAQ]).
- A protected virtual network cannot move resource group or subscription.
  Disabling protection to move it resets tuned thresholds ([D-QS]).
- A plan cannot move between subscriptions; delete and recreate it ([D-PERM]).
  Choose the plan's subscription carefully.
- Dissociate all virtual networks before deleting a plan ([D-QS]).
- Managing plans needs Network Contributor, or custom actions
  `Microsoft.Network/ddosProtectionPlans/read`, `write`, `delete` and
  `join/action` with virtual network permissions ([D-PERM]).
- After protection is enabled, later virtual network operations still require
  `join/action` ([D-PERM]). Workload deployment identities need it, or their
  virtual network changes can fail.
- Microsoft recommends restricting plan creation with Azure Policy or RBAC and
  using Conditional Access for administrators ([D-SEC]).

Do not design on Basic public IPs: they were retired on 30 September 2025
([Basic IP guidance][IP-BASIC]), although [D-SKU] still lists their protection.
Application Gateway v1 retired on 28 April 2026 ([IP-BASIC]), although
[D-FAQ] still mentions it for the WAF discount.

### Zones and regional resilience

- The service is zone-redundant by default and this cannot be disabled
  ([D-REL]). Microsoft recommends zone-redundant public IPs too ([D-REL]).
- If the plan's region fails, IPs elsewhere stay protected; plan management may
  be unavailable ([D-REL]).
- Global public IPs stay protected under IP Protection during a region failure
  ([D-REL]).
- An SLA covers availability of the mitigation service ([D-REL]). Its
  percentage was not checked.
- Microsoft recommends multi-region deployment with protection in each region
  and failover through Traffic Manager or Front Door ([D-SEC]).

### Monitoring and alerts

Metrics are on the public IP resource ([D-MREF]). Microsoft recommends an alert
on `IfUnderDDoSAttack` for each protected public IP, at 1 or more using the
Maximum aggregation ([D-ALERT], [D-SEC]).

| Signal | Use | Source |
| --- | --- | --- |
| `IfUnderDDoSAttack` | Attack status | [D-MREF] |
| `PacketsDroppedDDoS`, `PacketsForwardedDDoS` | Mitigation effect | [D-MREF] |
| `DDoSTriggerSYNPackets`, `DDoSTriggerTCPPackets`, `DDoSTriggerUDPPackets` | Current trigger values | [D-MREF] |
| `DDoSProtectionNotifications`, `DDoSMitigationFlowLogs` | Resource logs to design on | [D-MREF] |

`DDoSMitigationReports` is retiring. Microsoft said it would stop on or around
mid-August 2026, with the old pipeline deprecated by September 2026
([D-LOG]). The pages checked still list it and say the changes are not live
yet, so its current status is unconfirmed. Do not build on it. Flow log columns
are scheduled to be renamed, port fields to become numeric, and attack
identifier and geography fields to be added ([D-LOG]). Check the live schema and
review queries and SIEM parsers.

Attack metrics are retained for 30 days ([D-FEAT]); keep longer history
elsewhere if you need it. Peacetime telemetry is in public preview, is enabled
automatically for supported protected resources, and missing data is not the
same as zero ([D-MON], [D-ALERT]). Review any alert that infers an attack from
the presence of a metric or from non-zero traffic ([D-ALERT]). Mitigation alerts
go to Microsoft Defender for Cloud, and Microsoft Sentinel integration is available ([D-BP]).
Logs contain source IP addresses; Microsoft recommends restricting access
([D-SEC]). Microsoft states that DDoS Protection does not store customer data
([D-SKU]); your own log workspace still holds what you send to it.

### Response and testing

- Microsoft recommends a response team, a runbook and a post-attack review
  ([D-RESP], [D-SEC]).
- Rapid Response is for Network Protection only. Raise a support request at
  severity A with problem type "Under attack" and select the linked DDoS plan
  ([D-DRR]).
- IP Protection customers raise an ordinary support request ([D-RESP]).
- Simulate only through approved testing partners (MazeBolt, Red Button and
  RedWolf), against your own protected public IPs ([D-TEST]). Get internal
  authorisation first.

### Cost drivers

- Network Protection is billed to the plan's subscription, with overage above
  100 public IPs ([D-PERM]). Agree how to recharge consumers.
- Disabling protection on a virtual network does not stop billing; the plan
  resource must be deleted ([D-QS]).
- With Network Protection only, an Application Gateway with WAF in a protected
  virtual network is billed at the non-WAF rate ([D-FAQ], [D-SKU]).
- Cost protection gives service credit for data transfer and scale-out from
  documented DDoS attacks, with Network Protection only ([D-OVER]). Its terms
  were not checked.
- Log ingestion is a separate Azure Monitor cost.

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Plan subscription and resource group | Enterprise supplies placement. Landing zone guidance on plan placement was not checked. | [Composition scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md). |
| Identity | Plan and join permissions | Identity team scopes roles, including workload deployment identities. | Unverified. |
| Networking | Virtual network association, public IP inventory | Workload teams declare public exposure; platform checks it. | Inventory missing. |
| Governance | Azure Policy built-ins, exceptions | Governance owner assigns and reviews; see [policy platform](../governance/azure-policy-governance-platform.md). | Not assigned. |
| Monitoring | Diagnostic settings, alerts, incident routing | Operations supplies workspace and on-call. | See [central monitoring](../../patterns/management/central-monitoring.md); not integrated. |

Microsoft Learn lists these built-in policies ([D-POL]):

- "Virtual networks should be protected by Azure DDoS Protection": Modify,
  Audit or Disabled.
- "Public IP addresses should have resource logs enabled for Azure DDoS
  Protection": AuditIfNotExists, DeployIfNotExists or Disabled.

Design recommendation: start with Audit. A Modify effect can change virtual
networks that Terraform also manages. Test for configuration drift before using
it.

## Technical design and decisions

All decisions are recommendations for review. No ADR covers DDoS Protection.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DDOS-DEC-001 | DDOS-REQ-001, 004, 005 | Select a tier from the public IP count and the need for Rapid Response, cost protection and WAF discount. If Network Protection, use one shared plan in a platform subscription. Sharing lowers duplication but makes one team a dependency. | Recommended; tier is an adopter input. [D-SKU], [D-FAQ], [D-OVER]. | Platform and FinOps owners. |
| DDOS-DEC-002 | DDOS-REQ-001 | Protect every supported public IP, and remove public IPs where Private Link serves the need ([D-SEC]). | Recommended. | Network and security owners. |
| DDOS-DEC-003 | DDOS-REQ-002, 003 | Per-IP attack alert, notification and flow logs, a runbook and approved simulation. Adds log cost and effort. | Recommended; [D-ALERT], [D-RESP], [D-TEST]. | Operations and security owners. |
| DDOS-DEC-004 | DDOS-REQ-003 | Pair with WAF for web workloads and design applications to scale. | Recommended; [D-REF], [D-BP]. | Workload owners. |
| DDOS-DEC-005 | DDOS-REQ-005 | Review inventory, plan use and cost on a set cycle. Microsoft recommends reviewing and optimising DDoS costs quarterly ([D-SEC]). | Recommended; cycle is an adopter input. | FinOps owner. |

### Alternatives and variants

| Alternative or variant | Decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| IP Protection | DDOS-DEC-001 | Few public IPs and no need for Network-only features. | Enablement is per IP, so new IPs can be missed. |
| Infrastructure protection only | DDOS-DEC-001, 002 | Accepted risk for non-critical or unsupported services. | No telemetry or alerting; higher threshold. |
| Front Door for web entry | DDOS-DEC-002, 004 | Global HTTP applications. | Separate platform protection; origins with public IPs still need assessment. |

## Security and threat model

Assets are application availability, the plan and its associations, public IP
inventory and attack logs. Trust boundaries are internet to Azure public IP,
and operator to management. No formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| DDOS-THR-001: volumetric or protocol attack on a public IP | DDOS-REQ-001, 002 | Protection and alerts; platform owner. | Approved simulation missing. | Mitigation might not start instantly. |
| DDOS-THR-002: application layer attack | DDOS-REQ-003 | WAF and application controls; workload owner. | WAF tests missing. | Outside DDoS Protection scope. |
| DDOS-THR-003: unprotected or replaced public IP | DDOS-REQ-001 | Policy, inventory and review; recheck custom policy after IP replacement. | Compliance evidence missing. | Unaccepted. |
| DDOS-THR-004: unsupported resource, including Virtual WAN hub | DDOS-REQ-001, 003 | Move ingress to protected virtual networks or accept the risk. | Review missing. | Risk owner to decide. |
| DDOS-THR-005: plan removed or dissociated, or logs disclosed | DDOS-REQ-004 | Restricted roles and log access, Conditional Access. | Access review missing. | Unaccepted. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies or gap |
| --- | --- | --- | --- |
| DDOS-REQ-001 | [VNet component](../../patterns/networking/virtual-network.md), buildable | Optional `ddos_protection_plan_id` input associates a virtual network; off by default. | Does not create the plan or protect individual IPs. |
| DDOS-REQ-001–005 | No DDoS Protection pattern | Plan, IP Protection, alerts and response. | Pattern and implementation needed. |

## Well-Architected Framework and evidence

Microsoft's [service guide catalogue][WAF-CAT] listed no DDoS Protection guide
when checked. The pillar mapping below is this document's own, drawn from
[D-BP] and [D-SEC]. It is not Microsoft service guide advice or certification.

| Pillar | Requirement and decision IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | DDOS-REQ-003; DEC-004 | Scale out; multi-region where required. | Targets and exercises missing. |
| Security | DDOS-REQ-001, 004; DEC-002 | Coverage, WAF, restricted roles. | Some resources cannot be protected. |
| Cost Optimization | DDOS-REQ-005; DEC-001, 005 | One plan, tier choice, regular review. | Prices and cost protection terms unchecked. |
| Operational Excellence | DDOS-REQ-002, 003; DEC-003 | Policy, alerts, runbook, simulation. | No runbook yet. |
| Performance Efficiency | DDOS-REQ-003; DEC-004 | Auto-tuning and application autoscale. | Capacity under attack untested. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Associate the virtual network or enable the IP; create alerts. | Declare public IPs, owners and critical services; grant needed roles. | Runbook missing. |
| Operations | Monitor, run incident response, raise Rapid Response, review after attacks. | Confirm application impact and recovery. | Support hours TBD. |
| Change and transition | Assess plan, association and log schema changes; stage them. | Tell the platform before moving or replacing resources. | Moving can reset tuned thresholds. |
| Exceptions and deprecation | Record unprotected resources with approver and expiry. | Accept risk through the accountable authority. | None approved. |
| Offboarding | Dissociate the virtual network or disable the IP; delete an unused plan. | Authorise removal of protection. | Check billing has stopped. |

## Deployment and guardrails

The [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
can associate an existing plan. No module or deployment root creates a plan,
enables IP Protection or configures DDoS alerts. State ownership is an adopter
input.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, gap and owner |
| --- | --- | --- | --- | --- |
| DDOS-REQ-001, no repository guardrail | None | None | Built-ins above; not assigned or verified here. | Adopter decides whether DDoS coverage needs a guardrail; security owner. |
| DDOS-REQ-005, GR-003 | None for DDoS plans | None | None | Tag the plan and public IPs; policy owner. |

## Source conflicts and unchecked items

| Topic | Conflict | Treatment here |
| --- | --- | --- |
| NAT Gateway | [D-SEC] says NAT Gateway public IPs are unsupported; [D-REF] and [D-SKU] exclude only the Standard SKU, with StandardV2 in preview. | Do not rely on preview. |
| Plan move | [D-PERM] says not between subscriptions; [D-SEC] adds resource groups. | Plan to recreate for either. |
| API Management | [D-REF] says Premium tier only; [D-SKU] describes support by deployment mode. | Check both tier and mode before relying on it. |
| Trigger metric name | [D-FEAT] names one metric; [D-MREF] has three per-protocol metrics. | Use [D-MREF]. |
| `DDoSMitigationReports` | Retirement dates have passed but pages still list it. | Status unconfirmed. |

Not checked: pricing page, SLA percentage, cost protection terms, optimisation
guide, alert templates, the Firewall Manager DDoS page, the NAT Gateway
StandardV2 DDoS page and landing zone guidance on plan placement.

## Promotion gates and acceptance

These are example gates; the repository owner agrees decision rights.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Inventory, tier reasoning and risks ready for review? | Network and security owners; unverified. |
| Architecture approval | Threat model, exceptions, response and cost accepted? | Architecture, security, operations and FinOps; missing. |
| Deployable | Components, policy, alerts and runbook verified? | Engineering, security and operations; missing. |

Architecture approval, deployability and authorisation to deploy in an
environment are separate.

## Validation checklist

- [ ] List every public IP and mark it protected or accepted risk.
- [ ] Choose the tier and the plan subscription, and record why.
- [ ] Check join permissions for deployment identities.
- [ ] Test alerts and rehearse the response runbook.
- [ ] Book an approved simulation if authorised.
- [ ] Confirm the log category status and update queries.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| DDOS-OPEN-001 | DDOS-REQ-001–005 | Requirements, targets, contract and requirement register missing. | Platform and repository owners | Dated agreement. | Open |
| DDOS-OPEN-002 | DDOS-DEC-001 | Tier and plan placement undecided; no ADR. | Architecture owner | Recorded decision. | Open |
| DDOS-OPEN-003 | DDOS-REQ-001–002 | No plan, IP Protection or alert implementation; no runbook. | Engineering and operations owners | Tested revision. | Open |
| DDOS-OPEN-004 | DDOS-THR-004 | Unsupported resources need risk acceptance. | Security and risk owners | Signed decision. | Open |
| DDOS-OPEN-005 | DDOS-SRC-003 | Source conflicts, log retirement status and unchecked items. | Evidence verifier | Recheck before use. | Open |

## Related artefacts and sources

- [Virtual WAN platform](virtual-wan-platform.md),
  [hub-and-spoke platform](hub-spoke-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [edge connectivity](edge-connectivity-traffic-management-platform.md),
  [regional traffic management](regional-traffic-management-platform.md).

Microsoft Learn, checked 2026-12-08:

- [D-OVER] — overview
- [D-SKU] — tier comparison
- [D-REF] — reference architectures
- [D-FAQ] — FAQ
- [D-BP] — fundamental best practices
- [D-SEC] — secure DDoS Protection
- [D-FEAT] — features
- [D-CUST] — custom policy
- [D-PERM] — permissions
- [D-QS] — manage DDoS Protection
- [D-MON] — monitoring
- [D-MREF] — monitoring data reference
- [D-ALERT] — alerts
- [D-LOG] — diagnostic logs
- [D-DRR] — Rapid Response
- [D-RESP] — response strategy
- [D-TEST] — simulation testing
- [D-POL] — built-in policy reference
- [D-REL] — reliability
- [V-ARCH] — hub-spoke architecture with Virtual WAN
- [V-WAF] — Virtual WAN service guide
- [IP-BASIC] — Basic public IP upgrade guidance
- [WAF-CAT] — Well-Architected service guide catalogue

[D-OVER]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview
[D-SKU]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison
[D-REF]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-reference-architectures
[D-FAQ]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-faq
[D-BP]: https://learn.microsoft.com/en-us/azure/ddos-protection/fundamental-best-practices
[D-SEC]: https://learn.microsoft.com/en-us/azure/ddos-protection/secure-ddos-protection
[D-FEAT]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-features
[D-CUST]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-custom-policy-overview
[D-PERM]: https://learn.microsoft.com/en-us/azure/ddos-protection/manage-permissions
[D-QS]: https://learn.microsoft.com/en-us/azure/ddos-protection/manage-ddos-protection
[D-MON]: https://learn.microsoft.com/en-us/azure/ddos-protection/monitor-ddos-protection
[D-MREF]: https://learn.microsoft.com/en-us/azure/ddos-protection/monitor-ddos-protection-reference
[D-ALERT]: https://learn.microsoft.com/en-us/azure/ddos-protection/alerts
[D-LOG]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-view-diagnostic-logs
[D-DRR]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-rapid-response
[D-RESP]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-response-strategy
[D-TEST]: https://learn.microsoft.com/en-us/azure/ddos-protection/test-through-simulations
[D-POL]: https://learn.microsoft.com/en-us/azure/ddos-protection/policy-reference
[D-REL]: https://learn.microsoft.com/en-us/azure/reliability/reliability-ddos-protection
[V-ARCH]: https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke-virtual-wan-architecture
[V-WAF]: https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-virtual-wan
[IP-BASIC]: https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-basic-upgrade-guidance
[WAF-CAT]: https://learn.microsoft.com/en-us/azure/well-architected/service-guides/
