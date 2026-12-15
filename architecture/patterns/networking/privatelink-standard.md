---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Private service access with Azure Private Link and private DNS

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.2. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) combines the DNS and registry endpoint examples for offline tests. The private path has no integrated policy checks or Azure proof. |
| Catalogue name | `networking-privatelink-standard` |
| Domain | Networking; dependencies on security, management and governance |
| Owner | Network platform owner (recommended role; not appointed) |
| Last reviewed | Unverified; written 2026-12-08 from a facts file, sources not opened by the author |

## Business need and platform outcome

Workload teams need to reach Azure services over a private address, with names
that resolve correctly. This pattern recommends one repeatable way to create
private endpoints, integrate private DNS, approve connections and operate the
result. It is not evidence that any client can connect. The adopting
organisation supplies the business case, targets and approvals.

## Applicability and boundaries

A private endpoint is a network interface that uses a private IP address from
your virtual network to connect to a service powered by Azure Private Link
([private endpoint overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)).
Only the client side can open connections through it
([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)).
It carries only TCP and UDP
([Private Link FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)).

Use this pattern when clients on an Azure or connected network need private
access to a supported service. Do not use it:

- when the target service starts the connection to your network;
- when the protocol is neither TCP nor UDP;
- as a substitute for service authentication, authorisation or the service's
  own public access setting;
- to design hybrid connectivity, a full DNS service, ingress or an application.

The [private service connectivity reference architecture](../../reference-architectures/networking/private-service-connectivity-platform.md)
gives the platform context. Region and private endpoint support must be checked
for each target service.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request an endpoint for a named resource and subresource, from a named client network. | Network, service and consumer roles; agreement unverified. |
| Variants and prerequisites | Endpoint in the consumer network or a shared network; address space, subnet, DNS zones and links, approval path. | Network owner; supported variants not agreed. |
| Expectations | Availability, support hours, request lead time, RTO and price allocation are your inputs. | No service level evidence. |
| Responsibilities | Platform operates endpoints and DNS; the resource owner approves connections and controls public access; consumers test their clients. | Responsibility agreement unverified. |

## Changes that can break connectivity

Read these before the design detail.

| Action | Effect | Recommended guard |
| --- | --- | --- |
| Linking a private link DNS zone to a network | A resource with private endpoints elsewhere and no record in the zone gets `NXDOMAIN` ([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)). | Inventory the resources of that service type that clients reach publicly before linking. |
| Using one zone for endpoints of two different Azure services | The first A record is deleted ([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)). | One zone per service name, as Microsoft recommends. |
| Deleting an endpoint that has a DNS zone group | All DNS records in the zone group are deleted ([DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)). | Plan for an outage before removal or replacement. List affected names, clients and owners. Agree how to restore each record and test resolution afterwards. |
| Turning High Scale Private Endpoints on or off | Connections reset once ([endpoint limits](https://learn.microsoft.com/azure/private-link/increase-private-endpoint-vnet-limits)). | Use a maintenance window. |
| Creating an endpoint and assuming the service is now private | Public network access is not necessarily restricted ([private endpoint overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)). | Set and test the target's public access setting separately. |

## Requirements and traceability

PLS-REQ-001 to 006 are design requirements derived from the catalogue entry and
repository guardrails. No owner has agreed them.

| Source ID | Source | Verification |
| --- | --- | --- |
| PLS-SRC-001 | [Pattern catalogue](../../pattern-catalogue.md), entry `networking-privatelink-standard`. | Repository file; not a business approval. |
| PLS-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository requirements. |
| PLS-SRC-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md). | Status Recommended; not accepted. |
| PLS-SRC-004 | Facts file `sources/claims/privatelink-standard.yaml`. | Quoted Microsoft Learn evidence; the author did not open the pages. |

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| PLS-REQ-001 | Reach supported services privately (PLS-SRC-001, 002). | PLS-DEC-001 | Connection succeeds from each intended client network; not run. |
| PLS-REQ-002 | Resolve service names to the private address (PLS-SRC-001, 002). | PLS-DEC-002 | Resolution tested from Azure and connected networks; not run. |
| PLS-REQ-003 | Control approval and public access (PLS-SRC-002). | PLS-DEC-003 | Test denial of unapproved connections and public access outside any approved exception. Test pending. |
| PLS-REQ-004 | Control traffic to endpoints (PLS-SRC-002, 003). | PLS-DEC-004 | Allowed and denied flows tested; not run. |
| PLS-REQ-005 | Redeploy and recover (PLS-SRC-001). | PLS-DEC-005 | Rehearse recovery against your targets. Include regional failover where required. Neither test has run. |
| PLS-REQ-006 | Own monitoring, limits and cost (PLS-SRC-001, 002). | PLS-DEC-006 | Alerts, quota review and tags verified; not run. |

## Platform architecture

### Topology and flows

**Private endpoint access, logical view.** Maturity: guidance; not deployed.
Version 0.1, 2026-12-08; owner as above. Related:
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md).
[Source](../../diagrams/privatelink-standard-logical.mmd).

```mermaid
flowchart LR
  client["External: client in a virtual network"]
  onprem["Optional: on-premises client and DNS server"]
  forwarder["Optional: DNS forwarder in Azure"]
  zone["Recommended: private DNS zone<br/>linked to client networks"]
  owner["External: target resource owner"]
  subgraph subnet["Network boundary: private endpoint subnet"]
    pe["Recommended: private endpoint"]
  end
  subgraph service["Trust boundary: target Azure service, outside the subnet"]
    target["External: target resource and subresource"]
  end
  client -->|"resolve service name"| zone
  onprem -->|"conditional forward"| forwarder
  forwarder -->|"resolve"| zone
  client -->|"TCP or UDP"| pe
  onprem -.->|"TCP or UDP over connected network"| pe
  pe -->|"Private Link"| target
  owner -->|"approve connection"| target
```

Legend: "Recommended" is what this pattern provides. "External" is supplied by
others. "Optional" applies only to connected networks. Subgraphs mark network
and trust boundaries.

Text description: a client resolves the service name through a linked private
DNS zone and receives the private endpoint address. It then connects to the
endpoint, which reaches the target resource over Private Link. An on-premises
client forwards the query to a DNS forwarder in Azure and uses an existing
connected network. The resource owner approves the connection. The diagram has
not been rendered or visually reviewed.

Traffic uses the Microsoft backbone and does not traverse the internet, and
Private Link stores no customer data
([Private Link FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)).

### Components, standards and interfaces

| Component | Behaviour to design for | Owner role |
| --- | --- | --- |
| Private endpoint | Must be in the same region and subscription as its virtual network; the target can be in another region. Each subresource needs its own endpoint ([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)). | Network platform |
| Private DNS zone and links | The service name must resolve to the endpoint private IP ([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)). A network cannot link two zones of the same name ([FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)). | DNS |
| DNS zone group | Keeps records in step with the endpoint; holds up to five zones ([DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)). | Network platform |
| Target resource | For storage, only general-purpose v2 accounts can have private endpoints ([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)). | Service owner |
| Resource providers | `Microsoft.Network` and the target's provider must be registered in the subscription ([RBAC permissions](https://learn.microsoft.com/azure/private-link/rbac-permissions)). | Subscription operator |

### DNS design

- Use Microsoft's recommended zone names. Zone configurations are generated
  automatically only with those names
  ([private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
- For clients using Azure-provided DNS, link the same zones to each hub and
  spoke network that needs them. For central forwarding, link the zones to
  the network where the forwarder queries Azure DNS
  ([DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)).
- On premises, point conditional forwarders at the public zone name, not the
  `privatelink` name
  ([DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)).
- A network with a custom DNS server does not query linked private zones
  automatically
  ([private DNS zones](https://learn.microsoft.com/azure/dns/private-dns-privatednszone)).
  Recommended: the in-Azure forwarder sends the public zone names to
  Azure-provided DNS from a network linked to the zones, and other custom and
  on-premises servers forward those names to it. The forwarding target is
  unverified here; confirm it and test resolution.
- Fallback to internet is set per virtual network link and retries public
  resolution after `NXDOMAIN`
  ([DNS fallback](https://learn.microsoft.com/azure/dns/private-dns-fallback)).
  Decide whether each link needs fallback and record why. Reject any
  configuration that returns a public address for a name that must resolve
  privately.

### Traffic control

- Network policies are disabled on a subnet by default. Enable them for network
  security groups or user-defined routes to apply to endpoints
  ([network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)).
- A `0.0.0.0/0` user-defined route does not override private endpoint routes
  ([network policies](https://learn.microsoft.com/azure/private-link/disable-private-endpoint-network-policy)).
  Do not assume a default route sends endpoint traffic to your firewall. Where
  inspection is required, use a more specific route that covers the endpoint
  addresses, applied on the source subnets. The required prefix length and
  placement are unverified; confirm them and test the path.
- Microsoft recommends source NAT for endpoint traffic that passes through a
  network virtual appliance, so that return traffic is honoured
  ([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)).
- Enabling network policies is not a restriction by itself. Add allow rules for
  named sources and ports, then an explicit deny for other virtual network
  traffic. Do not rely on default rules (their effect is unverified here).
- Do not rely on flow logs at the private endpoint for audit; whether they
  record this traffic is unverified. Where audit is needed, log at the client
  side or an inspection point.

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Subscription, network, subnet and address space supplied by the platform. | Placement and capacity unverified. |
| Identity | Built-in Network Contributor covers endpoint management ([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)) but is broader than this task. Recommended: a custom role limited to endpoint actions, scoped to the endpoint subnet and resource group. Only the DNS owner and deployment identity can write to central zones. | Exact actions, role design and approval authority are unverified or your inputs. |
| Networking | Peering, routing and DNS forwarding for each client network. | End-to-end paths untested. |
| Governance | Tags, zone ownership and exceptions. | Policy scope unverified. |
| Monitoring | Metrics and activity log routing. | Alert routing and support hours are your inputs. |

### Availability and recovery

- Private endpoints are zone-agnostic: a zone failure in their region does not
  affect their availability
  ([FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)).
  For private endpoint behaviour with a given Azure service, check that
  service's reliability guide.
- Availability of the target is separate. Make the target resource zone
  resilient
  ([Private Link overview](https://learn.microsoft.com/azure/private-link/private-link-overview)).
- Endpoints are regional. For regional failures, endpoints in other regions can
  connect to the same resource
  ([FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)).
- Azure DNS private zones are nonregional, and Microsoft spreads the service
  across zones and regions
  ([DNS reliability](https://learn.microsoft.com/azure/reliability/reliability-dns-private)).
- Document how clients resolve to the right regional endpoint, and test the DNS
  changes as part of failover
  ([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)).
- Keep endpoints, DNS records and network security group rules as
  infrastructure code
  ([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)).

**Regional DNS choice.** Clients using a shared zone see the same record
set. To direct them to a recovery endpoint for the same resource, choose
one of these approaches.

- a separate zone instance for each DNS scope (region), linked only to that
  scope's networks; or
- a scripted change of the record in the shared zone at failover, run by the
  DNS owner.

Both are unverified and untested, including how a scripted change interacts
with zone groups. Choose one before adding a recovery endpoint, name who runs
it, and include it in the failover test.

**Zone restore.** If a zone or link is lost, recreate the zone and links from
code, then re-apply the zone groups and test resolution. Records created by zone
groups may not be in your code. This procedure is untested. Decide on delete
protection for central zones only after checking that a lock does not block
zone group record removal.

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements
unless a source is cited.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| PLS-DEC-001 | PLS-REQ-001 | One endpoint per resource and subresource for a network sharing one DNS setup, following [Microsoft's recommended practice](https://learn.microsoft.com/azure/private-link/private-endpoint-overview). More endpoints add cost and DNS conflicts to manage. | Recommended; network owner. |
| PLS-DEC-002 | PLS-REQ-002 | Share an endpoint in a hub or shared network by default. Link central zones as described in [DNS design](#dns-design). Prefer a zone group where the service supports it and the DNS owner agrees to how it manages records. Central zones simplify governance but widen the effect of a mistake. | Recommended by the pattern for network and DNS owners. |
| PLS-DEC-003 | PLS-REQ-003 | Keep requester and approver separate. Require the service owner's explicit approval for each connection. Use manual requests and restrict approval permissions. Disable public access where supported. Manual approval adds time to onboarding. | Recommended by the pattern for security and service owners. |
| PLS-DEC-004 | PLS-REQ-004 | Enable subnet network policies; allow named sources and ports and deny other virtual network traffic; add routes only where inspection is required. Inspection adds hops, cost and failure points. | Recommended; network and security owners. |
| PLS-DEC-005 | PLS-REQ-005 | Define endpoints, DNS and rules in Terraform; add regional endpoints only for an agreed recovery need. | Recommended; engineering and operations. |
| PLS-DEC-006 | PLS-REQ-006 | Alert on connection state changes, failed or unexpected DNS answers and changes to zones, records and links. Review metrics, activity logs, limits and orphaned resources on an agreed schedule. | Recommended by the pattern for operations and finance. |
| PLS-DEC-007 | PLS-REQ-001, 002 | A platform pipeline would create the endpoint and, where PLS-DEC-002 applies, the zone group. Delegating endpoint creation to consumers could speed up onboarding. Automating zone group assignment with Azure Policy would need additional rights and an unverified policy. The central zone and subnet permissions remain unverified. | Recommended by the pattern for network and DNS owners. |

### Operator inputs

The two offline examples leave integration to the adopting organisation.
Supply these values before reviewing a deployment plan.

| Input | Baseline or constraint |
| --- | --- |
| Target resource, subresource and region | Required; confirm endpoint support. |
| Client networks, ports and on-premises clients | Required for DNS links and rules. |
| Endpoint subscription, network and subnet | Shared network by default; check free addresses. |
| DNS zone subscription, owner and forwarder | Central by default. |
| Approver and requester identities | Kept separate. |
| Fallback to internet, inspection | Decide per link and per path, with reason. |
| Availability target and private connectivity budget | Supply both for the endpoint, DNS path and shared dependencies. |
| Recovery region, RTO and regional DNS choice | Required only for an agreed recovery need. |
| Tag values, alert responders and review schedule | Required. |

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| Shared endpoint in a hub or shared network (default) | Fewer endpoints and one shared set of records. Consumers depend on peering, routing and the central team. |
| Endpoint in the consumer network | Clear ownership and cost; more endpoints, and each network needs its own zone instance linked only to it, not the central zone. |
| Regional endpoints for recovery | Needs the regional DNS choice above; each endpoint is charged ([storage failover and private endpoints](https://learn.microsoft.com/azure/storage/common/storage-failover-private-endpoints)). |
| Public access with network rules, or a service endpoint | Outside this pattern. GR-001 needs a recorded exception where public access stays on. |

### Limits

| Limit | Value and source |
| --- | --- |
| Private endpoints per virtual network | 1,000 by default ([endpoint limits](https://learn.microsoft.com/azure/private-link/increase-private-endpoint-vnet-limits)). |
| Across peered networks | Above 4,000, connection health may degrade ([endpoint limits](https://learn.microsoft.com/azure/private-link/increase-private-endpoint-vnet-limits)). |
| With High Scale Private Endpoints | 5,000 per network and 20,000 across peered networks ([endpoint limits](https://learn.microsoft.com/azure/private-link/increase-private-endpoint-vnet-limits)). |
| Zones per DNS zone group | Five ([DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)). |
| Virtual network links per private DNS zone | 1,000 ([private DNS zones](https://learn.microsoft.com/azure/dns/private-dns-privatednszone)). |
| Per subscription | Unverified: sources give different figures. Confirm before planning to a number. |

## Security and threat model

Assets are service data, DNS records, approval rights and network rules. A
formal threat model and risk acceptance are missing.

Only endpoints in an approved state can send traffic. Approval is automatic or
manual depending on the requester's permissions on the target
([overview](https://learn.microsoft.com/azure/private-link/private-endpoint-overview)).
Requests across tenants need manual approval
([FAQ](https://learn.microsoft.com/azure/private-link/private-link-faq)).
For this pattern, automatic approval alone cannot establish the service
owner's consent. Private Link leaves encryption to the service. Enforce
TLS 1.2 or later for TLS connections
([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)).

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| PLS-RISK-001: public path stays open | PLS-REQ-003; GR-001 | Disable public access on the target where supported; service owner. | Test public denial. Exceptions and service bypasses remain. |
| PLS-RISK-002: unwanted connection approved | PLS-REQ-003; GR-001 | Limit who holds approval permissions on targets; review connection events; resource owner. | Test a request without permission. Privileged identities can still approve. |
| PLS-RISK-003: wrong or missing DNS answer | PLS-REQ-002; GR-001 | Control zone changes, test resolution before and after; DNS owner. | Shared zones keep a wide effect. |
| PLS-RISK-004: unrestricted traffic to the endpoint | PLS-REQ-004; GR-001 | Enable network policies and restrict sources; network owner. | Test denied sources. Rules do not authorise users. |
| PLS-RISK-005: weak transport or identity on the service | PLS-REQ-001 and GR-002 | The service owner enforces authentication, authorisation and approved encrypted transport on the target. | Test identity and transport separately on the private path. No automated test covers this pattern. |
| PLS-RISK-006: endpoint to an unapproved or other-tenant resource sends data out | PLS-REQ-003/006; GR-001 | The remote resource owner approves, so PLS-DEC-003 does not protect. Restrict who can create endpoints and manual connections; deny or alert on cross-tenant and out-of-scope `privateLinkServiceId` targets with Azure Policy (unverified); review activity logs and the endpoint inventory; network and security owners. | Test that an unapproved target is denied. No control exists. |

## Pattern relationships

| Related item | Fit and gap |
| --- | --- |
| [Virtual network pattern](virtual-network.md) | Supplies the network and subnet. The [virtual network module](../../../infra/terraform/modules/networking/virtual-network/README.md) fixes `private_endpoint_network_policies` to `Enabled` on every subnet, checked by the composition mock test `PSC_STD_006_endpoint_subnet_policies`. Effective NSG rules, route enforcement and traffic inspection still need live verification. |
| [Blob Storage pattern](../data/blob-standard.md) | A consumer of this pattern. |

## Well-Architected Framework and evidence

Design assessment only, not certification.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | PLS-REQ-005, PLS-DEC-005 | Regional endpoints cost more; DNS failover untested. |
| Security | PLS-REQ-003/004, PLS-DEC-003/004 | Private access does not replace identity; no tests. |
| Cost Optimization | PLS-REQ-006, PLS-DEC-001/006 | Each endpoint is charged and cross-region traffic costs extra ([storage failover and private endpoints](https://learn.microsoft.com/azure/storage/common/storage-failover-private-endpoints)). Prices not checked. |
| Operational Excellence | PLS-REQ-006, PLS-DEC-006 | Central DNS needs coordination. Follow the [operating procedure](../../runbooks/private-connectivity-operations.md). |
| Performance Efficiency | PLS-REQ-001, PLS-DEC-004 | Inspection paths may add latency; not measured. |

Cost drivers to price. Apart from the endpoint and cross-region charges cited
above, the charging basis is unverified.

| Item | Grows with or fixed |
| --- | --- |
| Private endpoints | Endpoint count |
| Data processed through endpoints and across regions | Traffic |
| Private DNS zones and queries | Zone count and query volume |
| DNS forwarder or resolver | Fixed running cost, plus scale |
| Inspection appliance or firewall | Fixed running cost, plus traffic |
| Log and metric retention | Volume and retention period |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or resource owner | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Check support, limits, subnet free addresses and zone name; create endpoint and records. | Name the resource, subresource and clients; owner approves. | Test resolution, access and denial. |
| Monitoring | Watch endpoint Bytes In and Bytes Out, and activity log events for connections created, approved, rejected or removed ([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)). | Monitor application errors. | Microsoft advises alerts on connection state changes ([securing Private Link](https://learn.microsoft.com/azure/private-link/secure-private-link)). No built-in alert for resolution failure is verified; design your own check. |
| Change | Plan zone links, routing and endpoint replacement. | Retest clients. | See the connectivity warnings above. |
| Offboarding | Check dependencies and [plan DNS recovery](#changes-that-can-break-connectivity) before removing the endpoint. Check for remaining zones and links afterwards. Orphaned resources add cost ([design guide](https://learn.microsoft.com/azure/networking/design-guide/private-platform-as-a-service)). | Confirm no client still depends on the path before removal. | Check that remaining clients still resolve their names. Set an audit schedule. |

## Requirement inheritance

The [private connectivity standard](../../standards/private-connectivity.md)
applies to this pattern. Each inherited line below identifies the task and
evidence the adopting team supplies. Zone groups and cost reviews carry
the standard's `should` level. Record the reason for any departure from
those recommendations. All other lines are mandatory where applicable.

The [guardrail coverage register](../../standards/all-resources/coverage.yaml)
shows which checks exist for individual services. No deployment or test
proves the complete path here.

Check the [virtual network](../../standards/virtual-network.md),
[network security and inspection](../../standards/network-security-inspection.md)
and [identity](../../standards/managed-identity.md) standards for each
supporting resource in scope. Use the [target service's standard](../../standards/README.md)
for its access and encryption settings.

| ID | Disposition | Task and evidence |
| --- | --- | --- |
| PSC-STD-001 | Inherited | For each service interface, confirm support for the target subresource. Record the target, region, subscription, endpoint subnet and client-facing service names in the request. |
| PSC-STD-002 | Inherited | Under PLS-DEC-003, match each connection's `Approved` state to the service owner's approval for that target and subresource before use. |
| PSC-STD-003 | Inherited | Where configurable, set public access to `Disabled`. Check the setting and test denial from an untrusted network. Any retained public path needs an approved GR-001 exception covering flows, filtering, approver and review date. Record any policy skip separately. |
| PSC-STD-004 | Inherited | Record each service name's DNS answers from every intended network, including peered and on-premises clients where present. Match each address to the approved endpoint. |
| PSC-STD-005 | Inherited | Under PLS-DEC-002, check the zone group and record owner where supported and agreed. If using another method, record why and who maintains and restores the records. |
| PSC-STD-006 | Inherited | Where rules or routes enforce the path, enable the matching endpoint subnet policies. Inspect the policy mode, effective routes and rules. Test allowed and denied flows. |
| PSC-STD-007 | Inherited | Review role assignments on the endpoint, target, zone, links and resolver. Restrict approvals and DNS changes to the designated roles at each scope. |
| PSC-STD-008 | Inherited | Require the target to authenticate callers. From the same client network, show that an authorised identity succeeds and an unauthorised identity fails the same operation. |
| PSC-STD-009 | Inherited | Test the negotiated encrypted transport against the service baseline. For a documented GR-002 exception, verify the agreed safeguards and expiry. |
| PSC-STD-010 | Inherited | Compare endpoint, resolver and target failure scenarios with the availability target. Record shared dependencies, regional exposure and redundancy for each. |
| PSC-STD-011 | Inherited | Rehearse restoring the endpoint, DNS and rules from reviewed configuration. Repeat the name, private service access and public denial tests. Record recovery time. |
| PSC-STD-012 | Inherited | Monitor connection state and query service names from representative client networks. Demonstrate that responders receive alerts for a state change and a failed lookup. |
| PSC-STD-013 | Inherited | Investigate unexpected approvals and DNS edits against authorised changes. Use controlled test changes to show detection, investigation and outcome for both. |
| PSC-STD-014 | Inherited | Before a service or provider upgrade, record target and regional support, DNS compatibility, resolver limits and provider versions. Resolve incompatibilities before proceeding. |
| PSC-STD-015 | Inherited | Before deleting or replacing an endpoint with a zone group, follow the [DNS recovery precautions](#changes-that-can-break-connectivity). Restore any missing required records and retest affected names. |
| PSC-STD-016 | Inherited | Reconcile endpoint and DNS charges with the endpoint inventory, query volume and agreed allocation of shared resolver costs. Compare the total with the private connectivity budget. |

## Deployment and guardrails

**Check ownership first.** Replacing a shared zone can remove records and
interrupt other services. Ask the existing owner for the zone ID and any
required links. Skip zone creation when that owner already manages the zone.

The [DNS module](../../../infra/terraform/modules/networking/private-dns-zone/README.md)
creates one new zone and resolution links for the named networks. The
[offline example](../../../infra/terraform/examples/private-dns-zone/README.md)
uses AzureRM 4.81.0. It has no backend. Do not apply it as supplied.
The module validates mandatory tag inputs. No policy covers the zone or links.

The [endpoint module](../../../infra/terraform/modules/networking/private-endpoint/README.md)
requests manual approval for one Azure Container Registry connection and
binds a zone group to the supplied `privatelink.azurecr.io` zone ID.
The [endpoint example](../../../infra/terraform/examples/private-endpoint/README.md)
uses the same provider version as the DNS example. Check the approved
inventory and state owners before setting `ownership_confirmed`.
The flag records a caller decision. It cannot check for other owners.
The registry owner approves the request separately. Verify public access,
actual DNS records, allowed clients and denied access before accepting the path.

Microsoft's
[Terraform quickstart](https://learn.microsoft.com/azure/private-link/create-private-endpoint-terraform)
shows those components together. Check for existing endpoint ownership
before proposing a separate deployment. Use the [private registry checks](../../../docs/architecture/network-foundations/private-connectivity-checks.md)
for the proposed integration test and the evidence required from each client.

| Guardrail | Intent for this pattern | Checkov, OPA and tests, Azure Policy | Owner |
| --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private path, DNS and public access off | No control for this pattern, including endpoints to unapproved targets | Network and policy |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | TLS and identity on the target service | No control for this pattern | Service and policy |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required tags on taggable resources | No control for this pattern | Governance and policy |

## Promotion gates and acceptance

All gates are open.

| Gate | Evidence needed | Reviewers |
| --- | --- | --- |
| Design | Sources checked, requirements and gaps reviewed. | Network and architecture owners. |
| Architecture approval | Threat model, trade-offs and responsibilities accepted. | Architecture, security and operations. |
| Deployable | Integrated endpoint and DNS configuration, protected state, versions, control tests and runbook. | Engineering, security and operations. |
| Environment verification | Resolution, access, denial and failover tests in the target environment. | Environment owner. |

## Validation checklist

- [ ] Confirm private endpoint support for the target service and region.
- [ ] Check zone links will not cause `NXDOMAIN` for other resources.
- [ ] Resolve the name to the private address from every client network.
- [ ] Check the service owner's approval, connection state and public access controls. Verify any GR-001 exception and test denial outside the approved flows.
- [ ] Test authorised and unauthorised identities on the same network and verify the encrypted transport.
- [ ] Test allowed and denied flows, including any inspection path.
- [ ] Confirm an endpoint to an unapproved target is denied or alerted.
- [ ] Test connection and DNS alerts, then trace a test change through investigation.
- [ ] Check limits, subnet free addresses, tags, cost allocation and orphan review.
- [ ] Exercise rebuild, zone restore and, where required, regional failover.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| PLS-OPEN-001 | Agree requirements, service contract, targets and owners. | Platform owner |
| PLS-OPEN-002 | Verify SKUs or tiers, prices, service level, retirements and the per-subscription limit. The retirement search was not exhaustive. | Evidence verifier |
| PLS-OPEN-003 | Check Azure DNS Private Resolver limits, regions and cost before choosing a forwarder. | Network owner |
| PLS-OPEN-004 | Review both examples, endpoint ownership, guardrail controls and the required subnet policy input. Test the integrated path. | Engineering and policy owners |
| PLS-OPEN-005 | Agree alerts for connection state and resolution failures. Rehearse DNS restoration. | Operations owner |
| PLS-OPEN-006 | Verify forwarding target, inspection routes, default rules, flow logging, role actions, target restriction by policy and the regional DNS choice. | Evidence verifier and network owner |

## Related artefacts and sources

- [Reference architecture](../../reference-architectures/networking/private-service-connectivity-platform.md),
  [networking selection guide](../../tech-select-guide/technology-selection-guide-networking.md)
  and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
  (Recommended).
- Product statements trace to the facts file
  `sources/claims/privatelink-standard.yaml`; links are inline.
