---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Managed Lustre platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Data; compute, containers, networking and security dependencies |
| Owner | Parallel file platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

High-performance computing jobs need many nodes to read and write the same files
quickly. A parallel file system delivers that, but its data protection, client
kernel dependency and security requirements differ from other Azure storage.
Treating it as durable shared storage risks losing results.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Parallel file access for compute jobs | ML-SRC-002 | Selection request; an exception candidate, not an approved requirement |
| Export does not copy all changes | [EXP] | Product behaviour |
| Requirements that conflict with defaults | [PRE], [CMK] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- jobs get provisioned parallel throughput;
- the file system can exist only while work needs it;
- durable results have a known home outside it.

## Scope

### Applicability

Azure Managed Lustre is a managed Lustre file system for high-performance
computing [OV]. One documented pattern is to create a file system for a job,
export the results and delete it [OV].

The [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
sends parallel file system needs to architecture review. Use it only when a job
needs Lustre semantics or throughput that a managed file share cannot give.

Clients need a supported Linux Lustre client, and only IPv4 is supported [PRE],
[PLAN]. **Inference:** Windows clients are not supported; none appears in the
client matrix [PLAN].

Region, zone, throughput tier, capacity, targets and owners are adopter inputs.

### Inclusions

File systems, subnet and network rules, Blob integration, encryption, root
squash, client compatibility, AKS access, monitoring, recovery and operating
boundaries.

### Exclusions

Compute clusters, job schedulers, application data design and the authoritative
data store.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | ML-OPEN-002 | Engineering role, TBD |
| Requirements register entry | ML-OPEN-003 | Architecture role, TBD |
| Threat model, including client authentication | ML-REQ-002, ML-OPEN-004 | Security role, TBD |
| Export, delete and rebuild exercise | ML-REQ-003, ML-OPEN-005 | Operations role, TBD |
| Key rotation tests | ML-REQ-002, ML-OPEN-007 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Job owners mount the file system from supported Linux hosts, or from AKS through the CSI driver [PLAN], [CSI]. Eligible consumers TBD. | Platform and job owners; agreement unverified. |
| Variants and prerequisites | Standalone or Blob-integrated. Consumers supply capacity, throughput, client images, data source, results to keep and classification. | Platform owner; inputs unverified. |
| Service expectations | Availability, support hours, RPO and RTO TBD; no commitment. The service SLA was not checked. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates file systems, network rules, keys and alerts. Compute owners maintain client kernels and modules. Data owners keep the authoritative copy and accept losses. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
No requirement register exists for this design; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| ML-SRC-001 | Service overview, [OV] | Checked 2026-12-08 |
| ML-SRC-002 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request; not a signed requirements record |
| ML-SRC-003 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| ML-SRC-004 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| ML-REQ-001 | Offer parallel file access to supported clients (S-REQ-001, ML-SRC-001) | Mount test on each client image | ML-D1, D6 | Client test missing |
| ML-REQ-002 | Limit client access and network paths, and encrypt (S-REQ-002, ML-SRC-003) | Allowed and denied paths tested | ML-D2, D7 | Access tests missing |
| ML-REQ-003 | Keep required data through deletion and failure (S-REQ-003) | Acceptable loss and rebuild time TBD | ML-D3, D5 | Export and rebuild test missing |
| ML-REQ-004 | Meet job throughput and attribute cost (S-REQ-004, ML-SRC-003) | Job profile and GR-003 values TBD | ML-D4 | Benchmark missing |
| ML-REQ-005 | Detect capacity, export and client failures, and manage lifecycle (S-REQ-005) | Thresholds and response times TBD | ML-D8 | Alert test missing |
| ML-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | None exists |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on need, "External"
is owned elsewhere; a solid arrow is initiation or flow and a dotted arrow is a
reference or signal. Related: [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Parallel file platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/managed-lustre-platform-logical.mmd).

```mermaid
flowchart LR
  source["External: authoritative source data"]
  operators["External: operators and deployment pipeline"]
  subgraph compute["Trust boundary: compute clients"]
    clients["External: Linux nodes or AKS with Lustre client"]
  end
  subgraph platform["Trust boundary: file system"]
    fs["Recommended: Azure Managed Lustre file system"]
  end
  blob["Optional: dedicated Blob Storage account"]
  keys["Optional: customer-managed key in Key Vault"]
  logs["External: Azure Monitor and alerts"]

  clients -->|"mount and run jobs"| fs
  operators -->|"manage, import and export jobs"| fs
  source -->|"copy input"| blob
  blob -->|"import"| fs
  fs -->|"export new and changed files"| blob
  fs -.->|"encryption key"| keys
  fs -.->|"metrics and audit logs"| logs
```

Text description: compute clients mount the file system and run jobs. With Blob
integration, input is imported from a dedicated storage account and new or
changed files are exported back. The authoritative source stays elsewhere.

### Deployment view

**Parallel file platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/managed-lustre-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph primary["Primary region (adopter input)"]
    subgraph vnet["Virtual network (external)"]
      clients["External: compute in the same zone"]
      subgraph subnet["Dedicated file system subnet"]
        fs["Recommended: file system, one zone, LRS disks"]
      end
      endpoint["Optional: private endpoint for Blob"]
      egress["External: required outbound access"]
    end
    blob["Optional: dedicated Blob Storage account"]
    vault["Optional: Key Vault, public access enabled"]
    workspace["External: Log Analytics workspace"]
  end
  subgraph secondary["Recovery region (adopter input)"]
    newfs["Optional: new file system, created during recovery"]
    newpath["Recommended: network path and DNS to the Blob account"]
    newvault["Optional: Key Vault in this region"]
  end

  deploy -->|"deploys"| fs
  clients -->|"TCP 988 and 1019-1023"| fs
  fs -->|"TCP 988 and 1019-1023"| clients
  fs -->|"import and export"| endpoint
  endpoint -.->|"private link to"| blob
  fs -->|"import and export without private endpoint"| blob
  fs -->|"platform dependencies"| egress
  fs -.->|"encryption key"| vault
  fs -.->|"diagnostic settings"| workspace
  newfs -->|"import"| newpath
  newpath -.->|"reaches the same account"| blob
  newfs -.->|"encryption key"| newvault
```

Text description: the file system occupies a dedicated subnet in one zone, near
its clients, and needs outbound access. It reaches the Blob account through an
optional private endpoint or without one. A recovery region gets a new file
system that imports from the same Blob account, so it does not survive an outage
of that account's region. The recovery region needs its own network path and DNS
to that account and, with customer-managed keys, its own vault.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| ML-D1 | ML-REQ-001 | Use a parallel file system only for jobs that need it. Client kernel management and network work may outweigh the benefit for simple access. | Recommended; [OV], [CLI] | TBD |
| ML-D2 | ML-REQ-002 | Dedicated subnet with only the required rules, root squash on, and virtual network encryption with supported client VM series. Encryption is not enforced by the service. | Recommended; [PRE], [SQUASH], [VENC] | TBD |
| ML-D3 | ML-REQ-003 | Treat file system data as reconstructible, and keep the authoritative copy and required results elsewhere. No native backup or snapshot feature was found. Export adds job time. | Recommended; [OV], [EXP] | TBD |
| ML-D4 | ML-REQ-004 | Choose throughput tier and capacity from a benchmark, and delete file systems that are idle. Capacity cannot be reduced. | Recommended; [CREATE] | TBD |
| ML-D5 | ML-REQ-003 | Decide Blob integration at creation; enable it where results must leave the file system through Azure's export. It needs account key access on that account. | Recommended; [BLOB], [PRE] | TBD |
| ML-D6 | ML-REQ-001 | Pin client images and kernel versions, and upgrade a kernel only when a matching Lustre module exists. Patching can lag. | Recommended; [CLI], [PLAN] | TBD |
| ML-D7 | ML-REQ-002 | Use Microsoft-managed keys unless a documented requirement needs customer-managed keys, which require a vault with public access enabled. | Recommended; [CMK], GR-001, GR-002 | TBD |
| ML-D8 | ML-REQ-005 | Alert on object and file usage, check export results and set the maintenance window. | Recommended; [MONL], [EXP], [CREATE] | TBD |

No ADR records a Managed Lustre decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Managed file share | ML-REQ-001, ML-D1 | Shared files without parallel throughput needs | Simpler clients; see [Azure Files](azure-files-platform.md) and [NetApp Files](azure-netapp-files-platform.md). |
| Standalone scratch file system | ML-REQ-003, ML-D5 | Data is disposable or jobs copy results out themselves | No Shared Key dependency; Azure export cannot be added later [EXP]. |
| Blob-integrated file system | ML-REQ-003, ML-D5 | Input and results live in Blob Storage | Hierarchical storage management; export limits apply [BLOB], [EXP]. |
| AKS with the CSI driver, static provisioning | ML-REQ-001 | Jobs run on AKS | Only the listed Linux node OS types; see [clients and AKS](#clients-and-aks) [CSI]. |
| AKS dynamic provisioning | ML-REQ-001, 003 | File systems whose lifecycle follows a volume claim | The driver creates the file system. **With `reclaimPolicy: Delete`, which Microsoft's example uses, deleting the claim deletes the file system and its data.** Use `Retain` for anything not disposable [DYN]. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before approving a variant.

- **Export does not carry everything.** Export saves owner, group and
  permissions as blob metadata for the files it exports. Metadata-only changes
  (owner, permissions, extended attributes, rename) are not exported, and
  deletes are not propagated. Auto-export behaves the same for renames,
  permissions and deletes [EXP].
- **Export from an active file system can fail to copy all data** [EXP].
- **Import can destroy local files.** `overwrite-dirty` deletes and reimports a
  file unless it is Clean and Archived. With auto-import deletions enabled, Blob
  deletes remove Lustre files, and overwrite-if-dirty removes even locally
  modified ones [IMP].
- **`overwrite-always` also deletes and reimports modified files**; it releases
  clean ones. With auto-import deletions on, `skip` protects only files modified
  in Lustre; unmodified files are still deleted [IMP].
- **Deleting an AKS volume claim can delete the file system and its data**
  where dynamic provisioning uses `reclaimPolicy: Delete`. With `Retain`, the
  persistent volume and file system remain [DYN].
- **Changes on both sides, or overlapping paths, can overwrite blobs** [EXP].
- **File system disks are locally redundant**, in one zone you choose [OV],
  [CREATE]. No native backup or snapshot feature was found; its absence is not
  confirmed.

Fixed at creation or one-way:

- capacity can grow but not shrink [CREATE];
- key type, assigned managed identity, Blob integration and import prefix
  [CREATE], [CMK];
- virtual network and subnet [PRE].

Deployment fails if:

- Blob integration role assignments do not exist first; validation does not
  detect this [PRE];
- the subnet contains, or has contained, Azure NetApp Files resources [PRE];
- required outbound access is missing. New virtual networks default to private
  subnets from 31 March 2026, so provide it explicitly [PRE];
- with customer-managed keys, the key identity does not already have access to
  the key vault [CREATE].

### Throughput tiers and capacity

File systems are durable SSD, sized by throughput tier [CREATE]:

| MBps per TiB | Minimum TiB | Default maximum TiB | Maximum TiB with Blob integration | Maximum TiB without | Increment TiB |
| --- | --- | --- | --- | --- | --- |
| 20 | 96 | 3,072 | 5,088 | 25,632 | 96 |
| 40 | 48 | 1,536 | 2,544 | 12,816 | 48 |
| 125 | 16 | 512 | 1,024 | 4,096 | 16 |
| 250 | 8 | 256 | 1,024 | 2,048 | 8 |
| 500 | 4 | 128 | 1,024 | 1,024 | 4 |

Exceeding the default maximum needs a support request. The portal rounds sizes
up, which affects cost [CREATE].

Expansion is generally available but needs a support request to enable it for
the subscription. It runs online, cannot be reversed and needs free subnet
addresses [XPND]. Data rebalancing after expansion is in public preview. It is
on by default through the CLI, SDKs, Bicep, Terraform and ARM, and off in the
portal; without it, existing data does not move [XPND]. **Recommended:** set it
explicitly. Terraform expansion uses an `azapi_resource` expansion job; confirm
the plan shows no replacement [XPND]. **Unverified risk:** if
`azurerm_managed_lustre_file_system` also manages the file system, the changed
capacity might make a later plan replace it, destroying data. Provider
documentation was not checked. **Recommended:** block replacement.

### Network

- Use a dedicated subnet. Microsoft's minimum size guide [PRE]:

| Capacity | Minimum subnet |
| --- | --- |
| 4 to 16 TiB | /27 |
| 20 to 40 TiB | /26 |
| 44 to 92 TiB | /25 |
| 96 to 196 TiB | /24 |
| 200 to 400 TiB | /23 |

- Calculate the size with `az amlfs get-subnets-size` before creation, and allow
  for growth [PRE].
- Allow TCP 988 and 1019 to 1023 both ways between clients and the file system
  subnet, and traffic within the subnet (TCP 22 is used for deployment) [PRE],
  [NSG].
- Take both the inbound and outbound rules from [NSG], including inbound TCP
  from `AzureMonitor` to `VirtualNetwork`, ahead of any deny-all rule.
- Outbound access: [PRE] cites the `AzureCloud` service tag. [NSG] lists narrower
  rules, which came from a test in one region with Blob integration. Start from
  [NSG] and test in the target region. [NSG] also offers a connectivity check
  script.
- Do not change the `amlfs-*-snic` network interfaces, check the custom DNS
  guidance and keep `ypbind` off port 988 [PRE].
- The Blob account must be reachable from the file system subnet. A private
  endpoint needs private DNS zone integration [PRE].
- **Microsoft recommends** the same region and zone as the clients [CREATE].
- AKS in another virtual network needs connectivity to the file system network,
  and private subnets need explicit outbound access such as NAT Gateway [CSI].

### Blob integration and data movement

- Supported accounts are standard (any redundancy) or premium block blob (LRS or
  ZRS), with or without a hierarchical namespace, and may be in another
  subscription [PRE].
- Before creation, assign Storage Account Contributor and Storage Blob Data
  Contributor to the service principal shown as HPC Cache Resource Provider or
  `storagecache`, and allow up to five minutes. Data and logging containers are
  two containers in the same account [PRE].
- Only one Blob job (import, export or auto) runs at a time [IMP].
- Imported file contents load on first access; use `lfs hsm_restore` to
  prefetch. Deployment can finish before import does. Conflict modes are fail,
  skip, overwrite-dirty and overwrite-always [IMP].
- Files added to the container later need an import job [PRE], [IMP].
- Auto-import relies on change feed, which does not support hierarchical
  namespace accounts. Keep change feed retention at least seven days, and do not
  run `lfs hsm_*` commands during auto-import [IMP].
- Export sends only new or changed files. Hard links become separate blobs, and
  names that are not valid blob names fail [EXP].
- Where wider redundancy is needed, export to a ZRS or GRS Blob account [OV].
- **Recommended:** use a dedicated account per trust boundary, not a main
  [data lake](azure-data-lake-storage-gen2-platform.md) account, so the key
  access exception does not spread. Prefer `fail` or `skip` on import unless the
  data owner accepts overwrite. `skip` does not stop auto-import deletions of
  unmodified files.

### Identity and access

- Root squash restricts client root access. Its default mode, `None`, disables
  it. Other modes are `RootOnly` and `All`, with trusted clients listed in
  `noSquashNidLists` [SQUASH].
- Root squash needs REST API 2024-03-01 or later. A PATCH replaces existing
  settings, so send every value [SQUASH].
- The client authentication model and user identity integration were not
  verified. Do not assume Microsoft Entra or Active Directory authentication for
  mounts.
- **Recommended:** until verified, treat any host that can reach the file system
  as able to mount it. Isolate it by workload and trust level.

### Encryption and guardrail exceptions

- Data is encrypted at rest with Microsoft-managed keys by default, with virtual
  machine host encryption [OV], [CMK].
- Customer-managed keys can be set only at creation. They need a vault in the
  same subscription and region with purge protection and Azure RBAC, an RSA 2048
  key and a user-assigned identity [CMK]. The identity needs vault access before
  creation, or creation fails [CREATE].
- The key version is chosen at creation. **Unverified:** rotation behaviour is
  not documented on the cited page. Do not disable the old version on the
  assumption that rotation is automatic.
- **Unverified:** the effect of rotating the storage account key on Blob
  integration. Test it before relying on rotation.
- In-transit encryption comes from virtual network encryption (DTLS 1.2). The
  service does not enforce it. Traffic from unsupported VM series stays
  unencrypted, and only `AllowUnencrypted` enforcement is generally available
  [VENC].
- A peered client network also needs virtual network encryption enabled [VENC].
- Enabling virtual network encryption after deployment takes effect only after a
  maintenance event and reboot; existing virtual machines also need a reboot
  [VENC]. Enable it before creating the file system.

The adopter must record an exception for each conflict that applies. These do
not change the guardrails.

| Product requirement | Conflicts with | Exception must cover |
| --- | --- | --- |
| The integrated storage account must have account key access enabled [PRE] | [GR-002](../../guardrails/GR-002-encryption-and-tls.md) identity preference and any rule that disables Shared Key | Limitation, least privilege, key storage and rotation, monitoring, approver and expiry |
| A customer-managed key vault must have public access enabled, either all networks or selected networks with the trusted services bypass [CMK] | [GR-001](../../guardrails/GR-001-network-isolation.md) and any private-only vault rule or policy | Selected networks where possible, compensating controls, approver and expiry |
| Transit encryption is not enforced [VENC] | GR-002, where any client path is unencrypted | Affected paths, compensating controls, approver and expiry |

The [private Key Vault pattern](../../patterns/security/private-key-vault.md)
cannot be used unchanged for this key.

### Clients and AKS

- Supported distributions include Ubuntu 24.04, 22.04 and 20.04, Azure Linux 3,
  and RHEL or AlmaLinux 10.2, 9.x and 8.6 to 8.10; check exact Lustre and kernel
  versions in [PLAN]. Ubuntu 18.04 and RHEL 7 are frozen at 2.15.4 [PLAN].
- On 8.x, **Microsoft recommends** 8.10. Versions 8.6 to 8.9 are listed as
  compatible but receive no Red Hat errata [CLI].
- **With prebuilt kmod packages, upgrading the kernel before a matching module is
  published stops the client from loading.** DKMS rebuilds the module on a
  kernel upgrade but is unsigned, which affects Secure Boot [PLAN].
- **Microsoft recommends** the Ubuntu LTS kernel rather than HWE, and RHEL 9.6
  extended support (ending 31 May 2027). Lustre 2.17 is not a long-term release
  [CLI].
- **Conflict:** [CLI] says packages do not yet support RHEL or AlmaLinux 9.8,
  while [PLAN] lists 9.8. [CLI] is the newer page. Do not use 9.8 until a test
  confirms it.
- AKS uses the CSI driver; other Kubernetes installations are not supported.
  Driver v0.6.0 needs Kubernetes 1.29 or later, and Windows node pools are not
  supported [CSI].
- Driver v0.6.0 images cover the `Ubuntu2204`, `Ubuntu2404` and `AzureLinux3`
  node OS types, plus `Ubuntu2004` Confidential VM pools as a deprecated path.
  Nodes also need outbound access to Microsoft Container Registry and
  `packages.microsoft.com` [CSI].

### Resilience and recovery

- A file system lives in one region and one zone [REGION], [CREATE]. Zone outage
  behaviour was not verified.
- Regional recovery means creating a new file system in a second region against
  the same Blob store, and remounting every client because mount addresses
  differ [REGION].
- That plan does not cover a complete outage of the storage account's region.
  Data must be saved outside the region manually [REGION].
- Plan the recovery region's route to the Blob account: its own private endpoint
  and DNS, or network rules. **Inference:** a region-specific `Storage.<region>`
  security rule would not cover an account in another region.
- **Inference:** with customer-managed keys, the recovery file system needs a
  vault in its own region, because the vault must be in the same region [CMK].
- The service does not store customer data outside its region; your Blob
  replication choice is separate [OV].
- The regional recovery page has a stale archive link; use the export guidance
  [EXP].

### Maintenance, monitoring and cost

- Maintenance occurs about every three months. The file system might be
  temporarily unavailable and new mounts may time out. Set the window and add
  Service Health alerts [CREATE].
- Platform metrics are collected automatically; audit logs (`AFSAuditLogs`) need
  a diagnostic setting [MONL].
- Microsoft's example alerts fire when object storage target bytes or files used
  exceed 0.85 of the total. Metadata target bytes and files free are also
  exposed [MONL]. Thresholds are adopter inputs.
- Cost follows provisioned capacity and throughput tier [CREATE], [XPND], plus
  Blob capacity, transactions and change feed. The pricing and billing page was
  not checked.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed Lustre file system | Parallel file access; ML-REQ-001, 004 | Lustre client mount | Platform owner; no component |
| Subnet, security rules, outbound path | Client and platform paths; ML-REQ-002 | Virtual network | Network owner; unverified |
| Blob account and containers | Import and export; ML-REQ-003 | Hierarchical storage management | Data owner; unverified |
| Client images | Mount capability; ML-REQ-001 | Kernel and Lustre module | Compute owner; unverified |
| Metrics, logs and alerts | Detection; ML-REQ-005 | Azure Monitor | Operations owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, zone, support requests, state | Enterprise supplies scope; platform operates | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Service principal roles, key identity, operator roles | Identity team supplies; platform assigns before creation | Untested |
| Networking | Dedicated subnet, peering, DNS, outbound | Network owner supplies; job owners state client networks | Untested |
| Governance | Policy, tags, recorded exceptions | Governance and security owners decide | No assignment |
| Monitoring | Alerts, logs, incident routing | Operations supplies; job owners report job failures | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Lustre alerts |

## Security and threat model

Assets are job data, results, the integrated storage account and its keys,
encryption keys and client hosts. Trust boundaries are client to file system,
file system to Blob account and operator to control plane. No formal threat
model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| ML-T1: an unauthorised or compromised client reads or changes data | ML-REQ-002, GR-001, GR-002 | ML-D2; compute and security owners | Denied path and root squash tests missing | Authentication model unverified; acceptance TBD |
| ML-T2: results are lost before or during export | ML-REQ-003 | ML-D3, D5; data owner | Export verification test missing | Metadata-only changes and renames not exported; acceptance TBD |
| ML-T3: storage key exposure from the required key access | ML-REQ-002, GR-002 | Dedicated account, restricted roles, rotation once tested (effect on Blob integration unverified); security owner | Exception and rotation test missing | Acceptance TBD |
| ML-T4: a kernel update stops clients mounting | ML-REQ-001 | ML-D6; compute owner | Image test missing | Delayed kernel fixes; acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network](#network) | ML-REQ-002 | Lustre rules and outbound access not mapped |
| [Private AKS](../../patterns/containers/private-aks.md) | [Clients and AKS](#clients-and-aks) | ML-REQ-001 | CSI driver and connectivity not mapped |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#maintenance-monitoring-and-cost) | ML-REQ-005 | Lustre alerts not mapped |
| No Managed Lustre pattern exists | File system, Blob integration, recovery | ML-REQ-001 to 006 | Engineering owner to define |

## Well-Architected Framework and evidence

No Well-Architected service guide for Azure Managed Lustre was found in the
service guide index [WAFIX]. The grouping below is this repository's synthesis
of product documentation, not a Microsoft assessment.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | ML-REQ-003, ML-D3, D5 | Authoritative copy elsewhere, verified export, rebuild plan | One zone; objectives missing |
| Security | ML-REQ-002, ML-D2, D7 | Isolated subnet, root squash, encrypted paths | Recorded exceptions; authentication unverified |
| Cost Optimization | ML-REQ-004, ML-D4 | Benchmark, create per job, delete when idle | Create and import time not measured |
| Operational Excellence | ML-REQ-005, ML-D6, D8 | Pinned images, alerts, delete checklist | No runbooks |
| Performance Efficiency | ML-REQ-004, ML-D4 | Tier by benchmark, same zone as compute | No measurements |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check subnet, roles, outbound and exceptions; create and test | Supply job profile, client image and results to keep | No runbook |
| Operations | Watch capacity, Blob jobs and maintenance notices | Keep client modules matched; report job failures | Thresholds TBD |
| Change and transition | Test expansion, driver and client versions | Test images before rollout | No migration plan |
| Exceptions and deprecation | Review the exceptions above before expiry | Accept risk through the accountable authority | None approved |
| Offboarding | Follow the retirement order below | Confirm results are complete and authorise deletion | Evidence TBD |

Retirement order for a Blob-integrated file system [EXP]. Only one Blob job runs
at a time, including auto-export, so a manual export cannot start while
auto-export is running [IMP].

1. Stop all I/O.
2. Export by the method in use:
   - With auto-export, wait for a successful iteration that began after I/O
     stopped (this timing rule is an **Inference**) with a failed file count of
     zero. Then disable auto-export.
   - For a manual export, disable auto-export first, run the export job, and
     check its status and the logging container.
3. Confirm the export path covers every result.
4. If needed, separately record what export does not carry: renames, and
   ownership, permission or extended attribute changes made without a content
   change.
5. Delete the file system after the data owner authorises it.

## Deployment and guardrails

This repository has no Managed Lustre module, pattern, deployment root or
Terragrunt unit. Microsoft's Terraform sample pins `azurerm` to `~>3.0`, offers
no 20 MBps tier and uses `azurerm_managed_lustre_file_system` [TF]. Treat it as
dated: check current provider documentation and Azure Verified Modules before
building.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| ML-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for Managed Lustre | Subnet rules and vault exception; network and policy owners |
| ML-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for Managed Lustre | Transit encryption, root squash and key access exception; security and policy owners |
| ML-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for Managed Lustre | Tag values and controls; governance owner |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Data durability, creation-time choices, exceptions and threat model | Architecture, security, data and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised mount, denial, export and rebuild tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm region, zone, tier, capacity, subnet size and owners.
- [ ] Confirm role assignments and outbound access before creation.
- [ ] Record the applicable exceptions with approver and expiry.
- [ ] Mount from every client image; test denied paths and root squash.
- [ ] Export, verify, delete and rebuild; compare data and permissions.
- [ ] Trigger capacity alerts and confirm the maintenance window.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| ML-OPEN-001 | ML-REQ-001, 003 | Client, data lifecycle and recovery behaviour sourced but not tested | Compute and data owners | Open |
| ML-OPEN-002 | ML-REQ-006 | No deployment component or controls | Engineering and security owners | Open |
| ML-OPEN-003 | ML-REQ-001 to 006 | Targets, owners and register entry missing | Architecture and repository owners | Open |
| ML-OPEN-004 | ML-T1 to T4 | Client authentication unverified; no threat model or approved exceptions | Security and evidence-verifier roles | Open |
| ML-OPEN-005 | ML-REQ-003 | No export or rebuild exercise; zone behaviour unverified | Operations owner | Open |
| ML-OPEN-006 | ML-REQ-001, 003 | Dynamic provisioning deletion behaviour: answered by [DYN]; not tested | Container platform and evidence-verifier roles | Closed |
| ML-OPEN-007 | ML-REQ-002, ML-T3 | Customer-managed key version rotation and storage account key rotation effects unverified | Security and evidence-verifier roles | Open |

SLA, prices, quotas, regional availability and firewall guidance were not
checked.

## Related artefacts and sources

- Reference architectures:
  [Data Lake Storage](azure-data-lake-storage-gen2-platform.md),
  [Azure Files](azure-files-platform.md),
  [NetApp Files](azure-netapp-files-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [private AKS](../../patterns/containers/private-aks.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- [OV] — [Overview](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-overview)
- [CREATE] — [Create a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/create-file-system-portal)
- [PRE] — [Prerequisites](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-prerequisites)
- [BLOB] — [Blob integration](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/blob-integration)
- [IMP] — [Import data](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/import-data)
- [EXP] — [Export data](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data)
- [NSG] — [Configure a network security group](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/configure-network-security-group)
- [MONL] — [Monitor a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/monitor-file-system)
- [XPND] — [Expand a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/expand-file-system-portal)
- [CLI] — [Install the client](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install)
- [PLAN] — [Plan client installation](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install-plan)
- [CSI] — [CSI driver for Kubernetes](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/use-csi-driver-kubernetes)
- [DYN] — [CSI driver dynamic provisioning](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/use-container-storage-interface-driver-dynamic-provisioning)
- [CMK] — [Customer-managed keys](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/customer-managed-encryption-keys)
- [VENC] — [Virtual network encryption](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/vnet-encryption)
- [SQUASH] — [Root squash](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/root-squash-configure-settings)
- [REGION] — [Region recovery](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-region-recovery)
- [TF] — [Terraform quickstart](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/create-aml-file-system-terraform)
- [WAFIX] — [Well-Architected service guide index](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
