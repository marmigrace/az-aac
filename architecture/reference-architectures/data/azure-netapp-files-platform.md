---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure NetApp Files platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain with network, identity and management
dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) provides S-REQ-001–006,
provenance, operating obligations, control gaps and gates.
Recommend managed file capability for workloads requiring its characteristics;
this is not a workload migration or application design.

Consumers bring compatible file clients, identity/permission mapping, workload
profile, classification and recovery needs. Candidate NFS, SMB and
dual-protocol volume variants are subject to validation, not a promised
catalogue. Platform recommends account, capacity and volume administration;
consumer owns file permissions and application tests; enterprise supplies
network and identity dependencies. Interfaces, SLOs, region, performance and
operating split are unagreed; baseline and target unknown.

## Topology, flows and decisions

**Diagram placeholder:** clients, network, volume, capacity pool, identity,
operator and recovery boundaries with protocol-labelled flows. No figure
exists. Clients cross a network and volume permission boundary; privileged
operators configure capacity and volumes separately. An external identity
dependency may be involved depending on protocol. Dual-protocol clients must
not be assumed to share identical identities or permissions.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| NF-D1; S-REQ-001 | Compare NFS, SMB and dual-protocol volume candidates against [Azure Files](azure-files-platform.md); validate protocol and identity mapping for actual clients. |
| NF-D2; S-REQ-002 | Specify client paths, volume permissions and encrypted transport or an approved exception per protocol; stronger isolation adds operational dependencies. |
| NF-D3; S-REQ-003 | Evaluate snapshots, independent protection and recovery against failure scenarios; a snapshot alone is not proof of an independent backup. |
| NF-D4; S-REQ-004/005/006 | Profile capacity, throughput, latency and client concurrency before selecting pool and performance options; higher capacity/performance may increase cost. |

NF-T1: incorrect identity mapping or mount permissions (S-REQ-002, GR-001/002);
security and consumer owners test denied and allowed access per protocol.
NF-T2: deletion or unrecoverable volume (S-REQ-003); data owner tests
restoration. Formal threat model, results and residual-risk acceptance absent.

## WAF and operations

Reliability: test volume and client recovery (NF-D3); recovery targets unknown.
Security: validate identity mapping and network (NF-D2); protocol trade-offs
remain. Cost Optimization: pool sizing and shared chargeback unagreed (NF-D4).
Operational Excellence: monitor mounts, capacity, failures and snapshots
(NF-D3/4); runbooks missing. Performance Efficiency: benchmark actual file
and concurrency profile (NF-D4); regional limits unverified.

Onboard with mount and permission tests; monitor volumes and client errors;
test migration, data consistency and rollback before cutover; revoke clients
and apply authorised retention on offboarding. See shared baseline for
unestablished Terraform, patterns, guardrails and promotion evidence.

## Sources and open items

NF-SRC-001: [Azure NetApp Files introduction](https://learn.microsoft.com/azure/azure-netapp-files/azure-netapp-files-introduction)
and NF-SRC-002: [dual-protocol permissions](https://learn.microsoft.com/azure/azure-netapp-files/dual-protocol-permission-behaviors)
are primary sources for NF-D1/2 and S-REQ-001/002, opened and checked
2026-12-08. Protocol, transport, availability
and recovery support remain unverified. NF-OPEN-001: network, identity and
data owners verify protocol/permission and recovery compatibility.
NF-OPEN-002: engineering establishes deployment and policy coverage. Both open.
