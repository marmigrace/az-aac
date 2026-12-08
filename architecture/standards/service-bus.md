---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Service Bus standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Service Bus, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| SB-STD-001 | Use the Premium tier. Private endpoints need it. | An approved GR-001 exception allows a public path. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| SB-STD-002 | Turn off public network access and the trusted Microsoft services bypass (bypass off is a repository choice). | Approved GR-001 exception: public path with default action Deny and an IP or virtual network (Premium) rule. Approved bypass: a listed trusted service needs it and uses a managed identity. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-ip-filtering) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| SB-STD-003 | Connect clients through a private endpoint with private DNS. | An approved GR-001 exception allows a public path. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/private-link-service) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| SB-STD-004 | Turn off local (shared access signature) authentication so clients use Microsoft Entra ID. | An approved exception covers a client that cannot use Entra ID, and each shared access policy it uses covers one queue or topic with only Send or Listen rights. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/disable-local-authentication) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| SB-STD-005 | Give applications only the Data Sender or Data Receiver role, not Data Owner, at namespace scope or narrower (our limit), on the queue, topic or subscription where possible. | An approved exception covers an application that must manage entities. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| SB-STD-006 | Set the namespace minimum TLS version to 1.2 or later. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/transport-layer-security-configure-minimum-version) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| SB-STD-007 | Deploy the namespace in a region with availability zones, where zone redundancy is automatic (Microsoft advises this; the exception rule is ours). | An approved exception requires a region without availability zones. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| SB-STD-008 | Send OperationalLogs, plus RuntimeAuditLogs on Premium (our category choice), to Log Analytics, storage or an event hub with a diagnostic setting. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/monitor-service-bus-reference) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| SB-STD-009 | Alert, with an action group (our choice), on active and dead-letter counts, entity size, server errors, throttling, Premium CPU and memory, and ReplicationLagDuration if Geo-Replication is on. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| SB-STD-010 | Put a CanNotDelete lock on each production namespace (Microsoft also allows ReadOnly, which blocks updates; CanNotDelete is our choice). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| SB-STD-011 | Tag the namespace and its private endpoint with non-blank cost_centre, owner, environment and data_classification (repository rule, GR-003). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| SB-STD-012 | Leave auto-delete on idle off on every queue, topic and subscription (repository choice). | The entity is temporary by design and losing its messages is accepted. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus).
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-service-bus>.
Also used: <https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/service-bus-security-baseline>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-premium-messaging>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-performance-improvements>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/private-link-service>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-ip-filtering>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/monitor-service-bus-reference>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/automate-update-messaging-units>.
Also used: <https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration>.
Also used: <https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources>.
Summaries are in our words; read the source before relying on a row.

93 recommendations: 0 in code, 65 for you to do, 28 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SB-MS-001 | Define recovery time, recovery point and maximum processing delay, and give each failure mode a recovery owner. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md). Targets are yours and are marked TBD. No failure mode analysis exists. |
| SB-MS-002 | Choose zone and region resilience for the whole message flow, including producers, consumers and dependencies. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Namespace variants are described. Resilience of producers, consumers and their dependencies is not designed. |
| SB-MS-003 | Size capacity against quotas for peaks, fan-out and draining the backlog after an outage. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Some quotas are listed and load testing is advised. Backlog drain capacity is not designed. |
| SB-MS-004 | Decide which messages need durability, ordering and protection from duplicate effects, allowing for redelivery. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Idempotent receivers and sessions are advised. None is tested. |
| SB-MS-005 | Design clients to survive transient faults, with retry budgets and a response when recovery fails. | Not covered | No retry budget or client error handling guidance. |
| SB-MS-006 | Plan time to live, delivery attempts, investigation, controlled replay and cleanup for messages that fail. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Dead-letter ownership and replay are advised. Values are not chosen and no runbook exists. |
| SB-MS-007 | Define health signals for the end-to-end flow and give each alert an owner and an action. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Namespace signals are listed. No thresholds, actions or application latency signals. |
| SB-MS-008 | Keep definitions in version control and rehearse an owned regional recovery runbook. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Code and rebuild exercises are advised. No Terraform or runbook exists. |
| SB-MS-009 | Deploy in a region with availability zones; zone redundancy is automatic on every tier. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Region is your input. For checks: the zoneRedundant property is deprecated and can read false when zone redundancy is on, so do not test it. |
| SB-MS-010 | Choose Premium for dedicated capacity or native regional replication, and size messaging units by load test. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Premium is the recommended baseline. No load test has been run. |
| SB-MS-011 | Use Geo-Replication when message data must survive a region failure, choosing synchronous or asynchronous to fit the recovery point. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Variant and trade-offs are described, not designed in code. |
| SB-MS-012 | Check that a secondary region is configured, replication lag is acceptable and the secondary is ready before promotion. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). A lag alert is advised. No readiness check or configuration inventory. |
| SB-MS-013 | Use metadata Geo-Disaster Recovery only when metadata-only recovery meets your requirements, with a separate plan for messages and unreplicated configuration. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Described as a variant. Its private DNS design is a gap. |
| SB-MS-014 | Document and rehearse regional promotion, including who decides and when a forced promotion is acceptable. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern says to decide this. No runbook exists and nothing is rehearsed. |
| SB-MS-015 | Configure Premium autoscale on CPU and memory with minimum, maximum and default units and headroom. | Not covered | Microsoft documents autoscale for Premium namespaces. The pattern still calls it unverified and no rules are designed. |
| SB-MS-016 | Where processing must survive consumer failures, use PeekLock, complete after success, renew locks for long work and keep processing idempotent. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Settle-after-processing and idempotency are advised. Lock renewal is not covered. |
| SB-MS-017 | Enable duplicate detection where producers may resend, with a stable message ID and a suitable window. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern says to decide it before creating an entity. Message ID and window are not covered. |
| SB-MS-018 | Scale out with concurrent receivers, and use sessions where related messages need order. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Sessions are advised. Concurrent receiver design is not covered. |
| SB-MS-019 | Set delivery count and time to live, dead-letter on expiry when needed, and manage the dead-letter queue. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Dead-lettering on expiry and an owner are advised. No values or retention policy. |
| SB-MS-020 | Alert on message counts, entity size, server errors, throttling, Premium CPU and memory, and application latency. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Alerts are listed with no thresholds. Application latency signals are not designed. |
| SB-MS-021 | Reuse long-lived client objects and configure retry policies. | Not covered | No client lifetime or retry guidance. |
| SB-MS-022 | Use separate namespaces for independent capacity and failure boundaries, defined as code and tested for recreation. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md), [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Alternatives and a rebuild test are described. No code exists. Templates do not restore messages. |
| SB-MS-080 | Lock production namespaces against accidental change (secure deployment page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Advised only. A CanNotDelete lock does not stop auto-delete on idle removing an entity. It does block deleting role assignments, and child resources inherit it, so lift it to remove either. By inference, not tested, a ReadOnly lock would block scaling, promotion and entity changes. |
| SB-MS-081 | Use AMQP and a current client library; SBMP and the old libraries are retired (performance page). | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md), [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Stated as an onboarding constraint. Nothing checks clients. |
| SB-MS-085 | With metadata Geo-Disaster Recovery, recreate role assignments, network configuration, identities, encryption and local authentication settings on the secondary (secure deployment page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern covers role assignments and the network path only. |
| SB-MS-088 | Set Azure Service Health alerts; Microsoft does not automatically notify you of a zone or region outage (reliability page). | Not covered | No Service Health alert is designed. |
| SB-MS-089 | For long-term retention, archive messages from the application to durable storage; there is no backup or restore (reliability page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern says to keep the authoritative copy in a data store. No archive is designed. |
| SB-MS-090 | Make sure both regions can carry the full load if one fails (reliability page). | Not covered | Secondary capacity is not sized. |
| SB-MS-091 | With private endpoints, configure networking in both the primary and secondary regions (reliability page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern describes it. No code or test. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SB-MS-023 | Apply the Service Bus security baseline. | Not covered | No control-by-control mapping. The baseline uses benchmark version 1.0 and points to the secure deployment page. |
| SB-MS-024 | Use Microsoft Entra ID, managed identities and least-privilege data roles, and review assignments regularly. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Roles are advised. Access reviews and group provisioning are not designed. |
| SB-MS-025 | Layer network controls with private endpoints or service endpoints and firewall rules, and turn off public access. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Private endpoint and public access off are the baseline. Service endpoints and IP rules apply only on the exception path, with public access enabled. No Terraform or check exists. |
| SB-MS-026 | Encrypt in transit with TLS 1.2 or higher and at rest, adding customer-managed keys where needed. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Minimum TLS and optional customer-managed keys are described. Nothing is checked. |
| SB-MS-027 | Remove unused entities, set retention and auto-delete deliberately, and disable features not needed such as forwarding. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern advises leaving auto-delete on idle off to avoid message loss. Unused entity cleanup and forwarding are not covered. |
| SB-MS-028 | Prefer identity connections; protect any connection strings in Key Vault and rotate keys. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Local authentication off is advised. Handling and rotation for an approved key exception are not designed. |
| SB-MS-029 | Monitor authentication failures and unusual activity, and send security events to a SIEM. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Failure and change alerts are advised. No SIEM integration or response procedure. |
| SB-MS-030 | Test security against the baseline, including unauthorised access, malformed messages and flooding, in deployment workflows. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Access, public path and load tests are listed. None is run or automated; malformed message tests are missing. |
| SB-MS-031 | Assign Data Sender, Data Receiver or Data Owner roles by least privilege. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Role assignments are not in code. |
| SB-MS-032 | Use private endpoints on Premium and disable public network access. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). No Terraform or policy check exists. |
| SB-MS-033 | Restrict access with IP firewall and virtual network rules. | Not covered | This repository's pattern uses private endpoints only. No rules are designed for an exception. |
| SB-MS-034 | Use customer-managed keys on Premium with a key rotation policy. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Optional, only for a documented obligation. Rotation is not designed. |
| SB-MS-035 | Require TLS 1.2 as a minimum and disable legacy authentication. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Nothing checks either setting. For checks: a namespace created with an API version earlier than 2022-01-01-preview gets minimum TLS 1.0. |
| SB-MS-036 | Keep connection strings and shared access keys in Key Vault and rotate them by pipeline. | Not covered | Not designed. Needed only where local authentication stays on. The security baseline says Service Bus has no native Key Vault secret store integration. |
| SB-MS-037 | Capture authentication, authorisation and administrative events with diagnostic settings, and connect them to Microsoft Sentinel. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Log collection is advised. Microsoft lists the category names; the pattern still calls them unverified. RuntimeAuditLogs is Premium only and has an export cost. Sentinel is not designed. |
| SB-MS-077 | Put the namespace in a network security perimeter when Geo-Replication is not used (secure deployment page). | Not covered | Not designed. |
| SB-MS-078 | Require Conditional Access for Service Bus administrators (secure deployment page). | Not covered | Identity policy is supplied by your organisation and is not described. |
| SB-MS-079 | Assign the built-in Azure Policy definitions for keys, Entra ID, private endpoints and logs (secure deployment page). | Not covered | No definition is assigned here. |
| SB-MS-082 | Scope role assignments to a queue, topic or subscription rather than the namespace when possible (secure deployment page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern advises the narrowest scope. Role assignments are not in code. |
| SB-MS-083 | Where shared access signatures are unavoidable, scope each policy to one queue or topic with only Send or Listen, and rotate keys (secure deployment page). | Not covered | Only the SB-STD-004 exception states the scope. No rotation is designed. |
| SB-MS-084 | Enable soft delete and purge protection on the vault holding a customer-managed key (secure deployment page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Listed as a dependency. Nothing checks it. |
| SB-MS-086 | Decide on trusted Microsoft services access, and always give those services a managed identity when it is on (private endpoint page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern asks for a recorded decision. Managed identity for trusted services is not stated there. |
| SB-MS-087 | On a public path, set at least one IP or virtual network rule with default action Deny (IP filtering page). | Not covered | Only the SB-STD-002 exception states it. No rules or check exist. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SB-MS-038 | Choose the tier from the features and capacity needed. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Tier choice table given. Prices are unverified. |
| SB-MS-039 | Forecast usage and model cost, including recovery testing. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md). Forecasting is recommended. No cost model. |
| SB-MS-040 | Review cost by namespace, set budget alerts and allocate shared costs. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md), [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Tags and allocation are advised. No budgets or alerts. |
| SB-MS-041 | Rightsize by cleaning dead letters, tuning retention, batching, compressing and scaling to demand. | Not covered | Only dead-letter ownership is covered; the rest is not designed. |
| SB-MS-042 | Use Azure Policy to restrict tiers, regions and Geo-Replication. | Not covered | No Service Bus policy definition exists here. |
| SB-MS-043 | Provision each environment with cost-appropriate defaults. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern limits Standard to development or test exceptions. No templates exist. |
| SB-MS-044 | Share namespaces where security and operations boundaries allow. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md). Shared and separate options are compared. |
| SB-MS-045 | Tag namespaces with cost centre, project and environment. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The repository keys differ and do not include project. |
| SB-MS-046 | Analyse volume to choose the tier and set budget alerts at 50, 75 and 90 per cent. | Not covered | No cost analysis or budget alerts. Thresholds are yours. |
| SB-MS-047 | Set retention and duplicate detection windows from real need. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Time to live is an input with no value. Window sizing is not covered. |
| SB-MS-048 | Batch messages to reduce billable operations. | Not covered | No batching guidance. |
| SB-MS-049 | Reduce payload size with compression and efficient formats. | Not covered | No payload guidance. |
| SB-MS-050 | Automate dead-letter cleanup, keeping enough history to troubleshoot. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). A named owner and removal period are advised. No automation. |
| SB-MS-051 | Keep the namespace in the same region as producers and consumers. | Not covered | Region is your input and co-location is not stated. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SB-MS-052 | Check the team has the messaging operations skills. | Not covered | No skills or training guidance. |
| SB-MS-053 | Deploy namespaces, entities, filters and access as code under version control. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Advised only; there is no Terraform module. |
| SB-MS-054 | Use safe deployment, such as blue-green namespaces and canary filter changes, with validation. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Plan review and a routing test are advised. Blue-green and canary are not designed. |
| SB-MS-055 | Automate dead-letter cleanup, scaling, access rotation and capacity monitoring. | Not covered | No automation exists. |
| SB-MS-056 | Collect metrics, logs and traces for the whole message flow. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Metrics and logs are covered. Distributed tracing is not. |
| SB-MS-057 | Write incident procedures, including promotion, ordering, duplicates and manual steps. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Decision points are listed. No runbook exists. |
| SB-MS-058 | Test messaging patterns, routing, filters and load, in the delivery pipeline. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Tests are listed. None is run or automated. |
| SB-MS-059 | Choose the client API, native SDK or JMS, to suit features and team skills. | You do it | [azure-service-bus-messaging-platform.md](../../architecture/reference-architectures/integration/azure-service-bus-messaging-platform.md). The architecture names the current .NET and Java libraries. JMS limits are not compared. |
| SB-MS-060 | Define namespaces and entities in parameterised ARM or Bicep templates. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). This repository uses Terraform and has no Service Bus module yet. |
| SB-MS-061 | Automate dead-letter cleanup and access rotation with Logic Apps or Functions. | Not covered | No automation exists. |
| SB-MS-062 | Build dashboards and alerts on Service Bus metrics and dependency health. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Alerts are listed. No dashboards or thresholds. |
| SB-MS-063 | Write and rehearse playbooks for promotion, reprocessing and dead-letter recovery. | Not covered | No playbook or runbook exists. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SB-MS-064 | Plan capacity from message volume and size, and load test. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Load testing is advised. No baseline. |
| SB-MS-065 | Plan scaling through partitions, messaging units and namespaces. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Partition and unit choices are described. Partition count cannot change later. |
| SB-MS-066 | Use batching, parallel receivers, filters and sessions to suit throughput and order. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Sessions are covered. Batching, parallel receivers and filter design are not. |
| SB-MS-067 | Monitor throughput, depth, latency and throttling to find bottlenecks. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Signals are listed. Latency and filter delay are not covered. |
| SB-MS-068 | Tune connection pooling, prefetch, batching, payloads and region placement. | Not covered | No client tuning guidance. |
| SB-MS-069 | Use Premium for production that needs predictable performance. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Premium is the recommended baseline. |
| SB-MS-070 | Enable Premium autoscale and run concurrent receivers. | Not covered | Not designed. |
| SB-MS-071 | Partition when one broker cannot meet throughput, and test the partition keys. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern advises not partitioning unless needed. Key design is not covered. |
| SB-MS-072 | Send and receive in batches and handle partial failures. | Not covered | No batching guidance. |
| SB-MS-073 | Track latency percentiles and alert on throttling and errors. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Throttling and error alerts are listed. Latency percentiles are not. |
| SB-MS-074 | Load test with Azure Load Testing, including scaling and throttling, and record limits. | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). Load testing is advised without a tool, scenarios or results. |
| SB-MS-075 | Set prefetch, pooling, batching and compression, and keep the namespace near applications. | Not covered | No client tuning guidance. |
| SB-MS-076 | Use express entities where reduced durability is acceptable. | Not covered | Not recommended here. The premium messaging page says Premium namespaces do not support express entities, so this guide row cannot apply to the Premium baseline. The guide links to EnableExpress in the Microsoft.ServiceBus.Messaging API, from a library retired on 30 September 2026. |
| SB-MS-092 | Add messaging units when CPU stays above 75 per cent or memory above 60 per cent (performance page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern quotes the memory threshold only. |
| SB-MS-093 | Plan AMQP connections against the namespace connection quota and reuse clients (performance page). | You do it | [servicebus-standard.md](../../architecture/patterns/integration/servicebus-standard.md). The pattern states the quota and a connection alert. Client reuse is not covered. |
