---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure DDoS Protection platform

This is a design for protecting Azure public IP addresses against distributed
denial-of-service (DDoS) attacks. It is guidance only. Nothing here has been
built as a whole or tested in Azure.

- **Use it if** you run public IP addresses in Azure virtual networks and need
  protection, alerts and a response route for them.
- **Decide** the [tier](#tiers), the subscription that owns the plan, who
  receives alerts and which unprotected resources you accept.
- **Next**, list your public IP addresses. Then follow
  [first-time setup](#first-time-setup).
- **Check first:** a plan cannot move between subscriptions. A protected virtual
  network cannot move resource group or subscription until you disable
  protection.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. No end-to-end implementation or Azure verification. |
| Version | 0.1 |
| Domain | Networking and security, with governance and management dependencies |
| Owner | Network or security platform owner recommended. Appointment unverified. |
| Last reviewed | 2026-12-08. Microsoft Learn pages read on that date. The repository claim check has not verified them. |

## Business need and platform outcome

DDoS attacks can make internet-facing workloads unavailable. This design
describes a shared platform capability that decides:

- which public IP addresses are protected
- who pays
- what is monitored
- how the organisation responds.

The adopting organisation supplies the sponsor, targets and acceptance.

## Applicability and boundaries

Azure DDoS Protection protects at network layers 3 and 4. Layer 7, the
application layer, needs a web application firewall (WAF) ([D-OVER]). The
service is designed for services deployed in a virtual network. Other services
get infrastructure protection ([D-OVER]). Infrastructure protection is free, but
its threshold is higher than most applications can handle. It gives no telemetry
or alerting ([D-FAQ]).

| Not covered or limited | Behaviour |
| --- | --- |
| Azure Virtual WAN | General product and Virtual WAN guidance exclude hub public IPs ([D-REF], [D-SKU], [D-SEC], [V-WAF]). The secured-hub page describes enhanced mitigation for customer-provided public IPs, leaving support unresolved for that case. Do not rely on it until Microsoft confirms. See [conflicts](#source-conflicts-and-unchecked-items). |
| Multitenant platform as a service (PaaS) and some API Management modes | Not supported ([D-REF]). For API Management, [D-SKU] supports only the mode it calls "APIM with virtual network integration". See [conflicts](#source-conflicts-and-unchecked-items). |
| NAT Gateway | The Standard SKU (product tier) is not supported. StandardV2 support is in preview ([D-REF]). |
| Classic (RDFE) virtual machines, the older deployment model | Not supported ([D-SKU]). |
| A single virtual machine behind a public IP | Supported but not recommended ([D-FAQ]). |
| Manual IP allow or block lists | Not offered ([D-FAQ]). |
| Azure Front Door | Has its own platform-level protection ([D-REF]). |
| On-premises backends | Protected only through public endpoints in Azure ([D-FAQ]). |

This design excludes WAF rule design, application scaling and the edge choice.
For those, see [edge connectivity](edge-connectivity-traffic-management-platform.md)
and [regional traffic management](regional-traffic-management-platform.md).

The adopter supplies the tier, plan owner subscription, regions, thresholds,
alert recipients, availability targets and risk acceptance.

### Platform service contract

| Contract element | Agreed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Recommended: association of a virtual network (Network Protection) or enablement on a public IP (IP Protection), with alerts and a response route. | Platform and workload owners. Unverified. |
| Variants and prerequisites | Network Protection or IP Protection. Public IPs of supported types in Azure Resource Manager virtual networks. An Azure support plan for the [response route](#response-and-testing). | Platform owner. Inventory missing. |
| Service expectations | Response times, support hours and recovery targets to be decided (TBD). | No commitment. |
| Ownership and boundaries | The platform team owns the plan, policy, alert standard and escalation. Workload teams own application resilience, WAF settings and their public IP inventory. | Agreement unverified. |

## Requirements and traceability

These requirements respond to the request and existing guardrails within this
design only. They are not approved enterprise requirements.
For protection scope, see the [DDoS Protection standard](../../standards/ddos-protection.md). The
[virtual network standard](../../standards/virtual-network.md) covers choosing
DDoS protection for a virtual network (VNET-MS-019).
[HUB-STD-022](../../standards/hub-spoke-platform.md) recommends a dated
decision from the security owner when the hub exposes a public IP. Include
the selected tier, eligible addresses, exclusions and any unresolved risks.

| Source ID | Public-safe source or description | Verification status |
| --- | --- | --- |
| DDOS-SRC-001 | Request for a reusable DDoS Protection platform design | Business requirements unverified. |
| DDOS-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) (network isolation), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) (mandatory cost management tags) | Repository guardrails. Neither requires DDoS Protection by name. |
| DDOS-SRC-003 | Microsoft Learn pages listed under [sources](#related-artefacts-and-sources) | Read 2026-12-08. Not verified by the repository claim check. Not tested in Azure. |

| Requirement ID | Platform requirement and source ID | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| DDOS-REQ-001 | Know and protect every in-scope public IP (DDOS-SRC-001, GR-001 exposure approval). | Inventory with protected or accepted-risk status. | DDOS-DEC-001, 002, 006. | Inventory review. Policy compliance covers virtual network protection only, not IP Protection. None yet. |
| DDOS-REQ-002 | Detect and alert on attacks (DDOS-SRC-001). | Recipients and response time TBD. | DDOS-DEC-003. | Alert test and approved simulation. None yet. |
| DDOS-REQ-003 | Respond to and recover from attacks (DDOS-SRC-001). | Recovery time objective (RTO) and escalation TBD. | DDOS-DEC-003, 004. | Exercise missing. |
| DDOS-REQ-004 | Control plan changes and access to attack data (DDOS-SRC-002). | Role and access review. | DDOS-DEC-001. | Access evidence missing. |
| DDOS-REQ-005 | Control and allocate cost (DDOS-SRC-002). | Budget and allocation TBD. GR-003 tag keys. | DDOS-DEC-001, 005. | Billing review missing. |

## Platform architecture

### Topology and flows

Both views show proposed designs. Version 0.2, 2026-12-12. Owner to confirm.

The [logical view](../../diagrams/ddos-protection-platform-logical.mmd) shows
a web application behind Application Gateway. The dashed arrow is optional.

```mermaid
flowchart TB
  users["Internet clients"]
  ip["Protected public IP address"]
  subgraph perimeter["Perimeter virtual network"]
    gateway["Application Gateway with WAF"]
    app["Web application"]
  end
  alert["Azure Monitor alert"]
  logs["Log Analytics workspace"]
  ops["Incident responder"]
  support["DDoS Rapid Response"]
  users -->|"HTTPS after network mitigation"| ip
  ip -->|"Web traffic"| gateway
  gateway -->|"Allowed requests"| app
  ip -->|"Attack status metric"| alert
  ip -->|"Diagnostic logs"| logs
  alert -->|"Notify"| ops
  ops -.->|"Network Protection only"| support
```

Network mitigation protects the public address. The web application firewall
filters requests. Azure Monitor notifies the responder, who can contact DDoS
Rapid Response during an attack under Network Protection.

The [deployment view](../../diagrams/ddos-protection-platform-deployment.mmd)
shows how one Network Protection plan can cover several virtual networks.

```mermaid
flowchart TB
  subgraph tenant["Microsoft Entra tenant"]
    subgraph platform["Platform subscription"]
      plan["DDoS protection plan"]
      hub["Self-managed hub virtual network"]
    end
    subgraph workloads["Workload subscriptions"]
      spokeA["Perimeter virtual network"]
      spokeB["Application virtual network"]
    end
  end
  plan -->|"Hub association"| hub
  plan -->|"Perimeter association"| spokeA
  plan -->|"Application association"| spokeB
  hub -->|"Check eligible addresses"| h["Firewall and Bastion public IPs"]
  spokeA -->|"Check eligible addresses"| a["Application Gateway public IP"]
  spokeB -->|"Check eligible addresses"| b["Load Balancer public IP"]
```

Check each public address separately. Peering alone does not associate a
spoke with the plan. The hub shown here is a virtual network managed by the
adopter. For Virtual WAN, check the limits below.

- Choose Network Protection per virtual network or IP Protection per
  eligible public address ([D-REF]).
- One plan can serve many subscriptions and regions in one Microsoft Entra
  tenant ([D-OVER]).
- No application or resource changes are needed ([D-OVER]).
- Protected types include public IPs on virtual machines, Load Balancer,
  Application Gateway, eligible API Management deployments, Bastion, Azure Firewall,
  network virtual appliances (NVAs), Service Fabric, VPN Gateway and
  bring-your-own IP ranges ([D-REF]).
- A public IP prefix on a public load balancer frontend is supported with
  Network Protection ([D-SKU]).
- VPN gateways are protected, but auto-tuning (Microsoft also calls it adaptive
  tuning) is not supported for them ([D-SKU]).

Placement by topology (recommendations):

- [Self-managed hub-spoke](hub-spoke-platform.md): associate the hub virtual
  network to cover firewall and Bastion public IPs ([D-REF]). Associate every
  spoke that has public IPs as well, because Microsoft says to protect every
  supported public IP ([D-SEC]).
- [Virtual WAN](virtual-wan-platform.md): associate spoke or perimeter virtual
  networks ([V-ARCH], [V-WAF]). Do not assume the plan protects
  a managed hub. Check the [secured hub caveat](#source-conflicts-and-unchecked-items).
  Place
  internet ingress in protected spokes. The risk owner must decide whether the
  remaining hub public IPs are acceptable.
- Web workloads: use DDoS Protection with a WAF ([D-REF]).

### Tiers

| Aspect | Network Protection | IP Protection |
| --- | --- | --- |
| Unit | Plan associated with virtual networks ([D-OVER]) | Pay per protected IP, with no plan ([D-OVER]) |
| DDoS Rapid Response (Microsoft's attack support team), cost protection (service credit after an attack), WAF discount | Included ([D-SKU]) | Not included ([D-SKU]) |
| Cost | Fixed monthly plan covering up to 100 public IPs, then overage ([D-FAQ], [D-PERM]) | Per protected IP ([D-SKU]) |

Microsoft's cost guidance is that IP Protection is cheaper below 15 public IPs
and Network Protection above 15 ([D-FAQ]). Features can outweigh the count.
Confirm current prices. The pricing page was not checked.

If you change from Network Protection to IP Protection, enable IP Protection
before you disable Network Protection. This avoids a gap in protection
([D-SWITCH]).

No maximum number of plans or other service quota was found in the checked
sources. Do not read that as no limit.

### Mitigation thresholds and scaling

- Where supported, the service tunes thresholds automatically for TCP SYN,
  TCP and UDP ([D-FEAT]). VPN gateways lack this feature ([D-SKU]).
- Custom policy, which sets your own threshold, is generally available. Inbound
  packets-per-second ranges are: TCP 50,000 to 2,000,000, UDP 20,000 to 200,000,
  and TCP SYN 1,000 to 100,000 ([D-CUST]).
- A custom threshold turns off auto-tuning for that protocol. The association
  does not move to a replacement public IP ([D-CUST]).
- Custom policy is limited to virtual machines, scale sets, Azure Kubernetes
  Service (AKS), Standard Load Balancer, Azure Firewall, Bastion and Application
  Gateway ([D-CUST]). VPN Gateway is not among them.
- Use auto-tuning unless measured traffic justifies a custom value
  (recommendation). Thresholds are adopter inputs.
- Mitigation might not start instantly ([D-FAQ]). Microsoft recommends designing
  applications to scale out and autoscale to absorb traffic that gets through
  ([D-BP], [D-SEC]).

### Network, identity and change constraints

- Public IPs in Azure Resource Manager virtual networks are the protected
  resource type ([D-FAQ]).
- A protected virtual network cannot move resource group or subscription.
  Disabling protection to move it resets tuned thresholds ([D-QS]).
- A plan cannot move between subscriptions. You must delete and recreate it
  ([D-PERM]). Choose the plan's subscription carefully.
- Dissociate all virtual networks before deleting a plan ([D-QS]).
- Managing plans needs Network Contributor, or a custom role with the
  `Microsoft.Network/ddosProtectionPlans/read`, `write`, `delete` and
  `join/action` actions ([D-PERM]).
- Enabling protection on a virtual network also needs virtual network
  permissions ([D-PERM]).
- After protection is enabled, later virtual network operations still require
  `join/action` ([D-PERM]). Without it, workload deployments that change the
  network can fail.
- Microsoft recommends restricting plan creation with Azure Policy or
  role-based access control (RBAC), and using Conditional Access for
  administrators ([D-SEC]).

Least privilege (recommendation, not tested):

- Give workload deployment identities a custom role with only
  `Microsoft.Network/ddosProtectionPlans/read` and `join/action`, scoped to the
  plan. Do not give them Network Contributor on the plan.
- Keep plan `write` and `delete` with the platform team.

Do not design on Basic public IPs. They were retired on 30 September 2025
([Basic IP guidance][IP-BASIC]), although [D-SKU] still lists their protection.
Application Gateway v1 retired on 28 April 2026 ([IP-BASIC]), although
[D-FAQ] still mentions it for the WAF discount.

### Zones and regional resilience

- In regions that support availability zones, the service is zone-redundant by
  default and you cannot disable this ([D-REL]). Microsoft says your public IPs
  must also be zone-redundant for full zone resilience ([D-REL]).
- If the plan's region fails, IPs elsewhere stay protected. Plan management
  might be unavailable ([D-REL]).
- Global public IPs stay protected under IP Protection during a region failure
  ([D-REL]).
- A service level agreement (SLA) covers availability of the mitigation service
  ([D-REL]). Its percentage was not checked.
- Microsoft recommends multi-region deployment with protection in each region
  and failover through Traffic Manager or Front Door ([D-SEC]).

### Monitoring and alerts

Metrics are on the public IP resource ([D-MREF]). Alerts and diagnostic settings
are therefore per public IP. Associating a virtual network does not complete
monitoring.

For each protected public IP:

- Create a metric alert on `IfUnderDDoSAttack`, at 1 or more using the Maximum
  aggregation ([D-ALERT], [D-SEC]).
- Create a diagnostic setting for the `DDoSProtectionNotifications` and
  `DDoSMitigationFlowLogs` resource logs ([D-MREF], [D-SEC]).

| Signal | Use | Source |
| --- | --- | --- |
| `IfUnderDDoSAttack` | Attack status | [D-MREF] |
| `PacketsDroppedDDoS`, `PacketsForwardedDDoS` | Mitigation effect | [D-MREF] |
| `DDoSTriggerSYNPackets`, `DDoSTriggerTCPPackets`, `DDoSTriggerUDPPackets` | Current trigger values | [D-MREF] |
| `DDoSProtectionNotifications`, `DDoSMitigationFlowLogs` | Resource logs to design on | [D-MREF] |

Log changes to check:

- Do not build on `DDoSMitigationReports`. Microsoft said it would stop on or
  around mid-August 2026, with the old pipeline deprecated by September 2026
  ([D-LOG]).
- Its current status is unconfirmed. Pages read still list it. [D-SEC] still
  includes it in the categories to send. [D-LOG] calls the retirement dates
  approximate, and says the flow log schema changes from the same migration are
  not live yet.
- Flow log columns are scheduled to be renamed, port fields to become numeric,
  and attack identifier and geography fields to be added ([D-LOG]).
- Check the live schema. Review queries and the parsers in your security
  information and event management (SIEM) system.

Keeping the alerts and logs complete (recommendation):

- The pipeline or process that creates or replaces a public IP also creates its
  alert and diagnostic setting. The platform team owns this step.
- The built-in logging policy under [enterprise integration](#enterprise-integration)
  can deploy diagnostic settings. No built-in policy listed there creates alerts.
- Compare the public IP inventory with alert rules on a set cycle.

Other behaviour:

- Attack metrics are retained for 30 days ([D-FEAT]). Keep longer history
  elsewhere if you need it.
- Peacetime telemetry, meaning DDoS metrics during normal operation, is in
  public preview. It is enabled automatically for supported protected resources,
  but protection alone does not establish that an IP is eligible ([D-MON]).
- Missing data is not the same as zero ([D-MON], [D-ALERT]). Review any alert
  that infers an attack from the presence of a metric or from non-zero traffic
  ([D-ALERT]).
- Mitigation alerts go to Microsoft Defender for Cloud, and Microsoft Sentinel
  integration is available ([D-BP]).
- Logs contain source IP addresses. Microsoft recommends restricting access
  ([D-SEC]).
- Microsoft states that DDoS Protection does not store customer data ([D-SKU]).
  Your own log workspace still holds what you send to it.

### Response and testing

- Microsoft recommends a response team, a runbook and a post-attack review
  ([D-RESP], [D-SEC]).
- Technical support needs an Azure support plan. The highest severity you can
  select depends on the plan and your country or region ([D-SUPPORT]). Confirm
  before an attack that your plan allows severity A. The plan is an adopter
  input.
- The person raising the request needs Owner, Contributor, Support Request
  Contributor or a custom role with `Microsoft.Support/*` on the subscription
  ([D-SUPPORT]).
- DDoS Rapid Response is for Network Protection only. Raise a support request at
  severity A with problem type "Under attack" and select the linked DDoS plan
  ([D-DRR]).
- IP Protection customers raise an ordinary support request ([D-RESP]).
- Simulate only through approved testing partners (MazeBolt, Red Button and
  RedWolf), against your own protected public IPs ([D-TEST]). Get internal
  authorisation first.

### Cost drivers

- Network Protection is billed to the plan's subscription, with overage above
  100 public IPs ([D-PERM]). Agree how to recharge consumers.
- Disabling protection on a virtual network does not stop billing. You must
  delete the plan resource ([D-QS]).
- With Network Protection only, an Application Gateway with WAF in a protected
  virtual network is billed at the non-WAF rate ([D-FAQ], [D-SKU]).
- Cost protection gives service credit for data transfer and scale-out from
  documented DDoS attacks, with Network Protection only ([D-OVER]). Its terms
  were not checked.
- Confirm Azure Monitor ingestion charges for the selected log destination and plan before agreeing the monitoring budget. This cost was not checked.
- Budget for the Azure support plan, and for any simulation partner fees.
  Neither price was checked.

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Plan subscription and resource group | Enterprise supplies placement. Landing zone guidance on plan placement was not checked. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates peered networks but exposes no plan input. |
| Identity | Plan and join permissions | Identity team scopes roles, including workload deployment identities. | Unverified. |
| Networking | Virtual network association, public IP inventory | Workload teams declare public exposure. The platform team checks it. | Inventory missing. |
| Governance | Azure Policy built-ins, exceptions | Governance owner assigns and reviews. See [policy platform](../governance/azure-policy-governance-platform.md). | Not assigned. |
| Monitoring | Diagnostic settings, alerts, incident routing | Operations supplies workspace and on-call. | See [central monitoring](../../patterns/management/central-monitoring.md). Not integrated. |

Microsoft Learn lists these built-in policies ([D-POL]):

- "Virtual networks should be protected by Azure DDoS Protection": Modify,
  Audit or Disabled.
- "Public IP addresses should have resource logs enabled for Azure DDoS
  Protection": AuditIfNotExists, DeployIfNotExists or Disabled.

Neither policy checks that a public IP is protected under IP Protection. The
first applies to Network Protection. The second checks logging, not protection.
If you use IP Protection, name an owner for an inventory query or custom control
that checks each IP. Microsoft recommends Azure Resource Graph queries to find
protection gaps ([D-SEC]). No query or control exists in this repository.

Design recommendation: start with Audit. A Modify effect can change virtual
networks that Terraform also manages. Test for configuration drift before using
it.

Modify and DeployIfNotExists remediate through a managed identity on the policy
assignment. Give it the minimum roles it needs ([AZ-REMEDIATE]). The portal
grants the listed roles. Other methods need a manual grant ([AZ-REMEDIATE]).
For Modify, check that the identity can also join a plan outside the assignment
scope (not tested).

## Technical design and decisions

All decisions are recommendations for review. No architecture decision record
(ADR) covers DDoS Protection.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DDOS-DEC-001 | DDOS-REQ-001, 004, 005 | Select a tier from the public IP count and the need for DDoS Rapid Response, cost protection and WAF discount. If Network Protection, use one shared plan in a platform subscription. Sharing lowers duplication but makes one team a dependency. | Recommended. Tier is an adopter input. [D-SKU], [D-FAQ], [D-OVER]. | Platform and FinOps (cloud cost management) owners. |
| DDOS-DEC-002 | DDOS-REQ-001 | Protect every supported public IP, and remove public IPs where Private Link serves the need ([D-SEC]). | Recommended. | Network and security owners. |
| DDOS-DEC-003 | DDOS-REQ-002, 003 | Per-IP attack alert, notification and flow logs, a runbook and approved simulation. Adds log cost and effort. | Recommended. [D-ALERT], [D-RESP], [D-TEST]. | Operations and security owners. |
| DDOS-DEC-004 | DDOS-REQ-003 | Pair with WAF for web workloads and design applications to scale. | Recommended. [D-REF], [D-BP]. | Workload owners. |
| DDOS-DEC-005 | DDOS-REQ-005 | Review inventory, plan use and cost on a set cycle. Microsoft recommends quarterly reviews ([D-SEC], [D-OPT]). | Recommended. Cycle is an adopter input. | FinOps owner. |
| DDOS-DEC-006 | DDOS-REQ-001 | For a Terraform-managed virtual network, set the association in the configuration that owns the network. The platform team supplies the plan ID as an input. Associating it another way risks a later apply removing protection (not tested). Check for drift. | Recommended. No Microsoft source. | Platform and workload owners. |

### Alternatives and variants

| Alternative or variant | Decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| IP Protection | DDOS-DEC-001 | Few public IPs and no need for Network Protection-only features. | Enablement is per IP, so new IPs can be missed. Neither listed built-in policy detects this. |
| Infrastructure protection only | DDOS-DEC-001, 002 | Accepted risk for non-critical or unsupported services. | No telemetry or alerting, and a higher threshold. |
| Front Door for web entry | DDOS-DEC-002, 004 | Global HTTP applications. | Separate platform protection. Origins with public IPs still need assessment. |

## Security and threat model

The assets are application availability, the plan and its associations, the
public IP inventory and attack logs. The trust boundaries are internet to Azure
public IP, and operator to management. No formal threat model or risk acceptance
exists.

| Threat or risk ID | Requirement and control IDs | Mitigation and responsible owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| DDOS-THR-001: volumetric or protocol attack on a public IP | DDOS-REQ-001, 002 | Protection and alerts. Platform owner. | Approved simulation missing. | Mitigation might not start instantly. |
| DDOS-THR-002: application layer attack | DDOS-REQ-003 | WAF and application controls. Workload owner. | WAF tests missing. | Outside DDoS Protection scope. |
| DDOS-THR-003: unprotected or replaced public IP | DDOS-REQ-001 | Inventory and review. Policy helps for virtual network protection only. Recheck custom policy, alert and logs after IP replacement. | Compliance evidence missing. | Unaccepted. |
| DDOS-THR-004: unsupported resource, including Virtual WAN hub | DDOS-REQ-001, 003 | Move ingress to protected virtual networks or accept the risk. | Review missing. | Risk owner to decide. |
| DDOS-THR-005: plan removed or dissociated, or logs disclosed | DDOS-REQ-004 | Prevent: restricted roles and log access, Conditional Access, and a `CanNotDelete` lock on the plan ([AZ-LOCK]). Detect: see below. | Access review missing. | Unaccepted. |

To detect removal (recommendation, not tested):

- Alert on plan deletion in the Azure activity log.
- Review activity log writes to protected virtual networks and public IPs.
- Check protection status in the inventory, because a write event might not show
  that protection changed.

A `CanNotDelete` lock stops deletion, not changes ([AZ-LOCK]). It does not stop
someone dissociating a virtual network.

## Pattern selection

| Requirement ID | Pattern and readiness | Platform role and fit | Dependencies or gap |
| --- | --- | --- | --- |
| DDOS-REQ-001 | [VNet component](../../patterns/networking/virtual-network.md), buildable | The optional `ddos_protection_plan_id` input associates a virtual network. It is off by default. | Does not create the plan or protect individual IPs. |
| DDOS-REQ-001–005 | [Plan-plus-alert profile](../../patterns/networking/ddos-standard.md), guidance | Network Protection plan and attack alerts. | Associations, diagnostics, IP Protection and live response remain external. |

## Well-Architected Framework and evidence

Microsoft's [service guide catalogue][WAF-CAT] listed no DDoS Protection guide
when checked. The pillar mapping below is this document's own, drawn from
[D-BP] and [D-SEC]. It is not Microsoft service guide advice or certification.

| Pillar | Requirement and decision IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | DDOS-REQ-003; DEC-004 | Scale out. Multi-region where required. | Targets and exercises missing. |
| Security | DDOS-REQ-001, 004; DEC-002 | Coverage, WAF, restricted roles. | Some resources cannot be protected. |
| Cost Optimization | DDOS-REQ-005; DEC-001, 005 | One plan, tier choice, regular review. | Prices and cost protection terms unchecked. |
| Operational Excellence | DDOS-REQ-002, 003, DEC-003 | Policy, alerts, runbook, simulation. | Candidate runbook exists. No response rehearsal. |
| Performance Efficiency | DDOS-REQ-003; DEC-004 | Auto-tuning and application autoscale. | Capacity under attack untested. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Associate the virtual network or enable the IP. Create alerts and diagnostic settings for each public IP. | Declare public IPs, owners and critical services. Grant needed roles. | [First-time setup](#first-time-setup). Runbook rehearsal missing. |
| Operations | Monitor, run incident response, raise DDoS Rapid Response, review after attacks. Add alerts and logs for new or replaced IPs. | Confirm application impact and recovery. Tell the platform team about new or replaced public IPs. | Support hours TBD. |
| Change and transition | Assess plan, association and log schema changes, and stage them. | Tell the platform team before moving or replacing resources. | Moving can reset tuned thresholds. |
| Exceptions and deprecation | Record unprotected resources with approver and expiry. | Accept risk through the accountable authority. | None approved. |
| Offboarding | Dissociate the virtual network or disable the IP. Delete an unused plan, after removing any lock. | Authorise removal of protection. | Check billing has stopped. Disabling IP Protection also ends that IP's DDoS telemetry ([D-PSIP]). |

### First-time setup

This sequence comes from the Microsoft how-to pages. It has not been run for
this design. For Network Protection, the built-in Modify policy or the Terraform
configuration that owns the network can do the association. The built-in logging
policy can deploy the diagnostic setting.

Network Protection:

1. Create one DDoS protection plan in the chosen subscription ([D-QS]). You need
   Network Contributor or the plan actions listed in [D-PERM]. It worked if the
   plan appears under **DDoS protection plans**.
2. Associate each virtual network that has public IPs ([D-QS]). Follow
   DDOS-DEC-006 for Terraform-managed networks. You need `join/action` on the
   plan and virtual network permissions ([D-PERM]). It worked if the network
   appears under the plan's **Protected resources** ([D-QS]).

[NAT Gateway StandardV2](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-nat-gateway-standardv2)
is a separate preview case. A public IP prefix inherits Network Protection
only after you associate the gateway with a subnet in the protected network.
IP Protection requires an individual StandardV2 address. Custom policies are
unsupported. Confirm region and cloud support before using the preview.

IP Protection for ordinary Standard addresses:

1. Enable protection on each eligible Standard SKU public IP ([D-PSIP]). It worked if
   `DdosSettings.ProtectionMode` returns `Enabled` ([D-PSIP]). The checked pages
   do not name the least-privilege role for this step.

Then, for both tiers:

1. Open each public IP, select **Properties**, then **DDoS protection**. It
   worked if **Protection status** shows the IP as protected ([D-SWITCH]).
2. Create the diagnostic setting for the two log categories in
   [monitoring and alerts](#monitoring-and-alerts). It worked if the setting
   lists both categories and your workspace. Do not expect rows in normal
   operation, because these logs report attacks and mitigation ([D-LOG],
   [D-MON]).
3. Create the `IfUnderDDoSAttack` alert and its action group ([D-ALERT]). For email receivers, complete the required one-time passcode verification within 30 minutes of saving. An unverified receiver cannot receive alert or test notifications after enforcement is active ([AZ-AG]).
4. Test the action group from its **Test** button. It worked if the test status
   is **Success** and recipients get the message ([AZ-AG]). This tests
   notification delivery only. Verify attack detection, mitigation and alert
   routing separately through an approved [simulation](#response-and-testing).
5. View the public IP's metrics. On an IP eligible for the preview, traffic
   metrics can show data while attack status reports 0 ([D-MON]).

An action group test does not prove that the alert rule fires. The checked pages
give no way to prove that end to end without an attack or an approved
simulation. The checked pages also do not name the roles for creating alerts and
diagnostic settings.

## Deployment and guardrails

The [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
can associate an existing plan. The [single-network example](../../../infra/terraform/examples/virtual-network/main.tf)
does not pass that input. Neither does the reference landing zone. For either
root, extend the configuration that owns the network through review first.
The [Azure test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
verified network settings without a DDoS plan. State ownership remains an adopter input.

[Profile](../../patterns/networking/ddos-standard.md), [standard](../../standards/ddos-protection.md), [module](../../../infra/terraform/modules/networking/ddos-protection/README.md), [example](../../../infra/terraform/examples/ddos-protection/README.md) and [runbook](../../runbooks/ddos-protection-operations.md) exist.

The delivered profile creates a Network Protection plan and an attack-status metric alert for each supplied public IP.
Network owners supply VNet associations. Operations supplies diagnostics and verifies notification receipt.
IP Protection, eligibility checks, effective mitigation and response exercises remain outside the module.

[Named mock assertions](../../../infra/terraform/modules/networking/ddos-protection/tests/baseline.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

| Requirement ID and guardrail ID | Checkov check | OPA policy and unit tests | Azure Policy definition and assignment | Coverage, gap and owner |
| --- | --- | --- | --- | --- |
| DDOS-REQ-001, no repository guardrail | None | None | Built-ins above. Not assigned or verified here. | Adopter decides whether DDoS coverage needs a guardrail. Security owner. |
| DDOS-REQ-002, GR-001 and GR-002 | None for DDoS plans | None | None | Confirm protected public IP scope, transport security and exceptions separately. Network and security owners. |
| DDOS-REQ-005, GR-003 | None for DDoS plans | None | None | Tag the plan and public IPs. Policy owner. |

## Source conflicts and unchecked items

| Topic | Conflict | Treatment here |
| --- | --- | --- |
| NAT Gateway | [D-SEC] says NAT Gateway public IPs are unsupported. [D-REF] and [D-SKU] exclude only the Standard SKU, with StandardV2 in preview. | Do not rely on preview. |
| Plan move | [D-PERM] says not between subscriptions. [D-SEC] adds resource groups. | Plan to recreate for either. |
| API Management | [D-REF] says Premium tier only and also lists "external mode". [D-SKU] and [D-SEC] name virtual network integration. | Check both tier and mode before relying on it. |
| Virtual WAN secured hub | [V-WAF], [D-REF] and [D-SKU] say not supported. The [secured hub public IP page][FW-PIP] says secured hub firewalls can enable enhanced DDoS mitigation with customer-provided public IPs. | Do not rely on it until Microsoft confirms. |
| Trigger metric name | [D-FEAT] names one metric. [D-MREF] has three per-protocol metrics. | Use [D-MREF]. |
| `DDoSMitigationReports` | Retirement dates have passed but pages still list it. | Status unconfirmed. |

Not checked: pricing page, SLA percentage, cost protection terms, alert
templates, the Firewall Manager DDoS page,
support plan prices and severity table, and landing zone guidance on plan
placement.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/ddos-protection.md), [profile](../../patterns/networking/ddos-standard.md) and [runbook](../../runbooks/ddos-protection-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | DDOS-STD-005 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | DDOS-STD-005 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | DDOS-STD-006 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | DDOS-STD-009, DDOS-STD-010 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | DDOS-STD-008 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | DDOS-STD-011, DDOS-STD-012 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | DDOS-STD-006 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | DDOS-STD-012, DDOS-STD-013 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | DDOS-STD-001, DDOS-STD-013 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and acceptance

These are example gates. The repository owner agrees decision rights.

| Example gate | Prompts for acceptance and evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Inventory, tier reasoning and risks ready for review? | Network and security owners. Unverified. |
| Architecture approval | Threat model, exceptions, response and cost accepted? | Architecture, security, operations and FinOps. Missing. |
| Deployable | Components, policy, alerts and runbook verified? | Engineering, security and operations. Missing. |

Architecture approval, deployability and authorisation to deploy in an
environment are separate.

## Validation checklist

- [ ] List every public IP and mark it protected or accepted risk.
- [ ] Choose the tier and the plan subscription, and record why.
- [ ] Confirm each in-scope public IP shows as protected.
- [ ] Confirm each protected public IP has an alert and a diagnostic setting,
  including new and replaced IPs.
- [ ] Check join permissions for deployment identities.
- [ ] Confirm the support plan allows severity A.
- [ ] Test the action group and rehearse the response runbook.
- [ ] Book an approved simulation if authorised.
- [ ] Confirm the log category status and update queries.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| DDOS-OPEN-001 | DDOS-REQ-001–005 | Agreed targets, contract and acceptance for the [DDoS Protection standard](../../standards/ddos-protection.md) missing. | Platform and repository owners | Dated agreement. | Open |
| DDOS-OPEN-002 | DDOS-DEC-001 | Tier and plan placement undecided. No ADR. | Architecture owner | Recorded decision. | Open |
| DDOS-OPEN-003 | DDOS-REQ-001–002 | Plan and alert profile exists. IP Protection, effective association, protection checks and runbook rehearsal remain open. | Engineering and operations owners | Tested revision. | Open |
| DDOS-OPEN-004 | DDOS-THR-004 | Unsupported resources need risk acceptance. | Security and risk owners | Signed decision. | Open |
| DDOS-OPEN-005 | DDOS-SRC-003 | Source conflicts, log retirement status and unchecked items. | Evidence verifier | Recheck before use. | Open |

## Related artefacts and sources

- [Virtual WAN platform](virtual-wan-platform.md),
  [hub-and-spoke platform](hub-spoke-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [edge connectivity](edge-connectivity-traffic-management-platform.md),
  [regional traffic management](regional-traffic-management-platform.md).

Microsoft Learn, read 2026-12-08:

- D-OVER: [overview][D-OVER]
- D-SKU: [tier comparison][D-SKU]
- D-REF: [reference architectures][D-REF]
- D-FAQ: [FAQ][D-FAQ]
- D-BP: [fundamental best practices][D-BP]
- D-SEC: [secure DDoS Protection][D-SEC]
- D-FEAT: [features][D-FEAT]
- D-CUST: [custom policy][D-CUST]
- D-PERM: [permissions][D-PERM]
- D-QS: [manage DDoS Protection][D-QS]
- D-MON: [monitoring][D-MON]
- D-MREF: [monitoring data reference][D-MREF]
- D-ALERT: [alerts][D-ALERT]
- D-LOG: [diagnostic logs][D-LOG]
- D-DRR: [Rapid Response][D-DRR]
- D-RESP: [response strategy][D-RESP]
- D-TEST: [simulation testing][D-TEST]
- D-POL: [built-in policy reference][D-POL]
- D-REL: [reliability][D-REL]
- V-ARCH: [hub-spoke architecture with Virtual WAN][V-ARCH]
- V-WAF: [Virtual WAN service guide][V-WAF]
- IP-BASIC: [Basic public IP upgrade guidance][IP-BASIC]
- WAF-CAT: [Well-Architected service guide catalogue][WAF-CAT]
- D-PSIP: [enable IP Protection with PowerShell][D-PSIP]
- D-SWITCH: [switch tiers and check protection status][D-SWITCH]
- D-OPT: [cost optimisation principles][D-OPT]
- D-SUPPORT: [create a support request][D-SUPPORT]
- AZ-LOCK: [lock resources][AZ-LOCK]
- AZ-REMEDIATE: [remediate with Azure Policy][AZ-REMEDIATE]
- AZ-AG: [action groups][AZ-AG]
- FW-PIP: [customer-provided public IPs in secured hubs][FW-PIP]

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
[D-PSIP]: https://learn.microsoft.com/en-us/azure/ddos-protection/manage-ddos-protection-powershell-ip
[D-SWITCH]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-switch-ddos-protection-tier
[D-OPT]: https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-optimization-guide
[D-SUPPORT]: https://learn.microsoft.com/en-us/azure/azure-portal/supportability/how-to-create-azure-support-request
[AZ-LOCK]: https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources
[AZ-REMEDIATE]: https://learn.microsoft.com/en-us/azure/governance/policy/how-to/remediate-resources
[AZ-AG]: https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups
[FW-PIP]: https://learn.microsoft.com/en-us/azure/firewall/secured-hub-customer-public-ip

## Source verification boundary

The [RA claim record](../../../sources/claims/ddos-protection-platform.yaml) records the independent product-source review and unresolved conditions for this architecture.
The [standard claim record](../../../sources/claims/ddos-protection.yaml) has a separate scope.
The review remains partial. The companion record identifies unsupported or conflicting evidence.
Native quotation retrieval was unavailable. A successful native quotation check is not claimed.
Source support, quotation matching, architecture approval and live verification are separate.
Keep the source-check date unset while the recorded verification gaps remain.
