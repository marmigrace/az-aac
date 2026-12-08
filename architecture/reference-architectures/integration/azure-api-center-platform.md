---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure API Center platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; exception candidate, not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration; governance, security and management dependencies |
| Owner | API governance platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; repository context only |

## Business need and boundaries

The [integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
identifies API inventory, including MCP servers, as an architecture-review
candidate for API Center. This design recommends an inventory capability for
publishers and consumers, not a mandatory product selection, runtime gateway,
API implementation or assurance that inventory is complete. The separate
[API Management design](azure-api-management-platform.md) addresses gateway
management; neither implies a shared instance or automated integration.
Existing inventory, supported MCP metadata, baseline and target are unknown.

### Platform service contract

| Element | Recommended scope / prerequisites | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | API publishers supply inventory metadata; authorised consumers discover records; governance operators administer the catalogue. Metadata schema, API versions and MCP metadata fit TBD. | API platform and publisher owners; agreement missing. |
| Variants | Shared or isolated catalogues and imported or manually maintained records are candidates, subject to product verification. Publishers supply ownership, lifecycle, classification and interface descriptions. | Governance and publisher owners; no supported variant agreed. |
| Expectations | Inventory completeness, freshness, availability, support hours, recovery and onboarding targets TBD. | Service owner unassigned; no agreement. |
| Boundaries | Platform operates inventory access and governance; publishers own record accuracy and API lifecycle; API consumers validate fitness; gateway and backend teams operate runtime services. | Hand-offs and provider escalation unverified. |

## Requirements and traceability

| Source | Provenance and status |
| --- | --- |
| AC-S01 | Integration selection guide above, working tree; exception candidate and feature/owner checks, not approval. |
| AC-S02 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md); conditional repository controls. |
| AC-S03 | [API Center overview](https://learn.microsoft.com/en-us/azure/api-center/overview), [register and discover MCP servers](https://learn.microsoft.com/en-us/azure/api-center/register-discover-mcp-server). Opened and checked 2026-12-08; MCP server inventory is documented. Metadata fit and configuration-specific behaviour remain **unverified**. |
| AC-S04 | [Integration patterns](../../patterns/integration/README.md), [domain register](../../capabilities/azure-domain-register.yaml) v1; no pattern for this service; none deployable. Working-tree revisions unrecorded. |

| ID | Recommended need and source | Design, acceptance and evidence |
| --- | --- | --- |
| AC-R01 | Discover governed API inventory (S01) | AC-D01; metadata, eligible consumers, coverage and freshness targets TBD; discovery tests missing. |
| AC-R02 | Protect metadata and access (S02) | AC-D02; classification, authorisation and network criteria TBD; access tests missing. |
| AC-R03 | Maintain and recover inventory (S01) | AC-D03; update, retention, restoration and lifecycle criteria TBD; exercise missing. |
| AC-R04 | Manage capacity, cost and accountability (S01, S02) | AC-D04; budget, volume and allocation TBD; reconciliation missing. |
| AC-R05 | Trace changes and controls (S02, S04) | Deployment and gates below; implementation and evidence missing. |

These are local derived design needs, not approved enterprise requirements.
Canonical revisions, criteria and cross-artefact source of truth are unverified.

## Platform architecture and decisions

**Diagram placeholder:** show publishers and consumers, recommended API Center
inventory, separate API Management and backend systems, management, identity,
network/DNS and telemetry boundaries, directional metadata and discovery
flows, regions, and external versus recommended components. Source and render
are missing; follow the [diagram standard](../../diagrams/README.md).

Publishers submit metadata to the inventory; consumers discover records and
separately obtain runtime access from the API owner. Operators maintain
catalogue governance through a separate management boundary. No import,
synchronisation, MCP feature or gateway integration is assumed to exist.
AC-S03 documents MCP server inventory; whether its metadata fits these needs
remains a design check.

Plan and region prerequisites (AC-S03): the Free plan has no Microsoft
support. Assess the Standard plan as a production prerequisite, and check the
supported region list before placement.

| Decision | Requirements | Recommended choice and trade-off |
| --- | --- | --- |
| AC-D01 | R01 | Require a named publisher and lifecycle metadata before catalogue entry; coverage improves but adds publisher effort. Verify supported schemas, ingestion and MCP inventory against AC-S03. |
| AC-D02 | R02 | Separate inventory reading from administration and classify metadata before publication. Restricted discovery reduces exposure but may inhibit findability; service identity and network support unverified. |
| AC-D03 | R03 | Agree update cadence, stale-record remediation, export/recovery and deprecation workflow with publishers. Recovery mechanisms and product support unverified. |
| AC-D04 | R04–R05 | Measure coverage, staleness and costs; allocate shared ownership and review changes. Metrics and cost model TBD. |

Alternative: retain an existing inventory or manual process if it meets the
same checks; compare completeness, integration, operating cost and control
coverage. A consequential inventory-system decision needs owner review and
an ADR assessment; no API Center ADR or pattern identified.

### Enterprise integration and security

Landing-zone and governance owners supply placement, policy and cost
allocation; identity and network owners supply access lifecycle, routes and
DNS; monitoring owner supplies alerting and retention. API owners supply
metadata and keep it current. These are assumptions, not agreements.
Inventory metadata, API specifications and administrator privileges cross
publisher, catalogue and consumer trust boundaries. Exposure of sensitive
metadata, unauthorised edits and stale records are risks. Apply AC-D01–D03;
security and governance owners must produce a threat model, test read/write
access and review residual risk. Acceptance is missing.

## Well-Architected assessment

Platform lens, not certification; AC-S03 was opened and checked 2026-12-08.

| Pillar | Response and trade-off |
| --- | --- |
| Reliability | R03/D03: exercise inventory restoration and stale-record handling; actual recovery features and targets unverified. |
| Security | R02/D02: validate visibility and administration boundaries; catalogue usability may decrease with tighter access. |
| Cost Optimization | R04/D04: compare inventory operation and shared allocation costs; pricing and budget unverified. |
| Operational Excellence | R05/D03: review catalogue freshness, changes and publisher hand-offs; runbooks missing. |
| Performance Efficiency | R01/R04: test discovery and ingestion at expected inventory size; limits and targets unverified. |

## Operations, deployment and guardrails

Onboard with publisher, ownership, interface and classification; routinely
review freshness and access. Communicate schema and catalogue changes, test
consumer compatibility and prepare rollback or migration; restoration and
rollback capability are unverified. Time-bound exceptions need risk,
compensating controls, approver and review date. At offboarding remove access
and agree record retention or disposal. Operational and support agreements,
including upstream and provider escalation, are missing.

| Trace | Pattern / implementation / validation |
| --- | --- |
| R01–R05 | AC-S04: no pattern for this service; none deployable. No API Center component, deployable root, version, backend owner or test results identified. [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding. Engineering to confirm implementation and evidence. |
| R02 / GR-001 | Network boundary and conditional private access. Checkov, OPA with unit tests and Azure Policy coverage and assignment unverified; network and policy owners to test paths and exceptions. |
| R02 / GR-002 | Data protection, TLS and identity or approved fallback. Checkov, OPA with unit tests, Azure Policy coverage and assignment unverified; security and policy owners to test applicable interfaces. |
| R04–R05 / GR-003 | Tags where supported and cost attribution otherwise. Checkov, OPA with unit tests, Azure Policy coverage and assignment unverified; governance and policy owners to validate effective tags. |

## Promotion gates and open items

Recommended owner-agreed gates: scope and contract review by platform
owner; architecture approval by architecture, security and operations
reviewers; deployable review by engineering, security and operations for
versioned implementation, controls, tests and handover. All decisions and
dated evidence are missing. Environment authorisation and live verification
are separate; approval is not deployment.

| Item | Gap and action | Owner / status |
| --- | --- | --- |
| AC-O01 | Agree inventory scope, coverage, ownership, interfaces and recovery targets. | Governance and API owners; open. |
| AC-O02 | Check MCP metadata fit, plan, interfaces, limits and regional availability; request evidence verification. | Evidence verifier via repository owner; open. |
| AC-O03 | Complete threat model, implementation, guardrail lifecycle tests and operational acceptance. | Security, engineering and operations; open. |
| AC-O04 | Agree consequential decisions, exceptions, diagram and authoritative revisions. | Repository and platform owners; open. |
