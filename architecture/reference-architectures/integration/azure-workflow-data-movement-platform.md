---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure workflow and data movement platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; data, networking, security, management and governance dependencies |
| Owner | Integration platform service owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository context only |

## Business need and boundaries

The [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
identifies Logic Apps Standard for orchestration across systems and Data
Factory for scheduled or bulk data movement. This covers two distinct
capabilities, not a requirement to deploy them together. Logic Apps
workflow logic and Data Factory data pipelines remain workload-owned; the
platform supplies recommended hosting, access, operational and lifecycle
interfaces. Compute-hosted integration code and the data platform's
transformation design are excluded. Baseline, target, region, owner and
existing estate are unknown.

### Platform service contract

| Element | Logic Apps Standard | Data Factory | Owner / evidence |
| --- | --- | --- | --- |
| Consumers and interfaces | Workflow teams provide workflow definitions, triggers, connector configuration and endpoint contracts. | Data teams provide pipelines, datasets, linked-service connection details and schedules or triggers. | Platform and workload owners; API and definition versions TBD. |
| Variants and prerequisites | Standard hosting, storage, connector identity and network paths are candidates; connector and runtime support unverified. | Integration runtime, source and destination connectivity and data-store permissions are prerequisites to investigate; runtime placement and connectivity support unverified. | Platform, network, identity and external system owners; support unverified. |
| Expectations | Workflow availability, latency, throughput, retries, recovery and support hours TBD. | Load window, throughput, recovery, data freshness and support hours TBD. | Service and consumer owners; no SLO, RTO or RPO agreement. |
| Ownership | Platform recommends hosting and shared operations; workflow owner handles business steps, error handling and connector contracts. | Platform recommends service administration; data owner handles mappings, data correctness, source/destination and recovery. | Recommended only; provider escalation and hand-offs unaccepted. |

## Requirements and traceability

| Source | Provenance and verification |
| --- | --- |
| WD-S01 | Integration selection guide above, working tree; establishes use cases and validation checks, not approved service targets. |
| WD-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md); conditional repository controls. |
| WD-S03 | [Logic Apps hosting comparison](https://learn.microsoft.com/en-us/azure/logic-apps/single-tenant-overview-compare), [Data Factory introduction](https://learn.microsoft.com/en-us/azure/data-factory/introduction), [integration runtime](https://learn.microsoft.com/en-us/azure/data-factory/concepts-integration-runtime). Opened and checked 2026-12-08; service behaviour, prerequisites and feature support for the selected configuration remain **unverified**. |
| WD-S04 | [Integration patterns](../../patterns/integration/README.md), [domain register](../../capabilities/azure-domain-register.yaml) v1; no pattern for these services; none deployable. Working-tree revisions unrecorded. |

| ID | Recommended need and source | Response, acceptance and evidence |
| --- | --- | --- |
| WD-R01 | Provide workflow and movement interfaces (S01) | WD-D01; eligible connector, runtime and interface versions TBD; interoperability tests missing. |
| WD-R02 | Protect paths, data and credentials (S02) | WD-D02; classification, approved flows and access criteria TBD; denied-access and TLS tests missing. |
| WD-R03 | Recover workflows and data movement (S01) | WD-D03; RTO, RPO, retry and recovery criteria TBD; failure exercises missing. |
| WD-R04 | Manage throughput, cost and allocation (S01, S02) | WD-D04; execution volumes, load windows and budgets TBD; load and cost tests missing. |
| WD-R05 | Govern deployment, controls and operation (S02, S04) | Deployment and gates below; versioned implementation and operating evidence missing. |

These are local derived design needs, not approved enterprise obligations.
Canonical revisions, detailed acceptance and cross-artefact traceability
authority are unverified.

## Platform architecture and decisions

**Diagram placeholder:** separate logical swimlanes for Logic Apps Standard
and Data Factory: workload authors, triggers, workflows/connectors and
external systems; data pipelines, integration runtimes and source/destination
stores. Show platform versus external boundaries, identity, storage,
network/DNS, monitoring, management and data flow directions, trust
transitions and unknown regions. Source and render are missing; follow the
[diagram standard](../../diagrams/README.md).

Recommended workflow flow: a trigger starts a workflow, whose actions call
external systems through chosen connectors; operators separately manage
deployment and observe failures. Recommended data flow: a trigger starts a
pipeline which coordinates movement between separately owned stores through
an appropriate integration runtime. Runtime, connector, trigger, identity
and network compatibility are **unverified** for the selected configuration.

| Decision | Requirements | Recommendation, rationale and trade-off |
| --- | --- | --- |
| WD-D01 | R01 | Keep workflow orchestration and bulk movement as separate offerings. Logic Apps: select built-in or managed connector only after checking authentication and execution location. Data Factory: select runtime based on reachable source and destination. Reduces misplaced workloads but creates two support paths; feature behaviour unverified. |
| WD-D02 | R02 | Inventory each outbound connector or data-store flow and identity; prefer managed identity where supported, otherwise approved secret storage and rotation. Verify private networking, DNS, connector paths and runtime requirements; network isolation may restrict third-party integrations. |
| WD-D03 | R03 | Workflow owners define timeouts, retries, compensation and duplicate-safe actions. Data owners define restart/checkpoint strategy, validation and partial-load handling. Recovery depends on endpoints and may need manual reconciliation; no automatic recovery guarantee asserted. |
| WD-D04 | R04–R05 | Forecast workflow executions, connector use, data volumes and runtime capacity separately; test load windows and alert failures. Shared capacity lowers duplication but increases contention. Limits and pricing unverified. |

Alternatives: workload compute for custom integration, or a separately
assessed data processing system for transformation. Review selection with
system owners; do not infer product substitution. No service-specific ADR or
integration pattern is identified; assess an ADR for consequential runtime,
isolation and recovery choices.

Microsoft advises: "If you're new to data integration, start with Fabric Data
Factory" (WD-S03, Data Factory introduction). The advice is addressed to
newcomers, not to all new work, and does not retire Azure Data Factory. Assess
Fabric Data Factory as an alternative. An organisation new to data integration
that chooses Azure Data Factory departs from this advice. The owner decision
needs recorded rationale and trade-offs (WD-O05); none is recorded yet.

A failed service provider-based trigger in Logic Apps Standard might cause
unnecessary scaling and dramatically increase billing (WD-S03, hosting
comparison). Test each trigger's permissions before release and alert on trigger
failures.

### Enterprise integration and security

Landing-zone owner supplies placement and policy scopes; identity owner
provides access lifecycle; network owner supplies DNS and approved paths;
monitoring owner supplies collection and incident routing. Logic Apps
depends on the chosen workflow host, storage, connectors and external APIs;
Data Factory depends on runtime placement, source and destination stores and
any externally supplied runtime hosts. Their ownership, availability and
supported configurations are unverified.

Assets include workflow definitions, connection credentials, pipeline metadata
and transferred data. Trust boundaries cross triggers, connectors, runtimes,
external systems and management. Risks include credential leakage,
unauthorised source access, repeated side effects and partial loads. Apply
WD-D02–D03; security and workload owners must complete a threat model, test
access and recovery, and record residual-risk acceptance. No evidence exists.

## Well-Architected assessment

Platform lens, not certification; WD-S03 was opened and checked 2026-12-08.

| Pillar | Logic Apps Standard | Data Factory |
| --- | --- | --- |
| Reliability | R03/D03: exercise connector outage, retry and compensation; endpoint failures can outlive a workflow. | R03/D03: exercise source/destination failure and partial-load reconciliation; runtime is a dependency. |
| Security | R02/D02: test trigger and connector access, secret rotation and outbound paths. | R02/D02: test runtime and store permissions, network paths and data protection. Service support unverified. |
| Cost Optimization | R04/D04: forecast host and connector usage; isolation can raise cost, and failing triggers can drive scaling charges. | R04/D04: assess pipeline and runtime demand and load windows; pricing unverified. |
| Operational Excellence | R05/D03: alert failed runs and coordinate connector owners; runbooks missing. | R05/D03: monitor pipeline failures, freshness and runtime health; escalation and retention TBD. |
| Performance Efficiency | R04/D04: load-test action concurrency and downstream throttling. | R04/D04: test throughput, runtime placement and store limits against load window. |

## Operations, deployment and guardrails

Onboard with workload owner, classifications, endpoints, permissions, test
data and recovery needs. Platform monitors shared service health; workflow
owners resolve business actions and connector failures; data owners validate
loads and coordinate store recovery. For changes, version definitions and
interfaces, test dependencies, notify consumers and document rollback or
forward-fix where side effects cannot be undone. Exceptions require scope,
risk, compensating controls, approver and review date. Offboard schedules,
access, connections and retained records only after owner authorisation.
Runbooks, support hours and hand-offs are missing.

| Trace | Pattern / implementation / validation |
| --- | --- |
| R01–R05 | WD-S04: no pattern for these services; none deployable. No Logic Apps Standard or Data Factory deployment root, component version, state/backend owner or test result identified. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold. Engineering to confirm implementation and evidence. |
| R02 / GR-001 | Restrict workflow and runtime flows; conditional private paths and DNS. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified for both services; network and policy owners to test paths. |
| R02 / GR-002 | Encryption, TLS and identity or approved fallback for each connector and store. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified; security and policy owners to test each path. |
| R04–R05 / GR-003 | Tags where supported and other cost attribution where not. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified; FinOps and policy owners to verify. |

## Promotion gates and open items

Recommended gates, subject to repository owner agreement: platform owner reviews
scope and contracts; architecture, security and operations separately
approve architecture and residual risks; engineering, security and operations
review deployability, tests, controls and handover. All decisions and dated
evidence are missing. Environment authorisation and live verification are
separate; approval is not deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| WD-O01 | Agree separate contracts, owners, regions, recovery and capacity targets; missing inputs block platform design. | Platform, workflow and data owners; open. |
| WD-O02 | Verify WD-S03, connector and runtime support, limits and regional availability; request evidence verification. | Evidence verifier via repository owner; open. |
| WD-O03 | Complete threat model, implementation, control lifecycle coverage, tests and operational acceptance. | Security, engineering and operations; open. |
| WD-O04 | Agree diagram, decisions, exceptions and source-of-truth revisions. | Repository and platform owners; open. |
| WD-O05 | Decide between Data Factory in Microsoft Fabric and Azure Data Factory; record rationale and trade-offs, including any departure from Microsoft's advice to newcomers. | Platform and data owners; open. |
