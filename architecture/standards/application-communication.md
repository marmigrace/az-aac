---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Application communication standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Application communication.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-004 | Must | Use private endpoints for supported internal service paths.<br>Applies when: The selected service and tier support the required private path. | An unintended public route can expose the messaging service. | Verify private name resolution and client connectivity from the approved network. | `true`<br>Input `use_private_endpoint`<br>Our choice: Restrict internal access to approved networks. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |
| ACOM-STD-005 | Must | Disable public network access wherever the selected service supports it.<br>Applies when: The selected service offers this setting. | A private endpoint alone may leave the public path open. | Verify public access is off and a connection from outside the private boundary fails. | `Disabled`<br>Input `public_network_access`<br>Our choice: Reduce exposure to unauthorised clients. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |
| ACOM-STD-006 | Must | Record the approved network exception for a path that cannot stay private.<br>Applies when: An internet client requires access or the required private path is unavailable. | A preview option may be unavailable in the target environment. | Inspect the route, compensating controls, accountable approver and review date for each unavoidable public path. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/notification-hubs/private-link) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-007 | Must | Authenticate the user before issuing a protected channel token or registering their device.<br>Applies when: The channel targets an identifiable user or restricted group. | A forged identity can subscribe to another user's private messages. | Try a different user's group or tag and verify the backend denies access before creating membership. | None | Approved exception only | Our choice |
| ACOM-STD-008 | Must | Keep Notification Hubs send and management credentials out of client software.<br>Applies when: The workload uses Notification Hubs. | An extracted credential could send unauthorised notifications. | Inspect client packages and verify a client cannot send messages or administer the hub. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-security) |
| ACOM-STD-009 | Must | Disable SignalR local authentication after dependent clients have migrated.<br>Applies when: SignalR clients and servers support the chosen identity path. | Disabling local authentication permanently deletes current keys. | Test Entra access first and confirm the old key fails after cutover. | `false`<br>Input `signalr_local_auth`<br>Our choice: Avoid reusable service credentials. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-concept-authorize-azure-active-directory) |
| ACOM-STD-010 | Must | Disable Web PubSub local authentication after securing the handler path.<br>Applies when: Web PubSub integrations support identity-based access. | Switching off local authentication deletes current keys. | Test identity-based access first and confirm the old key fails after cutover. | `false`<br>Input `pubsub_local_auth`<br>Our choice: Avoid reusable service credentials. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-disable-local-auth) |
| ACOM-STD-011 | Must | Check the managed identity token on every Web PubSub handler request.<br>Applies when: Web PubSub invokes an application event handler with managed identity. | A token for another audience could let an unrelated service trigger the handler. | Verify the configured audience and reject expired, incorrectly signed or wrong-audience tokens. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-use-managed-identity) |
| ACOM-STD-021 | Must | Restrict Notification Hubs device registration to the application backend for protected audiences.<br>Applies when: An audience tag identifies a user or restricts access to notifications. | A client with Listen access can register for any tag. | Confirm the backend derives tags from the authenticated identity and direct client registration fails. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-security) |
| ACOM-STD-022 | Must | Use a managed identity for Web PubSub callbacks before disabling local authentication.<br>Applies when: Web PubSub calls an application event handler. | Disabling local authentication removes the upstream request signature. | Confirm each event handler receives a token issued to its own audience and rejects an unsigned request without a valid token. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/howto-disable-local-auth) |
| ACOM-STD-023 | Must | Limit Web PubSub client permissions to approved groups.<br>Applies when: Web PubSub uses restricted groups. | Broad permissions can disclose messages to another audience. | Check an authorised operation succeeds and an attempt to join or send to another group fails. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-012 | Must | Require encrypted transport on each application messaging path. | Interception can expose client tokens and message contents. | Confirm secure web or socket connections reject invalid certificates and plaintext traffic. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-013 | Must | Require automatic reconnection for SignalR clients and any deployed hub servers.<br>Applies when: The workload uses SignalR Service. | A dropped connection can interrupt all live updates to an affected client. | Drop each connection in turn and verify authorised updates resume without manual action. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-signalr) |
| ACOM-STD-014 | Must | Test Web PubSub state reconciliation after a connection drops.<br>Applies when: The workload uses Web PubSub for state updates. | A new connection can leave clients showing stale state. | Interrupt delivery, change a record and verify the reconnected client matches the authoritative version. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-web-pubsub) |
| ACOM-STD-019 | Must | Test peak connection or notification demand against the selected tier. | A reconnect surge or mass notification can exceed available capacity. | Compare observed throttling and latency at [your: peak demand] with the approved limits. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-001 | Must | Rehearse restoring device registrations or installations independently of namespace metadata.<br>Applies when: The workload uses Notification Hubs. | Metadata recovery alone can leave every device unreachable. | Restore a test population or repeat registration, then confirm intended devices receive the next test message. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-notification-hubs) |
| ACOM-STD-015 | Must | Rehearse rebuilding the selected service from its approved definition. | An incomplete rebuild can leave applications unable to reconnect. | Restore endpoint configuration, access and dependencies in isolation and confirm a test delivery meets [your: recovery target]. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-016 | Must | Monitor end-to-end delivery separately from service acceptance. | A successful handoff may still leave a device without an update. | Trace a synthetic message to the intended client and verify an alert fires if delivery stalls. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-017 | Must | Alert on unusual increases in rejected client authorisations. | A burst of failures may signal misuse of registration or channel permissions. | Test denied connections and confirm the responder receives the service and failure reason without exposing tokens. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-002 | Must | Record architecture approval for an alternative communication service before adoption.<br>Applies when: The workload selects Web PubSub or Notification Hubs under the application communication selection guide. | Different delivery and access models change the support boundary. | Check the approved exception names the service, scope, risks, controls, approver and review date. | None | Approved exception only | Our choice |
| ACOM-STD-003 | Must | Choose Default or Serverless mode for a new SignalR application.<br>Applies when: A new SignalR Service instance is created. | An incompatible mode can reject the application server connection. | Check the mode matches the application design and exercise a real client negotiation. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-018 | Must | Test client compatibility before changing the message contract. | Older clients may silently discard a changed payload. | Send each supported client version a candidate message and compare its result with the expected behaviour. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACOM-STD-020 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| ACOM-STD-024 | Should | Review messaging costs against peak connections and deliveries per message. | A single broadcast can drive traffic to many clients. | Compare connection peaks, recipients per message and push volume as applicable with the chosen service tier and actual charges. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ACOM-STD-001 | You set it | Not checked | None | No Application communication recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACOM-STD-002 | You set it | Not checked | None | No Application communication lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| ACOM-STD-003 | You set it | Not checked | None | No Application communication lifecycle check is recorded. | [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ACOM-STD-004 | You set it | Not checked | None | No Application communication network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACOM-STD-005 | You set it | Not checked | None | No Application communication network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACOM-STD-006 | You set it | Not checked | None | No Application communication network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACOM-STD-007 | You set it | Not checked | None | No Application communication access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-008 | You set it | Not checked | None | No Application communication access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-009 | You set it | Not checked | None | No Application communication access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-010 | You set it | Not checked | None | No Application communication access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-011 | You set it | Not checked | None | No Application communication access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-012 | You set it | Not checked | None | No Application communication encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACOM-STD-013 | You set it | Not checked | None | No Application communication resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| ACOM-STD-014 | You set it | Not checked | None | No Application communication resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| ACOM-STD-015 | You set it | Not checked | None | No Application communication recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACOM-STD-016 | You set it | Not checked | None | No Application communication alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ACOM-STD-017 | You set it | Not checked | None | No Application communication threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ACOM-STD-018 | You set it | Not checked | None | No Application communication release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ACOM-STD-019 | You set it | Not checked | None | No Application communication resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling) |
| ACOM-STD-020 | You set it | Not checked | None | No Application communication cost check is recorded. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| ACOM-STD-021 | You set it | Not checked | None | No restricted registration test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-022 | You set it | Not checked | None | No callback identity test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-023 | You set it | Not checked | None | No cross-group denial test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACOM-STD-024 | You set it | Not checked | None | No comparison of measured usage with service costs is recorded. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 13 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
