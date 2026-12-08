---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Shared design baseline for data platform candidates

## Document information

This page holds the requirements, responsibilities, controls and open items that
several data platform designs share. It is for people who write, review or adopt
one of those designs. It is not an independently offered service. It describes
recommended responsibilities, not an approved design, deployment or operating
agreement.

Design 0.1, 2026-12-08. Domain: data, with compute, containers, networking,
security and management dependencies. Accountable owner and last review:
unverified.

To use this page:

1. Open your technology design. It makes the decisions for that technology.
2. Meet or answer each shared need (S-REQ-001 to S-REQ-006) below.
3. Agree the responsibilities, control actions and exceptions with their owners.
4. Check the [promotion gates and open items](#promotion-and-open-items). All
   are still open.

These designs use this baseline:

- Analytics:
  [Data Explorer](azure-data-explorer-platform.md),
  [Databricks](azure-databricks-platform.md) and
  [Fabric](microsoft-fabric-platform.md).
- Storage:
  [Data Lake Storage](azure-data-lake-storage-gen2-platform.md),
  [NetApp Files](azure-netapp-files-platform.md),
  [managed disks](azure-managed-disks-platform.md),
  [Elastic SAN](azure-elastic-san-platform.md),
  [Managed Lustre](azure-managed-lustre-platform.md) and
  [Container Storage](azure-container-storage-platform.md).
- Databases:
  [MySQL](azure-database-for-mysql-platform.md),
  [Managed Redis](azure-managed-redis-platform.md),
  [SQL Server enabled by Azure Arc](sql-server-enabled-by-azure-arc-platform.md)
  and [Database Migration Service](azure-database-migration-service-platform.md).

## Scope, provenance and requirements

The sources of this baseline are:

- S-SRC-001: selection request, 2026-12-08, selecting every option and
  exception candidate in the
  [analytics](../../tech-select-guide/technology-selection-guide-analytics.md)
  and [storage](../../tech-select-guide/technology-selection-guide-storage.md)
  guides, but not their out-of-scope services. This is not a signed requirements
  baseline.
- S-SRC-002: [template](../../../template/reference-architecture-template.md)
  and [data patterns](../../patterns/data/README.md), repository working tree,
  revision unrecorded.
- S-SRC-003: [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md),
  working tree, revision unrecorded.

S-SRC-001 does not cover database requests. A database design may reuse
S-REQ-001 to S-REQ-006 as a checklist, but it needs its own source. If it has
none, it records that as an open item.

The three guardrails (GR) are this repository's rules for every resource:

- **GR-001, network isolation.** Applies to workload networks and the shared
  network components that connect them. Private endpoints are the default access
  path for services that support them. Disable public network access by default
  wherever the service has that control. If a service does not support private
  endpoints, or public access must stay enabled for a justified use, record the
  reason, compensating controls, accountable approver, and review or expiry
  date. Test private DNS resolution from the intended clients.
- **GR-002, encryption and TLS (Transport Layer Security).** Apply it to the
  actual data and paths.
- **GR-003, cost and ownership tags.** Apply it to taggable Azure resources.

For non-Azure resources, check for equivalent controls. Do not assume Azure
controls apply.

The needs below are recommended design needs, not invented enterprise mandates.
They apply to each linked design. Each design's numbered decisions and
technology-specific validation complete the trace. Acceptance criteria, owners,
tested revision and any source of truth beyond these designs remain unverified.
No shared machine-readable traceability model was identified.

| Stable ID and source | Need and design response | Acceptance and validation owner |
| --- | --- | --- |
| S-REQ-001; S-SRC-001/002 | Define consumers, interface, variants and boundary. See each design's contract and decisions. | Platform and consumer agree the support matrix and test the interface. No evidence. |
| S-REQ-002; S-SRC-002/003 | Define access, network, encryption and trust flows. Grant least privilege roles and review them. Prefer managed identities. Keep any secrets in a managed secret store. Send audit or diagnostic logs to a destination that resource operators cannot alter. See each design's decisions, threat table and control table. | Security and network test allowed and denied access, transport and paths. No evidence. |
| S-REQ-003; S-SRC-001/002 | Define failure, protection and recovery. See each design's decisions and operations. | Data and service owners agree recovery point and recovery time objectives (RPO and RTO), retention and a restore test. No evidence. |
| S-REQ-004; S-SRC-001/003 | Address capacity, performance and cost attribution. See each design's decisions and Well-Architected Framework (WAF) section. | Platform and finance agree the workload profile, limits and allocation. No evidence. |
| S-REQ-005; S-SRC-002 | Define operations, change and consumer lifecycle. See the operating model below and each design. | Operations and consumers agree support and runbooks. No evidence. |
| S-REQ-006; S-SRC-002/003 | Trace the pattern, implementation and control lifecycle before promotion. See the deployment table below. | Engineering and security establish versions, tests and assignment evidence. None supplied. |

Microsoft's Well-Architected guidance on
[identity and access](https://learn.microsoft.com/azure/well-architected/security/identity-access)
supports least privilege, access reviews, managed identities, a secret store and
an audit trail. The condition that resource operators cannot alter the log
destination is this repository's recommendation.

Decision identifiers (D1, D2 and so on) are local to each design. They are not
architecture decision records (ADRs). Their numbers do not map one-to-one to
S-REQ IDs, so use the requirement IDs that each decision states. The
[ADR catalogue](../../standards/decisions/README.md) contains ADR-0001,
Recommended, for hub-spoke and private connectivity. It does not approve any of
these designs.

Each design records its own source check status. Treat product behaviour,
interface, SKU, region, limit, recovery and compatibility assertions as
**unverified** unless the design records a source check for that point. The
platform owner should request an evidence-verifier review, which checks Azure
claims against Microsoft Learn. A link does not imply approval. The
[WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars) are
the reference for the Well-Architected view.

## Enterprise integration and operating model

The estate baseline and target are unknown. This baseline assumes that these
already exist: an enterprise landing zone and governance scope, identity,
network and DNS, monitoring, recovery and key services. Their owners,
availability and compatibility are unverified.

Recommended responsibilities:

- The platform owner recommends infrastructure and service configuration.
- Consumers own workload data, usage profile, application permissions and
  recovery acceptance.
- Enterprise teams provide and operate their dependencies.
- Providers operate only what their actual agreements specify.

Determine tenant, billing, service and operator boundaries separately,
especially for software as a service (SaaS). Service hours, availability,
support response, throughput, RPO, RTO, retention and allocation are not agreed.
They are not service commitments.

| Lifecycle | Recommended platform activity | Consumer or external dependency | Gap |
| --- | --- | --- | --- |
| Onboard | Validate identity, scope, paths, policy, capacity and protection. Assign least privilege roles, prefer managed identities, store any secrets in a managed secret store and turn on audit or diagnostic logs. | Supply classification, clients, access, recovery and cost owner. Test integration. | Intake and acceptance unverified. |
| Operate | Monitor health, access, capacity, cost and changes. Review role assignments and audit logs. Route incidents and coordinate recovery. | Own data and application alerts. Identity, network and monitoring teams support dependencies. | Signals, support, retention, escalation and restore exercises unverified. |
| Change and migrate | Assess interface, version, policy and dependency impact. Stage the change, communicate it and agree rollback triggers. | Test compatibility, data transfer and cutover. | No migration or rollback plan. Destructive changes may not be reversible without verified recovery. |
| Exceptions and retirement | Record scope, risk, compensating controls, approver, and review or expiry date. Recommend deprecation and notice. | Risk owner accepts explicitly. Consumer plans migration. | Authority, approvals and notice period unverified. |
| Offboard | Revoke access. Retire resources only after authorised retention and disposal. | Data owner authorises export, retention, deletion and recovery. | Runbook and evidence missing. |

## Deployment, patterns and guardrail lifecycle

You cannot deploy any of these designs from this repository yet.

- The [data patterns](../../patterns/data/README.md) page says no pattern is
  deployable there yet.
- The [pattern catalogue](../../pattern-catalogue.md) lists the pattern for each
  design that uses this baseline as planned.
- These designs establish no option-specific golden (approved reusable)
  component, runnable root, Terragrunt unit, version, state or backend owner, or
  test evidence.
- The
  [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
  is a scaffold and the reserved place for cross-domain composition. It is not a
  deployment.

Modules must remain flat and independent. Through the repository owner,
engineering must identify provider support, inputs, state boundary, dependencies
and versions. Product support is not proof of Terraform support.

The [resource standards](../../standards/README.md) say what a resource must
have. The resources these designs cover have no standard of their own yet. Check
whether the [Blob Storage](../../standards/blob-storage.md) standard applies to a
design that uses a storage account. Apply the
[Key Vault](../../standards/key-vault.md) standard where a design uses Key Vault.
No line in either standard is checked by policy code.

The [policy inventory](../../../infra/policy-as-code/README.md) records partial
controls for some services only: Azure Container Registry, Azure Kubernetes
Service, PostgreSQL, Event Hubs and virtual networks. None is evidence for these
options. Evaluate applicability and coverage per resource, path and provider.
Matching file names do not establish equivalence.

Each guardrail needs a Checkov check, an Open Policy Agent (OPA) policy with unit
tests, and an Azure Policy definition. The table shows what is unverified for
these options.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Action |
| --- | --- | --- | --- | --- |
| S-REQ-002; GR-001 network paths | Option-specific coverage unverified. | Option-specific policy and tests unverified. | Definition and live assignment unverified. | Network and policy owners verify flows, DNS, access and exceptions. Use private endpoints and disable public access by default where supported. Record exceptions as GR-001 requires. |
| S-REQ-002/003; GR-002 encryption, transport and identity | Coverage unverified. | Policy and tests unverified. | Definition and assignment unverified. | Security and engineering verify actual paths, key lifecycle and supported identity. Document approved fallbacks and exceptions. |
| S-REQ-004; GR-003 allocation tags | Coverage unverified. | Policy and tests unverified. | Definition and assignment unverified. | Finance and policy owners verify the GR-003 keys and values on taggable Azure resources: `cost_centre`, `owner`, `environment` and `data_classification`. These keys are a repository example. If the organisation replaces them, change the checks too. Agree allocation for other charges and services. |

No commands, results, tested revisions, live assignments or control enforcement
are evidenced. Manual review is not an implemented control. Provider-native
controls and SaaS tenant controls require separate mapping.

## Promotion and open items

These gates are examples and need the repository owner's agreement. All gates
and reviewer acceptances are open.

| Gate | Reviewers | What they review or verify |
| --- | --- | --- |
| 1. Design | Architect and service owner | Scope, sources, contract and requirements. |
| 2. Architecture approval | Architecture, security, engineering and operations, each separately | Trade-offs, threat model, exceptions and ownership. |
| 3. Deployable | Engineering, security and operations | Pattern, root, versions, control tests and runbooks. |
| 4. Environment verification | Environment owner, who authorises it separately | Actual configuration and recovery. |

Environment verification is not a prerequisite for general architecture
approval.

| ID | Gap and action | Recommended owner |
| --- | --- | --- |
| S-OPEN-001 | Agree baseline, target, acceptance criteria, owners, measurable contract and architecture authority. | Repository and platform owners |
| S-OPEN-002 | Record each design's source check status. Verify each remaining feature, region, limit and provider support, and request evidence verification. | Platform and evidence verifier |
| S-OPEN-003 | Complete threat models, residual-risk acceptance and representative access, failure and recovery tests. | Security, consumer and data owners |
| S-OPEN-004 | Establish patterns, deployment roots, state and guardrail lifecycle coverage with dated tested revisions. | Engineering and policy owners |
| S-OPEN-005 | Agree operational lifecycle, service targets, diagrams and separate promotion gates. | Operations and platform owners |

No local validation, independent review, Azure deployment or production
readiness is evidenced by this baseline.
