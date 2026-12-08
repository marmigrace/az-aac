---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Database for MySQL flexible server platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain with
network, identity and management dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates.
Consider the service for workloads that need a managed MySQL Community Edition
engine ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)).
This is not a schema, application or migration design.

The platform recommends server provisioning, network, identity, protection and
version management. Consumers own schemas, queries, database grants and
recovery acceptance. Region, compute tier, size, service targets, retention and
allocation are inputs the adopting organisation supplies.

## Topology, flows and decisions

**Diagram placeholder:** clients, private path, DNS, primary and standby,
operator, backup and replica boundaries. No figure exists. Clients connect by
fully qualified domain name, not IP address, because failover can change the
address ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| MY-D1; S-REQ-001 | Build new servers on MySQL 8.4. Standard support for 5.7 ended 30 September 2026; for 8.0 it ends 31 January 2027. Later servers are enrolled in paid Extended Support ([version policy](https://learn.microsoft.com/azure/mysql/concepts-version-policy)). Do not run production on Innovation Release versions, which are preview, removed after 30 days and lack HA, replicas and automated backups. |
| MY-D2; S-REQ-002 | Choose the connectivity mode at creation; it cannot be changed between public access and virtual network integration. Public access mode supports private endpoints and can have public access disabled ([networking](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-networking)). Recommend private endpoint with public access disabled, or virtual network integration where its fixed subnet suits the design. |
| MY-D3; S-REQ-002 | Prefer Microsoft Entra authentication. The default is MySQL password authentication only, and adding Entra does not by itself turn passwords off: where all clients can use Entra, set the `aad_auth_only` server parameter to `ON`. Entra needs a user-assigned managed identity with Microsoft Graph permissions that a Privileged Role Administrator grants ([Entra authentication](https://learn.microsoft.com/azure/mysql/security/security-entra-authentication)). Keep TLS enforcement on; TLS 1.0 and 1.1 are denied ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)). |
| MY-D4; S-REQ-003 | For production, use General Purpose or Memory-Optimized compute; Burstable does not support HA. Zone-redundant HA can only be enabled at creation and depends on region support. The standby serves no reads. Storage autogrow is on by default with HA and cannot be disabled, so budget and alert for storage growth. Typical failover is 60–120 seconds and can take longer ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)). |
| MY-D5; S-REQ-003 | Set backup retention (1–35 days, default 7) and decide on geo-redundant backup, which has creation-time limits with zone-redundant HA. A restore creates a new server without HA. Geo-restore can lose up to an hour of data. **Data-loss warning:** deleting a server deletes its backups. The same article describes a five-day recovery path and also says the backups cannot be recovered. Assume they cannot, and put a management lock on production servers ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore)). |
| MY-D6; S-REQ-004 | Use read replicas (asynchronous, up to 10) for read scale, and test for stale reads ([overview](https://learn.microsoft.com/azure/mysql/flexible-server/overview)). Profile load before choosing size; replicas, HA and retention add cost. |

The backup article is inconsistent: its introduction describes locally
redundant storage, while its redundancy section also offers zone-redundant and
geo-redundant options. Verify the effective redundancy on
the deployed server. Long-term retention through Azure Backup is paused
preview ([backup and restore](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-backup-restore));
do not design on it.

MY-T1: exposed endpoint or over-privileged login (S-REQ-002, GR-001/002);
security and consumer owners test allowed and denied access. MY-T2: deleted or
corrupted data (S-REQ-003); data owner tests restore and application
reconnection. Formal threat model and residual-risk acceptance absent.

## WAF and operations

Reliability: test forced failover and restore (MY-D4/5). Avoid cascading
deletes with foreign keys on HA servers, because a MySQL defect can break
replication ([high availability](https://learn.microsoft.com/azure/mysql/flexible-server/concepts-high-availability)).
Security: review identities, grants and network paths (MY-D2/3). Cost
Optimization: avoid Extended Support charges and agree sizing (MY-D1/6).
Operational Excellence: schedule maintenance windows and monitor replication
lag, backups and capacity; runbooks missing. Performance Efficiency: benchmark
actual concurrency and IO (MY-D6).

Onboard with client, TLS and permission tests; plan engine upgrades with a
rehearsal and an on-demand backup; for migrations see
[Database Migration Service](azure-database-migration-service-platform.md).
Revoke access and apply authorised retention on offboarding.

## Deployment and open items

Terraform: an Azure Verified Module,
[avm-res-dbformysql-flexibleserver](https://registry.terraform.io/modules/Azure/avm-res-dbformysql-flexibleserver/azurerm/latest),
exists. This repository does not implement or test it, and no guardrail
coverage for MySQL is established.

Microsoft Learn links above were opened and checked 2026-12-08. Other
behaviour, limits and regional support are unverified. MY-OPEN-001: platform
and data owners agree targets and test recovery. MY-OPEN-002: engineering
establishes deployment and policy coverage. Both open.
