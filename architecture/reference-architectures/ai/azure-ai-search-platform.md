---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure AI Search technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Offline example only. Azure tests NOT RUN |
| Version | 0.1 |
| Domain | AI, with data, networking, security and management dependencies |
| Owner | Platform service owner, unverified |
| Last reviewed | 2026-12-08, with repository context and source status below |

## Start here

Azure AI Search is a managed service that stores searchable copies of your
content and answers queries against them. Microsoft now calls it **Foundry IQ**,
and its documentation uses "Foundry IQ (Azure AI Search)"
([What is Foundry IQ?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)).
Look for that name when you create the service. The name covers both classic
search and agentic retrieval. This document says Azure AI Search.

Use this guidance if you will run a shared search platform for several data
producers and applications. It is not a design for one retrieval-augmented
generation (RAG) application. The [Search pattern](../../patterns/ai/search-standard.md)
covers a private Standard S1 service for push ingestion. Its
[runbook](../../runbooks/ai-search.md) describes synthetic indexing, access and recovery checks.
The application owner supplies the index schema, source records and query client.

**Warning: know these before you build.**

- Deleting an index cannot be undone, and the service has no self-service backup
  and restore. A delete lock does not protect indexes.
- A Serverless service cannot move to or from another pricing tier.
- The service runs in one region. A regional outage makes it unavailable.
- API key authentication is on by default. An admin key gives full read and
  write access to the data in every index.

### Decide

Your organisation supplies these. This document does not choose them.

| Input | Who supplies it |
| --- | --- |
| Data classification, permitted content, source permissions, and who may see which documents | Data owner |
| Region and data residency | Data and platform owners |
| Availability, query latency, freshness, recovery time objective (RTO) and recovery point objective (RPO) | Service owner |
| [Pricing model and tier](#pricing-models-and-tiers), capacity and budget | Platform and FinOps owners |
| Network paths, DNS and any public access exception | Network and security owners |
| Tag values | Governance and FinOps owners |

### Do

The platform team does these steps in order, with the owners above. They are a
recommended outline, not a tested runbook.

1. Record the inputs above. It worked when each has a named owner and a value.
2. Choose the pricing model and tier. It worked when the choice supports every
   private path and availability target you recorded.
3. For an approved trial, create the service with the GR-003 tags.
   The S1 example disables public network access and API key authentication at creation.
   Check the tags and both settings before connecting any clients.
4. Ask the network owner to add a private endpoint and private DNS.
   Verify that the service name resolves to a private address from the client
   network and a request from the public internet fails.
5. Assign Microsoft Entra roles. It worked when an
   authorised identity succeeds, an unauthorised identity is denied, and a
   request with an API key is refused.
6. Turn on a diagnostic setting and alerts. It worked when a test query appears
   in the logs and a test alert reaches its owner.
7. Create the index from definitions kept in version control, then load it. It
   worked when an authorised query returns the expected documents and a caller
   cannot see another consumer's documents.
8. Rebuild into a second test index from source. Keep the original available for rollback.
   Check the elapsed time against the agreed RTO. Compare results and access denials before switching clients.

### Terms

| Term | Meaning here |
| --- | --- |
| Index | The searchable content on the service, made of documents that follow a schema |
| Push | A producer's application uploads JSON documents to an index |
| Pull, indexer | An indexer is a crawler in the service that reads a data source and fills an index |
| Skillset | Optional processing that an indexer applies to content before indexing it |
| Replica, partition | A replica is a copy of the index that serves requests. A partition is storage |
| Private endpoint | A private address in your network for requests coming in to the service |
| Shared private link | A private connection going out from the service to another Azure resource |
| Classic search | A direct query against one index |
| Agentic retrieval | Retrieval planned across knowledge sources through a knowledge base |
| Knowledge API | The knowledge base and knowledge source interfaces used for agentic retrieval |
| SLA, SLO | Service-level agreement (Microsoft's) and service-level objective (yours) |
| GR, ADR | Repository guardrail and architecture decision record |
| WAF | Azure Well-Architected Framework |
| TBD | To be decided |

## Business need and platform outcome

The programme request asks for a reusable search technology platform
(SEA-SRC-001), not a workload-specific RAG design or service guide. The
recommended outcome is a governed index and query capability with clear
producer, consumer and operator boundaries. The request describes the programme
as approved. Its approval record, scope, sponsor and measurable outcomes were
not provided.

## Applicability and boundaries

Consider this platform for independently managed search indexes and queries
where data owners can define classification, permitted content and access.
Assess alternatives where you cannot demonstrate the required isolation,
residency, query capability or data handling. Workload-specific ingestion
pipelines, ranking, application responses and data governance decisions remain
external. Knowledge APIs are an option for assessment, not a committed service.

This document assumes that other owners provide enterprise identity,
connectivity, landing zone, telemetry and source data services. None is
verified. Required region, versions, capacity, quotas, data residency and source
permissions are unknown. Data and platform owners must decide these before a
variant is recommended.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Data producers administer or populate indexes, authorised applications query, and operators manage the platform. API versions, access model and eligibility TBD. | Platform, data and consumer owners TBD |
| Variants and prerequisites | Direct index/query and knowledge API paths are candidates, not supported variants. Data ownership, network, identity and classification prerequisites need agreement. | Platform and data owners TBD |
| Expectations | Availability, query latency, freshness, throughput, support, retention, RTO and RPO TBD. No service commitment. | Service owner and agreement unverified |
| Boundaries | The platform recommends service governance. Data owners own source and index content and access decisions. Consumers own queries and application behaviour. Escalation TBD. | Acceptance unverified |

## Requirements and traceability

Requirements taken from the request define scope. They are not independently
approved enterprise obligations. Repository guardrails apply within their scope.
Acceptance criteria and tests are missing unless stated.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| SEA-SRC-001 | Public-safe programme request, 2026-12-08 | Scope supplied. Approval record and requirement version unverified |
| SEA-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository source of truth, scope assessed below |
| SEA-SRC-003 | [Azure AI Search overview](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search) | Checked 2026-12-08. Classic search is generally available. Agentic retrieval is generally available with some capabilities in preview, and is region restricted. Support for the chosen features, region and versions remains unverified |
| SEA-SRC-004 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), 2026-12-07, and [AI pattern index](../../patterns/ai/README.md) | ADR status is Recommended. See the [Search pattern](../../patterns/ai/search-standard.md) for the offline scope |
| SEA-SRC-005 | [Reliability in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/en-us/azure/reliability/reliability-foundry-iq), [FAQ](https://learn.microsoft.com/en-us/azure/search/search-faq-frequently-asked-questions) | Checked 2026-12-08: backup, index deletion, replicas, zones, regions and SLA |
| SEA-SRC-006 | [Choose a pricing model and tier](https://learn.microsoft.com/en-us/azure/search/search-sku-tier) | Checked 2026-12-08: pricing models, tier changes and private access limits |
| SEA-SRC-007 | [What is Foundry IQ?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq) | Checked 2026-12-08: product name |
| SEA-SRC-008 | [Connect using roles](https://learn.microsoft.com/en-us/azure/search/search-security-rbac), [disable API keys](https://learn.microsoft.com/en-us/azure/search/search-security-enable-roles#disable-api-key-authentication), [managed identity connections](https://learn.microsoft.com/en-us/azure/search/search-how-to-managed-identities) | Checked 2026-12-08: authentication, roles and outbound identity |
| SEA-SRC-009 | [Create a private endpoint](https://learn.microsoft.com/en-us/azure/search/service-create-private-endpoint), [security overview](https://learn.microsoft.com/en-us/azure/search/search-security-overview) | Checked 2026-12-08: private access, DNS, TLS and encryption at rest |
| SEA-SRC-010 | [Document-level access control](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview), [security filters](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search) | Checked 2026-12-08: restricting results to permitted documents |
| SEA-SRC-011 | [Enable diagnostic logging](https://learn.microsoft.com/en-us/azure/search/search-monitor-enable-logging), [log data reference](https://learn.microsoft.com/en-us/azure/search/monitor-azure-cognitive-search-data-reference), [service management](https://learn.microsoft.com/en-us/azure/search/search-manage) | Checked 2026-12-08: log categories and contents |
| SEA-SRC-012 | [Plan and manage costs](https://learn.microsoft.com/en-us/azure/search/search-sku-manage-costs) | Checked 2026-12-08: billing units and premium features |
| SEA-SRC-013 | [Data import and ingestion](https://learn.microsoft.com/en-us/azure/search/search-what-is-data-import) | Checked 2026-12-15: push uses Search APIs to upload documents into an index. Pull uses indexers |

Validate the required capabilities, API version and region before recommending
classic search or agentic retrieval (SEA-SRC-003).

| Requirement ID and source | Acceptance | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- |
| SEA-REQ-001: Define producer, index and query interfaces (001, 003) | Versions, eligibility and acceptance TBD | Contract, SEA-DEC-001. [Push ingestion](../../patterns/ai/search-standard.md) | Consumer and data owner interface review missing |
| SEA-REQ-002: Control network and source paths (001, 002) | GR-001 applies to connected networks. Approved flows TBD | SEA-DEC-002, SEA-DEC-004. [Private Link](../../patterns/networking/privatelink-standard.md) needs a Search endpoint and DNS | DNS, positive/negative paths and source access tests missing |
| SEA-REQ-003: Protect indexed data, transport and access (002) | GR-002. Classification, TLS, keys and authorisation criteria TBD | SEA-DEC-002, security model | Access, encryption and data-isolation evidence missing |
| SEA-REQ-004: Allocate cost metadata (002) | GR-003 keys. Approved values TBD | SEA-DEC-003, SEA-DEC-004 | Tag and cost reconciliation missing. FinOps owner |
| SEA-REQ-005: Plan availability, index recovery and freshness (001) | SLO, RTO, RPO and freshness TBD | SEA-DEC-003, [index recovery and availability](#index-recovery-and-availability) | Recovery and re-index exercise missing. Operations and data owners |
| SEA-REQ-006: Govern scale, cost and operations (001) | Capacity, latency and budget TBD | SEA-DEC-003, SEA-DEC-004, operating model | Representative query/ingest load evidence missing |

Source suffixes refer to SEA-SRC IDs, and requirement suffixes below refer to
SEA-REQ IDs. This version 0.1 is the source of its SEA-REQ and SEA-DEC IDs.
Linked files are authoritative for their own IDs. The
[requirement trace](../../../docs/architecture/connectivity-desktop-ai/requirements.md#ai-search)
links the [Search standard](../../standards/ai-search.md) to configuration tests
and operating procedures. Record the tested revision before accepting any lab evidence.
Azure access, ingestion, load and recovery tests remain open.

## Platform architecture

### Topology and flows

Logical view, guidance, 2026-12-12, owner unassigned. This view separates Search authorisation from the delegated user's permission evaluation and optional ingestion and retrieval paths. Push and pull ingestion are alternative designs.
Editable source: [azure-ai-search-platform-logical.mmd](../../diagrams/azure-ai-search-platform-logical.mmd).
Solid arrows are required in this view. Dashed paths are conditional.

```mermaid
flowchart LR
  accTitle: AI Search indexing and query flows
  accDescr: A trusted app queries Search. A producer pushes documents or an indexer pulls records. Knowledge-base dependencies are optional.
  user["External: requesting user"]
  app["External: trusted query application"]
  entra["External: Microsoft Entra ID"]
  subgraph search["Search service trust boundary"]
    query["Search query interface"]
    index["Index and permission metadata"]
    indexer["Optional: indexer"]
    kb["Optional: knowledge base"]
  end
  source["External: source data"]
  producer["External: producer application"]
  models["Optional: model and skill endpoints"]
  remote["Optional: remote knowledge source"]
  ops["External: operator"]
  logs["External: approved monitoring"]
  user -->|"Request with user identity"| app
  app -->|"Obtain Search token"| entra
  app -->|"Query and delegated user token"| query
  query -->|"Search results"| app
  app -->|"Authorised results"| user
  query -->|"Evaluate supported permissions"| index
  index -->|"Matching documents"| query
  source -.->|"Provide records if selected"| producer
  producer -.->|"Push documents through Search API"| index
  indexer -.->|"Pull records from source if selected"| source
  source -.->|"Return records if selected"| indexer
  indexer -.->|"Populate index and permissions"| index
  app -.->|"Retrieve if selected"| kb
  kb -.->|"Query indexed content"| index
  index -.->|"Matching documents"| kb
  kb -.->|"Call approved model"| models
  models -.->|"Model response"| kb
  kb -.->|"Retrieve from approved remote source"| remote
  remote -.->|"Retrieved content"| kb
  kb -.->|"Grounded response"| app
  ops -->|"Manage definitions and access"| search
  query -->|"Approved metadata"| logs
```

The trusted application authorises Search requests and supplies a delegated user token where supported native filtering requires it. A producer application pushes documents through the Search API, or an indexer pulls records from an agreed source. Ingestion preserves source permissions, and optional retrieval dependencies have separate access rules.

Recommended flows:

- A producer pushes authorised data to an index, or an indexer pulls it from an
  agreed source.
- A consumer submits queries and receives results.
- An operator manages the service and index lifecycle.
- Operational signals go to external monitoring.

Assess source access, content processing, management, query and network
boundaries separately, each with its own permissions. Exact integration,
telemetry contents, regional placement and private paths are unverified. The
existing baseline and target deployment are unknown.

### Deployment paths

This view distinguishes the caller's private ingress, outbound indexing paths and optional query-time retrieval. Confirm tier, target, runtime and source permission support before use.

![AI Search private query path, optional indexer access to source storage, and optional knowledge-base model or remote-source paths.](../../diagrams/azure-ai-search-platform-deployment.drawio.svg)

Search remains outside the customer subnet. Target-owner approval and eligible private execution are needed for shared private links. Model calls and remote sources must be checked separately. The logical view describes the delegated user permission contract.

[Editable Draw.io source](../../diagrams/azure-ai-search-platform-deployment.drawio). This is guidance,
not evidence of deployment. Actual visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Building block | Role and requirements | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| Azure AI Search and indexes | Index and query capability, 001, 003, 005–006 | Direct interfaces. Versions and limits TBD | Platform owner TBD, SEA-SRC-003 |
| Knowledge API option | Potential alternative interface, 001, 003 | Agentic retrieval has some preview capabilities and region restrictions. Required feature, region and version support unverified | Platform owner TBD, SEA-SRC-003 |
| Source data and producers | Provide authorised content, 001–003, 005 | External data contract, freshness and permissions TBD | Data owner TBD |
| Identity, network and DNS | Bound management, data and source access, 002–003 | Enterprise dependencies. Support for the chosen configuration and DNS design unverified | Identity and network owners TBD |
| Monitoring and governance | Cost, service and capacity oversight, 004–006 | External telemetry, policy and cost reporting | Operations and governance owners TBD |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | The enterprise owner provides placement and scopes. The platform owner defines the service boundary | Placement and ownership TBD |
| Identity | The identity owner manages lifecycle, the data owner defines authorisation and consumers request access | Role assignments and custom roles TBD (SEA-SRC-008) |
| Networking | The network owner provides DNS, routing and controls. Source and consumer owners validate paths | Support for the chosen tier, sources and region unverified (SEA-SRC-006, SEA-SRC-009) |
| Governance | The governance owner supplies policies, exception process and tag values | Assignment, scope and authority unverified |
| Monitoring | The monitoring owner provides collection. The platform team triages service and capacity. Data owners triage ingestion and quality | Alert routing and retention TBD |

## Technical design and decisions

All decisions are recommendations local to this design, not accepted ADRs.
Versions, regions and data characteristics may change the choice, so check them.

### Pricing models and tiers

Choose this first, because it limits private access and availability
(SEA-SRC-006).

| | Dedicated | Serverless | Free (a limited tier) |
| --- | --- | --- | --- |
| Use for | Steady, predictable, high-use workloads | Infrequent, bursty or highly variable workloads | Small projects such as tutorials and development |
| Capacity and billing | Fixed hourly rate per search unit (replicas × partitions) and tier | Compute units used and indexed storage | One per subscription, no scaling |
| Idle cost | Billed while the service exists | No pre-provisioned or idle capacity charge | Not billed |
| Inbound private endpoint | Available | Verify before relying on it | Not available |
| Outbound shared private link | Available, except on S3 High Density (S3 HD) | Not available | Not available |
| Private indexer execution | Basic and higher, with conditions below. Not on S3 HD | Not available | Not available |
| SLA | Needs two or three replicas | Read and write SLA included | None |
| Tier changes | In place between Basic, S1, S2 and S3 only, subject to target limits and regional capacity | No migration to or from other tiers | See the note below |

Dedicated tiers are Basic, Standard (S1, S2, S3), S3 HD and Storage Optimized
(L1, L2). To make a change that is not supported in place, create a new service,
move the content to it, then delete the old service when it is no longer needed.

Where indexers need private paths, use a Dedicated tier of Basic or higher, but
not S3 HD:

- For indexers without a skillset, private execution is available on those
  tiers.
- For indexers with a skillset, check eligibility by workload, region and
  service creation date. On Basic or S1 with a shared private link, the service
  must be created after 3 April 2024 in a high-capacity region.

The Free tier also lacks managed identity for indexer connections,
customer-managed keys, the IP firewall and availability zones. The service might
be deleted after periods of inactivity.

### Decisions

| Decision ID | Requirements | Recommendation and trade-off | Status / owner |
| --- | --- | --- | --- |
| SEA-DEC-001 | 001, 003 | Assess direct index/query as a bounded base interface, and assess knowledge APIs separately. Direct access offers explicit index control. Another interface adds dependencies, and some of its capabilities are in preview. | Recommended. Platform and data owners TBD |
| SEA-DEC-002 | 002–003 | By default, use least privilege, [Microsoft Entra roles with API keys disabled, managed identities, private endpoints and disabled public access](#identity-and-network-defaults). Use private paths for source access too. Record exceptions. Isolation adds integration and DNS complexity. | Recommended. Security and network owners TBD. ADR-0001 is Recommended |
| SEA-DEC-003 | 004–006 | Agree index lifecycle, capacity, cost and recovery with data owners. A central service simplifies governance but creates contention and shared failure exposure. | Recommended. Service and data owners TBD |
| SEA-DEC-004 | 002, 004, 006 | Choose the [pricing model and tier](#pricing-models-and-tiers) before the private access design. A Serverless choice cannot be migrated. | Recommended. Platform, network and FinOps owners TBD |

### Identity and network defaults

These are the starting position for SEA-DEC-002. Record every exception with the
reason, compensating controls, accountable approver, and review or expiry date.

**Callers** (SEA-SRC-008):

- Use Microsoft Entra ID with role-based access. Give producers Search Index
  Data Contributor and consumers Search Index Data Reader, scoped to one index.
  At service scope these roles reach every index. The Azure portal cannot assign
  roles at index scope, so use another tool.
- Owner, Contributor and Search Service Contributor can retrieve admin keys.
  Search Service Contributor also manages indexes and other objects. Grant these
  roles only to trusted operators, because they control index deletion.
- Assign and test roles, then
  [disable API key authentication](https://learn.microsoft.com/en-us/azure/search/search-security-enable-roles#disable-api-key-authentication)
  (`disableLocalAuth`). This needs Owner or Contributor. The service then
  refuses data requests that pass an API key.
- If a consumer cannot use Microsoft Entra ID, record the exception. Follow the
  GR-002 fallback: least privilege, an approved managed secret store, restricted
  access, rotation and monitoring.

**Indexers and other outbound connections:** use a managed identity for data
source and enrichment connections where the target supports it. Otherwise apply
the same GR-002 fallback to connection strings and keys.

**Network** (GR-001, SEA-SRC-009):

- Add a private endpoint and disable public network access. Use the private DNS
  zone `privatelink.search.windows.net`.
- From each client network, check that `<service-name>.search.windows.net`
  resolves to a private address. Check that a public request fails.
- An inbound private endpoint does not secure outbound connections. Use shared
  private links only for supported targets, tiers and execution environments.
  Obtain target-owner approval and prove connectivity from the actual runtime.
  Record each unsupported path as a blocked variant or an approved exception.
- With a private endpoint, the Azure portal can only reach index data and
  definitions from inside the virtual network.
- Free has no private endpoint. On Serverless, a network security perimeter
  controls the public endpoint but does not create private connectivity.

**Agentic retrieval paths.** Follow the [network security guidance](https://learn.microsoft.com/azure/search/agentic-retrieval-network-security).
Inventory the caller-to-Search path, source ingestion, skill processing and
billing, auxiliary storage, query-time vectorization, knowledge-base planning
and remote sources separately. The trusted-services exception does not admit
agent MCP tool calls. Where the documented network security perimeter option
is chosen, it permits network traffic from managed identities in the named
subscription, not only the project. RBAC still applies. This is not Private
Link. S3 HD and Serverless cannot use outbound shared private links or private
indexer execution. Do not treat remote SharePoint as private ingress or a
shared private link target. A firewall or managed identity is not proof of a
private path. Test denied paths independently (SEA-DEC-004).

**Encryption** (SEA-SRC-009): the service uses TLS 1.2 or 1.3 in transit and
encrypts data at rest with service-managed keys by default. Use customer-managed
keys only under the GR-002 conditions.

**Documents within an index:** permission to query an index does not by itself
restrict individual documents. Where consumers or users must not see each
other's documents, choose one (SEA-SRC-010):

- Separate indexes or services. Pick this for separate tenants or consumers.
- Native permission filtering. The [query-time access guidance](https://learn.microsoft.com/azure/search/search-query-access-control-rbac-enforcement)
  distinguishes the Search-authorised caller and delegated user's token for
  document permissions. Supported SharePoint, ADLS Gen2 and standard Blob
  permission filtering is generally available in the 2026-10-01 data-plane API.
  Purview label enforcement remains preview. Verify the exact source and
  surface (direct query, knowledge base or MCP). Do not assume their contracts
  are interchangeable.
- Security filters. Pick this for a custom identity system. This is a string
  filter, not authorisation by the service. A trusted application must
  authenticate users, apply the filter to every query and prevent bypasses.

Test two users with disjoint grants, a revoked grant with no alternate grant,
missing and invalid delegated tokens, and direct-query bypass attempts. Allow
for permission metadata propagation and caches. The application must fail
closed on authorization errors, not retry with elevated read or an unfiltered
query. Restrict elevated read to authorised administrative investigations.
Record source and API-specific permission evidence (SEA-SRC-010).

### Index recovery and availability

The service has no built-in backup and no self-service backup and restore, and
index deletion cannot be undone (SEA-SRC-005). Before production:

1. Keep the source data from which each index can be rebuilt, or a tested
   export. Microsoft publishes `index-backup-restore` samples that save an index
   definition and its documents to JSON files. Review their limitations and test
   a restore before relying on them.
2. Keep definitions of indexes, indexers, data sources, skillsets, synonym maps
   and role assignments in version control, without secrets.
3. Restrict who can delete indexes and the service. A delete lock protects the
   service resource, not indexes or documents.
4. Time a full rebuild and compare it with the agreed RTO. It passes when the
   same queries return the expected documents within that time.

**SLA.** In the Dedicated model, the SLA needs two replicas for read workloads
and three for read-write workloads. Every Serverless service has a read-write
SLA. The Free tier has no SLA.

**Zones.** A Dedicated service is zone redundant when it is Basic or higher, has
at least two replicas and is in a region with availability zone support.
Serverless manages this for you in supported regions. Exact zone placement is
not guaranteed. Writes not yet replicated might be lost if the primary replica's
zone fails.

**Regions.** The service does not replicate indexes or fail over between
regions. Regional resilience needs a second service in another region. Your
organisation must plan its index synchronisation, request routing, failover and
capacity, or accept the outage risk.

### Alternatives and variants

| Option | IDs | Fit and impact |
| --- | --- | --- |
| Direct indexing and query | 001, 003, DEC-001 | Explicit producer and consumer contracts. Data and query owners manage their own integration. |
| Knowledge API option | 001–003, DEC-001–002 | Consider where its verified capabilities meet needs. Check feature status, version, region, boundaries and extra dependencies first. |
| Separate service or alternative technology | 002–006, DEC-001–004 | Consider for differing isolation, cost or residency requirements. More operational overhead. No selection made. |

## Security and threat model

No formal threat model or risk acceptance was found. The security owner is to
assess with platform and data owners. The following mitigations are
recommendations.

| Risk / asset and boundary | Requirements and controls | Mitigation / owner | Verification and residual risk |
| --- | --- | --- | --- |
| SEA-T01: unauthorised index administration or query | 002–003, GR-001/002 | Entra roles per index, API keys disabled, restricted delete rights, private access, and separate indexes or tested document filtering. Security and identity owners | Access, denial, API key rejection and cross-tenant tests missing. Cross-consumer exposure unaccepted |
| SEA-T02: sensitive data, index contents or logs cross privacy/residency boundary | 003, GR-002 | Classify source and index content. Review regional handling, retention, permissions and log access. Data owner | Data-flow and provider terms review missing. Residual residency/privacy risk unaccepted |
| SEA-T03: public or untrusted source content contaminates results | 001, 003, no specific guardrail identified | The data owner reviews provenance, ingestion permission and content lifecycle. The consumer treats results as untrusted | Source and result validation missing. Injection and misinformation risks unaccepted |
| SEA-T04: index loss, stale data or quota exhaustion | 005–006, no specific guardrail identified | Retain source data or a tested export, since deleted indexes cannot be recovered (SEA-SRC-005). Agree refresh and capacity procedures. Data and operations owners | Rebuild, freshness and load tests missing. Loss and availability risk unaccepted |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–006 | [Search pattern](../../patterns/ai/search-standard.md) in the [AI pattern index](../../patterns/ai/README.md) | One Standard S1 service with a system identity. The data owner tests push ingestion and document access. Indexers, agentic retrieval and failover need separate designs. |
| 002–003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md): Recommended | Network design input, not a service pattern or proof of service-specific support. |

## Well-Architected Framework and evidence

This is a platform-level assessment, not certification. SEA-SRC-003 supports
high-level service scope, not the recommendations below.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005–006, DEC-003–004 | No built-in backup, so index reconstruction depends on sources and freshness or a tested export. Single region. Recovery objectives and exercise missing |
| Security | 002–003, DEC-002 | Shared index access and source flows need isolation, privacy and residency verification |
| Cost Optimization | 004, 006, DEC-003–004 | Shared capacity reduces duplication but complicates cost attribution. Budget unknown |
| Operational Excellence | 005–006, DEC-003 | Central operations need source-owner hand-offs, monitoring and index lifecycle runbooks |
| Performance Efficiency | 001, 006, DEC-001, DEC-003 | Ingest/query contention, scale and quota need representative tests. No targets agreed |

See [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars).

**Cost drivers** to estimate (SEA-SRC-012):

- search units (Dedicated), or compute units and indexed storage (Serverless)
- AI enrichment, image extraction and vectorisation, including model charges
- semantic ranker and agentic retrieval, including model tokens
- shared private links, private endpoints and data traffic
- storage for knowledge stores, debug sessions or enrichment caches (preview)
- Key Vault for customer-managed keys, and your log destination

Before selection, request evidence-verifier review of required feature status,
interface versions, region, networking, identity, quotas, privacy and
residency. No independent review is claimed.

## Operating model and consumer lifecycle

| Activity | Platform responsibility, recommended | Consumer / dependency responsibility and gap |
| --- | --- | --- |
| Onboarding | Validate access, capacity and service prerequisites | The data owner supplies classification, source permissions and index contract. The consumer validates the query interface using the [access procedure](../../runbooks/ai-search.md#check-access) |
| Operations | Monitor service, ingestion failures, capacity, cost and incidents | The data owner monitors quality and freshness. The consumer owns query behaviour. Targets and incident routing TBD |
| Change and transition | Assess API, schema, index and dependency changes, and plan staged rollout | Data and consumer owners test compatibility, migration and rollback. Triggers and approvals TBD. Agree recovery when rollback is not possible |
| Exceptions and deprecation | Record scope, reason, compensating controls, approver, expiry/review and notice | The risk owner explicitly accepts. Schedule and approvals missing |
| Offboarding | Revoke access and retire indexes after authorisation | The data owner determines retention, export, deletion and source reconciliation. Evidence missing |

### Logging and alerts

Activity logs are collected automatically. Resource logs need a diagnostic
setting that you create (SEA-SRC-011).

- Send resource logs and the Activity log to your approved destination.
- Alert on index deletion, service deletion, authentication setting changes,
  network changes and role changes.
- Restrict log access. Resource logs record query parameters, which may contain
  sensitive text.
- Do not rely on audit logs to name the caller. They do not include user or
  group identities.

## Deployment and guardrails

| Requirements | Pattern / component | Entry point, inputs and evidence |
| --- | --- | --- |
| 001–006 | [Search service module](../../../infra/terraform/modules/ai/ai-search/README.md) | The [example](../../../infra/terraform/examples/ai-search/README.md) takes the service name, region, resource group, tags, replicas and partitions. Inspect the [module tests](../../../infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl). The network owner supplies the endpoint and DNS. |

Use a separate state key for the service. Keep cross-domain composition in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
The registry endpoint example cannot supply a Search endpoint.
Use the [rebuild procedure](../../runbooks/ai-search.md#rebuild-an-index) to check
the new index against the source data before switching clients.

| Requirement / guardrail | Checkov | OPA and unit tests | Azure Policy / assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | [Public access check](../../../infra/policy-as-code/checkov/ai-search/checks/GR_001_aisearch_network.py) | [Rule](../../../infra/policy-as-code/opa/ai-search/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/ai-search/GR_001_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/ai-search/GR-001-ai-search-public-access.json). Assignment unverified | Partial. Public access setting on the Search service only. Network owners verify endpoint approval, DNS and allowed and denied client paths. |
| 003 / [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Search-specific check not identified | Search-specific policy/test not identified | Definition and assignment unverified | Encryption, TLS, identity and keys need evidence from the deployed service. Security and policy owners |
| 004 / [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Search-specific check not identified | Search-specific policy/test not identified | Definition and assignment unverified | Taggability, values and allocation need verification. FinOps and policy owners |

The [offline checks](../../../docs/architecture/connectivity-desktop-ai/validation.md)
cover planned public access and policy structure. Policy owners must verify
the Azure Policy alias, assignment and enforcement in the approved environment.
Terraform checks the supplied tag values. Cost allocation still needs evidence.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) and the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| SEA-REQ-003, SEA-T01 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), SEA-STD-004 | [GR-004 definition](../../../infra/policy-as-code/azure-policy/ai-search/GR-004-ai-search-local-auth.json), matching Checkov and OPA check disableLocalAuth. Effect is Audit. Aliases, assignment and enforcement are unverified. Prove key rejection and approved Entra access separately. |
| SEA-REQ-003/005 | [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) and [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md), SEA-STD-003/005/008/009 | Verify index/document grants, log contents, source locations and timed rebuild. No document-permission proof follows from the auth flag. |
| SEA-REQ-001/006 | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), SEA-STD-010–013 | Check supported API, approved changes and drift. [Source review](../../../docs/architecture/connectivity-desktop-ai/evidence-review.md) is bounded to the offline profile. |

## Promotion gates and acceptance

Recommended gates require repository owner agreement. All remain open.

| Gate | Required evidence | Reviewers / outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open issues reviewed | Platform architect and owner, unverified |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted separately | Architecture, security, engineering and operations. No acceptance |
| Deployable | Pattern, root, controls, tests, versions and operating arrangements verified | Engineering, security and operations. No acceptance |
| Environment authorisation | Separately verify actual region, configuration, policy assignments, handover and deployment authority | Environment and service owners. No evidence |

Approval, deployability and deployment are distinct.

## Validation checklist

- [ ] Confirm requirements, acceptance criteria, traceability and source revision.
- [ ] Agree contract, enterprise responsibilities and service expectations.
- [ ] Review threat model, guardrails, residual risks and all five WAF pillars.
- [ ] Verify product features, preview status, versions, region, patterns and control tests.
- [ ] Accept lifecycle, recovery, promotion and environment-specific evidence.

On 2026-12-08, `scripts/check_links.py` and `scripts/check_claims.py` were used
to check links and quoted source text. No product tests, Azure operations,
rendered diagrams or formal review were run. The exact tested repository
revision is unrecorded.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| SEA-OPEN-001 | 001–006, DEC-001–004 | Confirm programme approval record, scope, owners, service contract and targets | Programme and platform owners | Agreement and dated review TBD. Open |
| SEA-OPEN-002 | 001–003, DEC-001–002, DEC-004 | Verify required classic search and agentic retrieval features, including preview status, by region and version. Review networking, identity, quotas, privacy and residency with primary sources and evidence-verifier | Platform and evidence verifier | [Source review](../../../docs/architecture/connectivity-desktop-ai/evidence-review.md) covers the offline variant. Confirm regional support. Open |
| SEA-OPEN-003 | 002–004, T01–T03 | Threat model, source trust, control implementation, tests and risk acceptance | Security, data, engineering and policy owners | Assessment and test evidence TBD. Open |
| SEA-OPEN-004 | 005–006, DEC-003–004 | Agree freshness, source of truth, capacity, recovery (including regional loss), cost and deployment/state ownership | Service, data and engineering owners | [Runbook](../../runbooks/ai-search.md) available. Owner agreement and exercises outstanding. Open |
| SEA-OPEN-005 | All | Inspect existing logical and deployment views. Review sources, links and traceability revision | Architecture owner | Editable and rendered artefacts exist above. Semantic and rendered visual inspection remain pending. See the [bounded offline checkpoint](../../../docs/architecture/connectivity-desktop-ai/validation.md). Open |

## Related artefacts and sources

- [AI domain patterns](../../patterns/ai/README.md). No AI service guide or selection guide identified.
- [ADR catalogue](../../standards/decisions/README.md). No accepted Search-specific ADR identified.
- [Guardrails](../../standards/all-resources/), with the lifecycle gaps above.
- [Azure AI Search overview](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search), checked during authoring 2026-12-08.
- No consuming workload architecture identified. Consumers own composition.
