# Evidence for the RS-02 to RS-04 resource standards

**Keep adoption on hold where a requirement conflicts with the service.**
A namespace lock cannot prevent idle deletion of a Service Bus entity.
PostgreSQL recovery after deletion is conditional.
Blob versioning cannot protect a hierarchical namespace.

This [issue #190](https://github.com/marmigrace/az-aac/issues/190) handover covers 11 standards at [main on 13 December 2026](https://github.com/marmigrace/az-aac/tree/0a283fa964071ecc3f9c1455868415dda63978a9).
The [original checkpoint](https://github.com/marmigrace/az-aac/blob/26e35f8c1ff42144172d45c82245e005b4fdab70/docs/architecture/resource-standards-preflight-rs02-rs04.md) predated the seven facts files added in [PR #207](https://github.com/marmigrace/az-aac/pull/207).
All 11 now have a facts file that names the correct standard.
The [foundation pilot](resource-standards-delivery/rs-01/checkpoint.md) and its acceptance decisions remain open.

## What changed since the first check

The 169 active requirement identifiers and five aliases match the original checkpoint.
Nine standards still need migration to version 2. Log Analytics and Azure Monitor already use version 2.
The final column links to each facts file and counts its claim records.
Those counts measure what reviewers can check. They do not measure verified requirements.

| Batch | Standard | Version | Active requirements | Claim records |
| --- | --- | ---: | ---: | ---: |
| RS-02 | [Log Analytics](../../architecture/standards/log-analytics.yaml) | 2 | 28 | [27](../../sources/claims/log-analytics.yaml) |
| RS-02 | [Azure Monitor](../../architecture/standards/azure-monitor.yaml) | 2 | 23 | [14](../../sources/claims/azure-monitor.yaml) |
| RS-02 | [Container Registry](../../architecture/standards/container-registry.yaml) | 1 | 26 | [22](../../sources/claims/container-registry.yaml) |
| RS-02 | [Azure Kubernetes Service (AKS)](../../architecture/standards/aks.yaml) | 1 | 11 | [12](../../sources/claims/aks.yaml) |
| RS-03 | [Event Hubs](../../architecture/standards/event-hubs.yaml) | 1 | 11 | [16](../../sources/claims/event-hubs.yaml) |
| RS-03 | [Service Bus](../../architecture/standards/service-bus.yaml) | 1 | 12 | [25](../../sources/claims/service-bus.yaml) |
| RS-03 | [API Management](../../architecture/standards/api-management.yaml) | 1 | 12 | [62](../../sources/claims/api-management.yaml) |
| RS-03 | [Container Apps](../../architecture/standards/container-apps.yaml) | 1 | 12 | [50](../../sources/claims/container-apps.yaml) |
| RS-04 | [PostgreSQL](../../architecture/standards/postgresql.yaml) | 1 | 11 | [13](../../sources/claims/postgresql.yaml) |
| RS-04 | [Azure SQL](../../architecture/standards/azure-sql.yaml) | 1 | 12 | [59](../../sources/claims/azure-sql.yaml) |
| RS-04 | [Blob Storage](../../architecture/standards/blob-storage.yaml) | 1 | 11 | [7](../../sources/claims/blob-storage.yaml) |
| Total | 11 standards | | 169 | 307 |

Keep the Container Registry aliases `ACR-REQ-002`, `ACR-REQ-004`, `ACR-REQ-008`, `ACR-REQ-009` and `ACR-REQ-020` with their replacements.
The registry total includes nine mandatory rows and 17 additional requirements. Never reissue an alias.

## Source records to reconcile

The 307 records cite 149 distinct page addresses after the repository checker removes locale, query and fragment differences.
Four of the 18 pages used in this review have no matching address in these 11 facts files.

- The [source register](../../sources/registry.yaml) lists three candidates. They cover AKS registry integration (RS02-04), system pools (RS02-06) and PostgreSQL deleted-server recovery (RS04-02).
- The Event Hubs TLS enforcement page (RS03-01) has no entry. The similarly named Service Bus page applies to another service.

Before adopting those claims, check each passage against the applicable product version and link the corresponding facts record.
Only a person can approve a source.

## What the recorded Azure tests establish

These results describe the recorded runs only. This review did not access Azure.
Keep [issue #156](https://github.com/marmigrace/az-aac/issues/156) open for the three outstanding diagnostic tests.

| Evidence | Recorded outcome | Limit for the reviewer |
| --- | --- | --- |
| [Log Analytics, 11 December](../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md) | Passed. The test detected and corrected shared-key authentication drift under LAW-STD-003. It read back the 1 GB daily cap and tested the delete lock. | The run sent no data and tested neither cap alerts nor a private scope. It did not establish human plan review under LAW-STD-021. |
| [Key Vault, 11 December](../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md) | The second attempt found 14 `AZKVAuditLogs` rows using the signed-in owner. | Partial evidence for AZMON-STD-006. Test identity permissions remain unproved. |
| [AKS, 12 December](../../infra/tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md) | Passed for the administrator audit category with 908 `AKSAuditAdmin` rows. | Partial evidence for AKS-STD-006 and AZMON-STD-006. No result for the other required categories. |
| [Container Registry, 12 December](../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md) | Blocked. Network rules refused the requests. No `ContainerRegistryLoginEvents` row arrived in 905 seconds. | To test ACR-STD-006, use an authorised private client and a traceable sign-in. This result cannot isolate a diagnostic setting fault. |
| [Event Hubs, 12 December](../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md) | Blocked before an Azure run. The Standard kit lacked the required tier and a client to send and receive events. | No runtime audit result for EH-STD-006. Changing category would test a different path. |
| [PostgreSQL, 12 December](../../infra/tests/azure/postgresql-flexible-server/evidence-2026-12-12-diagnostics.md) | Failed. Only one of three attempts reached the query. It found no `PGSQLServerLogs` row in 923 seconds. | PG-STD-006 requires server and audit logs. Confirm both streams independently. |

## Targeted findings for the next review

The findings retain the original identifiers and proposed severity.
Each review is **partial**. Reviewers checked 18 Microsoft Learn pages against selected requirements and repository evidence.
Checking the document links did not verify the wording or applicability of all 307 claims.
The last column proposes work for [issue #191](https://github.com/marmigrace/az-aac/issues/191). It grants no exceptions.

### RS-02 monitoring and containers

| Finding | Evidence and conflict | Verification or migration action |
| --- | --- | --- |
| RS02-01 High | LAW-STD-011 requires an alert. LAW-STD-023 covers [daily cap behaviour](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap). The cap can interrupt Analytics and Basic logs. Auxiliary tables are exempt. | Test the cap alert and independent detection of missing events. Do not promise a spending ceiling. |
| RS02-02 High | LAW-STD-028 still leaves a documented limit unresolved. Log Analytics ingestion uses [resource-specific endpoints](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/private-link-design) outside the private link scope access modes. | Align its verification text with LAW-STD-006. Test allowed and blocked destinations, outbound filtering and public ingestion. Check queries and shared name resolution separately under LAW-STD-007 to LAW-STD-009. |
| RS02-03 High | AZMON-STD-001 leaves the [trusted-services firewall bypass](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) unresolved. Storage and Event Hubs destinations need it with virtual network rules. Regional sources need those destinations in the same region. | Check GR-001 before permitting the route. Test AZMON-STD-006, AZMON-STD-007 and AZMON-STD-011 for category delivery, destination tables and missing signals. The current module targets Log Analytics. |
| RS02-04 High | ACR-REQ-014 concerns [registry permissions](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-built-in-roles-overview). For attribute-based access control, [AKS integration](https://learn.microsoft.com/en-us/azure/aks/cluster-container-registry-integration) requires Container Registry Repository Reader on the kubelet identity. AKS does not support `--attach-acr` in that mode. | Separate image pulls from pod identity under AKS-STD-010. Test a permitted pull, repository restrictions and denied runtime push. Check catalogue listing and import separately. |
| RS02-05 High | The [Defender for Cloud command-line tool](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-cli-overview) supports image scans. No release-blocking result establishes ACR-STD-009 here. | Trace the approved digest through ACR-REQ-005, ACR-REQ-015 and ACR-REQ-016. Test refusal above the severity threshold, on missing scans and on digest mismatch. Keep the non-production exception subject to security owner acceptance. |
| RS02-06 Medium | AKS-STD-004 requires three system and two user nodes by default. Microsoft [requires two system nodes and recommends three](https://learn.microsoft.com/en-us/azure/aks/use-system-pools) for production with one system pool. User pools can start at zero. | Preserve the stricter repository choice and the AKS Automatic and region exceptions. Test node counts, pool isolation and zone placement separately. |
| RS02-07 High | The AKS evidence above covers only `kube-audit-admin`. | Keep the other AKS-STD-006 requirements. Verify arrival of `kube-apiserver` and `guard` for the intended cluster and workspace. |

### RS-03 messaging, gateways and applications

| Finding | Evidence and conflict | Verification or migration action |
| --- | --- | --- |
| RS03-01 Medium | EH-STD-005 requires Transport Layer Security (TLS) 1.2 or later. The [configuration guide](https://learn.microsoft.com/en-us/azure/event-hubs/transport-layer-security-configure-minimum-version) supports this. The [enforcement page](https://learn.microsoft.com/en-us/azure/event-hubs/transport-layer-security-enforce-minimum-version) retains older compatibility wording alongside the 20 October 2025 retirement notice. | Retain the minimum. Check the namespace setting and actual client operations. An endpoint scan alone cannot establish acceptance of older protocols. |
| RS03-02 High | [Event Hubs monitoring](https://learn.microsoft.com/en-us/azure/event-hubs/monitor-event-hubs-reference) distinguishes Kafka commits from Advanced Message Queuing Protocol (AMQP) deliveries. Application metrics logs and runtime audit logs require Premium or Dedicated. | For EH-STD-006 and EH-STD-010, separate throttling, lag and missing data. Kafka reporting depends on recent commits across the partition. AMQP delivery can stop without a checkpoint change. Check expected activity before interpreting silence. |
| RS03-03 High | The [namespace deletion lock](https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-expiration) in SB-STD-010 cannot prevent automatic idle deletion. The [mock test](../../infra/terraform/modules/integration/service-bus/tests/baseline.tftest.hcl) checks the configuration only. | Read back SB-STD-012 for queues, topics and subscriptions. Limit the exception to intentionally temporary entities with accepted message loss. |
| RS03-04 High | A [private endpoint](https://learn.microsoft.com/en-us/azure/api-management/virtual-network-concepts) covers inbound managed gateway access. The [module test](../../infra/terraform/modules/integration/api-management/tests/baseline.tftest.hcl) covers internal mode on the Developer tier. | For APIM-STD-002, test gateway ingress and backend access separately. Verify the tier, name resolution, public access, management and portal exposure before choosing a network mode. |
| RS03-05 High | [Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull) checks the image on each start. Managed identity pulls require registry acceptance of Azure Resource Manager audience tokens. | For CONTAINERAPPS-STD-005, reconcile the registry settings with other consumers. Extend the [mock digest check](../../infra/terraform/modules/containers/container-apps/tests/baseline.tftest.hcl) with authorised start, restart and refused access tests. |

### RS-04 data and recovery

| Finding | Evidence and conflict | Verification or migration action |
| --- | --- | --- |
| RS04-01 High | PG-STD-010 needs distinct [recovery paths](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore). Same-region recovery creates a new server at an available restore point. Geo-restore uses the latest data available in the paired region. | Decide on geographic backup at creation. Rehearse reconnecting clients and restoring network access, parameters, roles, availability and alerts. Measure lost data and elapsed recovery time. |
| RS04-02 High | The backup overview warns that deletion removes backups. The [deleted-server procedure](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/how-to-restore-deleted-server) describes conditional recovery within five days in the original subscription and location, only while a backup remains. | Treat deletion as destructive. Keep PG-STD-007 and require independent recovery evidence. Assess optional preview backup immutability separately. Once enabled, it cannot be disabled. |
| RS04-03 High | [SQL Database](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-settings) cannot revert to the implicit TLS default after an explicit minimum is set. [Managed Instance](https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/minimal-tls-version-configure) enforces TLS 1.2 or later. | Split SQL-STD-001 and SQL-STD-004 verification by service. The [SQL Database test](../../infra/terraform/modules/data/azure-sql/tests/baseline.tftest.hcl) checks a setting. Verify private connectivity and real driver logins for each service. |
| RS04-04 High | BLOB-STD-010 requires [versioning](https://learn.microsoft.com/en-us/azure/storage/blobs/versioning-overview). Hierarchical namespace accounts and blobs uploaded through Data Lake APIs are excluded. | Keep the [ADLS-STD-009 adoption hold](../../architecture/standards/data-lake-storage.yaml) until an authorised decision and a successful overwrite recovery test. Verify permissions, container recovery and account protection separately under BLOB-STD-005 and BLOB-STD-006. |

## Hand over to the standards owners

1. Finish the [RS-01 pilot](https://github.com/marmigrace/az-aac/issues/194) and verify the project workflow with registration disabled. The preparation and activation changes merged in [#189](https://github.com/marmigrace/az-aac/pull/189) and [#193](https://github.com/marmigrace/az-aac/pull/193).
2. Compare every existing outcome, exception and alias with the proposed wording. Record each change in meaning for owner review.
3. Obtain separate source, domain, security and implementation reviews for each resource. Review all claims and implementation evidence before advancing any dates or accepting a migration.
4. Reconcile [outstanding catalogue decisions](resource-standards-delivery/rs-20/readiness.md) before registration. This checkpoint changes no requirements, source dates, approvals or live resources.
