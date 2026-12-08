---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure managed disks platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/block-storage domain with compute, security and
management dependencies; owner and review unverified. The
[VM design](../compute/azure-virtual-machine-platform.md) covers VM disk
protection hand-off, not disk variants, attachment and operational lifecycle;
this complements it without changing compute ownership.
[Shared baseline](selection-platform-common.md) provides S-REQ-001–006,
provenance, lifecycle, control and gate gaps.

VM consumers request OS and data disk candidates and supply VM size, workload
I/O, guest filesystem, classification and recovery needs. Platform recommends
disk lifecycle and configuration; compute owner manages VM attachment and
guest boundary; consumer owns application consistency and data validation;
recovery and key teams own agreed dependencies. Disk types, interface
versions, support, RPO/RTO, region and operating split unagreed. Existing and
target estate unverified; this is not a VM design or deployment.

## Topology, flows and decisions

**Diagram placeholder:** VM/guest, attached OS/data disks, operator
management plane, encryption/key and recovery services; show guest I/O,
management and restore flows and trust boundaries. No figure exists.
Guest I/O crosses the VM-to-disk boundary; operators manage disks and
attachment through a separate privileged management boundary. Backup and key
services are external; guest file permissions and application consistency
remain consumer responsibilities. Do not model VM disk attachment as a
Private Link endpoint.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| MD-D1; S-REQ-001 | Evaluate disk types and attachment against VM, zone, size and workload needs; higher performance can increase cost and compatibility constraints. Standard HDD as an OS disk retires on 8 September 2028 (MD-SRC-001). |
| MD-D2; S-REQ-002 | Verify disk encryption, host and guest paths, key ownership and privileged management; apply network guardrails to actual VM and management flows, not a presumed disk endpoint. Server-side encryption is always on. Use encryption at host for new VMs: Azure Disk Encryption retires on 15 September 2028, after which disks it encrypted fail to unlock after reboot (MD-SRC-002). Private Link and `NetworkAccessPolicy` can restrict disk import and export (MD-SRC-001). |
| MD-D3; S-REQ-003 | Agree snapshot/backup and application-consistent recovery; test disk, guest and application restoration. Replication or a snapshot alone is not a recovery test. |
| MD-D4; S-REQ-004/005/006 | Benchmark IOPS, throughput, latency and VM limits together; resize and detach procedures need compatibility and rollback checks. |

MD-T1: unauthorised disk export, snapshot or attachment (S-REQ-002,
GR-002); compute and security owners test management privileges and data
access. MD-T2: inconsistent restore or unavailable key (S-REQ-003, GR-002);
data and recovery owners test full restore and key recovery. Threat model,
results, residual-risk owner and acceptance absent.

## WAF and operations

Reliability: exercise guest and application recovery (MD-D3); objectives
unknown. Security: protect disk, snapshot and key access (MD-D2); extra key
dependencies affect recovery. Cost Optimization: size disks for observed
demand and allocate snapshot costs (MD-D4); cost model unagreed.
Operational Excellence: coordinate attach, resize and restore across compute
and data owners (MD-D1/3/4); runbooks absent. Performance Efficiency:
benchmark VM and disk limits jointly (MD-D4); no test results.

Onboarding tests VM/SKU compatibility and recovery; operations monitor disk
and guest symptoms; migration tests application consistency and rollback;
offboarding revokes access and handles disk/snapshot retention by data-owner
authority. Pattern, root, controls and gates are gaps in the shared baseline.

## Sources and open items

MD-SRC-001: [Managed disks overview](https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview)
and MD-SRC-002: [disk encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
are primary sources for MD-D1/2 and S-REQ-001/002, opened and checked
2026-12-08. Disk variants, host encryption support by VM and region,
limits and recovery combinations remain unverified. MD-OPEN-001: compute,
data and security owners agree attachment, encryption and recovery split.
MD-OPEN-002: engineering verifies provider, root and control coverage. Open;
no acceptance or test evidence.
