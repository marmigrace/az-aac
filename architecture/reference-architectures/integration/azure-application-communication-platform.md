---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure application communication platform

This design covers three separate Azure services that send messages to the
users of your application. Use it if your application needs live updates, mobile
push notifications or publish/subscribe over WebSockets.

| You need | Service | Status |
| --- | --- | --- |
| Live updates from your server to connected web or app clients | Azure SignalR Service | Selected by the selection guide |
| Mobile push notifications | Azure Notification Hubs | Candidate only. Needs architecture review before use |
| Publish/subscribe over WebSockets without the SignalR library | Azure Web PubSub | Candidate only. Needs architecture review before use |

It is guidance only. The repository has no Terraform, no deployable pattern and
no service-specific control for any of the three. Go to [Start here](#start-here)
for the decisions and first steps.

Know these before you create anything:

- **Notification Hubs registrations can be lost.** Metadata disaster recovery
  does not copy device registrations or installations to the second region. You
  must keep your own copy and test the restore (CM-S06).
- **Some zone choices cannot be changed later.** In regions where Notification
  Hubs zone redundancy is optional, you can turn it on only when you create the
  namespace (the container for notification hubs) (CM-S06).
- **Turning off access keys deletes them.** On SignalR Service and Web PubSub,
  disabling local (access key) authentication permanently deletes the current
  keys. Tokens signed with them stop working (CM-S07).
- **SignalR upstream endpoints are in public preview** (CM-S06).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Exception candidates, not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration, with security, networking, management and governance dependencies |
| Owner | Application communication platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08, against repository context and the cited Microsoft Learn pages. No Azure verification |

## Business need and boundaries

The [app communication selection guide](../../tech-select-guide/technology-selection-guide-app-communication.md)
selects SignalR Service for live application updates. It identifies
Notification Hubs and Web PubSub as architecture-review candidates for mobile
push and WebSocket publish/subscribe. These are distinct offerings, not a
combined deployment or approved exceptions.

To use Notification Hubs or Web PubSub, submit an exception for architecture
review. Include scope, risk, compensating controls, approver and review date.
Your organisation names the approving role.

The platform recommends reusable communication interfaces. Workload owners keep
application logic, user consent, content, device registration and end-to-end
business delivery. Azure Communication Services, staff email and Teams are
outside scope. Baseline, regions, existing estate and target are unknown.

### Platform service contract

All contracts, owners and variants below are recommended, not agreed. Identity,
connectivity and monitoring depend on enterprise teams. Consumers must provide
data classification, traffic, client compatibility and recovery needs.

#### SignalR Service

- **Consumers and interfaces:** application servers and compatible clients.
  Interfaces are negotiate (the first request, which returns the service address
  and an access token to the client), connect and send. Client and protocol
  versions TBD.
- **Choose with the workload owner:** service mode and client library. Verify
  the client-to-server path and upstream support.
- **Expectations:** connections, latency, availability, recovery and support
  hours TBD.
- **Ownership:** the platform is recommended to administer the service. The
  application owner handles authorisation, reconnect and state synchronisation.

#### Notification Hubs

- **Consumers and interfaces:** application senders and mobile clients. Device
  registration and push interfaces depend on external platform notification
  systems (PNS), such as Apple's and Google's push services.
- **The workload supplies:** app registration, device lifecycle, consent, PNS
  configuration and credential ownership. PNS availability and platform rules
  are external dependencies.
- **Expectations:** push acceptance, expiry, user-visible delivery and support
  targets TBD. There is no end-to-end delivery guarantee.
- **Ownership:** the platform is recommended to administer the service. The app
  owner handles registrations, message content and PNS hand-offs.

#### Web PubSub

- **Consumers and interfaces:** application publishers and WebSocket clients.
  Connection, messaging and management interfaces. Client protocol versions TBD.
- **Choose with the workload owner:** client and messaging model,
  authentication, connection lifetime and any application event handler (a web
  endpoint in your application that the service calls for client events). Verify
  product support.
- **Expectations:** connection count, message latency, availability, recovery
  and support hours TBD.
- **Ownership:** the platform is recommended to administer the service. The app
  owner handles client authorisation, group membership and message meaning.

## Requirements and traceability

| Source | Provenance and verification |
| --- | --- |
| CM-S01 | App communication selection guide above, working tree. Covers scope, alternatives and feature/owner checks. It does not approve any exception. |
| CM-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). Conditional repository controls. |
| CM-S03 | [SignalR Service overview](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-overview), [service modes](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode), [Notification Hubs overview](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-overview), [Web PubSub overview](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/overview). Opened 2026-12-08. Configuration-specific behaviour, release status unless stated here, and client compatibility remain **unverified**. |
| CM-S04 | [Integration patterns](../../patterns/integration/README.md) and [pattern catalogue](../../pattern-catalogue.md). The [operating-only SignalR profile](../../patterns/integration/appcommunication-standard.md) is documented. No Terraform deployment is supplied. Working-tree revisions unrecorded. |
| CM-S05 | [Migrate from GCM to FCM v1](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-gcm-to-fcm). Opened 2026-12-08. Legacy FCM API retirement and Standard tier telemetry. |
| CM-S06 | Reliability of [SignalR Service](https://learn.microsoft.com/en-us/azure/reliability/reliability-signalr), [Web PubSub](https://learn.microsoft.com/en-us/azure/reliability/reliability-web-pubsub) and [Notification Hubs](https://learn.microsoft.com/en-us/azure/reliability/reliability-notification-hubs), the [SignalR FAQ](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-resource-faq) and [upstream endpoints](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-upstream). Opened 2026-12-08. Source approval pending. |
| CM-S07 | Access and network pages: [SignalR Entra ID and roles](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-concept-authorize-azure-active-directory), [SignalR private endpoints](https://learn.microsoft.com/en-us/azure/azure-signalr/howto-private-endpoints), [Web PubSub Entra ID and roles](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/concept-azure-ad-authorization), [Web PubSub disable local authentication](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-disable-local-auth), [Web PubSub managed identity](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-use-managed-identity), [Web PubSub client protocols](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/concept-client-protocols), [Notification Hubs security](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-security), [Notification Hubs Private Link (preview)](https://learn.microsoft.com/en-us/azure/notification-hubs/private-link), [Notification Hubs security baseline](https://learn.microsoft.com/security/benchmark/azure/baselines/notification-hubs-security-baseline). Read 2026-12-08, some as search extracts. Source approval pending. |

| ID | Recommended need and source | Response, acceptance and evidence |
| --- | --- | --- |
| CM-R01 | Offer appropriate real-time and push interfaces (CM-S01) | CM-D01. Clients, versions, protocols and delivery semantics TBD. Interoperability tests missing. |
| CM-R02 | Protect client, operator and provider paths (CM-S02) | CM-D02. Identity, classification and network criteria TBD. Negative-access tests missing. |
| CM-R03 | Handle disconnects, delivery failure and recovery (CM-S01) | CM-D03. Retry, delivery, recovery time objective (RTO) and recovery point objective (RPO) criteria TBD. Failure exercises missing. |
| CM-R04 | Manage capacity, cost and allocation (CM-S01, CM-S02) | CM-D04. Connection, notification, throughput and budget targets TBD. Load tests missing. |
| CM-R05 | Govern controls and operations (CM-S02, CM-S04) | Deployment and gates below. Implementation, control and operating evidence missing. |

These are locally derived design needs, not approved enterprise obligations.
Canonical revisions, detailed acceptance criteria and cross-artefact
traceability authority are unverified.

## Platform architecture and decisions

The arrows follow an outbound message after client negotiation or device
registration. The SignalR example uses Default mode. Each row shows a
separate service choice.

```mermaid
flowchart LR
  subgraph workload["Application backends"]
    hub["SignalR hub server"]
    publisher["WebSocket publisher"]
    sender["Push notification sender"]
  end
  subgraph services["Azure services"]
    signal["Azure SignalR Service"]
    web["Azure Web PubSub"]
    push["Azure Notification Hubs"]
  end
  pns["External push provider"]
  client["Connected SignalR client"]
  socket["Connected WebSocket client"]
  device["Registered device"]
  hub -->|"Send update"| signal
  signal -->|"Deliver over connection"| client
  publisher -->|"Publish message"| web
  web -->|"Deliver over connection"| socket
  sender -->|"Target registrations"| push
  push -->|"Submit notification"| pns
  pns -->|"Attempt delivery"| device
```

SignalR and Web PubSub deliver to connected clients. Notification Hubs hands
the notification to an external push provider. A successful hand-off tells
the sender that the provider accepted the request. Device receipt needs a
separate check. [Editable source](../../diagrams/application-communication-delivery.mmd).

### SignalR service mode

SignalR Service has Default, Serverless and Classic modes (CM-S03).

| Mode | Pick it when |
| --- | --- |
| Default | Your application server hosts the SignalR hub (the server code that handles client calls). Clients cannot connect unless a hub server is connected to the service. |
| Serverless | You do not run a hub server. It works with Azure Functions. |
| Classic | Do not use Classic mode for new use. It exists for backward compatibility. |

An upstream endpoint is a web address the service calls with client messages and
connection events. Upstream endpoints are available only in Serverless mode.
Microsoft documents them as public preview (CM-S06). Do not depend on them in
production without an accepted exception. In Serverless mode, the service
ignores client messages if no upstream endpoint is configured. ASP.NET SignalR
is deprecated.

### Notification Hubs and Firebase

The legacy Firebase Cloud Messaging (FCM) APIs have been retired and
unsupported since June 2024 (CM-S05). At Notification Hubs onboarding, require
FCM v1 credentials, registrations and payloads.

### Decisions

#### CM-D01: choose the service (CM-R01)

- Select SignalR for compatible clients that need its application protocol.
- Assess Web PubSub for WebSocket messaging without that library.
- Assess Notification Hubs for mobile push through external PNS.

Compatibility, supported features and exception approval remain unverified.
Running more than one offering increases operating overhead.

#### CM-D02: separate and protect access (CM-R02)

Separate client connection authorisation, service administration and provider
credentials. Protect device tokens and message content. Use managed identity (an
Azure-managed identity for a service) where supported, or an approved secret
lifecycle.

Recommended rules for all three services:

- Never ship service access keys, or any key or connection string with send or
  manage rights, in mobile or web clients. The one exception is a Notification
  Hubs Listen-only key. Use it only where notifications are not sensitive and
  tags do not identify users or restrict an audience. Do not embed it in Windows
  Store apps. Have those apps fetch it from the backend at startup (CM-S07).
- Authenticate the user before the backend issues a client token or registers a
  device. Give short-lived tokens with the least permission needed.
- The backend, not the client, assigns user tags and group membership. A tag is
  a label that selects which devices receive a push.
- Authenticate every call from the service to your application.

| Service | Documented support and conditions (CM-S07) |
| --- | --- |
| SignalR Service | Microsoft Entra ID with Azure roles, and local authentication can be disabled. Private endpoints are not available on the Free tier. A private endpoint alone does not block public access, so also set network access control. For upstream calls, select `ManagedIdentity`, not `None`. The upstream URL is not encrypted, so keep secrets in it as Key Vault references (CM-S06). |
| Web PubSub | Microsoft Entra ID with Azure roles, local authentication can be disabled, private endpoints, public network access can be disabled, IP rules (these network controls: CM-S03). Grant clients group-scoped roles such as `webpubsub.sendToGroup.<group>`, not `webpubsub.sendToGroup` or `webpubsub.joinLeaveGroup`, which cover any group. With local authentication disabled, event handler requests carry no signature. Add a system-assigned or user-assigned managed identity to the resource. Set the event handler's authentication to **Use Managed Identity**. Specify the issued token audience as the Application ID or URI of a service principal that represents the event handler. An empty audience gives a Microsoft Graph token that the application cannot validate ([managed identity](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-use-managed-identity)). Then validate the access token in the `Authorization` header, including its audience. |
| Notification Hubs | Shared access signature keys with Listen, Send and Manage rights. Give clients Listen only, if anything. Never give them `DefaultFullSharedAccessSignature`. A Listen key lets a client register for any tag, so register through the backend where tags identify users or restrict an audience. Private Link is **preview**, and the Notification Hubs security baseline says it is not supported. Treat it as unresolved. The same baseline records Microsoft Entra ID data-plane authentication as not supported, so use shared access signature keys. Microsoft warns that this baseline may be outdated. |

Which tiers support each control is unverified unless stated above.

#### CM-D03: handle failure and recovery (CM-R03)

SignalR and Web PubSub clients should reconnect and resynchronise application
state. Verify ordering and missed-message behaviour rather than assume
persistence. Neither service persists messages in the base offering covered by
the reliability pages (CM-S06). Notification Hubs owners track provider failures
and stale registrations. PNS and device delivery are outside platform control.
These mechanisms add workload complexity.

| Failure | SignalR Service and Web PubSub (CM-S06) | Notification Hubs (CM-S06) |
| --- | --- | --- |
| Zone outage | Zone redundancy needs the Premium tier, in supported regions. Active connections to the affected zone drop. | Available on all tiers. Automatic in some regions. In other regions that support Notification Hubs and have availability zones, set only at namespace creation. Extra charge. |
| Region outage | The resource is unavailable unless you use Premium geo-replication or your own second resource. Size each replica for the full load. | Metadata disaster recovery copies configuration only. Microsoft decides when to fail over, which generally takes several hours. Restore registrations yourself. |
| Instance deleted | No backup or restore. Redeploy from infrastructure as code. Whether keys and endpoint names come back is unverified. | Infrastructure as code restores configuration, not registrations or installations. Restore them from your own copy. |

For Notification Hubs, the workload or platform owner (to be agreed) must:

1. Keep the authoritative device and tag data in the application backend.
2. Choose a recovery method that the tier supports. [Bulk import and export
   of registrations](https://learn.microsoft.com/azure/notification-hubs/export-modify-registrations-bulk)
   requires Standard. For Free or Basic, rebuild registrations from the backend.
   If the app uses installations, test recreating them separately from the
   backend record, including consent changes and revoked devices.
3. Test a restore into a new namespace. It works when a test push reaches a test
   device through the restored hub.

Web PubSub also offers reliable subprotocols that resume a dropped connection.
Messages can still be lost, for example after a disconnect of more than one
minute.

#### CM-D04: size, tier and cost (CM-R04, CM-R05)

Forecast concurrent connections and message rates separately from notification
sends. Test reconnect storms (many clients reconnecting at once), PNS failures
and cost allocation. Tier limits, quotas, pricing and thresholds are unverified,
except these tier conditions (CM-S05, CM-S06, CM-S03):

| Service | Tier conditions | Cost drivers to price |
| --- | --- | --- |
| SignalR Service | Premium for zone redundancy and geo-replication. | Tier, units, each replica's units and outbound messages, cross-region data transfer, private endpoints, logs, environments. |
| Web PubSub | Premium for autoscale, zone redundancy and geo-replication. | Tier, units, each replica's units and outbound messages, private endpoints, logs, environments. |
| Notification Hubs | The availability SLA applies only to Basic and Standard. Bulk registration import and export, per-message telemetry and the PNS feedback API need Standard. | Tier, namespaces, pushes, zone redundancy charge, disaster recovery bandwidth, any second hub, private endpoints (preview), logs, environments. |

Alternatives include application-hosted communication or another provider,
subject to protocol, security, delivery and operating review. The guide names no
non-Azure service candidate. Assess an architecture decision record (ADR) for
consequential provider, isolation and delivery choices. The
[decision records](../../standards/decisions/README.md) hold no service-specific
ADR, and the [SignalR operating profile](../../patterns/integration/appcommunication-standard.md) is guidance without a Terraform deployment.

### Enterprise integration and security

| Who | Supplies or maintains |
| --- | --- |
| Landing-zone and governance owners | Placement, policy and cost allocation |
| Identity and network owners | Access lifecycle, routes and DNS |
| Monitoring owner | Alerting and retention |
| Application owners | Client compatibility, device registrations, consent and response to delivery failures |
| PNS operators | Their own service and policies |

Owners and hand-offs are unverified.

Assets include connection tokens, notification content, device identifiers,
provider credentials and service configuration. Trust boundaries cross
application, platform, clients, management and external PNS. Risks include
unauthorised subscriptions, misdirected push notifications, leaked tokens and
stale client state. Apply CM-D02 and CM-D03. Security and application owners
must complete a threat model, test isolation and failure paths, and record
residual risk and acceptance. No security review is evidenced.

## Well-Architected assessment

This applies the Well-Architected Framework to the platform. It is not a
certification. CM-S03 was opened on 2026-12-08.

### Reliability (CM-R03, CM-D03)

- **SignalR:** exercise server outage, client reconnect and state resync.
- **Notification Hubs:** exercise PNS outage, stale registrations,
  user-visible delivery failure and registration restore. Provider recovery is
  external.
- **Web PubSub:** exercise reconnect and missed messages. Verify persistence and
  delivery semantics for the capability you choose.

### Security (CM-R02, CM-D02)

- **SignalR:** test negotiation, client and admin access.
- **Notification Hubs:** protect PNS credentials, device tokens and payloads.
  Test that one user cannot receive another's audience.
- **Web PubSub:** test client and group authorisation and management access.

### Cost Optimization (CM-R04, CM-D04)

- **SignalR:** forecast connections and messages. Isolation adds cost.
- **Notification Hubs:** forecast sends, provider dependencies and allocation.
  Prices unverified.
- **Web PubSub:** forecast connections and messages. Tier costs unverified.

### Operational Excellence (CM-R05, CM-D03)

- **SignalR:** monitor connectivity and agree app/server escalation.
- **Notification Hubs:** monitor send failures and credential expiry. Detailed
  per-message diagnosis needs the Standard tier. PNS escalation TBD.
- **Web PubSub:** monitor connection failures and event handler health. Runbooks
  TBD.

### Performance Efficiency (CM-R04, CM-D04)

- **SignalR:** load-test peak connections and reconnect storms.
- **Notification Hubs:** test burst sends, provider throttling and latency.
- **Web PubSub:** load-test message fan-out (one message delivered to many
  clients) and client concurrency.

## Operations, deployment and guardrails

### Start here

1. Pick the service from the table at the top. For Notification Hubs or Web
   PubSub, get the exception approved first. It worked when the approval records
   scope, approver and review date.
2. Collect the application owner, client versions, data classification,
   authorisation, traffic and recovery needs. For Notification Hubs, also
   collect provider configuration and credential ownership.
3. Make the choices below. Record each one with its owner.
4. Try the service in a non-production environment with the Microsoft guide.
   This repository has no deployment route for these services.
5. Run the [validation checks](#validation-checks).

| Service | Decide before creating | Access to arrange (CM-S07) | Microsoft guide |
| --- | --- | --- | --- |
| SignalR Service | Mode, tier, units, region, private access, Entra ID or keys | With Entra ID: `SignalR App Server` role for a Default mode app server. `SignalR Service Owner` for a Serverless negotiation server. | [SignalR quickstart](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-quickstart-dotnet-core) |
| Notification Hubs | Tier, region, zone redundancy, disaster recovery region, registration owner, PNS credentials | Backend holds Send or Manage keys. Clients get Listen at most. | [Create a notification hub](https://learn.microsoft.com/en-us/azure/notification-hubs/create-notification-hub-portal) |
| Web PubSub | Capability, tier, units, region, private access, Entra ID or keys, event handler | With Entra ID: `Web PubSub Service Owner` role for a server that handles negotiation and client events. | [Create a Web PubSub resource](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-develop-create-instance) |

The Azure roles for people who create these resources are unverified.

### Validation checks

None of these has been run. Each needs a named test owner and dated evidence.

| Service | Check | Expected result |
| --- | --- | --- |
| SignalR Service | An authorised client negotiates and the server sends a message | The client receives it |
| SignalR Service and Web PubSub | An unauthenticated or unauthorised client connects or joins another user's group | Refused |
| SignalR Service and Web PubSub | Drop the connection, then restore it | The client reconnects and its state matches the server |
| Web PubSub | An authorised publisher sends to a group | Only group members receive it |
| Notification Hubs | Send a test push to a test device | The test device receives it. Service acceptance alone does not prove this |
| Notification Hubs | A client tries to register another user's tag or to send | Refused |
| Notification Hubs | Restore registrations to a new namespace | A test push reaches the test device |

### Running the service

- The platform monitors service health. Workload teams respond to client, state
  and content issues. PNS failures need external escalation.
- Version and test client or provider changes and notify consumers. Plan
  rollback, or forward-fix where registrations or delivered messages cannot be
  reversed.
- Exceptions need scope, risk, compensating controls, approver and review date.
- Offboard clients, registrations, credentials and retained data only with owner
  authorisation.

The [operating runbook](../../runbooks/application-communication-operations.md) is untested. Support hours and agreements remain open.

### Traceability and guardrails

CM-R01 to CM-R05: the [SignalR operating profile](../../patterns/integration/appcommunication-standard.md) exists as guidance (CM-S04).
It supplies no Terraform deployment. Notification Hubs and Web PubSub remain separate review candidates. No service-specific components, deployment roots, versions,
backend owners or test results are identified. The
[landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
provides base networking and leaves this service to the adopter. Engineering to confirm implementation and evidence.

Apply the [Application communication standard](../../standards/application-communication.md) for the selected service.
The rules for all resources still apply. The repository has no Checkov, OPA,
unit test or Azure Policy files for SignalR Service, Notification Hubs or Web
PubSub. Live policy assignment is unverified.

| Trace | What to meet | Who tests |
| --- | --- | --- |
| CM-R02 / GR-001 | Document client, management and provider paths. Private access depends on support. | Network and policy owners test paths and exceptions |
| CM-R02 / GR-002 | TLS, data protection and identity or approved credential fallback | Security and policy owners test each interface |
| CM-R04 and CM-R05 / GR-003 | Tags where supported and cost attribution otherwise | FinOps and policy owners validate |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify client and backend identities, audience permissions and PNS credentials. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify delivery alerts, application-state recovery and registration copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify client support, reviewed provider changes and configuration drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Promotion gates and open items

Recommended gates, subject to repository owner agreement:

1. The platform owner reviews scope and contracts.
2. Architecture, security and operations separately review architecture, threat
   model and exception risks.
3. Engineering, security and operations review deployability, implementation,
   controls, tests and handover.

All decisions and dated evidence are missing. Environment authorisation and live
verification are separate. Approval is not deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| CM-O01 | Agree separate contracts, support, capacity and recovery targets. Approve or reject exception candidates. | Platform, application and architecture owners. Open. |
| CM-O02 | Verify CM-S03, SignalR mode/upstream status, PNS and client compatibility, Web PubSub features, limits and regions. Resolve Notification Hubs Private Link support. Check current documentation for Entra ID support, which the possibly outdated security baseline records as not supported. Request evidence verification. | Evidence verifier via repository owner. Open. |
| CM-O03 | Complete threat models, implementation, guardrail lifecycle tests and operational acceptance for each service. | Security, engineering and operations. Open. |
| CM-O04 | Agree diagram, provider decisions, exception ownership and source-of-truth revisions. | Repository and platform owners. Open. |
