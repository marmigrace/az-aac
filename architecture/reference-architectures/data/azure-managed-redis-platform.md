---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-01-15
---

# Redis on Azure (Azure Managed Redis) platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.3 |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Urgent: Enterprise tier retirement

Azure Cache for Redis Enterprise and Enterprise Flash retire on 31 March 2027
([retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq)).

- Inventory Enterprise and Enterprise Flash caches now.
- Name an owner for each cache.
- Set a latest start date and a cutover date before 31 March 2027. The adopting
  organisation supplies the owner and both dates.
- Follow the interim path under
  [Migration](#migration-from-azure-cache-for-redis) (RD-OPEN-006).

## Business need and platform outcome

A shared in-memory data capability is recommended for workload teams. Azure
Managed Redis provides an in-memory data store based on Redis Enterprise
software
([overview](https://learn.microsoft.com/azure/redis/overview)). "Shared" means a
common platform offering, not one instance for all consumers (RD-D7). No
business case, baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use this design for new Redis needs, and as the target for existing Azure Cache
for Redis instances. It is not a workload cache design, a key model, a system of
record or a completed migration plan. Consumers own keys, expiry, client
behaviour and whether data can be rebuilt. Assume enterprise identity,
connectivity, DNS, governance and monitoring can be provided; their readiness is
unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
lifecycle activities, control gaps and gates. It was written for the analytics
and storage guides; reusing it here is a design recommendation. No selection
request or selection guide for Redis is evidenced. The shared baseline's
statement that sources were checked does not extend to this document.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Applications use Redis clients over an encrypted, private path. Client libraries and versions TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Tier, size, cluster policy, high availability, persistence and geo-replication are candidates. Region, identity, network, classification, load and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, latency, RPO, RTO and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Platform recommends instance, network, identity and protection configuration; consumers own data and client behaviour; enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs, not signed requirements. Decisions
RD-D1–D7 are local recommendations, not ADRs.

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | RD-D1, RD-D2, RD-D7: tier, size, client interface and tenancy. | Client and cluster behaviour tests not run; platform and consumer. |
| S-REQ-002 | RD-D3, RD-D4, RD-D7: network, identity, encryption and separation; RD-T1, RD-T5. | Allowed and denied access, DNS and TLS tests not run; security and network. |
| S-REQ-003 | RD-D5, RD-D6: availability and recovery; RD-T2, RD-T3. | RPO, RTO, failover and restore tests unverified; service and data owners. |
| S-REQ-004 | RD-D1, RD-D7: capacity, performance and cost. | Load profile and benchmark absent; platform and finance. |
| S-REQ-005 | Operating model. | Runbooks, alerts and support unverified; operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence; engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **Cluster policy.** Switching between the OSS and Enterprise cluster policies
  means deleting and recreating the cache
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). Assume the
  data is lost unless exported first. Review every Terraform plan for
  replacement.
- **Geo-replication join.** Adding an existing instance to an active
  geo-replication group clears its data and causes a short outage
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- **Geo-replication is not a backup.** Do not treat a second region as
  protection against deletion, flush or corruption. Assume those changes
  replicate to every member (unverified). Exports are the recovery path.
- **Persistence is not a backup.** Persisted files cannot be restored to another
  instance and do not protect against corruption or accidental deletion
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- **Import.** Assume an import overwrites or removes existing data (unverified).
  Export the target first and restrict who can import.
- **Deletion.** Treat deletion of an instance as permanent, put a delete lock on
  production instances and keep exports outside the cache. This is a design
  recommendation; recovery of a deleted instance is unverified.
- **High availability.** The
  [reliability guide](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)
  and the
  [architecture page](https://learn.microsoft.com/azure/redis/architecture) say
  it cannot be reversed on an existing instance. The
  [overview](https://learn.microsoft.com/azure/redis/overview) says it can be
  disabled, with data loss and downtime. Plan as if it cannot be reversed.
- **Scaling.** You cannot scale between the in-memory tiers and Flash Optimized.
  Geo-replicated caches cannot scale down, and scaling geo-replicated caches is
  in preview
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). For other
  caches Microsoft pages conflict: the
  [architecture page](https://learn.microsoft.com/azure/redis/architecture) says
  scaling down is not supported, while the
  [scaling page](https://learn.microsoft.com/azure/redis/how-to-scale) allows it
  to certain SKUs. Size as if you cannot scale down.
- **Disruptive changes.**
  - Changing the access key authentication setting ends all client connections
    that use access keys or Microsoft Entra ID
    ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
  - On a geo-replicated cache, disabling access keys needs the cache unlinked,
    changed and relinked
    ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
    Relinking an existing instance clears its data
    ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
    Disable access keys before a cache joins a geo-replication group.
  - Switching between Microsoft-managed and customer-managed keys disrupts the
    service, and Microsoft says not to do it in production
    ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)).
- **Public access can return.** Deleting all private endpoints makes the cache
  default to public network access
  ([private link](https://learn.microsoft.com/azure/redis/private-link)).
  Whether an explicit `publicNetworkAccess` value of `Disabled` survives this is
  unverified. Assume the cache can become public (RD-OPEN-008).

### Azure Cache for Redis retirement

Base new designs on Azure Managed Redis. Existing Azure Cache for Redis
instances need a migration plan.

| Azure Cache for Redis tier | Retirement | Source |
| --- | --- | --- |
| Enterprise and Enterprise Flash | Retire on 31 March 2027; the FAQ says instances are disabled from 1 April 2027. | [Retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq) |
| Basic, Standard and Premium | Retire on 30 September 2028; remaining instances are disabled from 1 October 2028. | [Retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq) |

Microsoft pages conflict for the Enterprise tiers:
[What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)
says remaining Enterprise and Enterprise Flash caches are migrated to Azure
Managed Redis. Do not rely on either outcome; finish your own migration before
your cutover date.

Creating new Enterprise or Enterprise Flash caches is blocked from 1 April 2026.
In Azure public cloud, new customers are also blocked from creating Basic,
Standard and Premium caches, while existing customers can continue until
retirement
([What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)).

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-08, guidance maturity, owner unverified. It
answers where data, management and recovery flows cross trust boundaries.
Editable source:
[managed-redis-platform-logical.mmd](../../diagrams/managed-redis-platform-logical.mmd).
Solid arrows are primary flows; dotted arrows are supporting or optional flows.
The diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  clients["External: consumer applications"]
  operators["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  pe["Recommended: private endpoint and private DNS"]
  subgraph cache["Trust boundary: Azure Managed Redis instance, one region"]
    endpoint["Database endpoint, port 10000"]
    nodes["Recommended: high availability nodes"]
  end
  scheduler["Recommended where needed: export scheduler"]
  export["Recommended where needed: export storage"]
  second["Optional: geo-replicated instance in another region"]
  keys["Optional: customer-managed key in Key Vault"]
  logs["External: Azure Monitor and alerts"]

  clients -->|"TLS"| pe
  pe -->|"private connection"| endpoint
  endpoint -->|"read and write"| nodes
  operators -->|"Azure resource management"| cache
  entra -.->|"authentication"| cache
  scheduler -.->|"start export"| cache
  nodes -.->|"export"| export
  nodes -.->|"asynchronous replication"| second
  second -.->|"asynchronous replication"| nodes
  keys -.->|"disk encryption key"| cache
  cache -.->|"metrics and connection logs"| logs
```

Text view: applications reach the instance through a private endpoint.
Operators manage the Azure resource on a separate privileged path. A scheduler
starts exports to storage. Exports and a second geo-replicated instance are
optional protection paths. With the OSS cluster policy, clients also connect to
individual nodes on other ports, which the diagram does not show. Network
reachability does not authorise access to data.

Clients connect to `<cachename>.<region>.redis.azure.net` on port 10000
([private link](https://learn.microsoft.com/azure/redis/private-link)).
Connections to individual nodes use ports in the 85xx range
([architecture](https://learn.microsoft.com/azure/redis/architecture)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Instance and database | In-memory data store, S-REQ-001, 003, 004. | `Microsoft.Cache/redisEnterprise` needs a `databases` child resource ([template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise)). | Platform |
| Identity | S-REQ-002. | New caches use Microsoft Entra ID authentication by default ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)). | Identity, security and platform |
| Network and DNS | S-REQ-002. | Microsoft recommends a private endpoint for network protection ([private link](https://learn.microsoft.com/azure/redis/private-link)); GR-001 and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Encryption keys | S-REQ-002. | Disks use Microsoft-managed keys by default ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)). | Security and platform |
| Export scheduler | S-REQ-003. | A named component the platform builds and monitors (RD-D6). | Platform |
| Export storage | S-REQ-003. | Private, separately permissioned storage (RD-D6). | Data owner and platform |
| Monitoring | S-REQ-005. | Metrics, connection logs and Activity Log to an agreed destination. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and instance boundaries unverified. |
| Identity | Identity team provides identities; platform grants data access. | Access model, review and emergency access unverified. |
| Networking | Network team provides subnet, routing and DNS; platform configures the endpoint. A private DNS zone `*.privatelink.redis.azure.net` is created automatically in your subscription ([private link](https://learn.microsoft.com/azure/redis/private-link)). | End-to-end resolution, including with central DNS, is unverified. |
| Governance | Governance sets policy and exceptions; consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### RD-D1: tier and size (S-REQ-001, 004)

Choose from measured memory, throughput and connection needs.

- Four tiers have different performance and price
  ([overview](https://learn.microsoft.com/azure/redis/overview)): Memory
  Optimized, Balanced, Compute Optimized and Flash Optimized
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)).
- In-memory sizes over 350 GB, and Flash Optimized A2000 and A4500, are in
  preview ([overview](https://learn.microsoft.com/azure/redis/overview)). Do not
  use preview sizes for production without an approved exception.
- Flash Optimized does not support active geo-replication, the non-clustered
  policy or search
  ([overview](https://learn.microsoft.com/azure/redis/overview)). Its
  persistence support is in preview
  ([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)).
- About 20% of memory is reserved for non-cache operations
  ([architecture](https://learn.microsoft.com/azure/redis/architecture)). Size
  for usable memory.
- Each SKU has a maximum number of client connections
  ([overview](https://learn.microsoft.com/azure/redis/overview)).
- With the default `volatile-lru` eviction policy, nothing is evicted if no key
  has a time to live
  ([memory management](https://learn.microsoft.com/azure/redis/best-practices-memory-management)).
  Require consumers to set expiry or agree another policy.
- Scale before the cache is heavily loaded: scaling under load can cause
  timeouts and can fail. Regional capacity can limit target SKUs, and the
  instance IP address can change
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)). Do not
  configure clients or firewalls by IP address. Scaling a geo-replicated cache
  is in preview
  ([scaling](https://learn.microsoft.com/azure/redis/how-to-scale)).
- Tier, SKU and availability setting are the main cost drivers
  ([service guide](https://learn.microsoft.com/azure/well-architected/service-guides/azure-managed-redis)).
  A reservation gives a billing discount but does not reserve capacity
  ([capacity troubleshooting](https://learn.microsoft.com/azure/redis/troubleshoot-insufficient-capacity)).
- Also estimate these costs; prices are unverified: geo-replicas and
  cross-region data transfer, export storage and scheduler, log ingestion and
  retention, private endpoints, dual running during migration and
  non-production instances.

### RD-D2: cluster policy and client (S-REQ-001)

Decide before creation and test the actual client library and commands.

| Consideration | Behaviour | Recommendation |
| --- | --- | --- |
| OSS policy | The client library must support the Redis Cluster API ([architecture](https://learn.microsoft.com/azure/redis/architecture)). RediSearch cannot be used ([architecture](https://learn.microsoft.com/azure/redis/architecture)). | Choose only where clients support clustering and search is not needed. |
| Multi-key commands | Commands on several keys can fail with `CROSSSLOT` errors ([architecture](https://learn.microsoft.com/azure/redis/architecture)). | Test key design against the chosen policy. |
| Non-clustered | Applies only to caches of 25 GB or less ([architecture](https://learn.microsoft.com/azure/redis/architecture)). | Use only where growth will stay under that size. |

### RD-D3: network (S-REQ-002)

- Use a private endpoint and set `publicNetworkAccess` to `Disabled` explicitly
  (GR-001).
- Use API version 2025-07-01 or later. Microsoft said earlier versions would be
  deprecated in October 2026 when this property arrived
  ([private link](https://learn.microsoft.com/azure/redis/private-link)). Check
  the version that the chosen module or provider uses.
- Alert on and restrict private endpoint deletion.
- Link and test the `*.privatelink.redis.azure.net` private DNS zone
  ([private link](https://learn.microsoft.com/azure/redis/private-link)).
- Network security group and route rules apply to private endpoint traffic only
  with subnet network policies enabled
  ([private link](https://learn.microsoft.com/azure/redis/private-link)).
- A cache is limited to 84 private links
  ([private link](https://learn.microsoft.com/azure/redis/private-link)).
- Permit port 10000, and the 85xx range where the OSS policy is used.

### RD-D4: identity and encryption (S-REQ-002)

**Data access.**

- Use Microsoft Entra authentication and disable access keys. Do this before
  consumers are onboarded, because changing the setting drops connections, and
  before the cache joins a geo-replication group.
- Microsoft Entra groups are not supported, and clients must refresh tokens
  before expiry
  ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
  Plan access per identity and test token refresh.
- Users get full access to all commands and keys unless restricted, and custom
  data access permissions are in preview
  ([Entra authentication](https://learn.microsoft.com/azure/redis/entra-for-authentication)).
  See RD-D7.

**Encryption in transit.**

- TLS is required by default, but non-TLS access can be enabled in the advanced
  settings
  ([TLS](https://learn.microsoft.com/azure/redis/tls-configuration)). Keep
  non-TLS access disabled (GR-002). In templates, set `clientProtocol` to
  `Encrypted` on the `databases` resource. The property name and value are
  unverified (RD-OPEN-008).
- Only TLS 1.2 and 1.3 are supported
  ([TLS](https://learn.microsoft.com/azure/redis/tls-configuration)).
- Test that a non-TLS connection fails.

**Management access.**

- Limit and time-bound the Azure roles that can write the resource, list keys,
  export, import, assign data access or remove locks. Role and operation names
  are unverified.
- Deny or alert on changes to authentication, client protocol and network
  settings.

**Encryption at rest and keys.**

- Data held in memory is not encrypted
  ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)).
  Data owners decide whether that suits the classification, or whether the
  application must encrypt values.
- Use a customer-managed key only for a documented need (GR-002). It needs a
  user-assigned managed identity and a key vault in the cache's region. After
  rotation, do not disable or expire the old key for two hours, or the cache may
  go offline
  ([encryption](https://learn.microsoft.com/azure/redis/how-to-encryption)).
- With a customer-managed key, also require:
  - soft delete and purge protection on the vault;
  - least-privilege key rights for the identity, and restricted rights to delete
    or disable the key;
  - alerts on key disable, expiry and deletion;
  - a named recovery owner; and
  - a private or trusted-service path from the cache to the vault, verified
    before use (RD-OPEN-008).

### RD-D5: high availability (S-REQ-003)

Use high availability for production.

- It places at least two nodes and replicates data between them
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
  It is enabled by default on the resource
  ([template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise)).
- Without it there is no replication and no availability SLA
  ([architecture](https://learn.microsoft.com/azure/redis/architecture)). It
  costs more
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Zone redundancy needs high availability and a supported region. A zone
  failover typically causes 10 to 15 seconds of downtime, and data not yet
  replicated to another zone might be lost
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Maintenance fails over to new nodes
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
  Require clients to reconnect and retry with backoff.
- The SLA covers connectivity to the endpoints, not data loss
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).

### RD-D6: persistence, export and geo-replication (S-REQ-003)

Choose per workload from agreed RPO, RTO and whether data can be rebuilt.
Persistence and active geo-replication cannot be combined, and persistence needs
high availability
([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)).

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Rebuild from source | No protection configured in the cache. | Suits disposable data. The source must absorb a cold cache. |
| Persistence | RDB or AOF, not both ([persistence](https://learn.microsoft.com/azure/redis/how-to-persistence)). Files cannot be accessed or restored elsewhere ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | Recovery of the same instance only. |
| Export | Files can be restored to the same or another instance. There is no built-in scheduler ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | The recommended backup. The platform builds, monitors and tests the schedule. |
| Active geo-replication | All instances need the same tier and size. The application owner redirects clients on failure, and asynchronous replication can lose recent writes ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). | Regional resilience, not backup; every instance is paid for ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)). Balanced B0 and B1 and Flash Optimized do not support it ([overview](https://learn.microsoft.com/azure/redis/overview)). |

RDB snapshot intervals, AOF write frequency and the resulting loss windows are
not recorded here. Verify them before matching persistence to an RPO
(RD-OPEN-009).

#### Export requirements

An export is a full copy of the data. Product support for each item below is
unverified (RD-OPEN-007).

- A named scheduler component, with alerts for failed and missed exports.
- A least-privilege managed identity to start the export and to write to
  storage. If export does not support it, use a short-lived SAS held in a secret
  store (GR-002).
- Storage with public access disabled and a proven private or trusted-service
  path from the cache (GR-001).
- Storage in a separate resource group and permission scope, so identities that
  can delete the cache cannot delete the copies.
- Soft delete or immutability, and delete protection.
- Redundancy or a second-region copy that survives loss of the cache's region.
- A retention period supplied by the adopting organisation.

#### Failover, failback and restore

The service owner decides when to run these. Rehearse them. Product steps marked
unverified need checking first (RD-OPEN-009).

Regional failover:

1. Confirm the regional failure from health signals.
2. Redirect clients to a healthy instance.
3. For a long outage, decide whether to force-unlink the unavailable instance.
   Replication backlog may use memory on the surviving instances, and unlinking
   may lose unreplicated writes (unverified). The service owner authorises this,
   with the data owner.

Failback:

1. Rejoin the recovered or replacement instance. Joining clears its data.
2. Check replication health.
3. Redirect clients back at an agreed time.

Restore from export:

1. Stop or redirect writers.
2. Create a replacement instance with the same configuration.
3. Import the chosen export (import steps unverified).
4. Validate the data with its owner, then redirect clients.

### RD-D7: tenancy (S-REQ-001, 002, 004)

Default to one instance per trust boundary. Share an instance only where every
consumer accepts that the others can read, change and flush its data. The
adopting organisation names who approves sharing.

| Option | Fit and trade-off |
| --- | --- |
| Instance per trust boundary | Default. Costs more because instance count drives spend, but cost allocation follows the instance. |
| Shared instance | Lower instance count. No data isolation without preview permissions; cost needs an agreed allocation rule. |

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| Azure Managed Redis | Recommended for new Redis needs. |
| Azure Cache for Redis | Retiring. Keep existing instances only until migration. |
| No shared cache | Consider where the source system already meets latency and load needs; it avoids another data copy to secure and operate. |

### Migration from Azure Cache for Redis

Clients need the new host name and access key
([retirement FAQ](https://learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq)).
If RD-D4 is adopted, move clients to Microsoft Entra authentication instead of
the new key. For Basic, Standard and Premium, the
[migration overview](https://learn.microsoft.com/azure/redis/migrate/migrate-basic-standard-premium-overview)
describes two paths. The tooled path was announced as public preview in April
2026
([What's new](https://learn.microsoft.com/azure/azure-cache-for-redis/cache-whats-new)).
Treat it as preview unless a current page shows general availability. Also test
port, cluster behaviour and network paths, rehearse data movement and agree
rollback. Data movement steps are unverified (RD-OPEN-001).

That overview does not cover the Enterprise tiers, and no Enterprise migration
guide has been verified. Until one is, plan this minimum path. Each step is
unverified (RD-OPEN-006).

1. Create a new Azure Managed Redis instance.
2. Export and import the data, or rebuild it from source.
3. Test clients, then cut over at the agreed date.
4. Keep the old cache and a rollback plan until acceptance, but never past
   31 March 2027.

## Security and threat model

Assets include cached data, access keys, tokens, exports, keys, configuration
and logs. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| RD-T1: leaked access key, unencrypted connection or public exposure | S-REQ-002; GR-001/002 | Private endpoint, public access disabled, non-TLS access disabled, Entra authentication, access keys off, setting change alerts; security and platform. | Test denied access from unapproved networks and identities, and that non-TLS fails. A compromised permitted identity has broad access. |
| RD-T2: cache loss overloading the source or losing data held only in Redis | S-REQ-003 | Fallback with load limits, no sole copy without an agreed recovery design; consumer and data owner. | Test a cold cache and failover. Unreplicated and unexported writes remain at risk. |
| RD-T3: deletion, flush or corruption of data | S-REQ-003 | Delete lock, separate instances, a limited set of data identities, scheduled exports to protected storage; platform and data owner. | Test restore to a new instance. Changes since the last export are lost. A resource lock is assumed not to stop data commands. Assume connection logs do not record commands (unverified), so a flush may not be attributable. |
| RD-T4: memory or connection exhaustion by one consumer | S-REQ-004 | Expiry rules, separate instances for critical consumers, alerts; platform and consumers. | Load test not run. Contention on shared instances remains. |
| RD-T5: privileged Azure identity re-enables keys or public access, grants itself data access, exports or imports data, or removes the lock | S-REQ-002/003; GR-001/002 | Least-privilege, time-bound management roles, policy deny or alerts, Activity Log review; security and platform. | Test that unapproved changes are denied or alerted. A compromised administrator remains a risk. |

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for Azure Managed Redis. | Engineering and architecture owners to define and verify one. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | RD-D5, RD-D6 | Replication and a second region add cost; failover and restore untested. |
| Security | RD-D3, RD-D4, RD-D7 | Private access, per-identity grants and separate instances add work; negative tests missing. |
| Cost Optimization | RD-D1, RD-D7 | Headroom, replicas and separation raise spend; scaling down may not be available. |
| Operational Excellence | RD-D6 and operating model | Export scheduling and runbooks missing. |
| Performance Efficiency | RD-D1, RD-D2 | No benchmark of commands, key sizes or connections. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.**

- Alert on used memory percentage, CPU and connected clients
  ([development practices](https://learn.microsoft.com/azure/redis/best-practices-development)).
- Enable connection logs, which record connection, disconnection and
  authentication events, including failures
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)).
  Configure logging on each geo-replicated instance
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)).
  Disconnection logs are not yet fully stable and can miss events
  ([diagnostic settings](https://learn.microsoft.com/azure/redis/monitor-diagnostic-settings)),
  so do not rely on them as complete audit evidence.
- Alert on the geo-replication healthy metric
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Set Service Health alerts; Microsoft does not automatically notify you of a
  zone outage
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-managed-redis)).
- Alert on failed or missed exports. The platform must provide this signal.
- Export the Azure Activity Log. Alert on deletion, lock removal, public access
  and access key changes, export, import, data access assignment, role changes
  and private endpoint deletion. Operation names are unverified.

The adopting organisation supplies thresholds, log retention and alert routing.

| Activity | Platform | Consumer |
| --- | --- | --- |
| Onboard | Create the instance, endpoint, identity access and protection. | Supply load, classification and recovery needs; test client, token refresh and retry. |
| Operate | Monitor health, capacity, exports and cost; run failover and restore (RD-D6). | Own expiry, client alerts, fallback and regional redirection tests. |
| Change | Review scaling, authentication, key and endpoint changes for disruption and replacement. | Test compatibility and agree timing. |
| Offboard | Revoke access; remove instance and exports only with authorisation. | Data owner authorises export, retention and disposal. |

## Deployment and guardrails

The Learn
[template reference](https://learn.microsoft.com/azure/templates/microsoft.cache/redisenterprise)
shows the AzAPI form of the resource. Azure Verified Modules are candidates for
[Azure Managed Redis](https://registry.terraform.io/modules/Azure/avm-res-cache-redisenterprise/azurerm/latest)
and, for managing existing caches until migration,
[Azure Cache for Redis](https://registry.terraform.io/modules/Azure/avm-res-cache-redis/azurerm/latest).
Their versions, feature coverage and the resource types they create are
unverified. This repository implements neither.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) | No Redis Checkov, OPA or Azure Policy control established; assignment not evidenced. | Network and policy |
| S-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Same gap, including no control that keeps client connections encrypted. | Security and engineering |
| S-REQ-004; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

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
- [ ] Test failover, failback, a cold cache and restore from an export.
- [ ] Confirm alerts, connection logs and Activity Log records arrive.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| RD-OPEN-001 | Inventory Basic, Standard and Premium caches and plan migration, including data movement and rollback steps not yet verified. | Platform and consumers |
| RD-OPEN-002 | Establish deployment and controls, including module version, provider argument support and built-in Azure Policy definitions. | Engineering and policy owners |
| RD-OPEN-003 | Record quotes for the Flash Optimized limits, which come from Learn tables, and recheck them before choosing that tier. | Platform and evidence verifier |
| RD-OPEN-004 | Verify region and SKU availability, SLA percentage and prices. | Platform and evidence verifier |
| RD-OPEN-005 | Resolve the Microsoft source conflicts on disabling high availability, scaling down and the Enterprise retirement outcome. | Platform and evidence verifier |
| RD-OPEN-006 | Priority, due before the latest start date: verify Enterprise tier migration guidance and the interim path. | Named migration owner (organisation input) |
| RD-OPEN-007 | Verify export authentication, private storage access, import behaviour and storage protection support. | Platform, security and evidence verifier |
| RD-OPEN-008 | Verify the client protocol property, public access after private endpoint deletion, DNS resolution, key vault network path and management operation names. | Network, security and evidence verifier |
| RD-OPEN-009 | Verify persistence intervals and loss windows, force-unlink, rejoin and import steps. | Platform and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md)

Product statements rest on the Microsoft Learn pages linked beside them, with
quotes recorded in `sources/claims/azure-managed-redis-platform.yaml`. Some
statements added at review have no quote yet; that file lists them under
`unverified`. An automated check on 2026-12-08 found every quote on its page.
No person has reviewed the sources. No Azure deployment, test or independent review is evidenced.
