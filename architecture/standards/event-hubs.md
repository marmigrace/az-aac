---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Event Hubs standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Event Hubs, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| EH-STD-001 | Turn off public network access. Keep the network rules default action at Deny (repository defence in depth). | An approved GR-001 exception allows a public path, with at least one IP or network rule. A recorded exception also needs a skip of the repository policy check. | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | GR-001 | [Microsoft](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-ip-filtering) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EH-STD-002 | Connect clients through a private endpoint with private DNS. | An approved GR-001 exception allows a public path. | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/event-hubs/private-link-service) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EH-STD-003 | Turn off the trusted Microsoft services bypass (repository choice). | The namespace receives Azure Monitor diagnostic settings or another listed trusted service, approved as an exception. | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EH-STD-004 | Disable shared access signature (SAS) authentication so clients use Microsoft Entra ID. | An approved exception covers a client that cannot use Entra ID. | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | GR-002 | [Microsoft](https://learn.microsoft.com/en-us/azure/event-hubs/authenticate-shared-access-signature) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EH-STD-005 | Require TLS 1.2 or later on the namespace. | No exception | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | GR-002 | [Microsoft](https://learn.microsoft.com/en-us/azure/event-hubs/transport-layer-security-configure-minimum-version) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| EH-STD-006 | Send diagnostic logs to a monitored destination. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| EH-STD-007 | Tag the namespace and its private endpoint with non-blank cost_centre, owner, environment and data_classification (repository tag keys). | No exception | [event-hubs](../../infra/terraform/modules/integration/event-hubs) | GR-003 | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| EH-STD-008 | Use the Standard tier or higher. Basic does not support private endpoints. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/event-hubs/private-link-service) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EH-STD-009 | Put a CanNotDelete lock on the namespace. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| EH-STD-010 | Set alerts on throttling, consumer lag and authentication failures. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 7 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs).
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-event-hubs>.
Also used: <https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas>.
Also used: <https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-auto-inflate>.
Also used: <https://learn.microsoft.com/en-us/azure/event-hubs/dynamically-add-partitions>.
Also used: <https://learn.microsoft.com/en-us/azure/event-hubs/geo-replication>.
Also used: <https://learn.microsoft.com/en-us/azure/event-hubs/monitor-event-hubs-reference>.
Summaries are in our words; read the source before relying on a row.

73 recommendations: 7 in code, 41 for you to do, 25 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| EH-MS-001 | Review quotas and limits, including partitions, capacity units, message size, retention and consumer groups. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). The module checks capacity, partition and retention ranges for Standard and Premium only. Review the other limits on the quotas page; some template reference descriptions and the FAQ message size are out of step with it. |
| EH-MS-002 | Analyse failure modes such as an unavailable namespace or partition and exceeded throughput. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). No formal failure mode analysis exists. Partition unavailability has no runbook steps. |
| EH-MS-003 | Define service level objectives for ingestion availability, consumer latency and end-to-end delivery. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). No objectives are set; they are yours. The guide quotes SLA figures of 99.9% Standard and 99.99% Dedicated, while the reliability page says only that Premium and Dedicated are higher. The SLA document was not checked. |
| EH-MS-004 | Plan redundancy across zones, regions, partitions, producers, consumers and checkpoint storage. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Microsoft conflict. The guide limits zone redundancy to Premium and Dedicated; the reliability page says all tiers. The guide limits geo-replication to Dedicated; product pages say Premium and Dedicated. Redundant producers, consumers and checkpoint storage are not designed. |
| EH-MS-005 | Scale reliably with auto-inflate, remembering that partition counts cannot be reduced. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). Auto-inflate is Standard only, off by default in the module and capped there at 20 throughput units. Partitions can be increased only on Premium and Dedicated, and Standard counts are fixed at creation. Adding partitions changes key hashing and can put events out of order. |
| EH-MS-006 | Monitor ingestion, throughput use, consumer lag and namespace health. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). Signals are listed. No thresholds or alerts exist, lag has no platform metric and the module creates no diagnostic settings. |
| EH-MS-007 | Degrade gracefully, handling poison events, circuit breaking, receiver ownership, SDK errors and replay. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). The guide says there is no built-in dead-letter queue. Idempotency and retries are covered; poison events, circuit breakers and replay from Capture are not. |
| EH-MS-008 | Test partition availability, lag recovery, stress, chaos, failover and storage dependency failure. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Rehearsal and a consumer restart test are recommended; none has been run. Chaos and storage failure tests are not described. |
| EH-MS-009 | Set recovery targets and a disaster recovery pattern, with runbooks, metadata and offset backup, and tests. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Targets are yours and metadata and offset backup is not designed. The guide says geo-disaster recovery provides automated failover; this is wrong against the reliability page, which says Microsoft does not fail over automatically. |
| EH-MS-010 | Get zone redundancy by choosing a region that supports availability zones. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). Region is your input. Dedicated needs at least three capacity units. Microsoft pages disagree on which tiers qualify. |
| EH-MS-011 | Use geo-replication and monitor replication lag. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Not designed. Premium and Dedicated, not Dedicated only as the guide says. |
| EH-MS-012 | Pair namespaces for geo-disaster recovery and connect clients through the alias. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Not designed. It copies metadata only, and Microsoft pages conflict on failback. Microsoft Entra role assignments on entities in the primary namespace do not replicate. Assign them on the secondary before any failover. |
| EH-MS-013 | Use hashed partition keys, set the partition count at creation and watch for hot partitions. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). partition_count is a required input per event hub. Key design is not described. A later partition increase changes key hashing and can break ordering. |
| EH-MS-014 | Use auto-inflate with a maximum on Standard, and Premium for sustained high throughput. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). sku has no default. maximum_throughput_units turns on auto-inflate, defaults to null and is capped at 20, below the 40 throughput unit quota. |
| EH-MS-015 | Alert on consumer lag, throughput use, throttling, and connection and authentication failures. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). No alerts or action groups exist and thresholds are yours. No authentication failure metric was found. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| EH-MS-016 | Apply the Event Hubs security baseline. | Not covered | Not mapped. Microsoft says the baseline uses benchmark version 1.0 and may be outdated; it also conflicts with product pages on the default for public network access, which they say is enabled. |
| EH-MS-017 | Segment by identity, network, namespace and consumer group. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Shared and separate services are both candidates; none is selected. |
| EH-MS-018 | Use Microsoft Entra ID with least privilege, Conditional Access, just-in-time administration and managed identities. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). Entra data roles at the narrowest scope are recommended. Conditional Access and just-in-time administration are not discussed. |
| EH-MS-019 | Control network access with private or service endpoints, a network security perimeter, IP rules and network security groups. | In code | [main.tf](../../infra/terraform/modules/integration/event-hubs/main.tf), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). Partial. Public access off, default action Deny, a private endpoint and no trusted-services bypass by default; not deployed. Security groups are yours. A network security perimeter does not support geo-disaster recovery, and IP or network rules with no entries allow traffic even with Deny, so keep public access disabled. |
| EH-MS-020 | Protect data with customer-managed keys where needed, double encryption, TLS 1.2 or later, key rotation, Managed HSM and, on Dedicated, confidential computing. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). The module fixes TLS 1.2 and cannot select 1.3. The customer-managed key creation limit is described; the rest is not. The module has no customer-managed key or double encryption input. A built-in policy description limits keys to Dedicated clusters, while the product page says Premium and Dedicated. |
| EH-MS-021 | Turn off unneeded features, including auto-inflate, and remove unused consumer groups and event hubs. | Not covered | Hardening and clean-up are not described. |
| EH-MS-022 | Prefer managed identity; otherwise keep keys in Key Vault, separated, rotated and used through short-lived tokens. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). The pattern disables SAS and treats key use as an exception. The module adds a system-assigned identity to the namespace and grants it no roles; client identities are yours. Key storage and rotation are not designed. |
| EH-MS-023 | Log diagnostics, monitor failed authentication and use threat detection. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). A diagnostic setting is a runbook prerequisite and the module creates none. Threat detection is not designed; the security baseline reports no Event Hubs-specific Defender offering. |
| EH-MS-024 | Test role scopes, private connectivity, customer-managed keys and TLS enforcement, and run penetration tests. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). Access, identity and TLS tests are recommended and not run. Key and penetration tests are not described. |
| EH-MS-025 | Assign the Data Owner, Data Sender and Data Receiver roles at namespace, event hub or consumer group scope. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). The module creates no role assignments. Consumer group scope cannot be assigned in the portal. |
| EH-MS-026 | Use private endpoints with network security groups, a network security perimeter or IP rules. | In code | [main.tf](../../infra/terraform/modules/integration/event-hubs/main.tf), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). Partial. Creates the private endpoint and its DNS zone group; you supply the subnet, zone, zone links and security group rules. Not deployed. |
| EH-MS-027 | Authenticate with Microsoft Entra ID, disable SAS where managed identities work, and require Conditional Access and multifactor authentication for owners. | In code | [main.tf](../../infra/terraform/modules/integration/event-hubs/main.tf). Partial. Local (SAS) authentication is disabled. Identities and role assignments are yours. Diagnostic streaming into such a namespace is untested. Conditional Access and multifactor authentication are not discussed. |
| EH-MS-028 | Set minimum TLS 1.2 and query logs for violations. | In code | [main.tf](../../infra/terraform/modules/integration/event-hubs/main.tf), [README.md](../../infra/terraform/modules/integration/event-hubs/README.md). Partial. The Microsoft module fixes minimum TLS 1.2 with no input, so 1.3 cannot be selected; not checked in Azure. No log query is supplied. Microsoft pages disagree on whether TLS 1.0 and 1.1 are still supported. |
| EH-MS-029 | Use RSA 2048 customer-managed keys with a scoped Key Vault role and 90-day rotation, and set double encryption at creation. | Not covered | Key design is not supplied and the module cannot apply a customer-managed key. Keys need Premium or Dedicated and a new or empty namespace, and double encryption cannot be added later, so decide before creation. |
| EH-MS-030 | Apply private DNS zone policy, alert on Event Hubs resource writes and review Defender for Cloud weekly. | Not covered | No policy, activity log alert or review is designed. With geo-replication, Microsoft advises a DNS zone per region. |
| EH-MS-031 | Keep connection strings in Key Vault with 90-day expiry, and issue one-hour send or listen tokens per entity. | Not covered | The pattern disables SAS. Design this only for an approved exception. |
| EH-MS-032 | Send logs to Log Analytics and Sentinel and alert on repeated authentication failures. | Not covered | No Sentinel connection or alert exists. The guide's metric RequestsAuthenticationError is not in the monitoring reference; do not use it. |
| EH-MS-033 | Check policy compliance and scan infrastructure code in pipelines, and notify penetration testing. | Not covered | See the guardrail coverage register for repository checks. No pipeline step or penetration test notification is designed here, and no policy is assigned. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| EH-MS-034 | Model cost for capacity, retention, Capture, schema registry, cross-region traffic and recovery. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Some cost items are listed; no model or estimate exists. |
| EH-MS-035 | Monitor cost with tags, budgets and anomaly detection. | In code | [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). Partial. The module requires the four GR-003 tag values. Budgets and anomaly detection are not designed. |
| EH-MS-036 | Size capacity and auto-inflate maximums, tune partitions and load test. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Forecasting and load testing are recommended; no measurements exist. |
| EH-MS-037 | Use policy to limit capacity, tier and retention, with approvals and exemptions. | Not covered | No cost policy exists. |
| EH-MS-038 | Use cheaper development and test setups, such as lower tiers, short retention, scheduled shutdown and shared namespaces. | Not covered | Not discussed. Basic has no private endpoints, which conflicts with the private access baseline. |
| EH-MS-039 | Automate capacity and retention adjustment and act on Azure Advisor. | Not covered | No automation or Advisor review is described. A retention change also applies to existing events. |
| EH-MS-040 | Consolidate namespaces and Capture destinations and charge costs back. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Shared against separate services and cost allocation are discussed. Capture destinations are not. |
| EH-MS-041 | Set Cost Management budgets at 50, 75, 90 and 100% with weekly and monthly reports. | Not covered | Budgets are not designed; amounts are yours. |
| EH-MS-042 | Choose the tier and set an auto-inflate maximum. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Auto-inflate is Standard only and does not scale down. A move from Standard to Premium needs a new namespace. |
| EH-MS-043 | Keep retention to what is needed and Capture to cool or archive storage. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf). message_retention_days is a required input. The module does not configure Capture, and Capture storage tiers are not discussed. The guide's retention figures omit Premium's 90 days. |
| EH-MS-044 | Use policy to cap throughput units and allow only chosen tiers, with an exemption process. | Not covered | No cost policy exists. |
| EH-MS-045 | Automate shutdown of lower environments and tag environments. | Not covered | No shutdown automation is described. |
| EH-MS-046 | Act on Azure Advisor cost recommendations and adjust throughput units with Azure Functions. | Not covered | Not discussed. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| EH-MS-047 | Deploy safely, for example blue-green namespace changes and canary consumer groups. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Migration and rollback planning is recommended; blue-green and canary methods are not designed. |
| EH-MS-048 | Use infrastructure as code, keep namespace and event hub settings separate and detect drift. | In code | [main.tf](../../infra/terraform/modules/integration/event-hubs/main.tf), [main.tf](../../infra/terraform/examples/event-hubs/main.tf). Partial. A Terraform module and example root exist; neither has been deployed. Drift detection is not designed. |
| EH-MS-049 | Use delivery pipelines for infrastructure, applications and schemas. | Not covered | No pipeline is designed. |
| EH-MS-050 | Monitor with structured logs and correlation identifiers, and alert on lag and capacity. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). Signals are listed. Correlation identifiers and alerts are not designed. |
| EH-MS-051 | Write procedures for consumer groups, rebalancing, scaling, retention, partition incidents, lag, throttling and regional recovery. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). The untested runbook covers lag, throttling, scaling and recovery. Consumer group, rebalancing, retention and partition incident procedures are missing. |
| EH-MS-052 | Automate routine tasks and detect drift with Azure Policy. | Not covered | No automation or policy assignment exists. |
| EH-MS-053 | Test partitioning, batching, scaling, schema evolution, checkpoints and retries. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Only restart and compatibility testing are recommended. Batching and schema evolution are not described. |
| EH-MS-054 | Use parameterised Bicep or Terraform templates. | In code | [variables.tf](../../infra/terraform/modules/integration/event-hubs/variables.tf), [main.tf](../../infra/terraform/examples/event-hubs/main.tf). Partial. Parameterised Terraform exists; it has not been deployed. |
| EH-MS-055 | Use multi-stage pipelines with approval gates. | Not covered | No pipeline is designed. |
| EH-MS-056 | Build Azure Monitor dashboards, diagnostic logs and Application Insights tracing. | Not covered | No dashboard or tracing is designed. Runtime audit and application metrics logs need Premium or Dedicated. |
| EH-MS-057 | Keep runbooks as Azure Monitor workbooks. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). The runbook is a Markdown file, not a workbook. |
| EH-MS-058 | Automate key rotation and capacity changes, and use policy for diagnostics, retention and network settings. | Not covered | No automation or policy assignment exists. |
| EH-MS-059 | Run Azure Load Testing in pipelines. | Not covered | Load testing tooling is not designed. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| EH-MS-060 | Plan capacity from peak ingestion, producers, consumer throughput and retention, and load test. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Inputs are named; no sizing or load test exists. |
| EH-MS-061 | Choose the tier by need. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). The guide omits Premium's 100 partitions per event hub and 90-day retention; use the quotas page. |
| EH-MS-062 | Plan scaling, avoid sending to specific partitions and keep consumers stateless. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). Consumer scaling limits are covered; partition-targeted sends and stateless consumers are not. Auto-inflate is Standard only. |
| EH-MS-063 | Set performance baselines and alerts for lag, capacity use and partition skew. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). No baselines or alerts exist; thresholds are yours. |
| EH-MS-064 | Test burst, sustained and lagging load. | You do it | [azure-event-hubs-streaming-platform.md](../../architecture/reference-architectures/integration/azure-event-hubs-streaming-platform.md). Load testing is listed as missing; scenarios are not defined. |
| EH-MS-065 | Tune connections, batches, compression, retries and partition keys, and place regions near clients. | Not covered | Client tuning is left to consumers and not described. |
| EH-MS-066 | Set initial throughput units, auto-inflate with a maximum and act at 80 to 90% use. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). The runbook leaves thresholds to you. Auto-inflate is Standard only, not Standard and Premium. |
| EH-MS-067 | Scale Dedicated capacity units, with scaling support enabled. | Not covered | Dedicated needs a separate design. |
| EH-MS-068 | Use an event processor or Azure Functions, set prefetch and monitor lag per partition. | You do it | [event-hubs.md](../../architecture/runbooks/event-hubs.md). Lag per partition is covered for Premium and Dedicated. Processor choice and prefetch are not. |
| EH-MS-069 | Use diagnostic settings, workbooks, and lag and throughput alerts. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md), [event-hubs.md](../../architecture/runbooks/event-hubs.md). No workbooks or alerts exist. Diagnostic settings export no metric dimensions. |
| EH-MS-070 | Trace with Application Insights and correlation identifiers. | Not covered | Not discussed. |
| EH-MS-071 | Load test with failure conditions and record baselines. | Not covered | Not designed. |
| EH-MS-072 | Tune batching, prefetch and retries, pool connections and compress. | Not covered | Client tuning is not described. |
| EH-MS-073 | Give stream processing services their own consumer groups and tune checkpoint frequency. | You do it | [private-event-hubs.md](../../architecture/patterns/integration/private-event-hubs.md). Consumer groups are your input. Checkpoint frequency is not discussed. |
