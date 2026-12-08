---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure application communication platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; exception candidates, not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; security, networking, management and governance dependencies |
| Owner | Application communication platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository context only |

## Business need and boundaries

The [app communication selection guide](../../tech-select-guide/technology-selection-guide-app-communication.md)
selects SignalR Service for live application updates and identifies
Notification Hubs and Web PubSub as architecture-review candidates for
mobile push and WebSocket publish/subscribe respectively. These are distinct
offerings, not a combined deployment or approved exceptions. The platform
recommends reusable communication interfaces; application logic, user consent,
content, device registration and end-to-end business delivery remain with
workload owners. Azure Communication Services, staff email and Teams are
outside scope. Baseline, regions, existing estate and target are unknown.

### Platform service contract

| Element | SignalR Service | Notification Hubs | Web PubSub |
| --- | --- | --- | --- |
| Consumers and interfaces | Application servers and compatible clients; negotiate, connect and send interfaces. Client and protocol versions TBD. | Application senders and mobile clients; device registration and push interfaces, dependent on external platform notification systems (PNS). | Application publishers and WebSocket clients; connection, messaging and management interfaces. Client protocol versions TBD. |
| Variants and prerequisites | Select service mode and client library with workload owner; client-to-server path and upstream support require verification. | Workload supplies app registration, device lifecycle, consent, PNS configuration and credential ownership. PNS availability and platform rules are external dependencies. | Select client and messaging model, authentication, connection lifetime and any application event handler; verify product support. |
| Expectations | Connections, latency, availability, recovery and support hours TBD. | Push acceptance, expiry, user-visible delivery and support targets TBD; no end-to-end delivery guarantee. | Connection count, message latency, availability, recovery and support hours TBD. |
| Ownership | Platform recommends service administration; application owner handles authorisation, reconnect and state synchronisation. | Platform recommends service administration; app owner handles registrations, message content and PNS hand-offs. | Platform recommends service administration; app owner handles client authorisation, group membership and message semantics. |

All contracts, owners and variants are recommended, not agreed. Identity,
connectivity and monitoring depend on enterprise teams. Consumers must provide
classification, traffic, client compatibility and recovery needs.

## Requirements and traceability

| Source | Provenance and verification |
| --- | --- |
| CM-S01 | App communication selection guide above, working tree; scope, alternatives and feature/owner checks, not approval of any exception. |
| CM-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md); conditional repository controls. |
| CM-S03 | [SignalR Service overview](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-overview), [service modes](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode), [Notification Hubs overview](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-overview), [Web PubSub overview](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/overview). Opened and checked 2026-12-08; configuration-specific behaviour, release status and client compatibility remain **unverified**. |
| CM-S04 | [Integration patterns](../../patterns/integration/README.md), [domain register](../../capabilities/azure-domain-register.yaml) v1; no pattern for these services; none deployable. Working-tree revisions unrecorded. |
| CM-S05 | [Migrate from GCM to FCM v1](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-gcm-to-fcm). Checked 2026-12-08; legacy FCM API retirement. |

| ID | Recommended need and source | Response, acceptance and evidence |
| --- | --- | --- |
| CM-R01 | Offer appropriate real-time and push interfaces (S01) | CM-D01; clients, versions, protocols and delivery semantics TBD; interoperability tests missing. |
| CM-R02 | Protect client, operator and provider paths (S02) | CM-D02; identity, classification and network criteria TBD; negative-access tests missing. |
| CM-R03 | Handle disconnects, delivery failure and recovery (S01) | CM-D03; retry, delivery, RTO and RPO criteria TBD; failure exercises missing. |
| CM-R04 | Manage capacity, cost and allocation (S01, S02) | CM-D04; connection, notification, throughput and budget targets TBD; load tests missing. |
| CM-R05 | Govern controls and operations (S02, S04) | Deployment and gates below; implementation, control and operating evidence missing. |

Local derived design needs are not approved enterprise obligations.
Canonical revisions, detailed acceptance criteria and cross-artefact
traceability authority are unverified.

## Platform architecture and decisions

**Diagram placeholder:** separate lanes for application server to SignalR to
connected clients; sender to Notification Hubs to external PNS to devices;
and publisher to Web PubSub to connected clients. Show negotiation, management,
identity, monitoring, trust boundaries, external providers, unknown regions
and recommended versus external components. Editable source and render are
missing; follow the [diagram standard](../../diagrams/README.md).

These flows are design candidates, not an implemented topology. Validate
service modes, connection paths, provider integration, supported client
protocols and feature status using CM-S03 before adoption.

SignalR Service has Default, Serverless and Classic modes (CM-S03). Upstream
endpoints are available only in Serverless mode. Do not use Classic mode for
new use. ASP.NET SignalR is deprecated.

The legacy Firebase Cloud Messaging (FCM) APIs have been retired and
unsupported since June 2024 (CM-S05). At Notification Hubs onboarding, require
FCM v1 credentials, registrations and payloads.

| Decision | Requirements | Recommended choice and trade-off |
| --- | --- | --- |
| CM-D01 | R01 | Select SignalR for compatible clients requiring its application protocol; assess Web PubSub for WebSocket messaging without that library; assess Notification Hubs for mobile push through external PNS. Compatibility, supported features and exception approval remain unverified. Multiple offerings increase operating overhead. |
| CM-D02 | R02 | Separate client connection authorisation, service administration and provider credentials. Protect device tokens and message content; use managed identity where supported or an approved secret lifecycle. Private connectivity, identity and public access controls are service- and SKU-specific and unverified. |
| CM-D03 | R03 | SignalR and Web PubSub clients should reconnect and resynchronise application state; verify ordering and missed-message behaviour rather than assume persistence. Notification Hubs owners track provider failures and stale registrations; PNS and device delivery are outside platform control. These mechanisms add workload complexity. |
| CM-D04 | R04–R05 | Forecast concurrent connections and message rates separately from notification sends; test reconnect storms, PNS failures and cost allocation. Tier limits, quotas, pricing and thresholds unverified. |

Alternatives include application-hosted communication or another provider,
subject to protocol, security, delivery and operating review; the guide names
no non-Azure service candidate. Assess an ADR for consequential provider,
isolation and delivery choices; no service-specific ADR or integration pattern
is identified.

### Enterprise integration and security

Landing-zone and governance owners supply placement, policy and cost
allocation; identity and network owners supply access lifecycle, routes and
DNS; monitoring owner supplies alerting and retention. Application owners
maintain client compatibility, device registrations, consent and response to
delivery failures. PNS operators control their own service and policies.
Owners and hand-offs are unverified.

Assets include connection tokens, notification content, device identifiers,
provider credentials and service configuration. Trust boundaries cross
application, platform, clients, management and external PNS. Risks include
unauthorised subscriptions, misdirected push notifications, leaked tokens
and stale client state. Apply CM-D02–D03; security and application owners must
complete a threat model, test isolation and failure paths, and record residual
risk and acceptance. No security review is evidenced.

## Well-Architected assessment

Platform lens, not certification; CM-S03 was opened and checked 2026-12-08.

| Pillar | SignalR Service | Notification Hubs | Web PubSub |
| --- | --- | --- | --- |
| Reliability | R03/D03: exercise server outage, client reconnect and state resync. | R03/D03: exercise PNS outage, stale registrations and user-visible delivery failure; provider recovery is external. | R03/D03: exercise reconnect and missed messages; persistence and delivery semantics unverified. |
| Security | R02/D02: test negotiation, client and admin access. | R02/D02: protect PNS credentials, device tokens and payloads; test audience isolation. | R02/D02: test client/group authorisation and management access; service support unverified. |
| Cost Optimization | R04/D04: forecast connections and messages; isolation adds cost. | R04/D04: forecast sends, provider dependencies and allocation; prices unverified. | R04/D04: forecast connections and messages; tier costs unverified. |
| Operational Excellence | R05/D03: monitor connectivity and app/server escalation. | R05/D03: monitor send failures and credential expiry; PNS escalation TBD. | R05/D03: monitor connection failures and handler health; runbooks TBD. |
| Performance Efficiency | R04/D04: load-test peak connections and reconnect storms. | R04/D04: test burst sends, provider throttling and latency. | R04/D04: load-test message fan-out and client concurrency. |

## Operations, deployment and guardrails

Onboard with application owner, client versions, data classification,
authorisation, traffic and recovery needs; Notification Hubs onboarding also
requires provider configuration and credential ownership. Platform monitors
service health; workload teams respond to client, state and content issues;
PNS failures require external escalation. Version and test client or provider
changes, notify consumers and plan rollback or forward-fix if registrations
or delivered messages cannot be reversed. Exceptions need scope, risk,
compensating controls, approver and review date. Offboard clients,
registrations, credentials and retained data with owner authorisation.
Support hours, runbooks and agreements are missing.

| Trace | Pattern / implementation / validation |
| --- | --- |
| R01–R05 | CM-S04: no pattern for these services; none deployable. No service-specific components, deployment roots, versions, backend owners or test results identified for these three services. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. Engineering to confirm implementation and evidence. |
| R02 / GR-001 | Document client, management and provider paths; private access conditional on support. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified for each service; network and policy owners to test paths and exceptions. |
| R02 / GR-002 | TLS, data protection and identity or approved credential fallback. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified; security and policy owners to test each interface. |
| R04–R05 / GR-003 | Tags where supported and cost attribution otherwise. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified; FinOps and policy owners to validate. |

## Promotion gates and open items

Recommended gates, subject to repository owner agreement: platform owner reviews
scope and contracts; architecture, security and operations separately
review architecture, threat model and exception risks; engineering, security
and operations review deployability, implementation, controls, tests and
handover. All decisions and dated evidence are missing. Environment
authorisation and live verification are separate; approval is not deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| CM-O01 | Agree separate contracts, support, capacity and recovery targets; approve or reject exception candidates. | Platform, application and architecture owners; open. |
| CM-O02 | Verify CM-S03, SignalR mode/upstream status, PNS and client compatibility, Web PubSub features, limits and regions; request evidence verification. | Evidence verifier via repository owner; open. |
| CM-O03 | Complete threat models, implementation, guardrail lifecycle tests and operational acceptance for each service. | Security, engineering and operations; open. |
| CM-O04 | Agree diagram, provider decisions, exception ownership and source-of-truth revisions. | Repository and platform owners; open. |
