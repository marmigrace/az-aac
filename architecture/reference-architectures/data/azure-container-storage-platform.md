---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Container Storage platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/storage domain with containers, compute, network
and security dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) supplies S-REQ-001–006,
provenance, operational lifecycle, control gaps and open gates. This is the
storage guide's exception candidate for AKS persistent volumes, not an AKS
platform, container release pattern or application design.

Consumers supply AKS cluster, supported node configuration, workload
persistence, topology, I/O and recovery needs. Candidate interfaces include
Kubernetes storage classes, persistent volume claims and provisioned
volumes. The current Azure Container Storage version, 2.x, supports only local
NVMe and Azure Elastic SAN, configured through a StorageClass; storage pools
are a version 1 concept. Version 2 does not support Azure Disks (CS-SRC-001).
AKS version compatibility and other constraints are unverified. Storage
platform recommends StorageClass and storage configuration;
cluster owner controls Kubernetes, consumer owns application consistency and
data; backing storage and recovery have separate owners. Support,
availability, region and objectives unagreed; baseline/target unknown.

## Topology, flows and decisions

**Diagram placeholder:** workload namespace and pod, Kubernetes control
plane, storage provisioner and StorageClass, backing storage, operators and recovery
boundaries; label claim, provisioning, volume I/O and management flows. No
figure exists. A consumer requests a claim within a cluster boundary; storage
provisioning crosses into a separate backing-resource management boundary;
pod I/O reaches the attached volume via the supported path. Kubernetes
permissions, cloud management privileges and data access are different
trust decisions. No underlying storage type or isolation is presumed.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| CS-D1; S-REQ-001 | Compare local NVMe and Elastic SAN variants with other AKS persistent-volume approaches; shared provisioning may simplify operations but ties consumers to cluster and storage compatibility. |
| CS-D2; S-REQ-002 | Separate namespace claims, cluster administration, cloud resource access and backing-data controls; validate encryption and actual network paths per backing variant. |
| CS-D3; S-REQ-003 | Establish backup, application consistency, zone behaviour and recovery of claims and underlying data; pod rescheduling is not a restore. Local NVMe defaults to generic ephemeral volumes, whose data is not kept after pod deletion, and has no snapshots or replication; Elastic SAN supports both (CS-SRC-001). |
| CS-D4; S-REQ-004/005/006 | Benchmark workload I/O and contention; monitor capacity and unbound claims. Shared backing storage can obscure workload costs. |

CS-T1: cross-namespace or privileged provisioner abuse (S-REQ-002,
GR-001/002); cluster and security owners test grants and data paths. CS-T2:
orphaned or lost persistent data (S-REQ-003); storage and workload owners
test restore and lifecycle behaviour. Threat model, tests, residual-risk
owner and acceptance absent.

## WAF and operations

Reliability: test claim, node and backing-storage failures (CS-D3); recovery
targets unknown. Security: assess Kubernetes and cloud boundaries separately
(CS-D2); added controls increase operational work. Cost Optimization: allocate
backing-resource costs (CS-D4); allocation unagreed. Operational
Excellence: coordinate cluster upgrades, provisioner health and storage
incidents (CS-D1/3/4); version matrix and runbooks absent. Performance
Efficiency: benchmark actual I/O and contention (CS-D4); no measured results.

Onboard with supported cluster, claim and restore tests; monitor backing capacity
and provisioning; test upgrades and rollback with backing-data compatibility;
remove claims and retain or dispose data only with authority. Shared baseline
records no established option-specific pattern, deployment root, control
evidence or gate acceptance.

## Sources and open items

CS-SRC-001: [Azure Container Storage overview](https://learn.microsoft.com/en-us/azure/storage/container-storage/container-storage-introduction)
is a primary source for CS-D1, CS-D3 and S-REQ-001, opened and checked
2026-12-08. Microsoft lists limited region availability. AKS versions,
network, encryption, recovery behaviour beyond the points above, specific
regions and provider support remain unverified.
CS-OPEN-001: cluster, storage and data owners verify supported variants and
recovery. CS-OPEN-002: engineering and security establish deployment,
control coverage and upgrade responsibilities. Both open; evidence absent.
