---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure API Management platform

This is guidance for a shared platform that publishes and governs APIs
(application programming interfaces) with Azure API Management (APIM). It is for
platform and application teams who plan to offer or use such a platform. It is
not deployable, and nothing in it has been tested in Azure.

## Start here

Make these decisions in order. Each is an input your organisation supplies.

| Order | Decide | Options | What drives the choice | Detail |
| --- | --- | --- | --- | --- |
| 1 | Shared or separate instances | One shared instance, or one per boundary | Trust, compliance, blast radius, cost | APM-D01 |
| 2 | Tier and network model | See the tier table | Private access, availability, scale, cost | APM-D05 |
| 3 | Network exposure | Private (default), or public by approved exception | Where legitimate callers connect from | APM-D02 |
| 4 | Caller authentication | OAuth 2.0 or client certificates | Who calls, and how you audit them | APM-D02 |

Then:

1. Name a platform owner. The step is done when one person or role accepts
   APM-O01.
2. Collect each first consumer's needs, using the Onboarding row of the
   [operating model](#operating-model-and-consumer-lifecycle). The step is done
   when each has a named API owner and backend.
3. Read [Read before you design](#read-before-you-design) and the
   [API Management standard](../../standards/api-management.md).
4. Record decisions 1 to 4 and any exceptions. The step is done when an
   accountable approver has dated them.

The [APIM pattern](../../patterns/integration/apim-standard.md) covers a new internal classic Developer gateway for testing only.
Production deployment and approval remain open.
No named contact exists. Ask the platform owner once appointed.

## Read before you design

Tier names used here:

- **Classic tiers:** Developer, Basic, Standard and Premium.
- **v2 tiers:** Basic v2, Standard v2 and Premium v2.
- **Consumption:** a serverless tier billed per execution.

Dated changes:

- **Trusted service firewall bypass (retired for the gateway).** This was a
  firewall exception that let the gateway reach a locked-down Azure service.
  After 15 March 2026 it no longer works from the gateway to Storage, Key Vault,
  Key Vault Managed HSM (hardware security module), Service Bus, Event Hubs or
  Container Registry. Management (control plane) operations are not affected.
  For backup and restore and custom hostname certificates, the target storage
  account or key vault must stay publicly accessible or keep its trusted
  services setting (APM-S06). Treat either as a GR-001 exception to record.
- **Built-in analytics (classic tiers).** The built-in dashboard and reports
  retire on 15 March 2027. Plan the Azure Monitor workbooks instead. Send gateway
  logs to a Log Analytics workspace, and price the log ingestion (APM-S07).

Actions that lose data or are hard to reverse:

- Deleting an instance with API version `2020-06-01-preview` or later
  soft-deletes it for 48 hours. After that, or after a purge, it is permanently
  deleted (APM-S13).
- Backups expire after 30 days. v2 and Consumption tiers have no built-in backup
  (APM-S11).
- On Standard v2 and Premium v2, you cannot change zone redundancy after you
  create the instance (APM-S11).
- Premium v2 virtual network injection is currently set only at creation. You
  cannot currently switch between injection and integration (APM-S09).
- Changing availability zones on classic Premium changes the instance's public
  and private IP addresses (APM-S11).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration, with AI, security, networking, governance and management dependencies |
| Owner | API platform service owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Repository context and source status below |

## Business need and platform outcome

The [programme](../../../COVERAGE.md) includes an API Management platform (APM-S01).
The recommendation is a reusable, governed API access and management capability
for platform and application teams. It has explicit consumer and backend
contracts. The programme is agreed for delivery. There is no evidence of a
sponsor, a measurable outcome, a requirements baseline or approval of this
design.

## Applicability and boundaries

Consider this platform for managed synchronous API interfaces, including
internal or partner access where appropriate. It is not a message broker,
workflow engine, API implementation or complete edge security architecture. See
the [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).

The [AI gateway design](../ai/azure-ai-gateway-platform.md) adds AI-specific
controls on APIM. The AI gateway is not a separate offering, and feature
availability varies by tier (APM-S05). The two capabilities do not have to share
an instance.

This design assumes that others supply enterprise identity, connectivity, DNS
(Domain Name System), governance, telemetry and backend services. These are
unknown: owners, existing estate, baseline and target, data classification,
regions, scale and service expectations. Verify tiers, availability, limits and
each required feature for your configuration before you select it.

The recommended split, which nobody has accepted:

- Platform operators own shared gateway configuration.
- Backend and consumer teams own their APIs, data, applications and end-to-end
  outcomes.

### Platform service contract

| Contract element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised API consumers, API publishers and operators. Interfaces: gateway request and response, publishing, management and the developer portal. API specifications, versions, protocols, eligibility and administrative interfaces TBD. | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | Shared or isolated gateway. Private access by default, public only by approved exception. Neither is yet a supported offering. Consumer supplies API owner, backend contract, classification, traffic, authentication and recovery needs. | Platform, network, security and backend owners. Support unverified. |
| Service expectations | Availability, latency, throughput, support hours, onboarding time, recovery time objective (RTO), recovery point objective (RPO) and retention TBD. | Service owner. No service level objective (SLO) or support agreement. |
| Ownership and boundaries | Platform manages gateway controls and change. Consumer owns usage and application security. Backend owner owns service and data. Enterprise teams provide dependencies. Provider escalation TBD. | Roles and hand-offs unaccepted. |

## Requirements and traceability

The requirements (APM-R) are design needs taken from the programme and the
guardrails (GR). They are not extra approved enterprise obligations. In the
requirement table, S01 means source APM-S01. Acceptance criteria are unverified
unless stated. Decisions are APM-D, risks APM-T and open items APM-O.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| APM-S01 | [Programme](../../../COVERAGE.md), agreed for delivery 2026-12-08 | Scope only. Approval record and versioned service requirements not supplied. |
| APM-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08. Applicability below. |
| APM-S03 | [API Management key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts) | Checked 2026-12-08 for platform scope, components and tier groups. |
| APM-S04 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (architecture decision record), [integration patterns](../../patterns/integration/README.md), [pattern catalogue](../../pattern-catalogue.md) | ADR Recommended. The catalogue lists `integration-apim-standard` as guidance. |
| APM-S05 | [AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities) | Checked 2026-12-08. AI gateway is not a separate offering and availability varies by tier. |
| APM-S06 | [Trusted service connectivity retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/trusted-service-connectivity-retirement-march-2026) | Checked 2026-12-08. Gateway trusted service access ended after 15 March 2026. |
| APM-S07 | [Analytics dashboard retirement](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/analytics-dashboard-retirement-march-2027) | Checked 2026-12-08. Retirement on 15 March 2027 for classic tiers. |
| APM-S08 | [Tier feature comparison](https://learn.microsoft.com/en-us/azure/api-management/api-management-features) | Checked 2026-12-08. |
| APM-S09 | [Virtual network options](https://learn.microsoft.com/en-us/azure/api-management/virtual-network-concepts); [outbound integration](https://learn.microsoft.com/en-us/azure/api-management/integrate-vnet-outbound) | Checked 2026-12-08. |
| APM-S10 | [Well-Architected service guide for API Management](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-api-management) | Checked 2026-12-08. |
| APM-S11 | [Reliability in API Management](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-management) | Checked 2026-12-08. |
| APM-S12 | [Backup and restore](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-disaster-recovery-backup-restore) | Checked 2026-12-08. |
| APM-S13 | [Soft-delete](https://learn.microsoft.com/en-us/azure/api-management/soft-delete) | Checked 2026-12-08. |
| APM-S14 | [Secure your API Management deployment](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | Checked 2026-12-08. |
| APM-S15 | [Network security perimeter with API Management](https://learn.microsoft.com/en-us/azure/api-management/using-network-security-perimeter) | Checked 2026-12-08. |
| APM-S16 | [Workspaces in API Management](https://learn.microsoft.com/en-us/azure/api-management/workspaces-overview) | Checked 2026-12-08. Says workspaces use the service's managed identity, which conflicts with APM-S06. |
| APM-S17 | [IP addresses in API Management](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-ip-addresses) | Checked 2026-12-08. No dedicated IP address in Consumption and v2 tiers. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| APM-R01 | Publish reusable API and management contracts (S01, S03) | Eligible consumers, versions and interface contract TBD | APM-D01. The pattern supplies a test gateway. API owners publish the contracts. | Compatibility and onboarding tests missing. Platform owner. |
| APM-R02 | Bound network, identity and transport access (S02) | GR-001/002 in scope. Flow, access and TLS (Transport Layer Security) criteria TBD | APM-D02, APM-D05. Internal network injection. Confirm the GR-001 decision for management traffic and the lack of a private endpoint. | Allowed/denied access, DNS and TLS tests missing. Security and network owners. |
| APM-R03 | Manage availability, recovery and change (S01) | SLO, RTO/RPO and rollback criteria TBD | APM-D03, APM-D05. See the [recovery runbook](../../runbooks/api-management.md). | Dependency failure and recovery exercises missing. Operations owner. |
| APM-R04 | Govern demand, performance and cost (S01, S02) | Capacity, latency, budget and GR-003 values TBD | APM-D04, APM-D05. The example requests one Developer unit with supplied tags. | Load and cost reconciliation missing. Platform and FinOps (cloud cost management) owners. |
| APM-R05 | Operate, monitor and evidence controls (S01, S02) | Signals, retention, support and review criteria TBD | APM-D03–D04. Lifecycle controls below | Control tests, operational acceptance and incident exercise missing. Engineering and operations. |

| Artefact or record | Revision and provenance | Related IDs and owner action |
| --- | --- | --- |
| APM-R01–R05, APM-D01–D05 | This design v0.1. Canonical local recommendations, enterprise authority unverified | Platform owner to agree requirements and choices. |
| ADR-0001 and GR-001–003 | Repository files. Working-tree revision unrecorded. ADR Recommended | R02, R04–R05. Security and policy owners verify scope and evidence. |
| [API Management standard](../../standards/api-management.md) | Repository standard, guidance. Your organisation approves it | R02–R05. Mock plans check selected settings. Runtime controls need separate evidence. |
| Patterns and implementation | APM-S04. [Internal Developer gateway](../../patterns/integration/apim-standard.md) | R01–R05. Engineering must verify the example and its external dependencies. |
| Tests and evidence | [Mock plan tests](../../../infra/terraform/modules/integration/api-management/tests/baseline.tftest.hcl) cover selected gateway settings. | R01–R05. Engineering and operations must supply revision-specific Azure results. |

No shared machine-readable traceability model was identified. The repository
owner is to confirm the source of truth and revisions. Links do not prove
enforcement.

## Platform architecture

### Topology and flows

Recommended flow:

1. A consumer crosses the ingress and authorisation boundary to the gateway.
2. The gateway applies agreed controls and calls a separately owned backend,
   across its own identity and network boundary.
3. The response returns to the consumer.

Publishers and operators change configuration through a separate management
boundary. API consumers may use the developer portal, a website where they can
read documentation, create accounts and get subscription keys (APM-S03). Treat
it as its own trust boundary. Operational signals cross into enterprise
monitoring. Implementation, exact policy execution, order and scope, network
paths and product support are unverified. No baseline or target deployment is
evidenced.

In this example, a publisher maintains the API in API Management (APIM).
A linked [API Center catalogue](azure-api-center-platform.md) helps developers
find it. Applications send requests to the APIM gateway.

![API publishers configure API Management. API Center receives catalogue updates, while client applications call the gateway and backend.](../../diagrams/api-management-discovery-runtime.drawio.svg)

[Synchronisation](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis) copies metadata into the catalogue. The gateway applies the runtime policies, including any [AI gateway controls](../ai/azure-ai-gateway-platform.md). [Editable draw.io source](../../diagrams/api-management-discovery-runtime.drawio).

### Components, standards and interfaces

| Building block | Platform role / requirements | Interface or dependency | Owner / evidence |
| --- | --- | --- | --- |
| APIM gateway and management plane | Shared API access, configuration and lifecycle, R01–R05 | Consumer and management APIs, API definitions and gateway policies (rules run on each request and response). Versions, supported protocols and feature scope TBD | Platform owner unassigned. S03. |
| Developer portal (not in Consumption) | API discovery, sign-up and key management, R01–R02 | Consumer accounts, subscriptions and an identity provider | Platform owner unassigned. S03, S08. |
| Consumers and backends | External callers and API providers, R01–R04 | Contract, identity, error semantics, backend availability and version compatibility | Consumer and backend owners. Agreements missing. |
| Identity and connectivity | Separate caller, administrator and backend trust, R02 | Enterprise identity, DNS, routes, certificates and permitted paths. Support unverified | Identity and network owners. |
| Telemetry and governance | Operations and cost, R04–R05 | External monitoring, policy scopes, cost allocation and incident routing | Operations and governance owners. Integration missing. |

Standards that apply:

- The [API Management standard](../../standards/api-management.md) lists what an
  instance must have, or record an approved exception for.
- GR-002 requires approved encrypted transport and prefers managed identity (an
  Azure-managed credential for a service) where supported.
- GR-001 makes private access the default.

GR-001 and GR-002 do not themselves show that APIM supports a feature. Verify
actual methods and versions.

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner supplies placement and governance scopes. Platform agrees regional and failure domains. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification. |
| Identity | Identity owner supplies lifecycle. API owner authorises callers and backend access. Platform scopes administration. | Supported authentication methods and roles unverified for your configuration. |
| Networking | Network owner supplies DNS, routes and ingress/egress. Platform and backend owners test paths. | Options by tier are in APM-D05. Behaviour in your network unverified. |
| Governance | Governance owner agrees tags, exceptions and policy scope. Platform maintains inventory. | Assignment, tag support and attribution unverified. |
| Monitoring | Monitoring owner provides collection, retention and escalation. Platform triages gateway, backend owner triages backend. | Signal coverage and hand-offs TBD. |

## Technical design and decisions

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| APM-D01 | R01, R04 | Share API governance, with separately versioned consumer and backend contracts. Separate instances may be better where trust or service needs differ. Sharing reduces duplication but increases blast radius. | Recommended. Platform owner unassigned. |
| APM-D02 | R02 | Private by default, with separate caller, operator and backend permissions. See [access and connectivity](#access-and-connectivity). Private paths add DNS and operations dependencies. | Recommended. Security and network owners. ADR-0001 is Recommended. |
| APM-D03 | R01, R03, R05 | Version and review configuration. Plan dependency failure, recovery and rollback before onboarding. See [failure and recovery](#failure-and-recovery). Central change control improves consistency but slows releases. | Recommended. Operations owner. |
| APM-D04 | R04–R05 | Meter and monitor demand, errors, capacity and cost. Assess request admission and isolation per consumer. Limits can protect shared capacity but can reject legitimate calls. | Recommended. Platform and FinOps owners. |
| APM-D05 | R02–R04 | Choose the tier and network model from the table below, per environment. Use the cheapest one that meets the requirements (APM-S10). | Open. Your organisation chooses. Platform and network owners. |

### Tier and network model (APM-D05)

| Tier | Private inbound | Private outbound to backends | Availability zones | Multi-region | Maximum scale units |
| --- | --- | --- | --- | --- | --- |
| Consumption | No | No | No | No | Scales automatically |
| Developer (non-production, no SLA) | Private endpoint or injection | Injection | No | No | 1 |
| Basic | Private endpoint | No | No | No | 2 |
| Basic v2 | No | No | No | No | 10 |
| Standard | Private endpoint | No | No | No | 4 |
| Standard v2 | Private endpoint | Integration | Sources conflict | No | 10 |
| Premium (classic) | Private endpoint or injection | Injection | Yes | Yes | 12 per region |
| Premium v2 | Private endpoint or injection | Integration or injection | Yes | No | 30 |

Sources: APM-S08, APM-S09 and APM-S11. Zones also depend on the region. For
Standard v2 zones, the reliability and security pages say yes. The tier
comparison page says no. Verify before you rely on it. In classic Developer and Premium, choose
either virtual network injection or an inbound private endpoint. An injected
instance cannot use an inbound private endpoint in either internal or external
mode. Standard v2 can combine an inbound private endpoint with outbound
integration. [Private endpoint limitations](https://learn.microsoft.com/en-us/azure/api-management/private-endpoint).

What the network terms mean:

- **Private endpoint:** a private IP address for inbound calls to the managed
  gateway only. It gives the gateway no outbound path, and does not serve a
  self-hosted or workspace gateway. You can disable public network access only after you
  configure one (APM-S09).
- **Injection:** the instance or gateway sits in your virtual network. In
  classic internal mode its endpoints are reachable only from the network. In
  classic external mode they are reachable from the internet. Premium v2
  injection covers the gateway only.
- **Integration (v2):** outbound only. The gateway, management plane and
  developer portal remain publicly accessible. A private endpoint can restrict
  the gateway only. It needs a dedicated, delegated subnet of at least /27, with a
  network security group, in the instance's region and subscription.
- **Self-hosted gateway:** a gateway container you run yourself. Developer
  (single node) and Premium (classic) only.

### Access and connectivity

Document the approved inbound, outbound and management flows, including
dependencies such as DNS (GR-001).

Inbound (GR-001):

- Make private access the default. Disable public network access where the tier
  provides that control.
- Any public gateway needs a recorded reason, compensating controls, an
  accountable approver and a review or expiry date.
- Route internet clients of public APIs through a web application firewall
  (APM-S10).

Outbound to private backends:

- A private endpoint or virtual network rule on the backend is not enough alone.
  Use a tier with injection or outbound integration. The inbound private endpoint
  on APIM does not provide this.
- For a private endpoint, make sure the gateway's network resolves the backend's
  private DNS name, and test it.
- A network security perimeter (an Azure boundary that controls access to
  platform services) can work without a virtual network, if the backend service
  supports it. Add an inbound rule that allows API Management by subscription or,
  in classic tiers only, by IP range. Authenticate with the gateway's managed
  identity.
- Microsoft pages disagree on whether workspace APIs support managed identity
  (APM-S06, APM-S16). Test it. If it fails, use another credential held as a
  secret named value (a stored setting that policies reference). A
  subscription-based perimeter rule admits only managed identity, so it does not
  admit that credential.
- In Developer, Basic, Standard and Premium (classic) tiers only, an IP rule on
  the backend can also work without a virtual network. Allow every APIM outbound
  IP address. If this keeps public network access enabled, record a GR-001
  exception (APM-S06, APM-S17).
- Consumption, Basic v2, Standard v2 and Premium v2 have no dedicated outbound
  IP address (APM-S17). Do not use an IP rule. Use outbound integration
  (Standard v2 or Premium v2), injection (Premium v2) or a subscription-based
  perimeter rule.
- Do not rely on trusted service firewall bypass from the gateway. See
  [Read before you design](#read-before-you-design).

Identity, secrets and transport:

- Authenticate callers with OAuth 2.0 or client certificates. A subscription key
  identifies a subscription, not a user or app (APM-S14). The security owner
  must assess the entire access path.
- Give no client app an all-access or all-APIs subscription key. Rotate any
  subscription keys you use.
- Use managed identity for Key Vault and for backends that accept Microsoft
  Entra authentication.
- Keep secrets and certificates in Key Vault, not in policy text. Name who
  rotates each one. Workspaces (team areas within one instance) cannot currently
  use Key Vault named values, so mark those values secret (APM-S14).
- Use TLS 1.2 or higher. Disable SSL 3.0, TLS 1.0, TLS 1.1 and weak ciphers, and
  expose APIs only over HTTPS or secure WebSocket (WSS). Consumption and v2
  tiers do not let you change default ciphers. Managed workspace gateways do not
  let you change protocols or ciphers (APM-S14).

Administrative surfaces and the developer portal (APM-S10, APM-S14):

- Disable the developer portal if you do not use it.
- If you use it, disable anonymous access and sign-up, and restrict it to
  trusted networks. Name who approves new consumers and test that others are
  refused.
- Disable the deprecated direct management API and manage through Azure Resource
  Manager.
- Give operators the narrowest role, and require multifactor authentication for
  administrators.

Logging (APM-S10, APM-S14):

- Send gateway resource logs and request logs to a monitored destination.
  Consumption does not support resource logs.
- Keep a record of configuration changes, and alert on policy and access changes
  (design recommendation, log source unverified).
- Exclude authorisation headers, keys and request bodies from logs by default,
  and restrict who reads logs (design recommendation, product settings
  unverified).
- Do not use API tracing in production.

### Failure and recovery

| Event | What happens or is lost | Recovery source |
| --- | --- | --- |
| Instance deleted | Gateway and configuration unavailable | Recover a soft-deleted instance within 48 hours (APM-S13). If it was not soft-deleted, or after 48 hours, restore a backup under 30 days old, or redeploy from code. A delete lock helps prevent this. |
| Bad configuration | APIs fail or lose protection | Redeploy the last good version from source control, or restore a backup. Rollback triggers TBD. |
| Zone failure, zone redundant | Requests in progress on units in the failed zone end and need a retry. Configuration changes not yet replicated, cache entries and current rate limit counts may be lost (APM-S11). | The platform fails over. Provision spare units, because extra capacity is not guaranteed. |
| Zone failure, instance zonal or without zones | Outage is possible. A zonal instance is unavailable until its zone recovers. | A second instance, or wait. Behaviour without zones is unverified. |
| Region failure, classic Premium multi-region | Gateways in other regions keep serving. If the primary region fails, management plane and developer portal are unavailable (APM-S11). | Automatic gateway rerouting. Backends need their own failover. |
| Region failure, otherwise | Gateway unavailable | Rebuild in another region from a backup or code. RTO untested. |

Built-in backup applies to classic tiers only, and not to instances with
workspace gateways. Restore needs a target of the same tier, and does not change
the target's custom hostname configuration. A backup does **not** include
(APM-S12):

- custom domain certificates or custom certificate authority certificates
- virtual network, managed identity or diagnostic settings
- protocol and cipher settings
- developer portal content
- analytics usage data

Keep those in code, Key Vault or an export. A backup does include users and
subscriptions. On v2 and Consumption tiers, how to restore subscription keys is
unverified. Check that named values come back after a restore (unverified).

Scaling: capacity is added in scale units. Watch the capacity metric on classic
tiers, and CPU and memory on v2 and workspace gateways (APM-S14). Autoscale is
not available on Developer. Consumption scales automatically. Multi-region
secondary regions need manual or custom scaling (APM-S11). Thresholds are your
input.

### Publishing an API

For each published API, recommend:

- an owned specification and version
- documented caller and backend authentication, transport, error and timeout
  contracts
- reviewed admission rules

Review control scope, inheritance and ordering, including whether a publisher
can bypass a shared rule. Test both permitted and denied requests and failure
behaviour. Feature and policy semantics are unverified. A subscription
credential, if used, must not be assumed to provide complete authentication or
authorisation.

These decisions are not accepted ADRs. Consequential topology, ownership and
recovery choices may require an ADR in the
[catalogue](../../standards/decisions/README.md). Exceptions require scope,
reason, risk, compensating controls, accountable approver, review or expiry and
dated approval. None is evidenced.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared APIM | R01–R05, D01 | Common API governance. Shared failure, capacity, administration and cost allocation need assessment. |
| Separate APIM instances | R02–R04, D01–D02 | Candidate for distinct trust, operational or compliance boundaries. More overhead and cost. No selection. |
| Direct backend access | R01–R02, D01 | May avoid a gateway hop for a narrowly scoped interface. It shifts access, governance and monitoring to the backend and requires review. |
| AI gateway capability | R01–R05, D01 | APIM AI-specific control profile, not another service. The [AI design](../ai/azure-ai-gateway-platform.md) adds provider and token boundaries. |

## Security and threat model

Assets include API contracts, credentials, configuration, request and response
data and logs. A formal threat model and risk acceptance are missing. The
security owner is to assess the caller to gateway, gateway to backend,
developer portal, management and monitoring boundaries. Mitigations are
recommendations, not verified APIM behaviour.

| Risk ID | Requirement / control | Mitigation and owner | Tests / evidence | Residual risk |
| --- | --- | --- | --- | --- |
| APM-T01: unauthorised callers, portal users, administrators or backend access | R02. GR-001/002 | Separate identities, least privilege and approved flows. Disable unused portal and management interfaces. Security and identity owners. | Allowed/denied caller, portal, backend and admin tests missing. | Compromise or misconfiguration. Acceptance unverified. |
| APM-T02: data or secrets exposed in transit, configuration or logs | R02, R05. GR-002 | Encrypt paths, restrict secrets, classify and minimise telemetry, no production tracing. Security and data owners. | TLS, credential lifecycle and log inspection missing. | Provider and endpoint settings unverified. |
| APM-T03: policy bypass, malicious change or shared-service exhaustion | R03–R05. GR-001 where applicable | Review configuration, detect drift and plan admission, incident and recovery. Platform and operations. | Bypass, load, drift and recovery tests missing. | Common failure domain and risk acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit, dependencies and gap |
| --- | --- | --- |
| R01–R05 | [Internal APIM pattern](../../patterns/integration/apim-standard.md), `integration-apim-standard` in the [pattern catalogue](../../pattern-catalogue.md). Guidance. | One new Developer service in a dedicated subnet. Supply APIs, policies and backends separately. The [AI gateway pattern](../../patterns/ai/gateway-standard.md) attaches a policy to an existing isolated API. |
| R02 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable, not deployable | Optional network building block only. Not an APIM pattern or proof of isolation. |

## Well-Architected Framework and evidence

This is a platform view, not certification. It uses the
[Well-Architected Framework (WAF) pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars) and the
APIM service guide (APM-S10), checked 2026-12-08. The
[standard](../../standards/api-management.md) lists each service guide
recommendation and what this repository does not cover.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | R03, D03, D05 | Gateway and backend dependencies can fail independently. Recovery topology, objectives and exercise missing. |
| Security | R02, D02 | Segmentation and least privilege add complexity. Policy behaviour and threat review missing. |
| Cost Optimization | R04, D04, D05 | Sharing can reduce duplication but needs allocation and capacity forecasts. Pricing and tier unverified. |
| Operational Excellence | R03, R05, D03 | Central control requires change, incident, certificate and ownership processes. Rehearse the gateway runbook before relying on it. |
| Performance Efficiency | R04, D04 | Controls add processing and may affect latency. Limits, capacity and load evidence absent. |

Price these cost drivers. All prices are unverified.

- Set by design choice: tier, minimum units, extra regions, number of gateways
  (including self-hosted), non-production instances and any standby instance.
- Also: private networking, web application firewall, DDoS (distributed denial
  of service) protection and Defender for APIs.
- Varying with use: autoscaled units, calls on tiers billed per request and log
  ingestion.

Before selection, have a reviewer check against Microsoft Learn all relevant
service features, policy behaviour, tiers, region, networking, security, limits
and availability. No independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Review API contract, access, capacity, controls and support boundary. | Supply owner, backend, classification, expected traffic and compatibility tests. | Eligibility and acceptance unverified. |
| Operations | Monitor errors, capacity, policy changes, certificates and costs. Coordinate incident, recovery and provider escalation. | Backend and consumer owners monitor their services and respond to shared incidents. | Confirm alerts, retention and objectives with the [runbook](../../runbooks/api-management.md). On classic tiers, move to Azure Monitor workbooks before 15 March 2027 (APM-S07). |
| Change and transition | Assess API, policy and dependency versions. Stage changes, communicate and agree rollback triggers. | Test compatibility, cutover and recovery. | Migration plan and approval missing. If rollback cannot restore state, agree forward recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, expiry and review. Agree notice and retirement plan. | Risk owner accepts explicitly. Consumers migrate. | No exception or notice period approved. |
| Offboarding | Revoke access, remove configuration and retire resources after authorised retention review. | Confirm dependencies and data disposal authorisation. | Offboarding evidence missing. |

## Deployment and guardrails

| Requirement | Pattern / component | Root, inputs and dependencies | Evidence / owner |
| --- | --- | --- | --- |
| R01–R05 | The [APIM module](../../../infra/terraform/modules/integration/api-management/README.md) configures a test gateway, system identity and gateway log routing. | The [example root](../../../infra/terraform/examples/api-management/README.md) pins AzureRM 4.81.0. Supply an unused name, publisher details, dedicated subnet, workspace and tags. | Engineering must verify protected state, management access, backend grants and recovery. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md). |

GR-001, GR-002 and GR-003 apply to
[every resource](../../standards/README.md), including APIM. The
[policy inventory](../../../infra/policy-as-code/README.md) lists partial
controls for other services. None covers APIM.

| Requirement / guardrail intent | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and action |
| --- | --- | --- | --- | --- |
| R02 / GR-001: approved network paths | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | Network owner tests paths and DNS. Policy owner assesses coverage. |
| R02 / GR-002: encryption, TLS and identity | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | Security and policy owners verify service support and actual paths. |
| R04 / GR-003: cost tags | No APIM check identified. | No APIM policy or tests identified. | No APIM-specific definition or assignment evidence identified. | FinOps and policy owners verify taggability, effective values and allocation. |

No APIM control test command, result, tested revision or live assignment is
available. Coordinate implementation and policy gaps through the repository
owner. File existence does not prove equivalence or enforcement.

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace APM-R01–R05 through the [api-management standard](../../standards/api-management.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify caller, administrator and backend identities separately. APM-R01–R05. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate API publication, policy edits, portal access and backend grants. APM-R01–R05. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect named values, certificates, subscription keys and state. APM-R01–R05. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify gateway logs and control-plane change alerts without sensitive payloads. APM-R01–R05. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Recover configuration and separately restore excluded certificates, grants and networking. APM-R01–R05. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review tier, gateway and policy support before publishing. APM-R01–R05. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve gateway, backend, log and backup locations. APM-R01–R05. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review effective policy inheritance and the exact API revision. APM-R01–R05. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect policy, portal, grant and network drift. APM-R01–R05. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates are subject to repository owner agreement. All remain open.

| Gate | Evidence prompt | Accountable reviewers / outcome |
| --- | --- | --- |
| Design review | Scope, requirements, contract and risks reviewed. | Architect and platform owner. Unverified. |
| Architecture approval | Choices, threat model, exceptions and responsibilities accepted separately. | Architecture, security, engineering and operations. No acceptance. |
| Deployable | Versioned component, entrypoint, controls, tests, dependencies and runbooks verified. | Engineering, security and operations. No acceptance. |
| Environment authorisation | Separate live configuration, assignment, connectivity and operational handover evidence. | Environment, security and operations owners. No authorisation. |

Architecture approval, deployability and environment deployment are distinct.

## Validation checklist

Design review:

- [ ] Agree sourced requirements, criteria, provenance, decisions and contract.
- [ ] Verify interfaces, dependencies, trust boundaries and threat model.
- [ ] Review all WAF pillars, source claims, capacity and recovery.
- [ ] Verify patterns, roots, guardrail lifecycle and revision-specific tests.
- [ ] Accept operational lifecycle, gates and environment-specific evidence.

On each deployed instance and published API, with the expected result:

- [ ] An authorised call returns the backend's response.
- [ ] A call without a valid credential is refused.
- [ ] A call from a network that is not allowed cannot connect.
- [ ] From the gateway, each backend name resolves to the intended address and
  the call succeeds.
- [ ] TLS 1.0 and 1.1 connections fail.
- [ ] The test calls appear in the gateway logs, without credentials or bodies.
- [ ] An unapproved user cannot sign up to or browse a restricted developer
  portal.
- [ ] A restore or redeployment exercise returns working APIs within the agreed
  RTO.

The figure illustrates a proposed configuration. The product, network and
recovery tests above still need deployment evidence and independent review.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| APM-O01 | R01–R05 | Agree consumers, baseline, targets, SLOs and service ownership. | Platform owner | Contract and requirements. Open. |
| APM-O02 | R02–R04, D01–D02, D05 | Choose tier and network model. Verify feature, tier, region, API version, identity, networking, policy and limits. Resolve topology. | Claims reviewer, platform and network owners | Primary-source review and design decision. Open. |
| APM-O03 | R02–R05 | Complete threat model, control coverage, tests and risk acceptance. | Security, policy and engineering owners | Versioned evidence and review. Open. |
| APM-O04 | R03–R05 | Verify the Developer example, state ownership, monitoring, recovery, cost and lifecycle procedures. Assess production separately. | Engineering, operations and FinOps owners | Tested procedures and acceptance. Open. |
| APM-O05 | R01–R05 | Agree gates, traceability source and diagram ownership. | Repository owner and architect | Review records and figures. Open. |

## Related artefacts and sources

- [AI gateway platform](../ai/azure-ai-gateway-platform.md) and [Foundry platform](../ai/microsoft-foundry-platform.md): distinct platform boundaries.
- [API Management standard](../../standards/api-management.md) and
  [pattern catalogue](../../pattern-catalogue.md).
- [Integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
  and [integration patterns](../../patterns/integration/README.md). See the [APIM runbook](../../runbooks/api-management.md).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended.
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- [APIM key concepts](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts),
  [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars) and the Microsoft pages listed as
  APM-S sources, checked 2026-12-08.
