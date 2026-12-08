---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Elastic SAN platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/block-storage domain with compute, networking
and security dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) supplies S-REQ-001–006,
provenance, lifecycle, control gaps and open promotion gates. This is the
storage guide's exception candidate for pooled SAN-style storage, not a
default selection or application architecture.

Consumers supply compatible hosts and iSCSI initiators, capacity, I/O,
classification and recovery needs. Candidate interface is iSCSI to volumes;
supported clients, multipath, authentication and interface versions need
verification. Platform recommends SAN, pool and volume management; consumers
manage hosts, filesystems and application consistency; network, security and
recovery teams provide dependencies. Service objectives, region, operational
split and estate baseline/target unverified.

## Topology, flows and decisions

**Diagram placeholder:** separate hosts/initiators, network, volume groups,
volumes, privileged management, monitoring and recovery boundaries; show
directional block I/O and control flows. No figure exists.
Hosts cross a network boundary to access provisioned volumes; operators cross
a separate management boundary to change pools and access. Validate
initiator-to-volume authorisation and network segmentation independently;
shared capacity is not proof of isolation. Recovery and host orchestration
remain separate dependencies.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| ES-D1; S-REQ-001 | Evaluate pooled SAN volumes against [managed disks](azure-managed-disks-platform.md); pooling may simplify shared capacity but adds network and host integration. |
| ES-D2; S-REQ-002 | Design iSCSI paths, host identity/access, encryption and segmentation for actual supported configuration. Microsoft lists encryption in transit as not supported (ES-SRC-001): this is a [GR-002](../../guardrails/GR-002-encryption-and-tls.md) gap that needs an exception. |
| ES-D3; S-REQ-003 | Define host-consistent snapshot, backup and recovery chain; test recovery of volumes and application state, not just connectivity. Microsoft lists soft delete as not supported (ES-SRC-001). |
| ES-D4; S-REQ-004/005/006 | Measure aggregate and per-host performance and capacity; shared pools can introduce contention and allocation complexity. |

ES-T1: unauthorised initiator or exposed block data (S-REQ-002, GR-001/002);
network and security owners test isolation and access, and assess the
unencrypted transport under the GR-002 exception. ES-T2:
lost or inconsistent volumes (S-REQ-003); data and host owners test
restoration. Threat model, controls, residual risk and test results absent.

## WAF and operations

Reliability: test host path failure and recovery (ES-D3); multipath support
unverified. Security: control initiator, network and management boundaries
(ES-D2); encryption in transit is listed as not supported. Cost Optimization: allocate shared
pool costs (ES-D4); model unagreed. Operational Excellence: coordinate host,
network and storage incidents (ES-D2/3); runbooks absent. Performance
Efficiency: benchmark mixed hosts and contention (ES-D4); limits unverified.

Onboard with supported host and path tests; monitor capacity and I/O; migrate
with filesystem consistency and rollback plans; offboard initiators and
volumes after retention authorisation. No established option-specific
pattern, root, control or tests; see shared baseline.

## Sources and open items

ES-SRC-001: [Azure Elastic SAN overview](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction)
is a primary source for ES-D1 to ES-D3 and S-REQ-001 to S-REQ-003, opened and
checked 2026-12-08. iSCSI, host compatibility, network, encryption at rest,
other recovery behaviour, region and limits remain unverified.
ES-OPEN-001: host, network and security owners validate connectivity and
decide on the GR-002 encryption-in-transit exception; none is approved. ES-OPEN-002: recovery and engineering owners validate backup and
deployment. Both open; no acceptance or test evidence.
