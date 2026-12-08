---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Managed Lustre platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/parallel-file domain with compute, network and
security dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) supplies S-REQ-001–006,
provenance, operations, control gaps and gates. This is an exception candidate
for parallel file workloads, not a complete HPC cluster or workload design.

Consumers provide compatible compute clients, workload, capacity, data
classification and recovery needs. Candidate interface is a Lustre client
mount; client versions, supported deployments, import/export paths and service
levels are unverified. Platform recommends filesystem lifecycle; compute and
workload owners operate clients and jobs; data owners own source data,
permissions and recovery acceptance. Provider and enterprise responsibilities,
service expectations, current estate and target remain unagreed.

## Topology, flows and decisions

**Diagram placeholder:** compute nodes and clients, network, managed
filesystem, external data source/target, privileged operators and monitoring
boundaries; label mount, data transfer and management flows. No figure exists.
Compute nodes cross a network boundary to mount the filesystem; any data
import/export crosses a separate storage boundary. Operators manage the
filesystem separately from workload jobs. Verify filesystem access and client
permissions independently from network reachability.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| ML-D1; S-REQ-001 | Consider parallel filesystem for suitable high-throughput jobs versus managed file shares; client and operational complexity may outweigh benefit for simple access. |
| ML-D2; S-REQ-002 | Design compute-to-filesystem and external-storage paths, identity/permissions and encryption; verify protocol support and document exceptions. |
| ML-D3; S-REQ-003 | Decide whether filesystem data is durable or reconstructible from an authoritative source; validate export, backup and restoration for each failure scenario. |
| ML-D4; S-REQ-004/005/006 | Benchmark job concurrency and file layout; provisioned capacity and throughput trade performance for cost. |

ML-T1: unauthorised client or exposed intermediate data (S-REQ-002,
GR-001/002); compute and security owners test mount and data paths. ML-T2:
loss of intermediate or unexported results (S-REQ-003); data owner tests
reconstruction and restoration. Threat model, residual-risk owner,
acceptance and test evidence absent.

## WAF and operations

Reliability: test source, filesystem and job recovery (ML-D3); objectives
unknown. Security: validate client paths and protocol controls (ML-D2);
private connectivity support not assumed. Cost Optimization: match filesystem
life to job use (ML-D4); retention and charging unagreed. Operational
Excellence: monitor mount, capacity and job failures across teams (ML-D3/4);
runbooks absent. Performance Efficiency: benchmark parallel I/O and client
compatibility (ML-D4); no measurements or limits verified.

Onboard with client mount and import/export tests; monitor filesystem and
compute incidents; test data transfer, cutover and rollback; export and
authorise retention before retirement. Pattern, root, guardrail lifecycle and
gate evidence remain missing in the shared baseline.

## Sources and open items

ML-SRC-001: [Azure Managed Lustre overview](https://learn.microsoft.com/azure/azure-managed-lustre/amlfs-overview)
is a primary source for ML-D1 and S-REQ-001, opened and checked 2026-12-08. Client support, data paths,
durability, encryption, region and limits remain unverified. ML-OPEN-001:
compute and data owners establish client, data lifecycle and recovery.
ML-OPEN-002: engineering and security establish deployment and controls. Both
open; no review or test evidence.
