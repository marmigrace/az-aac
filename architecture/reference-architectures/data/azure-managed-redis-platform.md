---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Redis on Azure (Azure Managed Redis) platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain with
network, identity and management dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates.

Base new designs on [Azure Managed Redis](https://learn.microsoft.com/azure/redis/overview),
not Azure Cache for Redis, which is retiring
([retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq)):

| Azure Cache for Redis tier | Retired on | Instances disabled from |
| --- | --- | --- |
| Enterprise and Enterprise Flash | 31 March 2027 | 1 April 2027 |
| Basic, Standard and Premium | 30 September 2028 | 1 October 2028 |

Microsoft pages conflict for the Enterprise tiers:
[What's new](https://learn.microsoft.com/en-us/azure/azure-cache-for-redis/cache-whats-new)
says remaining Enterprise and Enterprise Flash caches are migrated to Azure
Managed Redis on 31 March 2027, not disabled. Plan to finish your own migration
well before that date.

Creation is also restricted from 1 April 2026: new Enterprise caches are
blocked, and new customers cannot create Basic, Standard or Premium caches
([retirement FAQ](https://learn.microsoft.com/en-us/azure/azure-cache-for-redis/retirement-faq)).

Existing caches need a migration plan. The platform recommends instance,
network, identity and protection configuration. Consumers own keys, expiry,
client behaviour and whether data can be rebuilt. Region, size, targets and
allocation are inputs the adopting organisation supplies.

## Topology, flows and decisions

**Diagram placeholder:** client, private endpoint, DNS, cache nodes, export
storage, optional second region and operator boundaries. No figure exists.
Clients connect to `<cachename>.<region>.redis.azure.net` on port 10000
([private link](https://learn.microsoft.com/azure/redis/private-link)). With
the OSS cluster policy, clients also connect to shard ports in the 85xx range
([architecture](https://learn.microsoft.com/azure/redis/architecture)).

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| RD-D1; S-REQ-001/004 | Choose Memory Optimized, Balanced, Compute Optimized or Flash Optimized from measured load. In-memory sizes over 350 GB and Flash A2000/A4500 are preview; about 20% of memory is reserved ([architecture](https://learn.microsoft.com/azure/redis/architecture)). Microsoft pages conflict on scaling down: the architecture page says it is not supported, while [scaling](https://learn.microsoft.com/en-us/azure/redis/how-to-scale) allows it for a limited set of SKUs, not for geo-replicated caches. Size as if you cannot scale down, and check `list-skus-for-scaling`. |
| RD-D2; S-REQ-001 | Test the client with the cluster policy. OSS gives the best throughput but needs cluster support and cannot use RediSearch; Enterprise uses one endpoint through a proxy; non-clustered is limited to 25 GB. Cross-slot commands can fail ([architecture](https://learn.microsoft.com/azure/redis/architecture)). Decide at creation: switching between OSS and Enterprise policies means deleting and recreating the cache, which loses its data unless you export it ([scaling](https://learn.microsoft.com/en-us/azure/redis/how-to-scale)). |
| RD-D3; S-REQ-002 | Use a private endpoint and set `publicNetworkAccess` to `Disabled` explicitly. The property arrived in API version 2025-07-01, and earlier API versions were due for deprecation in October 2026, so use a current API or module. Deleting all private endpoints returns the cache to public access, so control that change. Network security group and route rules apply to endpoint traffic only if subnet network policies are enabled ([private link](https://learn.microsoft.com/azure/redis/private-link)). |
| RD-D4; S-REQ-002 | Use Microsoft Entra authentication and disable access keys. Groups are not supported, clients must refresh tokens, users get full access by default and custom access policies are preview. Changing the key setting drops connections ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)). |
| RD-D5; S-REQ-003 | Use high availability for production; it cannot be turned off later and gives zone redundancy in regions with zones. Zone failover can lose seconds of data ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). |
| RD-D6; S-REQ-003 | Choose per workload between persistence and active geo-replication; they cannot be combined ([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)). **Data-loss warning:** adding an existing instance to an active geo-replication group clears its data and causes a short outage; export what you need first. Persistence needs high availability, is preview on Flash Optimized, and restores only the same cache and is not backup; export to storage for backups, with your own schedule. With geo-replication, the application owns regional failover and handles eventual consistency ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Balanced B0 and B1 and Flash Optimized do not support active geo-replication ([overview](https://learn.microsoft.com/en-us/azure/redis/overview)). |

RD-T1: leaked access key or public exposure (S-REQ-002, GR-001/002); security
owner tests denied access. RD-T2: cache loss overloading the source database or
losing data held only in Redis (S-REQ-003); consumer tests fallback. Formal
threat model and residual-risk acceptance absent.

## WAF and operations

Reliability: retry with backoff and test fallback and failover (RD-D5/6).
Security: private path and identity (RD-D3/4). Cost Optimization: size with
care because scale-down may be unavailable (RD-D1). Operational Excellence:
monitor memory, server load, connections and geo-replication health; runbooks
missing. Performance Efficiency: benchmark commands, key sizes and
connections (RD-D1/2).

To migrate, check cluster behaviour, host name, port and credentials, rehearse
data movement and agree rollback
([migration guidance](https://learn.microsoft.com/azure/redis/migrate/migrate-basic-standard-premium-overview),
unverified). Revoke clients and dispose of exports on offboarding.

## Deployment and open items

Terraform: Azure Verified Modules exist for
[Azure Managed Redis (`cache-redisenterprise`)](https://registry.terraform.io/modules/Azure/avm-res-cache-redisenterprise/azurerm/latest)
and [Azure Cache for Redis (`cache-redis`)](https://registry.terraform.io/modules/Azure/avm-res-cache-redis/azurerm/latest).
Use the second only to manage existing caches until migration. This repository
implements neither, and no guardrail coverage is established.

Microsoft Learn links above were opened and checked 2026-12-08 unless marked
unverified. Region, module support for specific features and other behaviour
are unverified. RD-OPEN-001: platform and consumers inventory existing caches
and plan migration. RD-OPEN-002: engineering establishes deployment and policy
coverage. Both open.
