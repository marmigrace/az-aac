---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Data Lake Storage Gen2 platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain, analytics, networking and security
dependencies; owner and review unverified. This complements the existing
[Blob design](azure-blob-storage-platform.md), which explicitly excludes data
lake design. The [shared baseline](selection-platform-common.md) supplies
S-REQ-001–006, source provenance, lifecycle, control gaps and open gates.
Recommend a reusable lake storage capability, not a workload data model or
analytics engine.

Data Lake Storage Gen2 is not a separate service. It is a set of capabilities
of Blob Storage with a hierarchical namespace (DL-SRC-001). Some Blob features
are unsupported or in preview with this configuration; check each required
feature before design.

Consumers are analytics teams and compatible tools using candidate
hierarchical namespace and object interfaces. API versions, eligible clients
and simultaneous interface behaviour are unverified. Consumers supply data
classification, directory, permission, performance and recovery needs;
platform recommends account and namespace administration, data owners govern
data and permissions, enterprise teams provide identity, networking and
monitoring. Support, recovery and availability targets and baseline/target
estate are unagreed.

## Topology, flows and decisions

**Diagram placeholder:** source, lake account, namespace, analytics client,
operator, identity, network/DNS, monitoring and recovery boundaries; show
separate management, ingestion and read flows. No diagram exists.
Sources write across an ingestion boundary; analytics compute reads across a
separate client boundary. Operators manage account configuration and
permissions through privileged paths. Storage account boundaries, directory
permissions and analytics-platform permissions are separate; permissions
and endpoint resolution must be tested end to end.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DL-D1; S-REQ-001 | Evaluate hierarchical namespace for directory-oriented analytics against the Blob object-only design; namespace features and client semantics require compatibility checks. |
| DL-D2; S-REQ-002 | Design account, directory and data access with identity, network and encryption controls; finer-grained permissions add administration and risk of inconsistent grants. |
| DL-D3; S-REQ-003 | Choose compatible protection and restore methods for namespace and data; redundancy is not a tested recovery. Feature combinations and recovery scope unverified. |
| DL-D4; S-REQ-004/005/006 | Profile file sizes, parallel reads/writes, transactions and access patterns; optimise cost only after performance and access tests. |

DL-T1: inappropriate inherited permissions or exposed data (S-REQ-002,
GR-001/002); data and security owners to test positive and negative access at
account and directory boundaries. DL-T2: destructive pipeline or unrecoverable
namespace (S-REQ-003); data owner to test data and permissions restoration.
Threat model, residual-risk acceptance and test evidence missing.

## WAF and operations

Reliability: verify compatible protection and full restore (DL-D3); objectives
unknown. Security: validate permission evaluation and encryption (DL-D2);
permission complexity adds operational cost. Cost Optimization: transactions,
capacity and data movement need attribution (DL-D4). Operational Excellence:
monitor access, ingestion and lifecycle changes (DL-D2/4); runbooks absent.
Performance Efficiency: benchmark file layout and concurrency (DL-D4);
workload measurements and service limits absent.

Onboard with identity, directory and client tests; monitor data paths and
capacity; migrate data and permissions with validated cutover and recovery;
offboard access and retain or dispose only with data-owner authority. No
option-specific pattern, deployment root, control or tests are established;
see shared baseline and its separate promotion gates.

## Sources and open items

DL-SRC-001: [Data Lake Storage Gen2 introduction](https://learn.microsoft.com/azure/storage/blobs/data-lake-storage-introduction)
is a primary source for DL-D1 and S-REQ-001, opened and checked 2026-12-08.
Detailed namespace behaviour,
protocols, access control, protection compatibility and regional support are
unverified. DL-OPEN-001: data and security owners verify namespace and
permission semantics and recovery. DL-OPEN-002: engineering and policy owners
establish implementation and lifecycle controls. Both open, evidence absent.
