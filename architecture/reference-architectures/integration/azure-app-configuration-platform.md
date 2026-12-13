---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure App Configuration platform reference architecture

This is a design for offering Azure App Configuration stores to workload teams.
A store holds application settings and feature flags that applications read at
run time. Use it if you run the platform that provides stores, or consume one.
Nothing here is deployed or approved.

1. Read the [irreversible choices](#irreversible-choices-and-data-loss).
2. Decide the store boundary, tier, network exposure, replication, encryption
   key and soft-delete retention. See the
   [design decisions](#technical-design-and-decisions).
3. Follow the [first deployment](#first-deployment) steps in a non-production
   environment.

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Integration, with dependencies on identity, networking, security and management |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

Product statements rest on quotes held in the
[facts file](../../../sources/claims/azure-app-configuration-platform.yaml).
No person has approved the sources, so `sources_checked` is not set. Statements
marked "unverified" have no confirmed source. Statements marked "recommended"
are design recommendations, not Microsoft requirements.

## Business need and platform outcome

A shared way to offer configuration stores is recommended, so that workload
teams do not each design access, networking and recovery. The repository
coverage register lists this capability (APPCS-SRC-017). No business case,
baseline, funding or approval evidence has been supplied.

## Applicability and boundaries

[App Configuration](https://learn.microsoft.com/azure/azure-app-configuration/overview)
centrally manages application settings and feature flags [APPCS-SRC-001]. It
complements Key Vault, which stores application secrets [APPCS-SRC-001]. Use
this design for settings and flags that applications read at run time. It is not
an application's configuration schema, a secrets store or a general data store.

The adopting organisation supplies region, naming, tag values, targets,
approvals and risk acceptance. It also supplies the soft-delete retention
period and the observation window before access keys are disabled. No existing
or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner |
| --- | --- | --- |
| Consumers and interfaces | Applications and pipelines use the data interface through provider libraries or software development kits (SDKs). | Platform and consumer roles. Agreement unverified. |
| Variants and prerequisites | Variants by tier, network exposure and replication. Identity, network, Domain Name System (DNS) and a log destination are prerequisites. | Platform, identity and network roles. |
| Expectations | Availability, recovery objectives, support hours and request budget are not set. | Service and business owners to agree. |
| Responsibilities | Platform owns store provisioning, access, networking and recovery settings. Consumers own keys, labels, values, feature-flag behaviour and application fallback. | Recommended split, unverified. |

## Irreversible choices and data loss

Read this before creating or changing a store.

- **Soft-delete retention is set only when the store is created** and cannot be
  changed afterwards [APPCS-SRC-006]. The Azure CLI reference gives a value from
  0 to 7 days for `--retention-days` [APPCS-SRC-020]. The default is unverified.
  Recommended: base the choice on how long it could take to notice a deletion,
  against how long the name can stay locked.
- **Purge protection cannot be disabled once enabled** [APPCS-SRC-006].
- **A deleted Standard or Premium store keeps its name reserved** for the
  retention period [APPCS-SRC-003]. Only a purge frees it early, and purge
  protection blocks the purge [APPCS-SRC-003]. After a purge, allow one hour
  before creating the store again [APPCS-SRC-003].
- **Disabling access key authentication deletes all access keys.** Running
  applications that use them then fail [APPCS-SRC-009]. Enabling it again makes
  new keys, and the old keys still fail [APPCS-SRC-009]. Do the
  [checks before disabling access keys](#checks-before-disabling-access-keys)
  first.
- **Downgrading to a non-production tier, such as Free, is not supported**
  [APPCS-SRC-003].
- **Recovering a soft-deleted store does not restore** role assignments, managed
  identities, Event Grid subscriptions or private endpoints. You must recreate
  them [APPCS-SRC-006].
- **Replicas are not a backup.** They give no historical recovery point for
  unwanted changes or deletions [APPCS-SRC-004]. Keep an exported, independent
  copy (see [backup export and restore](#backup-export-and-restore)).
- **With customer-managed keys, data cannot be decrypted** if the store identity
  loses authorisation to unwrap the key [APPCS-SRC-011]. The same applies if the
  key is permanently deleted or the key version in use expires [APPCS-SRC-011].

**API retirement:** control plane preview API versions are deprecated 90 days
after a newer preview or stable version is released. A deprecated version stops
working [APPCS-SRC-013]. Check the API versions that tools and modules use.

## Requirements and traceability

APPCS-REQ-001 to APPCS-REQ-006 are **design requirements** derived from the
coverage register and repository guidance. They are not a signed requirements
baseline.

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| APPCS-REQ-001 | Provide central settings and feature flags (APPCS-SRC-017, 001). | APPCS-D5, D7 | Consumer read and release tests, not run. |
| APPCS-REQ-002 | Control access and network paths (APPCS-SRC-017, GR-001, GR-002). | APPCS-D1, D2, D6 | Allowed, denied and DNS tests, not run. |
| APPCS-REQ-003 | Recover from deletion, bad change and regional failure (APPCS-SRC-017). | APPCS-D3, D4, D5 | Restore, rollback and failover tests, not run. |
| APPCS-REQ-004 | Stay within request and storage limits and allocate cost (GR-003). | APPCS-D7 | Load profile, alert and tags, unverified. |
| APPCS-REQ-005 | Define ownership, monitoring and lifecycle (APPCS-SRC-017). | APPCS-D8 | The [configuration procedure](../../runbooks/app-configuration-operations.md) exists. Alerts and live rehearsal remain open. |
| APPCS-REQ-006 | Trace implementation and controls before promotion (APPCS-SRC-018). | APPCS-D8 | A store module and mock plan tests exist. Runtime and automated guardrail enforcement remain separate. |

## Platform architecture

### Topology and flows

Logical view, version 0.4, 2026-12-08, guidance maturity, owner unverified. It
shows where configuration data, management and recovery flows cross trust
boundaries. Editable source:
[app-configuration-platform-logical.mmd](../../diagrams/app-configuration-platform-logical.mmd).
Solid arrows are primary flows. Dotted arrows are supporting or optional flows.
The diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  apps["External: consumer applications"]
  pipeline["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  arm["External: Azure Resource Manager"]
  pe["Recommended default: private endpoint and private DNS"]
  subgraph region["Trust boundary: App Configuration, primary region"]
    store["Configuration store: settings, feature flags, snapshots"]
  end
  replicape["Optional: private endpoint and DNS in replica region"]
  replica["Optional: replica in another region"]
  vault["External: Key Vault for secrets and any customer-managed key"]
  export["Recommended: independent exported copy"]
  logs["External: Azure Monitor and alerts"]

  apps -->|"read configuration"| pe
  pipeline -->|"write configuration"| pe
  pe -->|"private connection"| store
  pipeline -->|"manage resource"| arm
  arm -->|"apply resource settings"| store
  entra -.->|"authentication"| store
  apps -.->|"resolve secret reference"| vault
  store -.->|"wrap and unwrap key, optional, network path unverified"| vault
  store -.->|"asynchronous replication"| replica
  replica -.->|"asynchronous replication"| store
  apps -.->|"failover reads"| replicape
  replicape -.->|"private connection"| replica
  pipeline -.->|"read for export"| pe
  pipeline -.->|"write exported copy"| export
  store -.->|"metrics and resource logs"| logs
```

In words:

- A pipeline writes configuration through a private endpoint. It manages the
  store resource through Azure Resource Manager (ARM).
- Applications read through the private endpoint.
- For a Key Vault reference, the application loads the secret from Key Vault
  itself and needs permission there [APPCS-SRC-002].
- With a customer-managed key, the store calls Key Vault to wrap and unwrap its
  key [APPCS-SRC-011].
- An optional replica serves another region, through its own optional private
  endpoint (APPCS-D4).
- The pipeline reads the store and keeps an exported copy outside it.

### Components, standards and interfaces

Use the [App Configuration standard](../../standards/app-configuration.md) alongside the
[guardrails](#deployment-and-guardrails) for every resource.

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Configuration store | Settings and flags, APPCS-REQ-001. Access is controlled per store [APPCS-SRC-003]. | `Microsoft.AppConfiguration/configurationStores`. | Platform. Consumers own contents. |
| Replica | Availability, APPCS-REQ-003. | Child resource of the store [APPCS-SRC-015]. | Platform. |
| Identity and authorisation | APPCS-REQ-002. | Microsoft Entra ID, managed identities and data roles. | Identity and platform. |
| Network and DNS | APPCS-REQ-002. | Private endpoint and private DNS. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended. | Network. |
| Key Vault | Secrets and any customer-managed key, APPCS-REQ-002. | [Private Key Vault pattern](../../patterns/security/private-key-vault.md). | Security and consumers. |
| Telemetry | APPCS-REQ-005. | Diagnostic setting, metrics and alerts. | Platform and monitoring. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement and policy. Platform sets store boundaries. | Region and replica region availability unverified. |
| Identity | Platform assigns data roles. Consumers manage application identities. | Roles and reviews not agreed. |
| Networking | Network team provides endpoints and DNS. Consumers test clients. | End-to-end resolution untested. |
| Delivery | Pipelines need a private network path to the store (APPCS-D2). See [deployment path](#deployment-path-for-a-private-store). | Runner placement and tool not decided. |
| Monitoring | Platform handles store incidents. Consumers handle application symptoms. | Destination, retention and routing not set. |

## Technical design and decisions

These are recommendations, not accepted decisions or ADRs.

| ID | Requirements | Recommended choice and trade-off |
| --- | --- | --- |
| APPCS-D1 | APPCS-REQ-002 | Use Microsoft Entra ID with managed identities. Create new stores with access keys disabled. Access keys are enabled by default [APPCS-SRC-009]. For an existing store, move every client first, then pass the [checks](#checks-before-disabling-access-keys). Read the [template access warning](#template-access-warning). |
| APPCS-D2 | APPCS-REQ-002 | By default, use a private endpoint and explicitly disable public network access, per GR-001. Adding an endpoint denies public network data requests by default [APPCS-SRC-007], but do not rely on that default. Any public store needs a recorded reason, compensating controls, accountable approver and expiry date. This adds DNS and pipeline dependencies. |
| APPCS-D3 | APPCS-REQ-003 | Use Standard or Premium for production. Set retention at creation. As Microsoft recommends, use soft delete and turn on purge protection [APPCS-SRC-004]. Purge protection cannot be disabled afterwards [APPCS-SRC-006]. Export configuration as an independent copy. |
| APPCS-D4 | APPCS-REQ-003 | Add geo-replication where a regional outage must not stop reads, and use App Configuration providers. Where those reads are private, use a private endpoint and DNS design in each replica region. Replicas and extra endpoints add cost, except that the Premium daily charge includes one replica [APPCS-SRC-003]. |
| APPCS-D5 | APPCS-REQ-001/003 | Release through source control and snapshots with progressive exposure. Avoid direct production edits and keep a last-known-good snapshot [APPCS-SRC-002]. A snapshot is a named, immutable subset of a store's key-values [APPCS-SRC-027]. |
| APPCS-D6 | APPCS-REQ-002 | Keep secrets in Key Vault. Never put access keys or connection strings in client applications. |
| APPCS-D7 | APPCS-REQ-001/004 | Use a separate store for each environment that needs different permissions [APPCS-SRC-003]. Cache values and set refresh intervals deliberately. |
| APPCS-D8 | APPCS-REQ-005/006 | Establish ownership, diagnostic settings, alerts and control evidence before promotion. |

App Configuration providers are Microsoft's client libraries. They include
caching, retry and replica failover [APPCS-SRC-002].

### First deployment

Recommended order for a new private store. It has not been tested.

| Step | Who | It worked when |
| --- | --- | --- |
| 1. Record the name, region, tier, retention period and purge protection choice. | Platform, with the service owner | The choices are approved. |
| 2. Create the store with access keys disabled (`--disable-local-auth true`), `--arm-auth-mode pass-through`, the chosen `--retention-days` and, if chosen, `--enable-purge-protection true` [APPCS-SRC-020]. Disable public network access. | Contributor or Owner [APPCS-SRC-008] | `az appconfig credential list` returns an empty list [APPCS-SRC-009]. |
| 3. Create the private endpoint and DNS. See [networking](#networking). | Network team | The store name resolves to a private address, and a public data request is denied. |
| 4. Create a diagnostic setting for audit and HTTP request logs. | Platform and monitoring | The store lists the setting [APPCS-SRC-016]. |
| 5. Assign data roles. Wait up to 15 minutes [APPCS-SRC-010]. | Owner or User Access Administrator [APPCS-SRC-010] | An assigned identity can read, and an unassigned identity cannot. |
| 6. Write configuration from inside the network with Microsoft Entra ID. | Pipeline identity with App Configuration Data Owner | The values are listed and the write appears in the `AACAudit` table [APPCS-SRC-016]. |
| 7. If required, add replicas and their endpoints (APPCS-D4), then a [customer-managed key](#encryption). | Platform, network and security | Each replica name resolves privately. `az appconfig show --query "encryption"` shows the key [APPCS-SRC-011]. |
| 8. Create the alerts, take an export and restore it into a test store. | Platform | Each alert has an owner, and the test store matches. |

The permissions needed for steps 3 and 4 are unverified.

### Identity and access

- Give read-only applications App Configuration Data Reader [APPCS-SRC-010].
- Applications that write need App Configuration Data Owner [APPCS-SRC-010].
- Owner, Contributor and App Configuration Contributor can enable access key
  authentication and read the keys. That gives data access [APPCS-SRC-010].
  Restrict those roles.
- Microsoft recommends Azure Policy to stop those roles enabling access keys
  [APPCS-SRC-010]. See [guardrails](#deployment-and-guardrails).
- A data role assignment can take up to 15 minutes to propagate
  [APPCS-SRC-010].
- The store resource has a property that disables all authentication methods
  other than Microsoft Entra ID [APPCS-SRC-014].
- Azure CLI data commands use access keys by default [APPCS-SRC-021]. Add
  `--auth-mode login` to use Microsoft Entra ID.

#### Template access warning

The ARM authentication mode controls how ARM templates, Bicep and Terraform
reach key-values. There are two modes [APPCS-SRC-008]:

- **Pass-through** (recommended by Microsoft): the deployment identity needs App
  Configuration data roles as well as ARM roles.
- **Local** (for backward compatibility): uses access keys. If access keys are
  disabled, templates and Terraform cannot read or write key-values.

Which mode a store gets by default is unverified. Check it in the portal under
**Settings**, **Access settings**. If templates or Terraform write key-values,
set pass-through and test the pipeline's data role before disabling keys.

#### Checks before disabling access keys

Do not disable access keys on an existing store until all of these pass. The
observation window must cover the least frequent client, such as a monthly job.

1. Split the **HTTP Incoming Request Count** metric by `AuthenticationScheme`.
   Over the window, `HMAC` (access key) requests are zero [APPCS-SRC-016].
2. If any remain, query `AccessKeyId` in the `AACHttpRequest` table to find the
   key used. This needs a diagnostic setting. The logs are aggregated, so some
   caller details can be lost [APPCS-SRC-016].
3. Check the client inventory with each owner, including scripts that call the
   Azure CLI without `--auth-mode login`.
4. Disable keys in a non-production store first and test its clients.

If a client fails afterwards, move it to Microsoft Entra ID. If that cannot be
done quickly, enable access keys again and give the client a **new** key
[APPCS-SRC-009].

### Networking

- Private endpoints need the Developer, Standard or Premium tier
  [APPCS-SRC-007].
- Service endpoints are not supported [APPCS-SRC-007].
- The private DNS zone in Azure public cloud is `privatelink.azconfig.io`
  [APPCS-SRC-024]. Other clouds use other names.
- Each replica gets its own DNS record, named
  `<AppConfigurationStoreName>-<ReplicaName>.privatelink.azconfig.io`
  [APPCS-SRC-007].
- Clients keep using the normal store address, not the `privatelink` one
  [APPCS-SRC-007].
- Recommended: the network team owns the zone and its virtual network links.
- **Before linking the zone**, find stores that clients on that network reach
  publicly but that have private endpoints elsewhere. The zone can answer
  `NXDOMAIN` (name not found) for them [APPCS-SRC-024]. Assess the Fallback to
  Internet option case by case, per GR-001.
- One private endpoint reaches all replicas. Private endpoints are regional, so
  this might not keep connectivity during a regional outage [APPCS-SRC-007].
  Use an endpoint per replica region where APPCS-D4 requires it, and test name
  resolution during a simulated regional loss.
- With private-only access, deployments that reach store data over public
  networks are blocked [APPCS-SRC-008].
- Test that a data request from a public network is denied.

### Deployment path for a private store

Recommended, and not yet tested:

1. Manage the store and replicas through Azure Resource Manager.
2. Write key-values and feature flags from a pipeline runner inside a network
   that resolves and reaches the private endpoint.
3. Use a data interface client (SDK or tool, not chosen) that signs in with
   Microsoft Entra ID.
4. Give the pipeline identity App Configuration Data Owner on that store only.

If ARM templates, Bicep or Terraform must write key-values instead, Microsoft
requires all of these [APPCS-SRC-008]:

1. Set up an Azure Resource Management private link.
2. Set the store's ARM authentication mode to pass-through.
3. Enable Azure Resource Manager private network access on the store.
4. Run the deployments through that private link.

**Warning:** this private link can currently be applied only at the root
management group, so it affects the whole tenant [APPCS-SRC-026]. Get the
tenant owner's approval. The tool choice and this path are open
(APPCS-OPEN-005).

### Client applications

A connection string in a client application risks exposing the store access key
publicly [APPCS-SRC-002].

Microsoft's recommended approach for client applications is Azure Front Door
integration [APPCS-SRC-002]. It is in preview [APPCS-SRC-004]. Configuration
exposed that way is public with no authentication [APPCS-SRC-012].

**This design departs from that guidance:** do not depend on the preview for
production. Use a proxy service that the workload operates, which Microsoft
gives as the alternative [APPCS-SRC-002]. The trade-off is that the workload
must build and run the proxy. If the preview is assessed, use a separate store
or tightly filtered data holding only non-sensitive values.

### Encryption

Sensitive information is encrypted at rest with a Microsoft-provided AES 256-bit
key by default [APPCS-SRC-011]. Network communication uses TLS 1.2 or TLS 1.3
[APPCS-SRC-003].

Choose a customer-managed key only for a stated requirement, because it adds the
key availability risk above. It needs [APPCS-SRC-011]:

- a Standard or Premium store with a managed identity
- a Key Vault with **soft delete and purge protection** enabled
- an RSA or RSA-HSM key that is enabled, not expired and allows wrap and unwrap
- the identity allowed to get, wrap and unwrap the key, for example with the
  Key Vault Crypto Service Encryption User role.

Recommended: use a key identifier without a version and automatic rotation in
Key Vault, as Microsoft advises [APPCS-SRC-011]. Assign a key owner, and alert
before the key expires and when key access fails.

**Network path to the key: unverified.** The linked private Key Vault pattern
and GR-001 point to a vault with public network access disabled. Key Vault's
trusted services list does not name App Configuration [APPCS-SRC-023]. The list
may lag new services. A network security perimeter can allow the store to reach
the vault, but it is in preview for App Configuration [APPCS-SRC-022]. Do not
enable a customer-managed key until the path is proven in a test store. If it
needs public access on the vault, record a GR-001 exception.

### Availability and recovery

- Stores in supported regions are zone redundant automatically [APPCS-SRC-004].
  No data loss is expected for a zone failure, because zones replicate
  synchronously [APPCS-SRC-004].
- A store is regional. A region-wide outage affects all stores in the region,
  and cross-region failover is not available by default [APPCS-SRC-005].
- Replication between regions is asynchronous and eventually consistent. Recent
  changes on a failed replica might not have reached other replicas
  [APPCS-SRC-004].
- All replicas accept reads and writes [APPCS-SRC-004].
- The service does not route traffic between regions [APPCS-SRC-004]. App
  Configuration providers configured with replicas fail over automatically.
  Other clients must switch to a healthy replica themselves [APPCS-SRC-004].
- Soft delete is automatic in Standard and Premium [APPCS-SRC-006].
- Revision history is kept for 7 days in Free and Developer and 30 days in
  Standard and Premium [APPCS-SRC-003].
- Roll back a bad release by redeploying the last-known-good snapshot
  [APPCS-SRC-002]. Retain active snapshots used by deployed clients or supported
  rollbacks. Archived snapshots remain usable until their retention period
  expires, then disappear. Recovery is possible only before expiry. Retention
  is set at snapshot creation (defaults: 7 days for Free and Developer, 30
  days for Standard and Premium) [APPCS-SRC-027]. Inventory client references
  before archiving and test a new application instance and rollback. A snapshot
  is not an independent regional backup.

No published recovery time or recovery point objective for regional failure is
verified. Microsoft does not automatically notify you of a region outage, so set
up Azure Service Health alerts [APPCS-SRC-004].

Regional recovery (recommended, not tested):

- **With a replica:** confirm clients are reading from a healthy replica. Hold
  routine changes until the affected region returns. The service then syncs the
  replica [APPCS-SRC-004]. Compare replicas and reconcile missing changes before
  releasing again. Check that clients move back.
- **Urgent change during the outage,** such as turning off a feature flag: get
  authority, write it to a healthy replica and record it. Check it again after
  recovery, because how conflicting writes resolve is unverified.
- **Without a replica:** wait for the region. If the business cannot wait,
  create a store with a new name in another region and import the latest export.
  Recreate roles, identities, endpoints and DNS, then point clients at it.
  Changes made after the export are not in it.

### Backup export and restore

All of this is recommended and untested.

- **Inputs:** export frequency (from the recovery point objective), destination,
  retention period and accountable owner. Also export before each production
  release. Keep the copy outside the store's region.
- **Relation to source control (APPCS-D5):** source control holds the intended
  configuration. The export records what the store held, including changes made
  outside the pipeline.
- **Protection:** give the destination least-privilege access, encryption,
  private access per GR-001, versioned or immutable retention, access logging
  and a disposal rule.
- **Secrets:** check each export for secrets. Treat any found as exposed: rotate
  them and move them to Key Vault. Do not use `--resolve-keyvault`, which
  resolves Key Vault references into their content [APPCS-SRC-021].

Export from inside the private network. Without `--label`, only unlabelled
items are exported [APPCS-SRC-019]. The `appconfig/kvset` profile keeps key,
value, label, content type and tags [APPCS-SRC-019].

```bash
az appconfig kv export --name <store> --destination file --path <file> \
  --format json --profile appconfig/kvset --label '*' --auth-mode login
```

Restore:

1. Import into a test store first.
2. Compare keys, labels and feature flags with the export.
3. Import into the target under authorised change.

```bash
az appconfig kv import --name <store> --source file --path <file> \
  --format json --profile appconfig/kvset --auth-mode login
```

Do not use strict import without a reviewed reason. With the KVSet profile it
can remove any store key-value absent from the file, not just one application's
prefix or label [APPCS-SRC-019]. Take a complete export, review the deletion
list, stop on unrelated keys and rehearse restoration in a separate test store. The export covers key-values and feature
flags. Whether it carries anything else, such as history, snapshots or
integrations, is **unverified**. Check that in the restore test.

### Tiers and limits

Figures are from [APPCS-SRC-003]. Confirm them before sizing.

| Item | Free | Developer | Standard | Premium |
| --- | --- | --- | --- | --- |
| Request quota | 1,000 a day | 6,000 an hour | 30,000 an hour | No request limit |
| Regular storage per store, with equal snapshot storage | 10 MB | 500 MB | 1 GB | 4 GB |
| Service level agreement (SLA) | None | None | 99.9%, or 99.95% with geo-replication | 99.9%, or 99.99% with geo-replication |
| Private endpoints [APPCS-SRC-007] | 0 | 1 | 10 | 40 |

- Standard supports 300 read and 60 write requests a second. Premium supports
  450 and 100 [APPCS-SRC-003].
- A single key-value, including its metadata, is limited to 10 KB
  [APPCS-SRC-003].
- Free is limited to three stores per region per subscription. Other tiers have
  no store limit [APPCS-SRC-003].
- Customer-managed keys, soft delete and geo-replication need Standard or
  Premium [APPCS-SRC-003].

Microsoft recommends Standard or Premium for production. For mission-critical
scenarios it recommends Premium, with the included replica replicating across
regions [APPCS-SRC-004].

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| Shared platform standard, store per workload and environment | Recommended. Clearer access and blast radius, but more stores to run. |
| One store shared by many workloads | Fewer resources, but access is per store and limits are shared. |
| Settings held in each application's deployment | No central service to depend on. Changes need a deployment and flags are harder to manage. |
| Key Vault alone | For secrets, not general settings or feature flags. |
| Replicated or single region | Replication improves availability and SLA at extra cost. It is not a backup. |

## Security and threat model

Assets are configuration values, feature flags, access keys, identities and
telemetry. Trust boundaries are application-to-store, operator-to-management,
store-to-replica, store-to-Key Vault and application-to-Key Vault. A formal
threat model and risk acceptance are missing.

| Risk | Controls and mitigation | Test and residual risk |
| --- | --- | --- |
| APPCS-T1: a bad value or feature flag breaks consumers. Incorrect changes can cause downtime [APPCS-SRC-002] | APPCS-D5, staged release and rollback. | Not tested. A bad change can pass review. |
| APPCS-T2: a leaked key or over-broad role exposes or changes configuration | APPCS-D1, D6, restricted control plane roles, GR-002. | Denied-access tests not run. |
| APPCS-T3: a deleted store loses configuration or integrations | APPCS-D3, export, and recreate roles and endpoints from code. | Restore not tested. |
| APPCS-T4: regional outage stops reads or loses recent changes | APPCS-D4, cached values and a tested start-up when the store is unreachable. | Failover not tested. |
| APPCS-T5: throttling affects many consumers | APPCS-D7 and a quota alert. | Load not tested. |
| APPCS-T6: an exported copy exposes configuration outside the store's controls | [Export protection and secret checks](#backup-export-and-restore). | Not tested. A secret can be missed. |

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| APPCS-REQ-001 to 006 | [Private Standard store pattern](../../patterns/integration/appconfiguration-standard.md), guidance. | The store-only profile excludes endpoints, roles, configuration releases, replicas and customer-managed keys. Verify those separately. |

## Well-Architected Framework

Platform assessment only, not certification.

| Pillar | Response | Trade-off and gap |
| --- | --- | --- |
| Reliability | APPCS-D3, D4, D5. | Objectives and tests missing. |
| Security | APPCS-D1, D2, D6. | Private access adds DNS and pipeline work. |
| Cost Optimization | APPCS-D7. See cost notes below. | Prices not verified. |
| Operational Excellence | APPCS-D5, D8: configuration as code. | Rehearse the [configuration procedure](../../runbooks/app-configuration-operations.md). |
| Performance Efficiency | APPCS-D7: cache and refresh deliberately, and test the request rate. | Consumer load unknown. |

Cost notes:

- Excess requests can cause throttling or overage charges [APPCS-SRC-002].
- Standard has a daily charge that includes 200,000 requests a day, with overage
  beyond that [APPCS-SRC-003].
- The Premium daily charge includes one replica, and 800,000 requests a day each
  for the origin and that replica [APPCS-SRC-003].
- Each other replica region is billed separately. Replication has no data egress
  charge [APPCS-SRC-004].
- Soft-deleted stores are not charged [APPCS-SRC-006].

Other drivers to price (all prices unverified):

- the store charge multiplied by workloads and environments
- log ingestion and retention, which grows with traffic for HTTP request logs
- private endpoints and DNS, including any per replica region
- Key Vault operations for customer-managed keys
- storage for exported copies.

## Operating model and consumer lifecycle

Activities are recommendations. No role has accepted them.

| Activity | Platform | Consumer or dependency |
| --- | --- | --- |
| Onboarding | Agree store boundary, tier, access and network. | Supply owner, load, recovery need and classification. Test start-up without the store. |
| Operations | Watch quota, throttling, access and changes. | Own values, flags and application fallback. |
| Change | Review tier, API versions and authentication changes. | Release through the pipeline with progressive exposure. |
| Recovery | Recover the store and recreate roles, identities, event subscriptions and endpoints. Or roll back to a snapshot, import from an export, or fail over and back. | Verify application behaviour. |
| Offboarding | Remove roles and endpoints. Delete or purge only under authorised retention. | Export needed configuration. |

### Monitoring

- Resource logs, including audit and HTTP request logs, are not collected until
  a diagnostic setting routes them [APPCS-SRC-016].
- Audit logs do not include data plane read operations [APPCS-SRC-016]. Collect
  HTTP request logs if reads must be traced.
- Microsoft recommends an alert when request quota use exceeds 80%
  [APPCS-SRC-016].

Further recommended alerts, each needing a named owner:

| Watch | Signal |
| --- | --- |
| Storage against the tier limit | **Daily Storage Usage** and **Snapshot Storage Size** metrics [APPCS-SRC-016] |
| Throttling and per-second request rate | **Throttled HTTP Request Count** and **HTTP Incoming Request Count** metrics [APPCS-SRC-016]. A per-second view from these metrics is unverified. |
| Replication lag | **Replication Latency** metric [APPCS-SRC-016] |
| Changes to access keys or public access, and store deletion | Activity log, which records control plane operations [APPCS-SRC-016] |
| Replica health, key expiry, failed key access and purge | Unverified |

## Deployment and guardrails

The store and its replicas can be written with the AzAPI provider
[APPCS-SRC-014] [APPCS-SRC-015]. The store resource also exposes a purge
protection property [APPCS-SRC-014]. Microsoft's template reference lists a
[Terraform Azure Verified Module for the store](https://github.com/Azure/terraform-azure-avm-res-appconfiguration-configurationstore)
[APPCS-SRC-014]. Its version and inputs were not checked here. The
[module](../../../infra/terraform/modules/integration/app-configuration/README.md)
and [example](../../../infra/terraform/examples/app-configuration/README.md)
create one Standard store with AzureRM 4.81.0. Assess the AVM and the
[Azure Verified Modules indexes](https://azure.github.io/Azure-Verified-Modules/)
before expanding this resource set.
They disable public access and local authentication, enable purge protection and require a one-to-seven-day retention choice.
They use pass-through ARM authentication, without private-link delegation. No settings, replicas, endpoints, roles or customer-managed keys are created.
Mock tests cover declared store settings. Private client access, release rollback and recovery remain unperformed.

No Checkov check, OPA policy or Azure Policy definition for App Configuration
was found in the repository. That includes no control that keeps access keys
disabled, which is a gap. Microsoft lists
[built-in policies](https://learn.microsoft.com/azure/azure-app-configuration/policy-reference)
[APPCS-SRC-025], including:

- App Configuration stores should have local authentication methods disabled
  (Audit or Deny)
- Configure App Configuration stores to disable local authentication methods
  (Modify)
- Configure App Configuration to disable public network access (Modify)
- App Configuration should use private link (audit).

Recommended: start with Audit. **A Modify assignment that disables access keys
deletes them**, so pass the
[checks](#checks-before-disabling-access-keys) first.

| Guardrail | Relevance | Coverage |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Private access and public network exposure. | Not evidenced. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Identity, encryption and TLS. | Not evidenced. The service uses TLS 1.2 or 1.3 [APPCS-SRC-003]. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Cost tags on stores. | Not evidenced. |

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace APPCS-REQ-001–006 through the [app-configuration standard](../../standards/app-configuration.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify runtime readers and deployment data identities. APPCS-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate data writes, role grants and control-plane key-enablement authority. APPCS-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Keep secrets in Key Vault and prove key-based clients migrated. APPCS-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify audit and HTTP logs, key-use observations and alert routing. APPCS-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Restore exported labels and separately recreate identities, endpoints and grants. APPCS-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review supported providers, API versions and client refresh behaviour. APPCS-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve store replicas, exports, logs and key locations. APPCS-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review snapshots, selector rollout and import deletion lists. APPCS-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect direct edits, key re-enablement, stale exports and client references. APPCS-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

All gates are open.

| Gate | Evidence needed |
| --- | --- |
| Design | Sources approved, requirements and gaps reviewed. |
| Architecture approval | Architecture, threat model, trade-offs and responsibilities accepted. |
| Deployable | Module choice, versions, control tests and runbooks verified. |
| Environment verification | Actual configuration, access, DNS, alerts and recovery verified under separate authority. |

## Validation checklist

- [ ] Open each cited source and confirm it supports its statement.
- [ ] Agree store boundaries, tier, targets and owners.
- [ ] Test allowed and denied access, public-path denial and private DNS
      resolution.
- [ ] Pass the [checks before disabling access keys](#checks-before-disabling-access-keys),
      then test pipeline writes after they are disabled.
- [ ] Test snapshot rollback, soft-delete recovery, import from an export, and
      replica failover and failback.
- [ ] If a customer-managed key is used, test the store's path to Key Vault.
- [ ] Test diagnostic settings and each alert.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| APPCS-OPEN-001 | Agree store boundaries, targets and recovery. | Platform and consumers |
| APPCS-OPEN-002 | Review the candidate module against AVM options and establish control coverage, including built-in policies. | Engineering and policy |
| APPCS-OPEN-003 | Verify prices, any TLS retirement, regional and replica availability, recovery objectives and other service retirements. | Evidence verifier and platform |
| APPCS-OPEN-004 | Render and inspect the diagram and rehearse the [operations runbook](../../runbooks/app-configuration-operations.md). | Platform and operations |
| APPCS-OPEN-005 | Choose and prove the private deployment path, tool and runner placement. | Platform and engineering |
| APPCS-OPEN-006 | Verify export contents, retention default, ARM authentication mode default, conflicting replica writes and the unverified alert signals. | Evidence verifier |
| APPCS-OPEN-007 | Set export frequency, destination, retention and owner. | Service and business owners |
| APPCS-OPEN-008 | Prove how a store reaches a customer-managed key in a vault with public network access disabled. | Security and engineering |

## Related artefacts and sources

Microsoft Learn sources, quoted in the facts file:

- APPCS-SRC-001: [App Configuration overview](https://learn.microsoft.com/azure/azure-app-configuration/overview)
- APPCS-SRC-002: [Best practices](https://learn.microsoft.com/azure/azure-app-configuration/howto-best-practices)
- APPCS-SRC-003: [App Configuration FAQ](https://learn.microsoft.com/azure/azure-app-configuration/faq)
- APPCS-SRC-004: [Reliability in App Configuration](https://learn.microsoft.com/azure/reliability/reliability-app-configuration)
- APPCS-SRC-005: [Resiliency and disaster recovery](https://learn.microsoft.com/azure/azure-app-configuration/concept-disaster-recovery)
- APPCS-SRC-006: [Soft delete](https://learn.microsoft.com/azure/azure-app-configuration/concept-soft-delete)
- APPCS-SRC-007: [Private endpoints](https://learn.microsoft.com/azure/azure-app-configuration/concept-private-endpoint)
- APPCS-SRC-008: [Deployment overview](https://learn.microsoft.com/azure/azure-app-configuration/quickstart-deployment-overview)
- APPCS-SRC-009: [Disable access key authentication](https://learn.microsoft.com/azure/azure-app-configuration/howto-disable-access-key-authentication)
- APPCS-SRC-010: [Microsoft Entra authorisation](https://learn.microsoft.com/azure/azure-app-configuration/concept-enable-rbac)
- APPCS-SRC-011: [Customer-managed keys](https://learn.microsoft.com/azure/azure-app-configuration/concept-customer-managed-keys)
- APPCS-SRC-012: [Client configuration at scale](https://learn.microsoft.com/azure/azure-app-configuration/concept-hyperscale-client-configuration)
- APPCS-SRC-013: [Preview API life cycle](https://learn.microsoft.com/azure/azure-app-configuration/concept-preview-api-life-cycle)
- APPCS-SRC-014: [Configuration store template reference](https://learn.microsoft.com/azure/templates/microsoft.appconfiguration/configurationstores)
- APPCS-SRC-015: [Replica template reference](https://learn.microsoft.com/azure/templates/microsoft.appconfiguration/configurationstores/replicas)
- APPCS-SRC-016: [Monitor App Configuration](https://learn.microsoft.com/azure/azure-app-configuration/monitor-app-configuration)
- APPCS-SRC-019: [Import or export configuration data](https://learn.microsoft.com/azure/azure-app-configuration/howto-import-export-data)
- APPCS-SRC-020: [Azure CLI: az appconfig](https://learn.microsoft.com/cli/azure/appconfig)
- APPCS-SRC-021: [Azure CLI: az appconfig kv](https://learn.microsoft.com/cli/azure/appconfig/kv)
- APPCS-SRC-022: [Network security perimeter (preview)](https://learn.microsoft.com/azure/azure-app-configuration/concept-network-security-perimeter)
- APPCS-SRC-023: [Key Vault trusted services](https://learn.microsoft.com/azure/key-vault/general/overview-vnet-service-endpoints)
- APPCS-SRC-024: [Private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)
- APPCS-SRC-025: [Azure Policy built-in definitions](https://learn.microsoft.com/azure/azure-app-configuration/policy-reference)
- APPCS-SRC-026: [Resource management private link](https://learn.microsoft.com/azure/azure-resource-manager/management/create-private-link-access-portal)
- APPCS-SRC-027: [Snapshots](https://learn.microsoft.com/azure/azure-app-configuration/concept-snapshots)

Repository sources:

- APPCS-SRC-017: [Resource coverage register](../../resource-coverage.yaml).
- APPCS-SRC-018: [Template](../../../template/reference-architecture-template.md),
  [ADR catalogue](../../standards/decisions/README.md) and
  [diagram standard](../../diagrams/README.md).
