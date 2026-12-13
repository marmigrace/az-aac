---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Storage

## 1. Business Context

### 1.1 Drivers & Objectives

Choose storage by data type, access patterns, performance, durability, and recovery requirements.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| Blob Storage, including Data Lake Storage Gen2, Azure Files, Azure NetApp Files and managed disks | Logs, metrics and traces, which go to the landing zone's Log Analytics workspace |
| | Data transfer appliances, such as Azure Data Box and Azure Stack Edge |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([Blob Storage](../reference-architectures/data/azure-blob-storage-platform.md), [Data Lake Storage Gen2](../reference-architectures/data/azure-data-lake-storage-gen2-platform.md), [Azure Files](../reference-architectures/data/azure-files-platform.md), [NetApp Files](../reference-architectures/data/azure-netapp-files-platform.md), [managed disks](../reference-architectures/data/azure-managed-disks-platform.md), and exception candidates [Elastic SAN](../reference-architectures/data/azure-elastic-san-platform.md), [Managed Lustre](../reference-architectures/data/azure-managed-lustre-platform.md) and [Container Storage](../reference-architectures/data/azure-container-storage-platform.md)) and patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Storage is chosen by the kind of data first: objects, files or virtual machine disks.

Where more than one option fits, the one with less operational overhead comes first, and PaaS before IaaS.

### 2.2 Decision Tree

Apply to each storage need. Stop at the first yes. The result is a starting
candidate; confirm it with the [selection validation](#41-selection-validation)
checks.

1. Is pooled SAN storage over iSCSI, a parallel file system for
   high-performance computing, or fully managed persistent volumes for AKS
   needed? Architecture review (candidates: Elastic SAN, Managed Lustre,
   Container Storage).
2. Is it block storage for a virtual machine's operating system or data disks?
   **Azure managed disks**.
3. Is it unstructured object data? **Azure Blob Storage**, with Data Lake
   Storage Gen2 where analytics needs a hierarchical file system.
4. Is it a file share?
   - With high throughput and low latency needs, a migration from an
     on-premises NetApp system, or SMB and NFS access to the same data:
     **Azure NetApp Files**.
   - Otherwise: **Azure Files**.
5. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the defaults can't provide | Use instead |
| --- | --- |
| File shares that need high throughput and low latency, a migration from an on-premises NetApp system, or SMB and NFS clients accessing the same data on one volume | Azure NetApp Files |
| None of the above fits, such as pooled SAN storage over iSCSI, a parallel file system for high-performance computing or fully managed persistent volumes for AKS | An architecture review. Candidates include Azure Elastic SAN, Azure Managed Lustre and Azure Container Storage |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Blob Storage | PaaS | Object storage for unstructured data, with Hot, Cool, Cold and Archive access tiers for block blobs. Premium block blob accounts don't support tiering between Hot, Cool, Cold and Archive ([access tiers](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview)). Data Lake Storage Gen2 adds a hierarchical file system for analytics. | [Microsoft Learn](https://learn.microsoft.com/azure/storage/blobs/storage-blobs-introduction) |
| Azure Files | PaaS | Managed SMB and NFS file shares with no virtual machine to run. Azure File Sync extends on-premises Windows file servers. NFS shares have no GRS, GZRS or Azure file share backup | [Microsoft Learn](https://learn.microsoft.com/azure/storage/files/storage-files-introduction) |
| Azure NetApp Files | PaaS | High-performance NFS and SMB file shares, with snapshots and cloning | [Microsoft Learn](https://learn.microsoft.com/azure/azure-netapp-files/azure-netapp-files-introduction) |
| Azure managed disks | IaaS | Block storage attached to Azure Virtual Machines. Disk types are Ultra, Premium SSD v2, Premium SSD, Standard SSD and Standard HDD. Standard HDD operating system disks retire on 8 September 2028 ([disk types](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types)) | [Microsoft Learn](https://learn.microsoft.com/azure/virtual-machines/managed-disks-overview) |

Microsoft runs the platform for Blob Storage, Azure Files and Azure NetApp Files. Managed disks are part of a virtual machine, so whoever runs the virtual machine looks after its disks.

### 3.2 Data and Access

| Technology | Data | Access | Suits |
| --- | --- | --- | --- |
| Blob Storage | Unstructured objects | HTTPS REST API | Documents and images, backup, archive, data lake |
| Azure Files | Files | SMB 3.1.1 and HTTPS. NFS 4.1 is generally available on SSD shares; NFS on HDD shares is in preview ([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)). Azure Files does not provide SMB and NFS access to the same share; Azure NetApp Files supports dual-protocol volumes. Confirm NFS version and identity mapping. NFS shares do not support geo-redundant (GRS or GZRS) storage or Azure file share backup, so plan protection another way. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/storage/files/files-smb-protocol> and <https://learn.microsoft.com/en-us/azure/azure-netapp-files/dual-protocol-permission-behaviors> | Windows and Linux file servers, shared volumes for containers |
| Azure NetApp Files | Files | NFS, SMB | Enterprise NAS, SAP and high-performance workloads |
| Managed disks | Block | Attached to a virtual machine | Operating system and data disks for applications on virtual machines |

### 3.3 Availability, Protection and Cost

| Technology | Redundancy and recovery | Encryption at rest | Ways to save |
| --- | --- | --- | --- |
| Blob Storage | not assessed | not assessed | not assessed |
| Azure Files | SMB: not assessed. [NFS](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol): no GRS or GZRS on either media tier, and Azure file share backup is not supported | On by default | Choose HDD or SSD media by workload performance needs. Provisioned v2 is Microsoft's recommended billing model for new file shares; eligible HDD shares also support pay-as-you-go. Compare capacity, IOPS, throughput and transaction costs. NFS is generally available on SSD; NFS on HDD is in preview ([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)). Microsoft Learn: <https://learn.microsoft.com/azure/storage/files/understanding-billing> |
| Azure NetApp Files | not assessed | On by default | Service level matched to the performance needed |
| Managed disks | not assessed | On by default. Azure Disk Encryption retires on 15 September 2028 ([disk encryption options](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)). Microsoft recommends encryption at host, which also covers temp disks, caches and data in transit to storage | Standard SSD where Premium SSD performance isn't needed |

This guide does not compare billing drivers, apart from the Azure Files notes
above. Assess cost for each candidate before selecting.

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| The vendor supports the chosen technology | Written vendor support statement |
| Every feature and protocol the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

These are illustrations.

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A vendor workload needs high-throughput NFS shares | Azure NetApp Files | The required throughput or latency exceeds [Azure Files scale targets](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-scale-targets) |
| A vendor application on an Azure virtual machine needs data disks | Azure managed disks | Block storage for a virtual machine |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Review your storage options](https://learn.microsoft.com/azure/architecture/guide/technology-choices/storage-options) | Decision tree logic, scenarios, redundancy and encryption |
| [Azure Storage redundancy](https://learn.microsoft.com/azure/storage/common/storage-redundancy) | Locally redundant and zone-redundant options |
| [Overview of managed disk encryption options](https://learn.microsoft.com/azure/virtual-machines/disk-encryption-overview) | Encryption at host and the Azure Disk Encryption retirement |
| [NFS Azure file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol) | NFS media tier status and protection limits |
