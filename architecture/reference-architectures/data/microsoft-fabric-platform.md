---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Microsoft Fabric platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; SaaS analytics/data domain with tenant governance,
identity, networking and management dependencies. This is the analytics
guide's **exception candidate**, not an approved Azure default. Owner and
review unverified. [Shared baseline](selection-platform-common.md) supplies
S-REQ-001–006, provenance, guardrail and promotion gaps.

Recommend a shared SaaS analytics capability for data engineers and analysts,
not an application, report or complete data estate. Consumers provide data
classification, sources, tenant/workspace needs, licences and workload
capacity profile. Platform and tenant administrators recommend tenant and
workspace governance; consumers own data, semantic models and reports;
provider and enterprise responsibilities require agreement. Product variants,
tenant location, API/client versions, service expectations and estate
baseline/target are unverified.

## Topology, flows and decisions

**Diagram placeholder:** distinct enterprise identity, SaaS tenant,
workspaces/capacity, data sources and downstream consumer boundaries, with
admin, ingestion, query and telemetry flows. No diagram exists.
Users and operators cross identity and tenant boundaries through separate
roles. Sources deliver data into a workspace or access it through a
separately evaluated integration; consumers access outputs across another
authorisation boundary. Capacity sharing is not workspace or data isolation.
The tenant and external data stores have different administrators and
lifecycle controls; validate each path and location.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| FB-D1; S-REQ-001 | Evaluate SaaS integration against independently selected analytics services; consolidated administration may simplify use but increases coupling and migration effort. |
| FB-D2; S-REQ-002 | Agree tenant, workspace, data and external source permissions and network constraints separately; validate provider-supported controls rather than assume Azure resource policy applies to SaaS objects. |
| FB-D3; S-REQ-003 | Identify recoverable artefacts, data, configuration and provider dependencies per experience; export and restore capability and location remain unverified. |
| FB-D4; S-REQ-004/005/006 | Allocate shared capacity and monitor contention and cost; shared capacity simplifies provisioning but can couple consumers. |

FB-T1: cross-workspace disclosure or excessive tenant administration
(S-REQ-002, GR-001/002); tenant and security owners to test isolation and
access. FB-T2: deletion or unrecoverable SaaS artefacts (S-REQ-003); data
owners to verify export and recovery. Threat model, test evidence, residual
risk and acceptance missing.

**Data-loss warning** (FB-D3,
[Fabric reliability](https://learn.microsoft.com/en-us/fabric/security/reliability-fabric)):

- Disaster recovery replication is opt-in for each capacity, and does not cover
  data stored outside OneLake.
- After a disaster, notebooks cannot be opened and their code content is not
  saved. Keep notebook code in source control.
- KQL database data is stored outside OneLake. Protect it separately.

## WAF and operations

Reliability: test recovery of each artefact and external dependency (FB-D3);
RPO/RTO unknown. Security: tenant and data boundaries require distinct controls
(FB-D2); Azure Policy coverage cannot be assumed. Cost Optimization: shared
capacity attribution is unagreed (FB-D4). Operational Excellence: tenant
settings, provider change and workload incidents need owners (FB-D2/4).
Performance Efficiency: benchmark capacity contention and workload mix
(FB-D4); service limits unverified.

Onboard only after tenant, licensing, data location and workspace review;
monitor capacity and access; test migration/export and compatibility before
change; offboard access and data under agreed retention. The shared baseline
records no established pattern, Terraform root or control lifecycle evidence.
Apply GR-003 to taggable Azure resources only and agree SaaS charge allocation
separately. Gates, deployment and operational acceptance remain open.

## Sources and open items

FB-SRC-001: [What is Microsoft Fabric?](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview)
is a primary provider source for FB-D1 and S-REQ-001, opened and checked
2026-12-08. FB-SRC-002:
[Reliability in Fabric](https://learn.microsoft.com/en-us/fabric/security/reliability-fabric),
checked 2026-12-08, supports the data-loss warning above. Other product
behaviour, licensing, residency, access, recovery, capacity and
Terraform/provider support are unverified. FB-OPEN-001: tenant, data and security owners assess
SaaS boundary and control equivalents. FB-OPEN-002: finance and operations
agree capacity and support model. Both open; no approval or review evidence.
