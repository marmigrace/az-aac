---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Databricks platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/analytics domain, with networking, security and
management dependencies. Owner and review unverified. The
[shared baseline](selection-platform-common.md) supplies S-REQ-001–006,
provenance, control mapping, operations and open gates. This design recommends a
reusable engineering and analytics platform, not a workload pipeline, model
or production deployment.

Consumers are data engineers and analysts using workspace and compute
interfaces and external data storage; exact API, client and compute variants
are unagreed. Consumers supply data classification, workload profile,
identity and recovery needs. Platform operates agreed workspace configuration;
data owners control data and permissions, enterprise teams supply network,
identity and monitoring. Provider/customer responsibilities, SLOs, region,
limits and current and target estates are unverified.

## Topology, flows and decisions

**Diagram placeholder:** separate workspace control plane, compute/data
plane, consumer, operator, storage and enterprise boundaries; show directional
management, data, identity and telemetry flows. No diagram exists.
Consumers enter a workspace boundary; compute accesses separately owned data
storage and external sources. Operators administer the workspace through a
distinct privileged path. Treat workspace, compute, storage and governance
permissions as separate trust decisions; networking alone is not data access
control. The control plane and serverless compute are in the Databricks
account; classic compute runs in your Azure subscription (DB-SRC-002). Verify
actual placement for the chosen configuration.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DB-D1; S-REQ-001 | Offer workspace-based data engineering; compare SQL/analytics and machine-learning needs separately. Standardised compute reduces variation but constrains consumers. |
| DB-D2; S-REQ-002 | Design identity, workspace, catalogue and storage permissions together; check supported private paths and DNS. Central governance adds dependencies and does not replace storage permissions. |
| DB-D3; S-REQ-003 | Protect source data, configuration and reproducible jobs separately; test recovery including external storage and catalogue dependencies. Rebuilding compute alone does not recover data. |
| DB-D4; S-REQ-004/005/006 | Select compute lifecycle and capacity after profiling; monitor idle use, job failures, quotas and cost. Elasticity can reduce idle cost but adds startup and operational variability. |

Threats: DB-T1 unauthorised notebook, job or storage access (S-REQ-002,
GR-001/002); platform and security should test allowed/denied access across
each boundary. DB-T2 destructive jobs or compromised credentials
(S-REQ-002/003); data and security owners should test isolation, recovery and
credential handling. No formal threat model, tests, residual-risk owner or
acceptance evidence exists.

**Data-loss warning** (DB-D3): do not delete or modify the workspace storage in
your cloud account. If it is deleted, the workspace cannot be recovered
(DB-SRC-002). Restrict and alert on changes to it, including during
offboarding.

**Tier retirement and cost:** require the Premium tier. New workspaces must be
Premium from 1 April 2026, and remaining Standard tier workspaces are upgraded
automatically in phases from 1 October 2026 (DB-SRC-003). Check bills for
upgraded workspaces.

## WAF and operational validation

Reliability: recover jobs, metadata and data together (DB-D3); recovery
objectives unknown. Security: workspace and storage isolation require separate
tests (DB-D2); integration increases complexity. Cost Optimization: compute
and data movement require allocation (DB-D4); budget unknown. Operational
Excellence: version jobs and coordinate provider changes (DB-D3/4); runbooks
absent. Performance Efficiency: benchmark data layout, concurrency and
compute choices (DB-D4); scale and limits unverified.

Onboard with access and storage compatibility tests; operate job, capacity
and data-path alerts; migrate jobs and metadata with a tested cutover and
rollback; offboard identities and retain data only as authorised. Shared
baseline supplies the pattern, Terraform and guardrail gaps and recommended
promotion gates. No option-specific implementation or test evidence is
established.

## Sources and unresolved decisions

DB-SRC-001: [Azure Databricks introduction](https://learn.microsoft.com/azure/databricks/introduction/)
is a primary source for workspace and analytics concepts, opened and checked
2026-12-08. It informs DB-D1 and S-REQ-001, not a verified requirement.
DB-SRC-002: [high-level architecture](https://learn.microsoft.com/en-us/azure/databricks/getting-started/high-level-architecture),
opened and checked 2026-12-08, supports the compute placement statement and the
workspace storage warning above.
DB-SRC-003: [Standard tier](https://learn.microsoft.com/en-us/azure/databricks/admin/account-settings/standard-tier),
checked 2026-12-08, supports the tier statement above.
Other product behaviour and support remain unverified. Verify
network modes, identity/catalogue integration, compute, recovery, region and
provider support with current primary documentation. DB-OPEN-001: platform
and security owners must agree workspace isolation and governance;
DB-OPEN-002: engineering must identify a pattern, root and controls. Both
open; review date and acceptance unverified.
