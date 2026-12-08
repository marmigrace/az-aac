---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Shared design baseline for analytics and storage candidates

## Document information

Design 0.1, 2026-12-08; data domain with compute, containers, networking,
security and management dependencies. Accountable owner and last review:
unverified. This baseline is part of the linked technology designs, not an
independently offered service. It describes recommended responsibilities, not an
approved design, deployment or operating agreement.

## Scope, provenance and requirements

S-SRC-001: selection request, 2026-12-08, selecting every option and
exception candidate in the [analytics](../../tech-select-guide/technology-selection-guide-analytics.md)
and [storage](../../tech-select-guide/technology-selection-guide-storage.md)
guides, but not their out-of-scope services. This is not a signed requirements
baseline. S-SRC-002: [template](../../../template/reference-architecture-template.md),
[domain register v1](../../capabilities/azure-domain-register.yaml) and
[data patterns](../../patterns/data/README.md), repository working tree;
revision unrecorded. S-SRC-003: [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), working tree;
revision unrecorded. The register identifies data, not a complete list of
network dependencies: GR-001 applies to connecting workload and shared
networks. Apply GR-002 to the actual data and paths, and GR-003 to taggable
Azure resources; check non-Azure equivalents rather than assuming Azure
controls apply.

These are recommended design needs, not invented enterprise mandates. They apply
to each linked design, whose numbered decisions and technology-specific
validation complete the trace. Acceptance criteria, source of truth beyond
these designs, owners and tested revision remain unverified. No shared
machine-readable traceability model was identified.

| Stable ID and source | Need and design response | Acceptance and validation owner |
| --- | --- | --- |
| S-REQ-001; S-SRC-001/002 | Define consumers, interface, variants and boundary; see each design's contract and decisions. | Platform and consumer agree support matrix and test interface; no evidence. |
| S-REQ-002; S-SRC-002/003 | Define access, network, encryption and trust flows; decisions, threat and control tables. | Security and network test allowed and denied access, transport and paths; no evidence. |
| S-REQ-003; S-SRC-001/002 | Define failure, protection and recovery; decisions and operations. | Data and service owners agree RPO/RTO, retention and restore test; no evidence. |
| S-REQ-004; S-SRC-001/003 | Address capacity, performance and cost attribution; decisions and WAF. | Platform and finance agree workload profile, limits and allocation; no evidence. |
| S-REQ-005; S-SRC-002 | Define operations, change and consumer lifecycle; operations below and per design. | Operations and consumers agree support and runbooks; no evidence. |
| S-REQ-006; S-SRC-002/003 | Trace pattern, implementation and control lifecycle before promotion; deployment table below. | Engineering and security establish versions, tests and assignment evidence; none supplied. |

Decision identifiers (D1, D2 and so on) are local to the respective design, not
ADRs. Their numbers do not map one-to-one to S-REQ IDs; use the requirement IDs
each decision states. The [ADR catalogue](../../adrs/README.md) contains ADR-0001, Recommended, for
hub-spoke and private connectivity; it does not approve any of these designs.
Sources linked in individual designs are primary product references, opened and
checked 2026-12-08. Unless a design states a point from that check, product
behaviour, interface, SKU, region, limit, recovery and compatibility
assertions remain **unverified**; the platform owner should request
evidence-verifier review. No approval is implied by a link. The
[WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars)
link was also opened and checked 2026-12-08.

## Enterprise integration and operating model

The estate baseline and target are unknown. Assume an enterprise landing zone
and governance scope, identity, network/DNS, monitoring, recovery and key
services exist; owners, availability and compatibility are unverified. The
platform owner recommends infrastructure and service configuration; consumers
own workload data, usage profile, application permissions and recovery
acceptance; enterprise teams provide and operate their dependencies; providers
operate only what their actual agreements specify. Determine tenant, billing,
service and operator boundaries separately, especially for SaaS. Service
hours, availability, support response, throughput, RPO/RTO, retention and
allocation are unagreed, not service commitments.

| Lifecycle | Recommended platform activity | Consumer or external dependency | Gap |
| --- | --- | --- | --- |
| Onboard | Validate identity, scope, paths, policy, capacity and protection. | Supply classification, clients, access, recovery and cost owner; test integration. | Intake and acceptance unverified. |
| Operate | Monitor health, access, capacity, cost and changes; route incidents and coordinate recovery. | Own data and application alerts; identity, network and monitoring teams support dependencies. | Signals, support, retention, escalation and restore exercises unverified. |
| Change and migrate | Assess interface, version, policy and dependency impact; stage change, communicate and agree rollback triggers. | Test compatibility, data transfer and cutover. | No migration or rollback plan; destructive changes may not be reversible without verified recovery. |
| Exceptions and retirement | Record scope, risk, compensating controls, approver, review/expiry; recommend deprecation and notice. | Risk owner accepts explicitly; consumer plans migration. | Authority, approvals and notice period unverified. |
| Offboard | Revoke access and retire resources only after authorised retention and disposal. | Data owner authorises export, retention, deletion and recovery. | Runbook and evidence missing. |

## Deployment, patterns and guardrail lifecycle

[Data patterns](../../patterns/data/README.md) have no documented deployable
pattern. No option-specific golden component, runnable root, Terragrunt unit,
version, state/backend owner or test evidence is established by these designs.
The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is a scaffold and the reserved cross-domain composition location, not a
deployment. Modules must remain flat and independent. Engineering must
identify provider support, inputs, state boundary, dependencies and versions
through the repository owner; product support is not proof of Terraform
support.

The [policy inventory](../../../infra/policy-as-code/README.md) describes
partial ACR controls, not evidence for these options. Applicability and
coverage must be evaluated per resource, path and provider; matching file names
do not establish equivalence.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Action |
| --- | --- | --- | --- | --- |
| S-REQ-002; GR-001 network paths | Option-specific coverage unverified. | Option-specific policy and tests unverified. | Definition and live assignment unverified. | Network and policy owners verify flows, DNS, access and exceptions; private endpoints/public-access controls only where supported. |
| S-REQ-002/003; GR-002 encryption, transport and identity | Coverage unverified. | Policy and tests unverified. | Definition and assignment unverified. | Security and engineering verify actual paths, key lifecycle and supported identity; document approved fallback and exceptions. |
| S-REQ-004; GR-003 allocation tags | Coverage unverified. | Policy and tests unverified. | Definition and assignment unverified. | Finance and policy owners verify the four required keys and values on taggable Azure resources; agree allocation for other charges and services. |

No commands, results, tested revisions, live assignments or control
enforcement are evidenced. Manual review is not an implemented control.
Provider-native controls and SaaS tenant controls require separate mapping.

## Promotion and open items

Example gates require repository-owner agreement. Design: architect and service
owner review scope, sources, contract and requirements. Architecture approval:
architecture, security, engineering and operations separately review
trade-offs, threat model, exceptions and ownership. Deployable: engineering,
security and operations verify pattern, root, versions, control tests and
runbooks. Environment verification: environment owner separately authorises
and verifies actual configuration and recovery; it is not a prerequisite for
general architecture approval. All gates and reviewer acceptances are open.

| ID | Gap and action | Recommended owner |
| --- | --- | --- |
| S-OPEN-001 | Agree baseline, target, acceptance criteria, owners, measurable contract and architecture authority. | Repository and platform owners |
| S-OPEN-002 | Primary sources opened and checked 2026-12-08. Verify each remaining feature, region, limit and provider support; request evidence verification. | Platform and evidence verifier |
| S-OPEN-003 | Complete threat models, residual-risk acceptance and representative access, failure and recovery tests. | Security, consumer and data owners |
| S-OPEN-004 | Establish patterns, deployment roots, state and guardrail lifecycle coverage with dated tested revisions. | Engineering and policy owners |
| S-OPEN-005 | Agree operational lifecycle, service targets, diagrams and separate promotion gates. | Operations and platform owners |

No local validation, independent review, Azure deployment or production
readiness is evidenced by this baseline.
