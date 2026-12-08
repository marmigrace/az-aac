---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# SQL Server and Oracle Database on Azure VMs platform

## Document information

Design 0.1, 2026-12-08; data domain with compute, networking, security and
management dependencies. Accountable service owner, baseline and deployment
are unverified. This is a recommended database operating boundary, not a generic
VM design, workload solution or approval. The [VM platform design](../compute/azure-virtual-machine-platform.md)
describes the compute dependency, not database operations or acceptance.

## Business need, scope and service contract

The [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
(DBVM-SRC-001) nominates SQL Server on Azure VMs where a vendor certifies SQL
Server but not Managed Instance, and Oracle on Azure VMs for Oracle-only
certification or existing PL/SQL without a funded rebuild. The 2026-12-08
request (DBVM-SRC-002) selects both for coverage, not deployment or
exception acceptance. Application and data design remain with consumers.
RAC/Exadata needs require separate review, including the
[Oracle Database@Azure design](oracle-database-at-azure-platform.md). Oracle
RAC is not certified or supported on Azure VMs, as stated for Oracle Database
Enterprise Edition in the
[Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture).
RAC is supported on Exadata in Oracle Database@Azure
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).

| Element | Recommendation, dependencies and gap |
| --- | --- |
| Consumers and interfaces | Workload teams request database instances on VMs, administrative and SQL/Oracle client access. Engine, OS and client versions, eligibility and interface contracts are unagreed. |
| Prerequisites | Consumer supplies vendor certification, database edition/version, extensions, workload and recovery profile, data classification and licence evidence. Platform and compute teams verify supported VM, disk, region, OS and network combinations. |
| Expectations | Availability, RPO/RTO, support, capacity, retention and onboarding targets are unverified. No service commitment is made. |
| Ownership | Compute team recommends VM/OS, disk, network and host operation; database platform recommends engine installation, patching, protection, HA and monitoring; consumer owns schema, data correctness, application jobs and recovery acceptance. Microsoft supplies Azure infrastructure, while database vendor support and split escalation must be agreed. Exact hand-offs and support contracts are unverified. |

## Requirements and traceability

The guide and request are sources for scope, not approved numerical targets.
Repository controls are DBVM-SRC-003: [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). All decisions
are recommendations; this is the local source of truth for its IDs at v0.1.
Repository revision, shared machine-readable model, owner and acceptance
evidence are unverified.

| Requirement | Source, design and control | Acceptance / verification gap |
| --- | --- | --- |
| DBVM-REQ-001: establish vendor-compatible engine and OS boundary | 001/002; DBVM-DEC-001. | Consumer and database owner provide written certification and test inventory. |
| DBVM-REQ-002: secure client, admin, backup and inter-node flows | 003; DBVM-DEC-002, GR-001/002. | Network/security test permitted and denied paths, TLS, credentials and encryption. |
| DBVM-REQ-003: protect and recover databases, not just VM disks | 001/002; DBVM-DEC-003, GR-002. | Data and database owners agree RPO/RTO and test database-consistent restore. |
| DBVM-REQ-004: plan capacity, licence and cost | 001/003; DBVM-DEC-004, GR-003. | Licence owner verifies before VM addition or resize; load, tags and allocation unverified. |
| DBVM-REQ-005: operate engine and lifecycle with evidence | 002; DBVM-DEC-005. | Engineering/operations deliver pattern, runbooks, change and controls; absent. |

## Platform architecture and decisions

**Diagram placeholder:** produce editable topology and trust-boundary views
for each engine, including clients, VM/database, data/log disks, backups,
optional standby, admin and monitoring flows, identity, network/DNS, key
services and vendor support. Label all elements recommended or external; no
diagram or visual review exists.

Client connections traverse controlled network and database authentication
boundaries to an engine on the VM. Privileged operators use a separate
management path. Database-aware protection writes to an agreed recovery
destination; monitoring and audit events go to enterprise services. Optional
replication crosses a separately approved inter-node path. Platform and
enterprise dependencies, routes, placement and ownership are not evidenced.

| Decision | Requirements | Recommendation and trade-off |
| --- | --- | --- |
| DBVM-DEC-001 | 001 | SQL Server VM: inventory edition, collation, Agent jobs, integrations and compatibility; assess SQL IaaS Agent extension and supported image/licence choices, without assuming registration alone configures backups or HA. [SQL Server on Azure VMs overview](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/sql-server-on-azure-vm-iaas-what-is-overview). |
| DBVM-DEC-001 | 001 | Oracle VM: confirm Oracle and application vendor support for database edition, OS, VM, features and version; inventory PL/SQL, scheduler, integrations and licensing. Assess database-aware backup and recovery and supported HA separately; Oracle RAC is not certified or supported on Azure VMs (applies to Enterprise Edition). [Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture). |
| DBVM-DEC-002 | 002 | Segment management, client, replication and backup paths; restrict ports, apply least privilege and encrypt transit and storage. GR-001 private endpoint default applies only to supporting services; VMs need controlled connectivity rather than an assumed database private endpoint. Protect database credentials and keys, define rotation and recovery. Public access or unsupported controls need documented approved exception and expiry. |
| DBVM-DEC-003 | 003/005 | Database team designs engine-consistent full and log backups, retention, recovery sequencing, isolation and restore verification, not only VM snapshots. Compare engine-native HA/replication with standalone restore; validate clustering, fencing, quorum, routing and failover for the chosen version. More nodes increase complexity and cost; replication is not protection from logical corruption. |
| DBVM-DEC-004 | 004 | Size CPU, memory, disk latency/IOPS and storage growth using measured workload; include VM, storage, backup, standby and licences. Verify Oracle per-vCPU position before resizing, as the guide requires; licensing owner must confirm contractual terms rather than assuming a universal formula. |
| DBVM-DEC-005 | 005 | Coordinate OS, engine and application patch windows, dependency order, rollback and restore. Database team owns engine service, jobs, capacity and integrity; compute team owns OS and VM health. Product and vendor responsibilities require agreement. |

**SQL Server support lifecycle** (DBVM-DEC-001): extended support for SQL
Server 2016 ends in 2026
([end of support](https://learn.microsoft.com/en-us/sql/sql-server/end-of-support/sql-server-end-of-support-overview)).
Require a supported version, or a funded Extended Security Updates plan, for SQL
Server 2016 and earlier.

**Data-loss warning for SQL Server on Azure VMs** (DBVM-DEC-001/003/004): set
host caching on log disks to `None`. `Read-only` or `Read/Write` caching on a
log disk risks breaking ACID durability. Do not put user database files,
transaction log files or anything you must keep on the temporary disk
([SQL Server VM storage best practices](https://learn.microsoft.com/en-us/azure/azure-sql/virtual-machines/windows/performance-guidelines-best-practices-storage)).
We also recommend keeping Oracle data and log files off the temporary disk; the
cited page covers SQL Server only.

The linked Microsoft Learn sources were opened and checked 2026-12-08. Apart
from the cited RAC support position, SQL Server 2016 end of support and SQL
Server storage guidance, product
behaviour and support claims are **unverified**. Ask the evidence-verifier to check them, especially supported HA, edition, licence,
image and region combinations, and obtain written vendor certification.
Managed SQL alternatives may reduce OS and engine operations but must pass
compatibility checks; a VM is not automatically cheaper or supported.

## Security and threat model

Assets include database contents, logs, backups, privileged accounts and
keys. Client, management, backup, replication and telemetry paths cross
trust boundaries. Formal threat review and acceptance are missing.

| Risk | Requirement and recommended mitigation | Evidence and residual risk |
| --- | --- | --- |
| DBVM-RISK-001: privileged or network compromise | 002; GR-001/002; security and database teams restrict access and protect credentials. | Access, port and TLS tests absent; residual risk owner unverified. |
| DBVM-RISK-002: corruption, backup or key loss | 003; GR-002; database and data owners protect keys and test recovery chain. | Restore and key recovery evidence absent; data loss remains possible. |
| DBVM-RISK-003: unsupported patch, licence or HA design | 001/004/005; database, compute and licence owners validate vendor support and change sequence. | Vendor evidence, failure test and risk acceptance absent. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | 003: test database recovery and HA separately from VM restart; failover complexity and recovery targets unverified. |
| Security | 002: engine, OS, secrets and backups enlarge the customer-managed attack surface; complete threat and patch reviews. |
| Cost Optimization | 004: assess compute, disk, standby, backup and vendor licensing; resizing may alter licence exposure. |
| Operational Excellence | 005: coordinate engine, OS, backup, jobs and vendor escalation; runbooks and ownership missing. |
| Performance Efficiency | 004: benchmark database IO, log latency, memory and concurrency; VM sizing alone is insufficient. |

## Patterns, deployment and guardrails

[Data patterns](../../patterns/data/README.md) identify no database VM
golden pattern. The domain register lists a planned VM module, not a database
engine component. No runnable database root, provider version, state/backend
owner or test evidence is established. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding. Coordinate implementation with the repository owner;
cross-domain composition belongs there, not in sibling modules.

| Trace | Checkov | OPA and unit tests | Azure Policy and assignment | Action |
| --- | --- | --- | --- | --- |
| DBVM-REQ-002, GR-001 | Database VM coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Network/policy verify all paths, including replication and backup. |
| DBVM-REQ-002/003, GR-002 | Database VM coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Security/policy verify engine, disk, backups and transport. |
| DBVM-REQ-004, GR-003 | Database VM coverage unverified. | Coverage and tests unverified. | Definition and live assignment unverified. | Governance/policy verify effective tags and billing allocation. |

These are gaps, not evidence that checks are absent everywhere or that
controls are enforced. No command, result, revision or live evidence exists.

## Operating model and gates

Onboarding: platform reviews vendor and licence evidence, network, recovery
and engine inventory; consumer tests its application. Operations: compute
monitors VM/OS and storage; database team monitors engine, jobs, backup,
replication, integrity and capacity; consumer validates recovered data.
Changes: teams stage and test engine/OS patches, coordinate maintenance and
vendor support, define rollback triggers; irreversible engine changes may
require restoring a tested backup. Exceptions: document scope, risk,
compensation, accountable approval and expiry. Offboarding: obtain data-owner
authorisation for export, retention, deletion, key and access removal and
licence disposition. Runbooks, contracts and approvals are missing.

Recommended gates, subject to owner agreement: design review by platform owner;
architecture, security, engineering and operations separately approve design
and threat model; engineering, security and operations verify deployability,
controls and runbooks. Environment authorisation and actual verification are
separate. No gate has evidence of acceptance.

| Open item | Owner and action |
| --- | --- |
| DBVM-OPEN-001 | Consumer, platform and licence owners confirm certification, contract, requirements, targets and support split. |
| DBVM-OPEN-002 | Evidence-verifier and database team check primary sources, supported versions, regional availability, HA, backup and licensing; sources opened and checked 2026-12-08, remaining behaviour unverified. |
| DBVM-OPEN-003 | Security, compute and database teams complete threat model, flow, restore, HA and patch tests and residual risk acceptance. |
| DBVM-OPEN-004 | Engineering/policy/operations coordinate patterns, control lifecycle, deployment roots, diagrams and separate gate reviews. |

Drafting validation: selection guide, template, register, guardrails
and related data designs were read. Cited Microsoft Learn sources were opened
and checked 2026-12-08; no automated check, control test, deployment or Azure verification was performed.

### Validation checklist

- [ ] Agree source requirements, contract, engine/OS support and licence evidence.
- [ ] Complete threat, path, backup, failover and engine recovery tests.
- [ ] Verify implementation and guardrail lifecycle with engineering and policy.
- [ ] Agree runbooks, diagrams and separate gate acceptances.
