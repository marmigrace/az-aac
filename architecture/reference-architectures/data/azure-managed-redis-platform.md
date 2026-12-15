---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-01-15
---

# Redis on Azure (Azure Managed Redis) platform reference architecture

This design describes how a platform team could offer Azure Managed Redis, an
in-memory data store, to application teams. It is guidance only. A candidate
pattern, Terraform module, example and mock plan tests exist, but nothing is
approved or tested in Azure.

- **Use it** for a new Redis need, or to move off Azure Cache for Redis.
- **Decide first** the tier and size, cluster policy, recovery option and
  tenancy. Some choices cannot be changed later
  ([read the warnings](#data-loss-irreversible-choices-and-replacement)).
- **Then** follow the [first deployment](#first-deployment) steps.
- **If you run Enterprise or Enterprise Flash caches**, start with the next
  section.

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Data, with dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | 2026-12-12. Checked client paths, migration constraints and recovery evidence. No live service test. |

## Urgent: Enterprise tier retirement

Azure Cache for Redis Enterprise and Enterprise Flash retire on 31 March 2027
([retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq)).

1. Inventory Enterprise and Enterprise Flash caches now.
2. Name an owner for each cache.
3. Set a latest start date and a cutover date before 31 March 2027. The adopting
   organisation supplies the owner, both dates and an escalation contact.
4. Follow the
   [Enterprise migration steps](#enterprise-and-enterprise-flash) (RD-OPEN-006).

## Business need and platform outcome

A shared in-memory data capability is recommended for workload teams. Azure
Managed Redis provides an in-memory data store based on Redis Enterprise
software ([overview](https://learn.microsoft.com/azure/redis/overview)). "Shared" means a common platform
offering, not one instance for all consumers (RD-D7). No business case,
baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use this design for new Redis needs, and as the target for existing Azure Cache
for Redis instances. It is not any of these:

- a workload cache design or a key model
- a system of record
- a completed migration plan

Consumers own keys, expiry, client behaviour and whether data can be rebuilt.
This design assumes enterprise identity, connectivity, DNS (Domain Name System),
governance and monitoring can be provided. Their readiness is unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
lifecycle activities, control gaps and gates. It was written for the analytics
and storage guides. Reusing it here is a design recommendation. No selection
request or selection guide for Redis is evidenced. This design records its own
source check status independently of the shared baseline.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications use Redis clients over an encrypted, private path. Client libraries and versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Tier, size, cluster policy, high availability, persistence and geo-replication are candidates. The adopting organisation supplies region, identity, network, classification, load and recovery needs. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, latency and cost allocation targets are unverified. So are the recovery point objective (RPO, how much recent data can be lost) and recovery time objective (RTO, how long recovery can take). | Service and business owners to agree. |
| Responsibilities | Platform recommends instance, network, identity and protection configuration. Consumers own data and client behaviour. Enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs, not signed requirements. Decisions
RD-D1–D7 are local recommendations, not ADRs (architecture decision records).

| Requirement | Need | Response in this design | Acceptance and validation |
| --- | --- | --- | --- |
| S-REQ-001 | Consumers, interface, variants and boundary. | RD-D1, RD-D2, RD-D7: tier, size, client interface and tenancy. | Client and cluster behaviour tests not run. Platform and consumer. |
| S-REQ-002 | Access, network, encryption and trust flows. | RD-D3, RD-D4, RD-D7: network, identity, encryption and separation. RD-T1, RD-T5. | Allowed and denied access, DNS and TLS (Transport Layer Security) tests not run. Security and network. |
| S-REQ-003 | Failure, protection and recovery. | RD-D5, RD-D6: availability and recovery. RD-T2, RD-T3. | RPO, RTO, failover and restore tests unverified. Service and data owners. |
| S-REQ-004 | Capacity, performance and cost attribution. | RD-D1, RD-D7: capacity, performance and cost. | Load profile and benchmark absent. Platform and finance. |
| S-REQ-005 | Operations, change and consumer lifecycle. | Operating model. | Runbooks, alerts and support unverified. Operations. |
| S-REQ-006 | Pattern, implementation and controls before promotion. | Deployment and guardrails. | Candidate pattern, module, example and mock tests exist. The example has a direct Azure apply, re-plan and destroy dated 2026-12-15. No automated policy controls. Engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **Cluster policy.** Switching between the OSS and Enterprise cluster policies
  means deleting and recreating the cache
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). Assume the data is lost unless exported
  first. Review every Terraform plan for replacement.
- **Modules.** Redis modules, such as search, can only be added when the
  database is created
  ([database template](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise/databases)).
- **Geo-replication join.** Adding an existing instance to an active
  geo-replication group clears its data and causes a short outage
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- **Geo-replication is not a backup.** Do not treat a second region as
  protection against deletion, flush or corruption. Writes reach the other
  members, and the group flush operation removes all data from every linked
  cache
  ([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)). Exports
  are the recovery path.
- **Force-unlink.** Force-unlink removes an unavailable instance from its group.
  After the region recovers, you must delete that cache and recreate it to add
  it back
  ([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)).
- **Persistence is not a backup.** Persisted files cannot be restored to another
  instance and do not protect against corruption or accidental deletion
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- **Import.** An import deletes any existing data in the cache. Clients cannot
  access the cache while it runs
  ([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)). Export the target
  first and restrict who can import.
- **Enterprise migration tooling.** It cannot be paused, cancelled or rolled
  back once it begins
  ([migration options](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-options)). Data
  sync is only best effort and can be turned off
  ([tooled migration](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-with-tooling)).
- **Deletion.** Treat deletion of an instance as permanent. Put a delete lock on
  production instances and keep exports outside the cache. This is a design
  recommendation. Recovery of a deleted instance is unverified.
- **High availability.** The
  [reliability guide](https://learn.microsoft.com/azure/reliability/reliability-managed-redis) and the
  [architecture page](https://learn.microsoft.com/azure/redis/architecture) say it cannot be reversed on an
  existing instance. The [overview](https://learn.microsoft.com/azure/redis/overview) says it can be disabled,
  with data loss and downtime. Plan as if it cannot be reversed.
- **Scaling.** You cannot scale between the in-memory tiers and Flash Optimized.
  Geo-replicated caches cannot scale down, and scaling geo-replicated caches is
  in preview ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). For other caches Microsoft
  pages conflict. The [architecture page](https://learn.microsoft.com/azure/redis/architecture) says scaling
  down is not supported. The [scaling page](https://learn.microsoft.com/azure/redis/how-to-scale) allows it to
  certain SKUs (size options). Size as if you cannot scale down.
- **Disruptive changes.**
  - Changing the access key authentication setting ends all client connections
    that use access keys or Microsoft Entra ID
    ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
  - On a geo-replicated cache, disabling access keys needs the cache unlinked,
    changed and relinked
    ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)). Relinking an
    existing instance clears its data
    ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Disable access
    keys before a cache joins a geo-replication group.
  - Switching between Microsoft-managed and customer-managed keys disrupts the
    service, and Microsoft says not to do it in production
    ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)).
- **Public access can return.** Deleting all private endpoints makes the cache
  default to public network access
  ([private link](https://learn.microsoft.com/azure/redis/private-link)). Whether an explicit
  `publicNetworkAccess` value of `Disabled` survives this is unverified. Assume
  the cache can become public (RD-OPEN-008).

### Azure Cache for Redis retirement

Base new designs on Azure Managed Redis. Existing Azure Cache for Redis
instances need a migration plan.

| Azure Cache for Redis tier | Retirement | Source |
| --- | --- | --- |
| Enterprise and Enterprise Flash | Retire on 31 March 2027. The FAQ says instances are disabled from 1 April 2027. | [Retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq) |
| Basic, Standard and Premium | Retire on 30 September 2028. Remaining instances are disabled from 1 October 2028. | [Retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq) |

Microsoft pages conflict for the Enterprise tiers.
[What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new) says remaining Enterprise
and Enterprise Flash caches are migrated to Azure Managed Redis. Do not rely on
either outcome. Finish your own migration before your cutover date.

Creating new Enterprise or Enterprise Flash caches is blocked from 1 April 2026.
In Azure public cloud, new customers are also blocked from creating Basic,
Standard and Premium caches. Existing customers can continue until retirement
([What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)).

## Platform architecture

### Topology and flows

This example separates private application traffic from the optional
export path. Dashed arrows show the export and copy steps. The platform
must obtain the storage exception before enabling either step. Version 0.4,
12 December 2026. [Editable source](../../diagrams/managed-redis-platform-logical.mmd).

```mermaid
flowchart TB
  subgraph network["Application virtual network"]
    app["Redis client"]
    pe["Private endpoint"]
    app -->|"TLS and token"| pe
  end
  app -->|"Request and refresh token"| entra["Microsoft Entra ID"]
  pe -->|"Private Link"| cache["Azure Managed Redis"]
  cache -.->|"Export RDB"| stage["Staging storage under exception"]
  stage -.->|"Verify and copy"| safe["Protected backup account"]
```

The client obtains a token and presents it to Redis over TLS. The platform
schedules exports and copies them to a separately protected account.
[Export requirements](#export-requirements) cover storage access and retention.
Management traffic, customer-managed keys and geo-replication are separate
design decisions. The diagram shows no deployed instance.

Clients connect to `<cachename>.<region>.redis.azure.net` on port 10000
([private link](https://learn.microsoft.com/azure/redis/private-link)). Connections to individual nodes use
ports in the 85xx range ([architecture](https://learn.microsoft.com/azure/redis/architecture)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Instance and database | In-memory data store, S-REQ-001, 003, 004. | `Microsoft.Cache/redisEnterprise` needs a `databases` child resource ([template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise)). | Platform |
| Identity | S-REQ-002. | New caches use Microsoft Entra ID authentication by default ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)). | Identity, security and platform |
| Network and DNS | S-REQ-002. | Microsoft recommends a private endpoint for network protection ([private link](https://learn.microsoft.com/azure/redis/private-link)). GR-001 and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Encryption keys | S-REQ-002. | Disks use Microsoft-managed keys by default ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)). | Security and platform |
| Export scheduler | S-REQ-003. | A named component the platform builds and monitors (RD-D6). | Platform |
| Export storage | S-REQ-003. | Separately permissioned storage. The account that receives exports cannot use a firewall or private link (RD-D6). | Data owner and platform |
| Monitoring | S-REQ-005. | Metrics, connection logs and Activity Log to an agreed destination. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and instance boundaries unverified. |
| Identity | Identity team provides identities. Platform grants data access. | Access model, review and emergency access unverified. |
| Networking | Network team provides subnet, routing and the private DNS zone `privatelink.redis.azure.net` ([DNS zone values](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)). Platform configures the endpoint. | End-to-end resolution, including with central DNS, is unverified. |
| Governance | Governance sets policy and exceptions. Consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### First deployment

The [Managed Redis pattern](../../patterns/data/redis-managed.md), [module](../../../infra/terraform/modules/data/managed-redis/README.md) and [example](../../../infra/terraform/examples/managed-redis/README.md) provide a scoped disposable-cache profile.
These wider design steps remain recommendations and have not been run in Azure.

Before you create anything, decide:

- tier, size and headroom (RD-D1)
- cluster policy and modules (RD-D2), which you cannot freely change later
- network and DNS owner (RD-D3)
- identities, and whether a customer-managed key is needed (RD-D4)
- high availability (RD-D5)
- persistence, geo-replication or neither (RD-D6)
- tenancy (RD-D7), region and tags (organisation inputs)

Then:

1. Create the instance and its database with high availability. Set
   `publicNetworkAccess` to `Disabled`, `clientProtocol` to `Encrypted` and
   `accessKeysAuthentication` to `Disabled`. Join any geo-replication group at
   creation. Check: read the settings back from Azure.
2. Create the private endpoint, DNS zone, virtual network link and DNS zone
   group (RD-D3). Check: `nslookup <hostname>` from the client network returns
   the private IP address.
3. Grant each application identity data access (RD-D4). Check: the connection
   test in RD-D4 succeeds.
4. Turn on connection logs and alerts, and add the delete lock. Check: a test
   connection appears in the logs and a test alert arrives.
5. Where recovery needs it, set up persistence or exports (RD-D6). Check for
   exports: restore a test export into another instance. Persisted files cannot
   be tested this way.
6. Run the denied-access tests. Check: a non-TLS connection, an unapproved
   network and an unapproved identity all fail.

### RD-D1: tier and size (S-REQ-001, 004)

Choose from measured memory, throughput and connection needs.

- Four tiers have different performance and price
  ([overview](https://learn.microsoft.com/azure/redis/overview)): Memory Optimized, Balanced, Compute Optimized
  and Flash Optimized ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)).
- In-memory sizes over 350 GB, and Flash Optimized A2000 and A4500, are in
  preview ([overview](https://learn.microsoft.com/azure/redis/overview)). Do not use preview sizes for
  production without an approved exception.
- Flash Optimized does not support active geo-replication, the non-clustered
  policy or search ([overview](https://learn.microsoft.com/azure/redis/overview)). Its persistence support is
  in preview ([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)).
- About 20% of memory is reserved for non-cache operations
  ([architecture](https://learn.microsoft.com/azure/redis/architecture)). Size for usable memory.
- Each SKU has a maximum number of client connections
  ([overview](https://learn.microsoft.com/azure/redis/overview)).
- Eviction means removing keys to free memory. With the default `volatile-lru`
  eviction policy, nothing is evicted if no key has a time to live
  ([memory management](https://learn.microsoft.com/azure/redis/best-practices-memory-management)). Require
  consumers to set expiry or agree another policy.
- Scale before the cache is heavily loaded. Scaling under load can cause
  timeouts and can fail. Regional capacity can limit target SKUs, and the
  instance IP address can change ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). Do not
  configure clients or firewalls by IP address.
- Scaling a geo-replicated cache is in preview
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). Size each geo-replicated cache with agreed
  headroom for its whole life. If it runs short, either approve a preview
  exception to scale up, or build a larger replacement group and cut over. The
  replacement procedure is not designed or tested (RD-OPEN-009).
- Tier, SKU and availability setting are the main cost drivers
  ([service guide](https://learn.microsoft.com/azure/well-architected/service-guides/azure-managed-redis)). A
  reservation gives a billing discount but does not reserve capacity
  ([capacity troubleshooting](https://learn.microsoft.com/azure/redis/troubleshoot-insufficient-capacity)).
- Also estimate these costs, whose prices are unverified:
  - geo-replicas and any cross-region data transfer
  - export storage and scheduler
  - log ingestion and retention
  - private endpoints
  - dual running during migration
  - non-production instances

### RD-D2: cluster policy and client (S-REQ-001)

Decide before creation and test the actual client library and commands. The
cluster policy sets how clients connect to the shards, which are the parts the
data is split into. The **Enterprise cluster policy is not the Enterprise
tier** that is retiring.

Recommended default: the OSS policy, which is also the template default
([database template](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise/databases)).
Choose another only for the reasons below.

| Policy | What it is and what the client needs | Limits ([architecture](https://learn.microsoft.com/azure/redis/architecture)) | Pick it when |
| --- | --- | --- | --- |
| OSS (`OSSCluster`) | Clients connect directly to shards. The client library must support the Redis Cluster API. Generally the lowest latency and best throughput. | RediSearch cannot be used. All keys in a multi-key command must map to the same hash slot. | Clients support clustering and search is not needed. |
| Enterprise (`EnterpriseCluster`) | One endpoint. A proxy routes requests, so the client needs no cluster support. | The proxy node can limit compute or network throughput. Only `DEL`, `MSET`, `MGET`, `EXISTS`, `UNLINK` and `TOUCH` work across slots. | You need search, or the client cannot use the Cluster API. |
| Non-clustered (`NoCluster`) | Data is not split into shards. | Applies only to caches of 25 GB or less. Less performant. You must change the policy before scaling up, and cannot change it with geo-replication on. | The application can use neither of the other two, and growth will stay under 25 GB. |

Multi-key commands can fail with `CROSSSLOT` errors. Active geo-replication
restricts them further: `DEL`, `MSET` and `UNLINK` need keys in the same slot
([architecture](https://learn.microsoft.com/azure/redis/architecture)). Test key design against the chosen
policy.

### RD-D3: network (S-REQ-002)

- Use a private endpoint and set `publicNetworkAccess` to `Disabled` explicitly
  (GR-001).
- Use API version 2025-07-01 or later. Microsoft said earlier versions would be
  deprecated in October 2026 when this property arrived
  ([private link](https://learn.microsoft.com/azure/redis/private-link)). Check the version that the chosen
  module or provider uses.
- Alert on and restrict private endpoint deletion.
- Use the private DNS zone `privatelink.redis.azure.net`
  ([DNS zone values](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)). The
  [private link page](https://learn.microsoft.com/azure/redis/private-link) writes it as
  `*.privatelink.redis.azure.net` and says it is created automatically.
- In infrastructure code, declare the zone, virtual network link and DNS zone
  group. Do not rely on automatic creation. Agree who owns central DNS.
- Before linking the zone, run the GR-001 check for resources that clients would
  stop resolving (`NXDOMAIN`). Then test resolution.
- Network security group and route rules apply to private endpoint traffic only
  with subnet network policies enabled
  ([private link](https://learn.microsoft.com/azure/redis/private-link)).
- A cache is limited to 84 private links ([private link](https://learn.microsoft.com/azure/redis/private-link)).
- Permit port 10000. With OSS clustering, clients discover shard ports in
  the 85xx range. [Shard ports can change](https://learn.microsoft.com/azure/redis/architecture).
  Avoid pinning the ports observed on the first connection. From each client
  network, test reads and writes across multiple shards and repeat after
  failover. A successful ping on port 10000 tests only the initial path.

### RD-D4: identity and encryption (S-REQ-002)

**Data access.**

- Use Microsoft Entra authentication and disable access keys. Do this before
  consumers are onboarded, because changing the setting drops connections, and
  before the cache joins a geo-replication group.
- Microsoft Entra groups are not supported, and clients must refresh tokens
  before expiry ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
  Plan access per identity and test token refresh.
- Users get full access to all commands and keys unless restricted, and custom
  data access permissions are in preview
  ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)). See RD-D7.

To connect an application identity
([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)):

1. In the Azure portal, open the cache, then **Authentication**, then
   **Microsoft Entra Authentication**. Add the managed identity or service
   principal. The infrastructure code equivalent is unverified (RD-OPEN-002).
2. Configure the client to get a token for `https://redis.azure.com/.default`.
3. Use the identity's object ID as the user and the token as the password.
4. Have the client send `AUTH` with a new token at least three minutes before
   expiry.
5. While signed in as that identity, run
   `az redisenterprise test-connection --name <cache-name> --resource-group <resource-group-name> --auth entra`.
   It worked if the ping succeeds. Then keep the application connected past one
   token expiry to test refresh.

**Encryption in transit.**

- TLS is required by default, but non-TLS access can be enabled in the advanced
  settings ([TLS](https://learn.microsoft.com/azure/redis/tls-configuration)). Keep non-TLS access disabled
  (GR-002).
- In templates, set `clientProtocol` to `Encrypted` on the `databases` resource.
  The other value is `Plaintext`
  ([database template](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise/databases)).
- Only TLS 1.2 and 1.3 are supported ([TLS](https://learn.microsoft.com/azure/redis/tls-configuration)).
- Test that a non-TLS connection fails.

**Management access.**

- Limit and time-bound the Azure roles that can write the resource, list keys,
  export, import, flush, assign data access or remove locks. Role and operation
  names are unverified.
- Deny or alert on changes to authentication, client protocol and network
  settings.

**Encryption at rest and keys.**

- Data held in memory is not encrypted
  ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)). Data owners decide whether that
  suits the classification, or whether the application must encrypt values.
- Use a customer-managed key only for a documented need (GR-002). It needs a
  user-assigned managed identity and a key vault in the cache's region. After
  rotation, do not disable or expire the old key for two hours, or the cache may
  go offline ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)).
- With a customer-managed key, also require:
  - soft delete and purge protection on the vault
  - least-privilege key rights for the identity, and restricted rights to delete
    or disable the key
  - alerts on key disable, expiry and deletion
  - a named recovery owner
  - a private or trusted-service path from the cache to the vault, verified
    before use (RD-OPEN-008)

### RD-D5: high availability (S-REQ-003)

Use high availability for production.

- It places at least two nodes and replicates data between them
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). It is enabled by
  default on the resource
  ([template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise)).
- Without it there is no replication and no availability SLA (service level
  agreement) ([architecture](https://learn.microsoft.com/azure/redis/architecture)). It costs more
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Zone redundancy needs high availability and a supported region. A zone
  failover typically causes 10 to 15 seconds of downtime, and data not yet
  replicated to another zone might be lost
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Maintenance fails over to new nodes
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Require clients to
  reconnect and retry with backoff.
- The SLA covers connectivity to the endpoints, not data loss
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).

### RD-D6: persistence, export and geo-replication (S-REQ-003)

For a disposable cache, the application can reload missing entries from a durable source.

![A cache miss reads the authoritative store. The application validates source data before rebuilding corrupt cache entries.](../../diagrams/redis-recovery.drawio.svg)

Measure the demand on the source during a cold start. If data exists only in Redis, this recovery path cannot recreate it.

[Edit this design example in draw.io](../../diagrams/redis-recovery.drawio). Updated 12 December 2026.

Choose per workload from agreed RPO, RTO and whether data can be rebuilt.
Persistence writes data to disk for the same instance. Persistence and active
geo-replication cannot be combined, and persistence needs high availability
([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)).

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Rebuild from source | No protection configured in the cache. | Suits disposable data. The source must absorb a cold cache. |
| Persistence | RDB (periodic snapshot) or AOF (append-only file, a log of writes), not both ([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)). Files cannot be accessed or restored elsewhere ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | Recovery of the same instance only. |
| Export | Files can be restored to the same or another instance. There is no built-in scheduler ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | The recommended backup. The platform builds, monitors and tests the schedule. Needs a GR-001 exception. |
| Active geo-replication | All instances need the same tier and size. The application owner redirects clients on failure, and asynchronous replication can lose recent writes ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | Regional resilience, not backup. Every instance is paid for ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Scaling is preview and scaling down is not available. Balanced B0 and B1 and Flash Optimized do not support it ([overview](https://learn.microsoft.com/azure/redis/overview)). |

Active geo-replication also has these conditions
([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)):

- High availability, and Redis 7.4. Redis 8.2 (preview) is not supported.
- Up to five instances, with the same SKU, capacity, eviction policy, cluster
  policy, modules and TLS setting.
- Only the RediSearch and RedisJSON modules.

RDB can run every `1h`, `6h` or `12h`. AOF writes every `1s`, and its `always`
setting is deprecated
([database template](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise/databases)).
The RDB interval starts after the previous backup completes
([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)). Do not treat an interval as the
maximum loss. Test before matching persistence to an RPO (RD-OPEN-009).

#### Export requirements

An export is a full copy of the data.

**Limitation.** Import and export do not support storage accounts that use
firewalls or private links
([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)). The account that
receives an export, or that an import reads from, therefore cannot meet GR-001.

Before the first export or import, record a GR-001 exception that covers each
such account, with the reason, compensating controls, approver and review or
expiry date. Without an approved exception, do not export or import. Rebuild from
source instead.

The export shared access signature (SAS, a time-limited storage token) needs
`read`, `add`, `create`, `write`, `delete`, `tag` and `move`. Import needs
`read`, `add`, `create` and `list`
([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)). Assume whoever holds
the export token can delete the copies in that container.

Confirm whether the operation accepts a user delegation SAS before choosing
the staging account. If a key-signed SAS is required, the
[Blob standard](../../standards/blob-storage.md) also requires a time-limited
Shared Key exception under BLOB-STD-002. A network exception cannot authorise
that change. If either approval is missing, use the rebuild path.

Test the following design before relying on it (RD-OPEN-007).

- A named scheduler component, with alerts for failed and missed exports.
- A least-privilege managed identity to start the export. The import and export
  page documents no managed identity option for writing to storage.
- A SAS held in a secret store (GR-002), as short-lived as the service allows.
  A documented error requires an end time at least 1 hour away
  ([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)).
- A staging storage account used only for exports and imports.
- A copy of each export to a second account with public access disabled, soft
  delete or immutability, and delete protection. Delete the staging copy after
  the second copy is verified.
- A separate resource group and permission scope for the second account, so
  identities that can delete the cache cannot delete the copies.
- Redundancy or a second-region copy that survives loss of the cache's region.
- A retention period supplied by the adopting organisation.

#### Failover, failback and restore

The service owner decides when to run these. Rehearse them. Steps marked
unverified need checking first (RD-OPEN-009).

Regional failover:

1. Confirm the regional failure from health signals.
2. Redirect clients to a healthy instance. Grant data access on every instance
   beforehand.
3. For a long outage, decide whether to force-unlink the unavailable instance.
   Until you do, unsent metadata builds up and the other caches might run out of
   memory
   ([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)).
   Unlinking may lose unreplicated writes (unverified). It also means the
   unlinked cache must later be deleted and recreated. The service owner
   authorises this, with the data owner.

Failback when you did **not** force-unlink:

1. Do not unlink or rejoin the instance. The service reintegrates and syncs it
   automatically
   ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
2. Wait until the geo-replication healthy metric shows healthy.
3. Redirect clients back at an agreed time.

Failback when you force-unlinked or replaced the instance:

1. After the region recovers, delete the affected cache
   ([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)).
2. Recreate it and add it to the group. Joining clears the joining instance's
   data. Restore its private endpoint, DNS, data access, logs, alerts and lock.
3. Check replication health.
4. Redirect clients back at an agreed time.

Restore from export:

1. Stop or redirect writers.
2. Create a replacement instance with the same configuration. **Do not join the
   old geo-replication group.** Joining clears the replacement, and the old
   group may hold the bad data.
3. Restore its private endpoint, DNS, data access, diagnostic settings, alerts
   and delete lock.
4. Copy the chosen export from the second account to the staging account, or
   another account that import supports. The GR-001 exception must cover that
   account. Give the import a short-lived SAS with `read`, `add`, `create` and
   `list`, held in a secret store (GR-002). Before importing, verify the
   target supports the RDB format and required modules. Redis 7.4 accepts
   RDB versions through 11. An individual key larger than 2 GB prevents
   import ([import limits](https://learn.microsoft.com/azure/redis/how-to-import-export-data)).
5. Import the staged copy. Clients cannot access the cache during the import,
   and its existing data is deleted
   ([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)). Count the copy
   time and the import time in the RTO.
6. Check sample values, expiry behaviour and the last known write with the
   data owner. Compare elapsed time and lost writes with the recovery targets.
   Stop on a mismatch. Redirect clients gradually and cap cache refill
   concurrency to protect the backing store. Watch latency, errors and hit
   ratio before restoring full traffic.
7. Delete the staged copy. Keep the copy in the second account.
8. For geo-replication, build a new group and add only empty instances. How to
   seed that group with the restored data is unverified (RD-OPEN-009).

### RD-D7: tenancy (S-REQ-001, 002, 004)

Default to one instance per trust boundary. Share an instance only where every
consumer accepts that the others can read, change and flush its data. The
adopting organisation names who approves sharing.

| Option | Fit and trade-off |
| --- | --- |
| Instance per trust boundary | Default. Costs more because instance count drives spend, but cost allocation follows the instance. |
| Shared instance | Lower instance count. No data isolation without preview permissions. Cost needs an agreed allocation rule. |

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| Azure Managed Redis | Recommended for new Redis needs. |
| Azure Cache for Redis | Retiring. Keep existing instances only until migration. |
| No shared cache | Consider where the source system already meets latency and load needs. It avoids another data copy to secure and operate. |

### Migration from Azure Cache for Redis

Clients need the new host name and access key
([retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq)). If RD-D4 is
adopted, move clients to Microsoft Entra authentication instead of the new key.
Also test port, cluster behaviour and network paths, rehearse data movement and
agree rollback.

Before you export or import any data, apply RD-D3 and RD-D4 to the new
instance, and meet the [export requirements](#export-requirements). Delete migration export files after
acceptance.

#### Basic, Standard and Premium

The
[migration overview](https://learn.microsoft.com/azure/redis/migrate/migrate-basic-standard-premium-overview)
describes two paths. The tooled path was announced as public preview in April
2026 ([What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)). Treat it as
preview unless a current page shows general availability. Data movement steps
are unverified here (RD-OPEN-001).

#### Enterprise and Enterprise Flash

Start with Microsoft's
[Enterprise migration guide](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-overview).
There are two paths
([migration options](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-options)).

| Path | Pick it when | Trade-off |
| --- | --- | --- |
| Self-service: a new instance. Microsoft recommends it for most customers. | You need to control the cutover, test first, move applications one at a time, or the cache is geo-replicated. | You move the data and change every client's host name and credential. |
| Tooling: transforms the existing instance. Generally available ([What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)). | All clients can move at once and you can accept that there is no rollback. | No rollback, no control of cutover timing. Geo-replicated caches are not supported. |

Azure Managed Redis runs Redis 7.4 and Enterprise runs 7.2. It has different SKUs
and reserves about 20% of memory, so size again
([differences](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-understand)).

**Self-service, without geo-replication**
([steps](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-self-service)). The order of
the rehearsal and cutover is this design's recommendation.

1. Choose the SKU and update deployment code.
2. Create the new instance using [first deployment](#first-deployment).
3. Rehearse with a trial export and import, or a rebuild from source. Test the
   clients. Time the import, because it sets the outage.
4. At cutover, stop all writers.
5. Take the final export and
   [import it](https://learn.microsoft.com/azure/redis/how-to-import-export-data). Writes made after the export
   are not captured. A single key over 2 GB makes the import fail.
6. Validate with the data owner, for example key counts and sample values.
7. Redirect clients and restart writers. Monitor errors and performance.
8. Keep the old cache and a rollback plan until acceptance, but never past
   31 March 2027. Rolling back loses writes made to the new instance unless you
   replay or rebuild them.
9. Delete the old cache and the migration export files.

If you cannot stop writers, consider Microsoft's dual-write strategy, where the
application writes to both caches before reads move
([steps](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-self-service)). Check that
data not rewritten during that period reaches the new instance.

**Self-service, with geo-replication**
([steps](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-self-service)):

1. Check that all Enterprise caches in the group are the same SKU and size.
2. Create an Azure Managed Redis instance as a member of the existing group.
3. Give it a private endpoint and DNS.
4. Verify that the new instance is accessible. Update your applications to
   include its endpoint.
5. Wait for all data to replicate, then remove one Enterprise instance.
6. Repeat for each remaining Enterprise cache.

Scaling is blocked while the group is mixed, and you cannot add new Enterprise
instances to it.

**Tooling**
([steps](https://learn.microsoft.com/azure/redis/migrate/migrate-redis-enterprise-with-tooling)):

1. Decide about data. The tag `amr-migration-data-preserve: false` turns off
   best-effort data sync. Microsoft recommends `False` for speed and success,
   and `True` only if the data is needed. Assume `False` loses the cached data.
2. Export or confirm you can rebuild the data. You cannot roll back.
3. Add the tag, then select **Migrate to Azure Managed Redis** in the portal and
   choose the SKU. Expect a connection blip. Other management operations are
   blocked until it finishes.
4. Validate the application. The old host name and access key keep working at
   first. Microsoft says the old host name will be deleted in future.
5. Move clients to the new host name. If you use private endpoints, add one for
   each virtual network that needs access. Check every application resolves and
   connects before deleting the old endpoints.
6. Update templates and automation, including `sku`, `zones` and `capacity`.

## Security and threat model

Assets include cached data, access keys, tokens, exports, keys, configuration
and logs. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| RD-T1: leaked access key, unencrypted connection or public exposure | S-REQ-002. GR-001/002 | Private endpoint, public access disabled, non-TLS access disabled, Entra authentication, access keys off, setting change alerts. Security and platform. | Test denied access from unapproved networks and identities, and that non-TLS fails. A compromised permitted identity has broad access. |
| RD-T2: cache loss overloading the source or losing data held only in Redis | S-REQ-003 | Fallback with load limits, no sole copy without an agreed recovery design. Consumer and data owner. | Test a cold cache and failover. Unreplicated and unexported writes remain at risk. |
| RD-T3: deletion, flush or corruption of data | S-REQ-003 | Delete lock, separate instances, a limited set of data identities, scheduled exports to protected storage. Platform and data owner. | Test restore to a new instance. Changes since the last export are lost. A resource lock is assumed not to stop data commands. Assume connection logs do not record commands (unverified), so a flush may not be attributable. |
| RD-T4: memory or connection exhaustion by one consumer | S-REQ-004 | Expiry rules, separate instances for critical consumers, alerts. Platform and consumers. | Load test not run. Contention on shared instances remains. |
| RD-T5: privileged Azure identity re-enables keys or public access, grants itself data access, exports or imports data, or removes the lock | S-REQ-002/003. GR-001/002 | Least-privilege, time-bound management roles, policy deny or alerts, Activity Log review. Security and platform. | Test that unapproved changes are denied or alerted. Detection of export and import is unproven. A compromised administrator remains a risk. |

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Managed Redis pattern](../../patterns/data/redis-managed.md), guidance and configuration example. | Use the [operations runbook](../../runbooks/managed-redis-operations.md). Data access, refill, failure and recovery remain unproved. |

Apply the [Managed Redis standard](../../standards/managed-redis.md) alongside GR-001 to GR-003.

## Well-Architected Framework and evidence

Use the [Microsoft service guide](https://learn.microsoft.com/azure/well-architected/service-guides/azure-managed-redis)
to review these decisions. For a cold start, measure the request rate the
backing store can handle before setting client retry and refill limits.
Record application latency, cache hit ratio and backing store load during
the rehearsal.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | RD-D5, RD-D6 | Replication and a second region add cost. Failover and restore untested. |
| Security | RD-D3, RD-D4, RD-D7 | Private access, per-identity grants and separate instances add work. Export needs a GR-001 exception. Negative tests missing. |
| Cost Optimization | RD-D1, RD-D7 | Headroom, replicas and separation raise spend. Scaling down may not be available. |
| Operational Excellence | RD-D6 and operating model | [Operating checks](../../runbooks/managed-redis-operations.md) exist. Export scheduling and runtime recovery remain unverified. |
| Performance Efficiency | RD-D1, RD-D2 | No benchmark of commands, key sizes or connections. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.**

- Alert on used memory percentage, CPU and connected clients
  ([development practices](https://learn.microsoft.com/azure/redis/best-practices-development)).
- Enable connection logs, which record connection, disconnection and
  authentication events, including failures
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)). Configure
  logging on each geo-replicated instance
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)). Disconnection
  logs are not yet fully stable and can miss events
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)), so do not rely
  on them as complete audit evidence.
- Alert on the geo-replication healthy metric
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Microsoft suggests
  alerting after 60 minutes unhealthy, because maintenance and scaling can show
  as unhealthy
  ([active geo-replication](https://learn.microsoft.com/azure/redis/how-to-active-geo-replication)).
- Set Service Health alerts. Microsoft does not automatically notify you of a
  zone outage ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Alert on failed or missed exports. The platform must provide this signal from
  the scheduler.
- Export the Azure Activity Log. Alert on deletion, lock removal, public access
  and access key changes, export, import, data access assignment, role changes
  and private endpoint deletion. Operation names are unverified.
- The import and export page says Activity Log support is not yet available in
  Azure Managed Redis
  ([import and export](https://learn.microsoft.com/azure/redis/how-to-import-export-data)). Treat export and
  import detection as unproven until tested. A scheduler signal does not cover
  manual exports or imports.

The adopting organisation supplies thresholds, log retention and alert routing.

| Activity | Platform | Consumer |
| --- | --- | --- |
| Onboard | Create the instance, endpoint, identity access and protection. | Supply load, classification and recovery needs. Test client, token refresh and retry. |
| Operate | Monitor health, capacity, exports and cost. Run failover and restore (RD-D6). | Own expiry, client alerts, fallback and regional redirection tests. |
| Change | Review scaling, authentication, key and endpoint changes for disruption and replacement. | Test compatibility and agree timing. |
| Offboard | Revoke access. Remove instance and exports only with authorisation. | Data owner authorises export, retention and disposal. |

## Deployment and guardrails

The Learn
[template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise) shows the
AzAPI form of the resource. Azure Verified Modules are candidates for
[Azure Managed Redis](https://registry.terraform.io/modules/Azure/avm-res-cache-redisenterprise/azurerm/latest)
and, for managing existing caches until migration,
[Azure Cache for Redis](https://registry.terraform.io/modules/Azure/avm-res-cache-redis/azurerm/latest).
Their versions, feature coverage and the resource types they create are
unverified. The repository instead supplies a [direct AzureRM module](../../../infra/terraform/modules/data/managed-redis/README.md).
It fixes Balanced B3, HA, OSSCluster, encrypted clients, public access disabled, access keys off and a private endpoint.
It deliberately selects `NoEviction`, rather than the product default discussed above. Clients must handle rejected writes at capacity.
The identity owner supplies data grants. The application owner tests bounded refill from its authoritative source.
No export, persistence or geo-replication is configured. [Mock assertions](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) and [operator checks](../../runbooks/managed-redis-operations.md) do not establish runtime proof. The
[coverage register](../../resource-coverage.yaml) has no Managed Redis test
kit. Its only Azure proof is a
[direct apply, re-plan and destroy on 2026-12-15](../../../infra/tests/azure/managed-redis/evidence-2026-12-15.md) of the example. A successful virtual network deployment would leave
cache authorisation, shard access, export and restore untested.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002. [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No Redis Checkov, OPA or Azure Policy control established. Assignment not evidenced. | Network and policy |
| S-REQ-002. [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Same gap, including no control that keeps client connections encrypted. | Security and engineering |
| S-REQ-004. [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Inventory Azure Cache for Redis instances, Enterprise tiers first, and
  date their migrations.
- [ ] Review boundaries, tenancy, threat model and residual risk.
- [ ] Confirm region, tier, SKU and feature support with current sources.
- [ ] Test private DNS, denied access and token refresh.
- [ ] Confirm a non-TLS connection fails.
- [ ] Confirm unapproved management changes are denied or alerted.
- [ ] Test client behaviour with the chosen cluster policy.
- [ ] Record the GR-001 export exception before any export.
- [ ] Test failover, failback, a cold cache and restore from an export.
- [ ] Confirm alerts, connection logs and Activity Log records arrive.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| RD-OPEN-001 | Inventory Basic, Standard and Premium caches and plan migration, including data movement and rollback steps not yet verified. | Platform and consumers |
| RD-OPEN-002 | Establish deployment and controls, including module version, provider argument support, data access assignment in code and built-in Azure Policy definitions. | Engineering and policy owners |
| RD-OPEN-003 | Record quotes for the Flash Optimized limits, which come from Learn tables, and recheck them before choosing that tier. | Platform and evidence verifier |
| RD-OPEN-004 | Verify region and SKU availability, SLA percentage and prices. | Platform and evidence verifier |
| RD-OPEN-005 | Resolve the Microsoft source conflicts on disabling high availability, scaling down, the Enterprise retirement outcome and the private DNS zone name. | Platform and evidence verifier |
| RD-OPEN-006 | Priority, due before the latest start date: rehearse the chosen Enterprise migration path, including export from the Enterprise tier, data validation and rollback. | Named migration owner (organisation input) |
| RD-OPEN-007 | Approve the GR-001 export exception. Verify the second-copy design, SAS handling, storage protection support and detection of export and import. | Platform, security and evidence verifier |
| RD-OPEN-008 | Verify public access after private endpoint deletion, DNS resolution, key vault network path and management operation names. | Network, security and evidence verifier |
| RD-OPEN-009 | Verify persistence loss windows, force-unlink data loss, seeding a new group after a restore and replacing a geo-replication group to add capacity. | Platform and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [ADR catalogue](../../standards/decisions/README.md) and [data patterns](../../patterns/data/README.md)

Product statements rest on the Microsoft Learn pages linked beside them, with
quotes recorded in `sources/claims/azure-managed-redis-platform.yaml`. Some
statements added at review have no quote yet. That file lists them under
`unverified`. An automated check on 2026-12-08 found every quote on its page.
No person has reviewed the sources. The only Azure evidence is a
[direct apply, re-plan and destroy on 2026-12-15](../../../infra/tests/azure/managed-redis/evidence-2026-12-15.md) of the example. No other test or independent
review is evidenced.
