---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Managed Lustre platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.4 |
| Domain | Data, with compute, containers, networking and security dependencies |
| Owner | Parallel file platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-12. Checked Blob integration, private connectivity, export and recovery. No live service test. |

This design is for teams whose Linux compute jobs need a parallel file system.
Azure Managed Lustre is that service. **Recommended:** do **not** use it as
authoritative or long-term storage, because its disks are locally redundant in
one zone [OV], [CREATE]. Keep the master copy and required results elsewhere.

Do these next:

1. Check [applicability](#applicability). Stop here if a managed file share is enough.
2. Read [data loss and irreversible choices](#data-loss-and-irreversible-choices).
3. Take the [decisions](#variants-and-key-decisions): variant, Blob integration,
   keys, tier, capacity and data protection.
4. Follow [create and first mount](#operating-model-and-consumer-lifecycle).

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

High-performance computing jobs need many nodes to read and write the same files
quickly. A parallel file system does that. Its data protection, client kernel
dependency and security requirements differ from other Azure storage. Treating it
as durable shared storage risks losing results.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Parallel file access for compute jobs | ML-SRC-002 | Selection request. An exception candidate, not an approved requirement |
| Export does not copy all changes | [EXP] | Product behaviour |
| Requirements that conflict with defaults | [PRE], [CMK] | Product behaviour |
| Controlled network paths | GR-001 | Repository guardrail |
| Encryption and identity | GR-002 | Repository guardrail |
| Cost metadata | GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- jobs get provisioned parallel throughput
- the file system can exist only while work needs it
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
[PLAN]. **Inference:** Windows clients are not supported, because none appears in
the client matrix [PLAN].

Region, zone, throughput tier, capacity, targets and owners are adopter inputs.

Terms used below:

| Term | Meaning |
| --- | --- |
| Blob integration | A link, set at creation, between the file system and a Blob Storage container for import and export |
| HSM (hierarchical storage management) | The Lustre feature behind Blob integration |
| Clean and Archived | The HSM state in which Lustre detects that a file's data is in sync with the blob container [IMP] |
| Release | Drop a file's contents from Lustre so they are read from Blob again later (**Inference** from HSM behaviour) |
| Change feed | The Blob Storage log of changes that auto-import reads |
| OST and MDT | Object storage target (file data) and metadata target (names and attributes) |
| NID | Lustre network identifier of a client, such as an IP address followed by `@tcp` |
| MGS | Lustre Management Service, the address clients mount |
| kmod and DKMS | A prebuilt kernel module, and a module compiled on the client (Dynamic Kernel Module Support) |
| HWE kernel | Ubuntu's Hardware Enablement kernel, a newer kernel with short support periods |
| AKS and CSI driver | Azure Kubernetes Service, and its Container Storage Interface storage driver |
| NSG | Network security group |

### Inclusions

File systems, subnet and network rules, Blob integration, encryption, root
squash, client compatibility, AKS access, monitoring, recovery and operating
boundaries.

### Exclusions

Compute clusters, job schedulers, application data design and the authoritative
data store.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Policy controls and remaining profiles (candidate scratch-file-system module exists) | ML-OPEN-002 | Engineering role, TBD |
| Targets and owner assignments (standard and resource-coverage entries exist) | ML-OPEN-003 | Architecture role, TBD |
| Threat model, including client authentication | ML-REQ-002, ML-OPEN-004 | Security role, TBD |
| Export, delete and rebuild exercise | ML-REQ-003, ML-OPEN-005 | Operations role, TBD |
| Key rotation tests | ML-REQ-002, ML-OPEN-007 | Security role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Job owners mount the file system from supported Linux hosts, or from AKS through the CSI driver [PLAN], [CSI]. Eligible consumers TBD. | Platform and job owners. Agreement unverified. |
| Variants and prerequisites | Standalone or Blob-integrated. Consumers supply capacity, throughput, client images, data source, results to keep and classification. | Platform owner. Inputs unverified. |
| Service expectations | Availability, support hours, recovery point objective (RPO) and recovery time objective (RTO) TBD. No commitment. The service level agreement (SLA) was not checked. | Platform owner. Agreement unverified. |
| Ownership and boundaries | Platform operates file systems, network rules, keys and alerts. Compute owners maintain client kernels and modules. Data owners keep the authoritative copy and accept losses. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. Each
refines the [shared baseline](selection-platform-common.md) requirement shown.
Use the [Managed Lustre standard](../../standards/managed-lustre.md) for file system requirements.

| Source ID | Source | Verification status |
| --- | --- | --- |
| ML-SRC-001 | Service overview, [OV] | Checked 2026-12-08 |
| ML-SRC-002 | [Shared baseline](selection-platform-common.md), S-REQ-001 to S-REQ-006 | Selection request, not a signed requirements record |
| ML-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| ML-SRC-004 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08. Not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| ML-REQ-001 | Offer parallel file access to supported clients (S-REQ-001, ML-SRC-001) | Mount test on each client image | ML-D1, D6 | Client test missing |
| ML-REQ-002 | Limit client access and network paths, and encrypt (S-REQ-002, ML-SRC-003) | Allowed and denied paths tested | ML-D2, D7 | Access tests missing |
| ML-REQ-003 | Keep required data through deletion and failure (S-REQ-003) | Acceptable loss and rebuild time TBD | ML-D3, D5, D9 | Export and rebuild test missing |
| ML-REQ-004 | Meet job throughput and attribute cost (S-REQ-004, ML-SRC-003) | Job profile and GR-003 values TBD | ML-D4 | Benchmark missing |
| ML-REQ-005 | Detect capacity, export and client failures, and manage lifecycle (S-REQ-005) | Thresholds and response times TBD | ML-D8 | Alert test missing |
| ML-REQ-006 | Trace implementation and controls before promotion (S-REQ-006) | Component, controls and tests at a recorded revision | [Deployment](#deployment-and-guardrails) | Candidate component exists. Live verification remains open |

## Diagrams

The logical view shows a Blob-integrated deployment. The recovery view
shows the dependency both regions share. These designs assume the required
exceptions are approved before use. Version 0.4, 12 December 2026. See the
[decisions](#variants-and-key-decisions) and [ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

**Parallel file platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/managed-lustre-platform-logical.mmd).

```mermaid
flowchart TB
  client["Linux compute clients"]
  jobs["Import and export operator"]
  fs["Azure Managed Lustre"]
  blob["Dedicated Blob Storage account"]
  logs["Azure Monitor"]
  client -->|"Mount and run jobs"| fs
  jobs -->|"Start one job at a time"| fs
  blob -->|"Import inputs"| fs
  fs -->|"Export changed files"| blob
  fs -->|"Metrics and logs"| logs
```

Compute clients mount the file system and run jobs. With Blob
integration, input is imported from a dedicated storage account and new or
changed files are exported back. The authoritative source stays elsewhere.

### Deployment view

**Parallel file platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/managed-lustre-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph primary["Primary region"]
    subgraph net["Virtual network"]
      clients["Linux clients"]
      fs["Lustre in a dedicated subnet"]
      pe["Blob private endpoint"]
      clients -->|"Mount and file operations"| fs
      fs -->|"Import and export"| pe
    end
    blob["Dedicated Blob Storage account"]
    pe -->|"Private Link"| blob
  end
  subgraph recovery["Recovery region"]
    newfs["Replacement Lustre file system"]
    second["Separate Blob private endpoint"]
    newfs -->|"Import verified results"| second
  end
  second -->|"Private Link"| blob
```

Both regions depend on one storage account. This design cannot recover
from loss of that account or its region. Each file system needs a working
network path and private DNS. Test both directions on TCP ports 988 and
1019–1023 between clients and the file system. Validate outbound access
separately. Customer-managed keys would require a vault in each region.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| ML-D1 | ML-REQ-001 | Use a parallel file system only for jobs that need it. Client kernel management and network work may outweigh the benefit for simple access. | Recommended. [OV], [CLI] | TBD |
| ML-D2 | ML-REQ-002 | Dedicated subnet that allows only the required traffic and denies the rest, root squash on, and virtual network encryption with supported client VM series. The service does not enforce encryption. | Recommended. [PRE], [NSG], [SQUASH], [VENC] | TBD |
| ML-D3 | ML-REQ-003 | Treat file system data as reconstructible, and keep the authoritative copy and required results elsewhere. No native backup or snapshot feature was found. Export adds job time. | Recommended. [OV], [EXP] | TBD |
| ML-D4 | ML-REQ-004 | Choose throughput tier and capacity from a benchmark, and delete file systems that are idle, after [retirement](#operating-model-and-consumer-lifecycle) checks. Capacity cannot be reduced. | Recommended. [CREATE] | TBD |
| ML-D5 | ML-REQ-003 | Decide Blob integration at creation. Enable it where results must leave the file system through Azure's export. It needs account key access on that account. | Recommended. [BLOB], [PRE] | TBD |
| ML-D6 | ML-REQ-001 | Pin client images and kernel versions, and upgrade a kernel only when a matching Lustre module exists. Patching can lag. | Recommended. [CLI], [PLAN] | TBD |
| ML-D7 | ML-REQ-002 | Use Microsoft-managed keys unless a documented requirement needs customer-managed keys, which require a vault with public access enabled. | Recommended. [CMK], GR-001, GR-002 | TBD |
| ML-D8 | ML-REQ-005 | Alert on object and file usage and on security changes, check export results, collect audit logs and set the maintenance window. | Recommended. [MONL], [EXP], [CREATE] | TBD |
| ML-D9 | ML-REQ-003 | Protect the integrated Blob account against overwrite and deletion, following the [Blob Storage standard](../../standards/blob-storage.md). Compatibility with Blob integration is unverified. | Recommended. See [Blob integration](#blob-integration-and-data-movement) | Data owner, TBD |

No ADR records a Managed Lustre decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Managed file share | ML-REQ-001, ML-D1 | Shared files without parallel throughput needs | Simpler clients. See [Azure Files](azure-files-platform.md) and [NetApp Files](azure-netapp-files-platform.md). |
| Standalone scratch file system | ML-REQ-003, ML-D5 | Data is disposable or jobs copy results out themselves | No Shared Key dependency. Azure export cannot be added later [EXP]. |
| Blob-integrated file system | ML-REQ-003, ML-D5 | Input and results live in Blob Storage | Hierarchical storage management. Export limits apply [BLOB], [EXP]. |
| AKS with the CSI driver, static provisioning | ML-REQ-001 | Jobs run on AKS against an existing file system | Only the listed Linux node OS types. See [clients and AKS](#clients-and-aks) [CSI]. |
| AKS dynamic provisioning | ML-REQ-001, 003 | File systems whose lifecycle follows a volume claim | The driver creates the file system and needs rights to delete it. **With `reclaimPolicy: Delete`, which Microsoft's example uses, deleting the claim deletes the file system and its data.** Use `Retain` for anything not disposable [DYN]. |

**Recommended:** prefer static provisioning. Dynamic provisioning needs the CSI
controller identity to read and join the subnet, validate its requirements, and
read, create, update and delete file systems [DYN]. By default that identity is
the node kubelet identity [DYN]. If you need dynamic provisioning, install with
Helm and use Microsoft Entra Workload Identity [DYN]. The kubelet identity then
need not hold delete rights (**Inference**). Whether the driver can set root
squash or customer-managed keys was not checked.

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Data loss and irreversible choices

Read these before approving a variant.

An import into an existing file system uses one conflict mode for files that
already exist [IMP]:

| Mode | What happens on a conflict | Auto-import with deletions enabled, when the blob is deleted |
| --- | --- | --- |
| `fail` | The job fails immediately with an error | Not documented |
| `skip` | The job skips the file | Unmodified files are **deleted**. Files modified in Lustre remain |
| `overwrite-dirty` | A Clean and Archived file only has its attributes updated, if necessary. Any other file is **deleted and reimported** | Files are **deleted**, even if modified in Lustre |
| `overwrite-always` | A dirty (modified) file is **deleted and reimported**. A clean file is released | Not documented |

- **Import can destroy local files.** Use the table above [IMP]. The auto-import
  deletion table calls `overwrite-dirty` "Overwrite if dirty". A Clean and
  Archived state does not guarantee that the file matches the blob [IMP].
- **Export does not carry everything.** Export saves owner, group and
  permissions as blob metadata for the files it exports. Metadata-only changes
  (owner, permissions, extended attributes, rename) are not exported, and
  deletes are not propagated. Auto-export behaves the same for renames,
  ownership, permissions and deletes [EXP].
- **Export from an active file system can fail to copy all data** [EXP].
- **Deleting an AKS volume claim can delete the file system and its data**
  where dynamic provisioning uses `reclaimPolicy: Delete`. With `Retain`, the
  persistent volume and file system remain [DYN].
- **Changes on both sides, or overlapping paths, can overwrite blobs** [EXP].
- **File system disks are locally redundant**, in one zone you choose [OV],
  [CREATE]. No native backup or snapshot feature was found. Its absence is not
  confirmed.

Fixed at creation or one-way:

- capacity can grow but not shrink [CREATE]
- key type, assigned managed identity, Blob integration and the initial import
  prefix [CREATE], [CMK], [IMP]
- virtual network and subnet [PRE].

Deployment fails if:

- the file system cannot access the blob container, for example because the role
  assignments do not exist first. Validation does not detect this [PRE]
- the subnet contains, or has contained, Azure NetApp Files resources [PRE]
- required outbound access is missing [PRE]. The
  [private subnet default](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
  depends on the API version used to create the virtual network. Verify
  the actual subnet settings and provide an explicit outbound path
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
portal. Without it, existing data does not move [XPND]. **Recommended:** set it
explicitly. Terraform expansion uses an `azapi_resource` expansion job. Confirm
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
- **Allow rules alone do not restrict access.** The default
  `AllowVnetInBound` and `AllowVnetOutBound` rules already permit the Lustre
  ports [PRE]. **Inference:** this includes hosts in peered networks.
- **Recommended** (follows [NSG] and
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md)): add the
  rules below, then an explicit deny of all other traffic in each direction.

| Direction | Allow, in this order of purpose | Then |
| --- | --- | --- |
| Inbound | Traffic within the file system subnet. TCP 988 and 1019 to 1023 from the approved client subnets only. TCP from `AzureMonitor` to `VirtualNetwork` | Deny all other inbound [NSG] |
| Outbound | Traffic within the subnet, the Lustre ports to the client subnets, and every platform rule listed in [NSG] | Deny internet and all other outbound [NSG] |

- Test that a non-client host in the same virtual network, and one in an
  unapproved peered network, cannot mount.
- Outbound sources differ. [PRE] cites the `AzureCloud` service tag. [NSG] lists
  narrower rules, from a test in one region with Blob integration. Start from
  [NSG] and test in the target region. Missing essential services can degrade the
  service and Microsoft's support [PRE], [NSG].
- [NSG] offers a connectivity check script. It does not test the Lustre ports.
- Do not change the `amlfs-*-snic` network interfaces. Check the custom DNS
  guidance and keep `ypbind` off port 988 [PRE].
- The Blob account must be reachable from the file system subnet [PRE].
  **Recommended:** use a private endpoint with private DNS zone integration and
  disable public network access
  ([BLOB-STD-001](../../standards/blob-storage.md)). Any other path needs a
  recorded GR-001 exception.
- **Inference:** the deny-all outbound rule also needs an allow for TCP 443 to
  the private endpoint address. Test import and export before relying on it.
- **Microsoft recommends** the same region and zone as the clients [CREATE].
- AKS in another virtual network needs connectivity to the file system network,
  and private subnets need explicit outbound access such as NAT Gateway [CSI].

### Blob integration and data movement

- Supported accounts are standard (any redundancy) or premium block blob (LRS or
  ZRS: locally or zone-redundant storage), with or without a hierarchical
  namespace, and may be in another subscription [PRE].
- Before creation, assign Storage Account Contributor and Storage Blob Data
  Contributor to the service principal shown as HPC Cache Resource Provider or
  `storagecache`, and allow up to five minutes [PRE].
- **Recommended:** assign both roles on the dedicated storage account only, never
  on a resource group or subscription. Remove them when no file system uses the
  account (**Inference:** file systems share this service principal).
- Data and logging containers are two containers in the same account [PRE].
- Only one Blob job (manual import, manual export, auto-import or auto-export)
  runs at a time [IMP].
- Imported file contents load on first access. Use `lfs hsm_restore` to
  prefetch. Deployment can finish before import does [IMP].
- Files added to the container later need an import job [PRE], [IMP].
- Auto-import relies on change feed, which does not support hierarchical
  namespace accounts. Keep change feed retention at least seven days, and do not
  run `lfs hsm_*` commands during auto-import [IMP].
- Export sends only new or changed files. Hard links become separate blobs, and
  names that are not valid blob names fail [EXP].
- Where wider redundancy is needed, export to a ZRS or geo-redundant (GRS) Blob
  account [OV].
- **Recommended:** use a dedicated account per trust boundary, not a main
  [data lake](azure-data-lake-storage-gen2-platform.md) account, so the key
  access exception does not spread.
- **Recommended:** prefer `fail` or `skip` on import unless the data owner
  accepts overwrite. `skip` does not stop auto-import deletions of unmodified
  files. Leave auto-import deletions off unless the data owner accepts them.

Protect exported results independently of the file system (ML-D9).
Prefer a dedicated flat namespace account when you need auto-import or
version history. The [Blob feature matrix](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-feature-support-in-storage-accounts)
excludes both change feed and blob versioning on hierarchical namespace
accounts. If the workload needs that namespace, use manual import, agree
alternative protection and resolve the BLOB-STD-010 gap before deployment.
Test recovery with the selected account features.

| Protection | Repository rule |
| --- | --- |
| Redundancy | [BLOB-STD-004](../../standards/blob-storage.md): ZRS or GZRS, with its listed exceptions |
| Blob and container soft delete | [BLOB-STD-005](../../standards/blob-storage.md): at least seven days |
| Delete lock on the account | [BLOB-STD-006](../../standards/blob-storage.md). A lock does not protect individual blobs ([Blob pattern](../../patterns/data/blob-standard.md)) |
| Versioning | [BLOB-STD-010](../../standards/blob-storage.md). The [Blob module](../../../infra/terraform/modules/data/blob-storage/main.tf) enables versioning. Test the lifecycle rule and restore a previous version on a flat namespace account |
| Backup | The [Blob pattern](../../patterns/data/blob-standard.md) requires vaulted backup where account deletion or ransomware is a threat, subject to its support check |

### Identity and access

- Root squash restricts client root access. Its default mode, `None`, disables
  it. Other modes are `RootOnly` and `All`. Trusted clients are listed by NID in
  `noSquashNidLists` [SQUASH].
- Root squash needs REST API 2024-03-01 or later. A PATCH replaces existing
  settings, so send every value [SQUASH].
- The client authentication model and user identity integration were not
  verified. Do not assume Microsoft Entra or Active Directory authentication for
  mounts.
- **Recommended:** until verified, treat any host that can reach the file system
  as able to mount it. Isolate it by workload and trust level with the
  [network deny rules](#network).

### Encryption and guardrail exceptions

- Data is encrypted at rest with Microsoft-managed keys by default, with virtual
  machine host encryption [OV], [CMK].
- Customer-managed keys can be set only at creation. They need a vault in the
  same subscription and region with purge protection and Azure role-based access
  control (RBAC), an RSA 2048 key and a user-assigned identity [CMK]. The
  identity needs vault access before creation, or creation fails [CREATE].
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
  maintenance event and reboot. Existing virtual machines also need a reboot
  [VENC]. Enable it before creating the file system.

The adopter must record an exception for each conflict that applies. These do
not change the guardrails.

| Product requirement or choice | Conflicts with | Exception must cover |
| --- | --- | --- |
| The integrated storage account must have account key access enabled [PRE] | [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) identity preference, [BLOB-STD-002](../../standards/blob-storage.md) and any rule that disables Shared Key | Limitation, least privilege, key storage and rotation, monitoring, approver and expiry |
| A customer-managed key vault must have public access enabled, either all networks or selected networks with the trusted services bypass [CMK] | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [KV-STD-002 and KV-STD-003](../../standards/key-vault.md) and any private-only vault rule or policy | Selected networks where possible, compensating controls, approver and expiry |
| Transit encryption is not enforced [VENC] | GR-002, where any client path is unencrypted | Affected paths, compensating controls, approver and expiry |
| The Blob account is reached without a private endpoint, or has public network access enabled (a choice, not a product requirement) | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [BLOB-STD-001](../../standards/blob-storage.md) | Reason, network rules, compensating controls, approver and expiry |
| A Blob protection rule is not met, for example because its compatibility is untested or fails the test (not a product requirement) | [BLOB-STD-004, BLOB-STD-005, BLOB-STD-006 or BLOB-STD-010](../../standards/blob-storage.md) | Rule, reason, compensating controls, approver and expiry |

If you use a public path, [PRE] recommends access from selected virtual networks
over all networks.

The [private Key Vault pattern](../../patterns/security/private-key-vault.md)
cannot be used unchanged for this key. The
[Blob Storage pattern](../../patterns/data/blob-standard.md) cannot be used
unchanged for this account. Its Terraform module disables Shared Key, while
Lustre Blob integration requires account key access [PRE]. BLOB-STD-002
allows a time-limited exception only for a client that cannot use Entra ID.
Keep anonymous access off. If the exception or a compatible deployment path
is missing, choose standalone storage with a tested application copy or stop.

### Clients and AKS

- Supported distributions include Ubuntu 24.04, 22.04 and 20.04, Azure Linux 3,
  and RHEL or AlmaLinux 10.2, 9.x and 8.6 to 8.10. Check exact Lustre and kernel
  versions in [PLAN]. Ubuntu 18.04 and RHEL 7 are frozen at 2.15.4 [PLAN].
- On 8.x, **Microsoft recommends** 8.10. Versions 8.6 to 8.9 are listed as
  compatible but receive no Red Hat errata [CLI].
- **With prebuilt kmod packages, upgrading the kernel before a matching module is
  published stops the client from loading.** DKMS rebuilds the module on a
  kernel upgrade but is unsigned, which affects Secure Boot [PLAN].
- **Microsoft recommends** the Ubuntu LTS kernel rather than HWE [CLI].
- For RHEL 9 production, **Microsoft recommends** 9.6 Extended Update Support
  (EUS), which ends 31 May 2027 [CLI]. That is before this document's review
  date, so choose the successor first (ML-OPEN-010).
- Lustre 2.17 is not a long-term release [CLI].
- **Conflict:** [CLI] says packages do not yet support RHEL or AlmaLinux 9.8,
  while [PLAN] lists 9.8. Do not use 9.8 until a test confirms it.
- AKS uses the CSI driver. Other Kubernetes installations are not supported.
  Driver v0.6.0 needs Kubernetes 1.29 or later, and Windows node pools are not
  supported [CSI].
- Driver v0.6.0 images cover the `Ubuntu2204`, `Ubuntu2404` and `AzureLinux3`
  node OS types, plus `Ubuntu2004` Confidential VM pools as a deprecated path
  [CSI].
- AKS nodes also need outbound access to Microsoft Container Registry,
  `packages.microsoft.com` and their node image's OS package repositories [CSI].
- **Inference:** automatic node OS upgrades
  ([AKS-STD-005](../../standards/aks.md)) can change kernels. Test the driver on
  each new node image.

### Resilience and recovery

This example separates compute output from the results that must survive the file system.

![An export job copies results to Blob Storage. An independent read checks the exported data before the file system is removed.](../../diagrams/lustre-export.drawio.svg)

Reopen the exported data from storage before removing the file system. Record any skipped paths and reconcile the expected file count.

[Edit this design example in draw.io](../../diagrams/lustre-export.drawio). Updated 12 December 2026.

- A file system lives in one region and one zone [REGION], [CREATE]. Zone outage
  behaviour was not verified.
- Regional recovery means creating a new file system in a second region against
  the same Blob store, and remounting every client because mount addresses
  differ [REGION].
- That plan does not cover a complete outage of the storage account's region.
  Data must be saved outside the region manually [REGION].
- The new file system can only recover data that had reached Blob Storage
  (**Inference**).
- The service does not store customer data outside its region. Your Blob
  replication choice is separate [OV].
- The regional recovery page has a stale archive link. Use the export guidance
  [EXP].

Before an outage, make sure the Blob store is accessible from the recovery
region. Prepare to repeat these items there [REGION]:

- virtual network and subnet structure
- cluster capacity
- details of client machines, if they are in the same region as the file system
- the mount command

**Recommended:** also prepare these in the recovery region:

- network rules and outbound access
- any limit increase the capacity needs
- client images
- a route to the Blob account: its own private endpoint and DNS, or network
  rules. **Inference:** a region-specific `Storage.<region>` security rule would
  not cover an account in another region
- role assignments on the storage account
- with customer-managed keys, a vault in that region, because the vault must be
  in the same region as the file system (**Inference** from [CMK]).

**Recommended** recovery order. It has not been tested. The platform owner runs
it after the data owner agrees.

1. Stop job writes to the original file system.
2. Cancel or disable its import, export, auto-import and auto-export jobs.
   Confirm that none is running.
3. If the original is unreachable, block its network path to the storage account,
   for example by removing its private endpoint connection (**Inference**). Do
   not remove the role assignments the new file system needs. If you cannot
   block it, do not let the new file system export to the same paths.
4. Create the replacement file system and check the import result. Compare
   the most recent successful export with the last required job checkpoint.
   A successful import cannot recover results that never reached Blob Storage.
5. Mount a test client. Read the required files to trigger content retrieval,
   compare checksums and validate ownership and permissions. Time this work
   as part of recovery. An imported directory listing alone proves too little.
6. Compare elapsed time and missing outputs with the agreed objectives.
   Resolve any shortfall before remounting the remaining clients and resuming jobs.

Failback is not designed (ML-OPEN-009). Do not let the original resume Blob jobs
when its region returns.

### Maintenance, monitoring and cost

- Maintenance occurs about every three months. Workloads that access the file
  system pause while an update is applied, then resume [CREATE].
- The file system might be temporarily unavailable and new mounts may time out.
  On AKS, the impact can vary with workload design, health checks and restart
  policies. Some workloads might restart, or be unable to start, if they need
  storage during this time [CREATE].
- **Recommended:** make AKS health checks and restart policies tolerate this
  pause.
- Set the maintenance window and add Service Health alerts [CREATE].
- Platform metrics are collected automatically. Audit logs (`AFSAuditLogs`) need
  a diagnostic setting [MONL]. **Recommended:** create it for production.
- Microsoft's example alerts fire when OST bytes or files used exceed 0.85 of the
  total. MDT bytes available and files free are also exposed [MONL]. Thresholds
  are adopter inputs.
- **Recommended:** add Activity Log alerts on changes to the file system
  (including root squash), network security group rules, role assignments and the
  key vault. Key operations need vault audit logs
  ([KV-STD-006](../../standards/key-vault.md)).
- For auto-export, watch **Files Failed** and the last successful iteration. For
  manual jobs, check job status and the logging container [EXP]. No Azure Monitor
  alert for a failed Blob job was verified, so name who checks and how often.
- Azure Monitor has Resource Health alerts [MONL]. Their support for Managed
  Lustre was not verified. Compute owners detect client mount failures.
- On a capacity alert, **Recommended:** pause writers, then remove only data
  confirmed safe elsewhere, or expand. Expansion needs the support enablement,
  free subnet addresses and cannot be reversed [XPND].
- Cost follows provisioned capacity and throughput tier [CREATE], [XPND], plus
  Blob capacity, transactions and change feed. The pricing and billing page was
  not checked.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed Lustre file system | Parallel file access: ML-REQ-001, 004 | Lustre client mount | Platform owner. Candidate component described below |
| Subnet, security rules, outbound path | Client and platform paths: ML-REQ-002 | Virtual network | Network owner. Unverified |
| Blob account and containers | Import and export: ML-REQ-003 | Hierarchical storage management | Data owner. Unverified |
| Client images | Mount capability: ML-REQ-001 | Kernel and Lustre module | Compute owner. Unverified |
| Metrics, logs and alerts | Detection: ML-REQ-005 | Azure Monitor | Operations owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, zone, support requests, state | Enterprise supplies scope. Platform operates | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates virtual networks and peerings. It does not create a Lustre file system. |
| Identity | Service principal roles, key identity, CSI controller identity, operator roles | Identity team supplies. Platform assigns before creation | Untested |
| Networking | Dedicated subnet, peering, DNS, private endpoint, outbound | Network owner supplies. Job owners state client networks | Untested |
| Governance | Policy, tags, recorded exceptions | Governance and security owners decide | No assignment |
| Monitoring | Alerts, logs, incident routing | Operations supplies. Job owners report job failures | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Lustre alerts |

## Security and threat model

Assets are job data, results, the integrated storage account and its keys,
encryption keys and client hosts. Trust boundaries are client to file system,
file system to Blob account and operator to control plane. No formal threat
model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| ML-T1: an unauthorised or compromised client reads or changes data | ML-REQ-002, GR-001, GR-002 | ML-D2. Compute and security owners | Denied path and root squash tests missing | Authentication model unverified. Acceptance TBD |
| ML-T2: results are lost before or during export | ML-REQ-003 | ML-D3, D5. Data owner | Export verification test missing | Metadata-only changes and renames not exported. Acceptance TBD |
| ML-T3: storage key exposure from the required key access | ML-REQ-002, GR-002 | Dedicated account, restricted roles, rotation once tested (effect on Blob integration unverified). Security owner | Exception and rotation test missing | Acceptance TBD |
| ML-T4: a kernel update stops clients mounting | ML-REQ-001 | ML-D6. Compute owner | Image test missing | Delayed kernel fixes. Acceptance TBD |
| ML-T5: blobs or the storage account are overwritten or deleted | ML-REQ-003 | ML-D9. Data and security owners | Restore test missing | Feature compatibility unverified. Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network](#network) | ML-REQ-002 | Lustre rules and outbound access not mapped |
| [Private Link and private DNS](../../patterns/networking/privatelink-standard.md) | [Network](#network) | ML-REQ-002 | Guidance only. Blob endpoint for Lustre not tested |
| [Private Blob Storage](../../patterns/data/blob-standard.md) | [Blob integration](#blob-integration-and-data-movement) | ML-REQ-003 | Guidance only. Cannot be used unchanged: Shared Key |
| [Private Key Vault](../../patterns/security/private-key-vault.md) | [Encryption](#encryption-and-guardrail-exceptions) | ML-REQ-002 | Cannot be used unchanged: public access |
| [Private AKS](../../patterns/containers/private-aks.md) | [Clients and AKS](#clients-and-aks) | ML-REQ-001 | CSI driver and connectivity not mapped |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#maintenance-monitoring-and-cost) | ML-REQ-005 | Lustre alerts not mapped |
| [Scratch file-system pattern](../../patterns/data/lustre-managed.md), guidance | Single-zone root-squashed scratch file system (no integrated Blob import or export) | ML-REQ-001 to 006 | Candidate module, example and mock tests exist. Integrated Blob import/export, policy controls and Azure proof remain open |

Apply the Managed Lustre standard alongside the standards for its dependencies,
including [Virtual Network](../../standards/virtual-network.md),
[Blob Storage](../../standards/blob-storage.md),
[Key Vault](../../standards/key-vault.md) and [AKS](../../standards/aks.md).

## Well-Architected Framework and evidence

No Well-Architected service guide for Azure Managed Lustre was found in the
service guide index [WAFIX]. The grouping below is this repository's synthesis
of product documentation, not a Microsoft assessment.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | ML-REQ-003, ML-D3, D5 | Authoritative copy elsewhere, verified export, protected Blob data, rebuild plan | One zone. Objectives missing |
| Security | ML-REQ-002, ML-D2, D7 | Isolated subnet, root squash, encrypted paths | Exceptions required before use. Authentication unverified |
| Cost Optimization | ML-REQ-004, ML-D4 | Benchmark, create per job, delete when idle | Create and import time not measured |
| Operational Excellence | ML-REQ-005, ML-D6, D8 | Pinned images, alerts, delete checklist | [Candidate runbook](../../runbooks/managed-lustre-operations.md), untested |
| Performance Efficiency | ML-REQ-004, ML-D4 | Tier by benchmark, same zone as compute | No measurements |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Follow create and first mount below | Supply job profile, client image and results to keep | [Candidate runbook](../../runbooks/managed-lustre-operations.md), untested |
| Operations | Watch capacity, Blob jobs and maintenance notices | Keep client modules matched. Report job failures | Thresholds TBD |
| Change and transition | Test expansion, driver and client versions | Test images before rollout | No migration plan |
| Exceptions and deprecation | Review the exceptions above before expiry | Accept risk through the accountable authority | None approved |
| Offboarding | Follow the retirement order below | Confirm results are complete and authorise deletion | Evidence TBD |

### Create and first mount

**Recommended** order. It has not been run.

| Step | Owner | Done when |
| --- | --- | --- |
| 1. Choose variant, region, zone, tier, capacity, key type and import prefix | Platform, job and data owners | Choices are recorded |
| 2. Record each [exception](#encryption-and-guardrail-exceptions) that applies | Security and governance owners | Each has an approver and expiry |
| 3. Size and create the subnet, [network rules](#network) and outbound access | Network owner | The [NSG] check script passes. It does not test Lustre ports |
| 4. Enable virtual network encryption on file system and client networks | Network owner | Enabled before creation |
| 5. For Blob integration, create the account, two containers, [data protection](#blob-integration-and-data-movement) and role assignments, then wait up to five minutes | Platform and data owners | Both roles show on the account only |
| 6. For Blob integration, create the Blob private endpoint with private DNS zone integration, disable public network access and add the [TCP 443 outbound allow](#network) to the endpoint address. Use another path only with a recorded GR-001 exception | Network owner | The endpoint and allow rule exist and public network access is disabled, or the exception is recorded |
| 7. For customer-managed keys, create the vault, key and identity access | Security owner | The identity has vault access |
| 8. If capacity may grow, raise the support request that enables expansion [XPND] | Platform owner | Support confirms enablement |
| 9. Create the file system | Platform owner | Deployment succeeds and any initial import has finished [IMP] |
| 10. Set root squash, maintenance window, diagnostic setting and alerts | Platform owner | Settings read back and a test alert arrives |
| 11. [Install the client](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install) and mount | Compute owner | `df -h` shows the mount and a test file reads back |
| 12. Try to mount from an unapproved host and test root squash | Security owner | The mount fails and root is squashed |

Mount to the MGS address. The portal **Client connection** pane gives the
command, in this form [CONN]:

```bash
sudo mount -t lustre -o noatime,flock <MGS_IP>@tcp:/lustrefs /<client_path>
```

Unmount cleanly, without `-f` or `-l`, before shutting a client down. Otherwise
other clients can have performance problems [CONN].

### Retirement order

**Deleting a file system is irreversible.** Retirement for a Blob-integrated file
system follows [EXP]. Only one Blob job runs at a time, including auto-import and
auto-export [IMP]. A manual export cannot start while either is running.

1. Stop all I/O.
2. Cancel any running import or auto-import job. Check that none is running.
3. Export by the method in use:
   - With auto-export, wait for a successful iteration that began after I/O
     stopped (this timing rule is an **Inference**) with a failed file count of
     zero. Then disable auto-export.
   - For a manual export, disable auto-export first. Run the export job with a
     path that covers every result. Require a successful status and no failed
     files in the logging container.
4. **Recommended:** list every result in the file system with path, size, owner,
   group and permissions. Add extended attributes where the data owner relies on
   them, and checksums where the data owner requires them.
5. Compare the list with the destination blobs. Export does not carry renames, or
   ownership, permission or extended attribute changes made without a content
   change. A renamed file may exist in Blob only under its old name.
6. Copy out every mismatch and compare again. Record what you accept as lost.
7. Unmount the clients. Delete the file system after the data owner authorises it.

For a standalone file system there is no export job. **Recommended:**

1. Stop all I/O.
2. Copy results out with client commands [EXP].
3. Compare file counts, sizes and, where required, checksums. Require no copy
   errors and no mismatches.
4. Unmount the clients. Delete the file system after the data owner authorises it.

With dynamic provisioning, finish these checks **before** deleting the volume
claim [DYN].

## Deployment and guardrails

The [coverage register](../../resource-coverage.yaml) records no Managed Lustre
test kit or Azure proof. A scratch service module, pattern and example exist. They omit integrated Blob staging and supply no Azure recovery proof.
Microsoft's Terraform sample pins `azurerm` to `~>3.0`, offers
no 20 MBps tier and uses `azurerm_managed_lustre_file_system` [TF]. Treat it as
dated: check current provider documentation and Azure Verified Modules before
building.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| ML-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for Managed Lustre | Subnet rules, Blob endpoint and vault exception. Network and policy owners |
| ML-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for Managed Lustre | Transit encryption, root squash and key access exception. Security and policy owners |
| ML-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for Managed Lustre | Tag values and controls. Governance owner |

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to disk, volume and recovery copies. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to disk, volume and recovery copies. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Current candidate delivery scope

The current [pattern](../../patterns/data/lustre-managed.md), [module](../../../infra/terraform/modules/data/managed-lustre/README.md), [example](../../../infra/terraform/examples/managed-lustre/README.md) and [runbook](../../runbooks/managed-lustre-operations.md) are scoped candidates. They create a single-zone, root-squashed scratch file system with external staging and checkpoints, and configure no integrated Blob import or export.

The named `AMLFS_STD_004_squash_every_root` assertion checks planned configuration. It does not establish effective access or recovery in Azure.

Follow the pattern requirement dispositions and numbered runbook checks. Keep unperformed client, denial, telemetry, performance and recovery checks open.

| Profile | Implementation boundary |
| --- | --- |
| Base | The linked module creates only its stated service resources. |
| Optional | Follow the example for any optional profile. Reassess its dependencies and plan separately. |
| Environment | Operators verify the full consumer path and recovery outcome. No new Azure evidence is claimed. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Data durability, creation-time choices, exceptions and threat model | Architecture, security, data and operations. Open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised mount, denial, export and rebuild tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm region, zone, tier, capacity, subnet size and owners.
- [ ] Confirm role assignments and outbound access before creation.
- [ ] Record the applicable exceptions with approver and expiry.
- [ ] Mount from every client image. Test denied paths and root squash.
- [ ] Confirm a non-client host in the same or a peered network cannot mount.
- [ ] Confirm import and export work through the private endpoint with public
      access disabled.
- [ ] Test each Blob data protection feature with Blob integration.
- [ ] Export, verify, delete and rebuild. Compare data and permissions.
- [ ] Trigger capacity alerts and confirm the maintenance window.
- [x] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| ML-OPEN-001 | ML-REQ-001, 003 | Client, data lifecycle and recovery behaviour sourced but not tested. Selected standard claim records exist. Full RA source verification remains incomplete | Compute and data owners | Open |
| ML-OPEN-002 | ML-REQ-006 | Candidate component exists. Controls and live outcomes remain partial | Engineering and security owners | Open |
| ML-OPEN-003 | ML-REQ-001 to 006 | Targets and named owners missing (service standard and resource-coverage entries exist) | Architecture and repository owners | Open |
| ML-OPEN-004 | ML-T1 to T5 | Client authentication unverified. No threat model or approved exceptions | Security and evidence-verifier roles | Open |
| ML-OPEN-005 | ML-REQ-003 | No export or rebuild exercise. Zone behaviour unverified | Operations owner | Open |
| ML-OPEN-006 | ML-REQ-001, 003 | Dynamic provisioning deletion behaviour: answered by [DYN], not tested | Container platform and evidence-verifier roles | Closed |
| ML-OPEN-007 | ML-REQ-002, ML-T3 | Customer-managed key version rotation and storage account key rotation effects unverified | Security and evidence-verifier roles | Open |
| ML-OPEN-008 | ML-D9, ML-T5 | Compatibility of soft delete, versioning, lock and backup with Blob integration unverified | Data and evidence-verifier roles | Open |
| ML-OPEN-009 | ML-REQ-003 | Failback after regional recovery not designed. Recovery order untested | Operations and data owners | Open |
| ML-OPEN-010 | ML-REQ-001, ML-D6 | Choose the successor to RHEL 9.6 EUS before 31 May 2027 | Compute owner | Open |

SLA, prices, quotas, regional availability and firewall guidance were not
checked.

## Related artefacts and sources

- Reference architectures:
  [Data Lake Storage](azure-data-lake-storage-gen2-platform.md),
  [Azure Files](azure-files-platform.md),
  [NetApp Files](azure-netapp-files-platform.md),
  [shared baseline](selection-platform-common.md).
- Patterns: [Managed Lustre](../../patterns/data/lustre-managed.md),
  [virtual network](../../patterns/networking/virtual-network.md),
  [Private Link](../../patterns/networking/privatelink-standard.md),
  [Blob Storage](../../patterns/data/blob-standard.md),
  [private Key Vault](../../patterns/security/private-key-vault.md),
  [private AKS](../../patterns/containers/private-aks.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Selection guide:
  [storage](../../tech-select-guide/technology-selection-guide-storage.md).
- Guardrails: GR-001 to GR-012 above and in the [coverage register](../../standards/all-resources/coverage.yaml).
- Resource standards: [Managed Lustre](../../standards/managed-lustre.md),
  [Virtual Network](../../standards/virtual-network.md),
  [Blob Storage](../../standards/blob-storage.md),
  [Key Vault](../../standards/key-vault.md), [AKS](../../standards/aks.md).
- Service guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- OV: [Overview](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-overview)
- CREATE: [Create a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/create-file-system-portal)
- PRE: [Prerequisites](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-prerequisites)
- BLOB: [Blob integration](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/blob-integration)
- IMP: [Import data](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/import-data)
- EXP: [Export data](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data)
- NSG: [Configure a network security group](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/configure-network-security-group)
- MONL: [Monitor a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/monitor-file-system)
- XPND: [Expand a file system](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/expand-file-system-portal)
- CONN: [Connect clients](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/connect-clients)
- CLI: [Install the client](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install)
- PLAN: [Plan client installation](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install-plan)
- CSI: [CSI driver for Kubernetes](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/use-csi-driver-kubernetes)
- DYN: [CSI driver dynamic provisioning](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/use-container-storage-interface-driver-dynamic-provisioning)
- CMK: [Customer-managed keys](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/customer-managed-encryption-keys)
- VENC: [Virtual network encryption](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/vnet-encryption)
- SQUASH: [Root squash](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/root-squash-configure-settings)
- REGION: [Region recovery](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-region-recovery)
- TF: [Terraform quickstart](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/create-aml-file-system-terraform)
- WAFIX: [Well-Architected service guide index](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
