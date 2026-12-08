---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Oracle AI Database@Azure platform

## Document information

Design 0.1, 2026-12-08. Data domain; networking, security, provider and
management dependencies. Accountable owner, baseline and deployment are
unverified. This is a recommended technology boundary, not a workload design,
deployment or approved exception.

## Business need, scope and contract

The [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
(ODA-SRC-001) names Oracle Database@Azure as an architecture-review candidate
for requirements such as Oracle RAC or Exadata. The 2026-12-08 selection
request (ODA-SRC-002) asks for coverage, not approval. Compare
[Oracle on Azure VMs](database-engines-on-azure-vms-platform.md) against
actual support and licensing requirements. The product is now named Oracle AI
Database@Azure (formerly Oracle Database@Azure). RAC is supported on Exadata
in this offering
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)),
but is not certified or supported on Azure VMs, as stated for Enterprise
Edition in the
[Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture).
Workload schema, application architecture and business
continuity decisions remain with consumers.

| Contract element | Recommendation and gaps |
| --- | --- |
| Consumers and interfaces | Workload teams request Oracle database capacity and connectivity; database client and cloud management interfaces and versions are unagreed. |
| Variants and prerequisites | Assess available Database@Azure offerings, region, capacity, Oracle and Azure accounts, tenancy, commercial subscription and network integration. Consumer supplies vendor certification, edition, feature, scale, data residency and recovery needs. Availability and release status must be verified. |
| Expectations | SLO, support hours, capacity, RPO/RTO, retention and onboarding lead time are unverified; no service commitment exists. |
| Ownership | Platform recommends Azure integration and service configuration; Oracle and Microsoft provider duties and support escalation must be confirmed contractually. Consumer owns data, schema, application and recovery acceptance; enterprise provides identity, connectivity, DNS, policy and monitoring. No hand-off is accepted. |

Check these before selecting the service
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)):

- It does not support Outsourcer Channel Agreements (OCAs) or Cloud Solution
  Providers (CSPs).
- Azure credits (ACO) cannot be used to buy it, so budget separately.
- Managed backups go to Oracle Cloud Infrastructure (OCI) object storage.
  Confirm that this meets your data residency requirements.

## Requirements and traceability

ODA-SRC-003 is [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). Sources
establish scope and repository intent, not approved workload targets.
The IDs below are local to this design v0.1; revision, canonical shared model
and acceptance are unverified.

| Requirement | Source, recommended decision and controls | Validation and owner |
| --- | --- | --- |
| ODA-REQ-001: assess Oracle compatibility and provider contract | 001/002; ODA-DEC-001. | Consumer and vendor verify edition, RAC/Exadata, region and certification. |
| ODA-REQ-002: protect client, admin and provider boundaries | 003; ODA-DEC-002, GR-001/002. | Security/network test paths, identity, TLS and keys. |
| ODA-REQ-003: define availability and data recovery | 001/002; ODA-DEC-003. | Data and platform owners agree RPO/RTO, test failover and restore. |
| ODA-REQ-004: assess capacity and cost attribution | 003; ODA-DEC-004, GR-003. | Finance/licence owners verify commercial terms, tags and billing. |
| ODA-REQ-005: establish operational and control evidence | 002; ODA-DEC-005. | Engineering/operations obtain runbooks, tests and acceptance. |

## Platform architecture and decisions

**Diagram placeholder:** create editable logical and trust-boundary views
showing consumers, Azure network and management, Oracle provider and database
infrastructure, identity, DNS, telemetry, backup and optional recovery paths.
Label recommended versus external and show administrative and data flows
separately. No diagram or visual inspection exists.

Clients connect across an agreed Azure-to-database network boundary; operators
manage cloud and database configurations via separately controlled interfaces.
Provider operations and support, telemetry and backup flows cross distinct
organisational boundaries. Landing-zone, DNS, identity, monitoring and key
services are external dependencies, not assumed implemented. Their compatibility
and ownership need agreement.

| Decision | Requirements | Recommendation and trade-off |
| --- | --- | --- |
| ODA-DEC-001 | 001 | Assess Oracle Database@Azure for Oracle-specific requirements, including Exadata and RAC only where supported in the chosen offering. Compare a VM alternative on certification, licensing, availability, portability and operational duties. Oracle and Microsoft describe the joint offering in the [Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure); provider and commercial scope must be checked. |
| ODA-DEC-002 | 002 | Design the provider network integration, address planning, DNS, identity, administrative access, encrypted client paths and key custody explicitly. GR-001 private endpoints are the default only where supported; document unsupported paths or justified exposure with compensating controls, approver and expiry. Private network placement does not replace database authorisation. |
| ODA-DEC-003 | 003/005 | Select availability and recovery by failure scenario: assess RAC node failure separately from site failure, backup, logical corruption and restore. Confirm provider-managed versus customer-operated tasks, backup destination, retention, recovery dependencies and cross-region support; test actual recovery. RAC is not itself a backup. |
| ODA-DEC-004 | 004 | Establish commercial, licence and support terms with both providers; budget infrastructure, database capacity, backup, network, telemetry and standby. Confirm any tag and charge allocation mechanism rather than assuming Azure tags cover provider charges. Capacity and availability may trade off with cost and regional placement. |
| ODA-DEC-005 | 005 | Define change windows, database and infrastructure patch ownership, monitoring, joint incident escalation and reversible migration/cutover. Provider dependencies and split support can increase coordination and recovery time. |

The linked Microsoft Learn sources were opened and checked 2026-12-08. Apart
from the cited product name, RAC support position, purchasing limits and managed
backup destination, product, provider, support and feature assertions above are
**unverified**. Request
evidence-verifier review of primary Microsoft and Oracle sources, current
offering, networking, availability, supported regions and lifecycle; obtain
written commercial and vendor support evidence. No selection is approved.

## Security and threats

Assets include database contents, backups, privileged accounts, keys,
configuration and provider links. Client, management, backup, provider and
monitoring flows cross trust boundaries. Formal threat review is outstanding.

| Risk | Requirement and recommended mitigation | Evidence and residual risk |
| --- | --- | --- |
| ODA-RISK-001: cross-provider or privileged access compromise | 002; GR-001/002; security and provider owners restrict and audit access. | Network, identity and denial tests absent; risk acceptance unverified. |
| ODA-RISK-002: backup, key or regional failure | 003; GR-002; data and provider owners define recovery and key custody. | Restore and failure tests absent; residual data loss remains possible. |
| ODA-RISK-003: support or licence gap | 001/004/005; platform and procurement validate both provider contracts and escalation. | Written terms, runbook and acceptance absent. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | 003: test database node, region and recovery scenarios separately; verify provider dependencies. |
| Security | 002: review network, identities, audit, encryption and keys across both providers; trust does not follow from co-location. |
| Cost Optimization | 004: compare capacity, standby, licences and support; commercial and attribution evidence missing. |
| Operational Excellence | 005: coordinate patching, monitoring and incident escalation between providers and database operators. |
| Performance Efficiency | 004: benchmark application-to-database latency, IO, concurrency and scale in the supported region. |

## Patterns, deployment and guardrails

[Data patterns](../../patterns/data/README.md) identify no Database@Azure
golden pattern. Implementation, runnable root, state ownership, provider
versions and tests are unverified. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding. Coordinate any implementation and provider boundary with the
repository owner and engineering; cross-domain composition belongs there.

| Trace | Checkov | OPA and unit tests | Azure Policy and assignment | Action |
| --- | --- | --- | --- | --- |
| ODA-REQ-002, GR-001 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Network/policy verify provider and client paths. |
| ODA-REQ-002/003, GR-002 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Security/policy verify database, backup, key and TLS coverage. |
| ODA-REQ-004, GR-003 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Governance/policy verify tag support and cost attribution across providers. |

No enforcement, local test, live assignment or tested revision is evidenced.

## Operating model and gates

Onboarding: platform confirms provider prerequisites and contract; consumer
provides certification and tests clients. Operations: platform and providers
agree patching, monitoring, backup and incident responsibilities; consumer
validates data and application recovery. Change: test compatibility and
migration, define rollback triggers and assess irreversible changes; restore
may be required. Exceptions need scope, risk, compensating controls, approver
and expiry. Offboarding requires authorised export, retention, disposal, key
and access removal and provider contract termination. All procedures and
responsibilities remain unagreed.

Recommended gates: platform owner reviews design; architecture, security,
engineering and operations separately approve design and threat model;
engineering, security and operations verify deployability, tests and
runbooks. Environment authorisation and live verification are separate.
No gate or exception acceptance is evidenced.

| Open item | Owner and action |
| --- | --- |
| ODA-OPEN-001 | Consumer, providers and platform confirm requirements, support, contracts, SLOs and regional availability. |
| ODA-OPEN-002 | Evidence-verifier checks Microsoft and Oracle primary sources and release status; cited Microsoft Learn sources opened and checked 2026-12-08, remainder unverified. |
| ODA-OPEN-003 | Security, provider and data owners complete threat model, flow, HA and recovery tests and accept residual risks. |
| ODA-OPEN-004 | Engineering/policy/operations establish patterns, control lifecycle, deployment, diagrams and separate gate evidence. |

Drafting validation: selection guide, template, register, guardrails
and related data designs were read. Cited Microsoft Learn sources were opened
and checked 2026-12-08; no automated check, control test, deployment or Azure verification was performed.

### Validation checklist

- [ ] Confirm provider feature, contract, support and regional evidence.
- [ ] Agree requirements, service contract, threat model and residual risk.
- [ ] Exercise access, failure, restore and cross-provider escalation.
- [ ] Verify implementation, controls, diagram and separate gate acceptances.
