---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Data Explorer platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data/analytics domain, integration, networking and
security dependencies; owner and review unverified.
[Shared baseline](selection-platform-common.md) defines S-REQ-001–006,
source provenance, operational and control gaps and gates.
Recommend an event analytics capability, not a complete ingestion pipeline,
workload schema or monitoring platform.

Consumers submit queries and supply event sources, identities, classification,
volume and retention/recovery needs. Platform recommends cluster and database
administration; source owners operate ingestion, consumers own queries and
data semantics, enterprise teams supply identity, network and monitoring.
Query API/client versions, supported ingestion variants, SLOs, region,
ownership agreements, baseline and target are unverified.

## Topology, flows and decisions

**Diagram placeholder:** source, ingestion, analytics cluster/database, query
consumer and privileged operator boundaries, plus identity, network and
telemetry; label directional flows. No diagram exists.
Events cross a source-to-ingestion trust boundary; queries cross a separate
consumer-to-database boundary; management is privileged and separate.
External source delivery and downstream results are not owned by the cluster.
Do not assume connectivity authorises ingestion or querying.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DX-D1; S-REQ-001 | Consider KQL-oriented event exploration where query and ingestion needs fit; validate source connectors and client support instead of assuming universal streaming support. |
| DX-D2; S-REQ-002 | Separate source, query and administrative grants; verify supported private access, DNS and public-access configuration. Extra isolation increases integration overhead. |
| DX-D3; S-REQ-003 | Agree retention, replay, availability and recovery across source and database boundaries. Retention is not independently verified backup. |
| DX-D4; S-REQ-004/005/006 | Profile ingestion rate, query concurrency and data retention before capacity choice; more headroom increases cost. |

**Defaults and retirements to check:**

- Auto-stop is on by default (`enableAutoStop = true`). A cluster inactive for
  five days stops and must be restarted manually
  ([auto-stop](https://learn.microsoft.com/en-us/azure/data-explorer/auto-stop-clusters)).
  Decide this setting for each cluster (DX-D4).
- Virtual network injection was retired by 1 February 2025. Design private
  access with private endpoints
  ([migration](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint))
  (DX-D2).

DX-T1: unauthorised source or query access (S-REQ-002, GR-001/002); security
and platform to test both roles and paths. DX-T2: event loss, replay gaps or
incorrect retention (S-REQ-003); source and data owners to exercise recovery.
Threat model, tests, residual-risk acceptance and owners are unverified.

## WAF and operations

Reliability: test ingestion interruption and replay (DX-D3); source retention
unknown. Security: separate ingestion and query grants (DX-D2); negative
tests missing. Cost Optimization: retention and capacity affect spend (DX-D4);
allocation unagreed. Operational Excellence: monitor lag, failures and query
health (DX-D3/4); alert ownership missing. Performance Efficiency: benchmark
ingestion and query patterns (DX-D4); no measurements or limits supplied.

Onboarding tests source, schema and query access; operations coordinate source
and service incidents; change plans cover schema, client compatibility,
replay and rollback; offboarding revokes access and follows authorised
retention. Pattern, Terraform, all guardrail lifecycle evidence and gates are
gaps as recorded in the shared baseline.

## Sources and open items

DX-SRC-001: [Azure Data Explorer overview](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview)
is a primary source for DX-D1 and S-REQ-001, opened and checked 2026-12-08. Apart from the cited auto-stop and virtual
network injection points, product behaviour, networking, ingestion, region and
limits remain unverified. DX-OPEN-001:
platform and source owners verify ingestion, replay, recovery and privacy.
DX-OPEN-002: engineering and policy owners establish deployment and controls.
Both open; review and evidence unverified.
