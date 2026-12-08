---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Files platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

This design recommends a shared managed file-share capability for multiple
workload teams, not a workload file hierarchy or application data model.
The programme requested the design (F-SRC-001); business case, approved
service catalogue, target estate, funding and deployment evidence are absent.

## Applicability and boundaries

Consider this platform for managed file shares and compatible SMB or NFS
clients. Protocol, client, identity and feature combinations must be checked
for the intended configuration; do not assume interchangeability or
simultaneous protocol access to a share. For object or block needs, use the
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md).
Application permissions, file structure and workload migration remain with
consumer teams. Assume enterprise identity, DNS, connectivity, protection and
monitoring can be provided; ownership and readiness are unverified. No
baseline or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams with compatible SMB or NFS clients; protocol versions, OS support, eligible consumers and service management interfaces TBD. | Platform and consumer roles recommended; F-SRC-002. |
| Variants and prerequisites | Candidate SMB and NFS share variants, subject to separate compatibility checks; platform support not yet agreed. Consumers provide client, authentication, performance, data protection and network needs. | Platform and security roles; agreement unverified. |
| Expectations | Availability, support hours, throughput, capacity, RPO, RTO, retention and allocation targets are unverified. | Service and business owners to agree; no SLO evidence. |
| Responsibilities | Platform recommends share provisioning, boundaries and operations; consumers own data and client permissions; enterprise teams provide external services. | Responsibility agreement unverified. |

## Requirements and traceability

The programme request identifies the capability, not a signed requirements
baseline. F-REQ-001–006 are **design requirements**, derived from the
request and repository guidance, subject to owner agreement. Acceptance
criteria and consumer workloads have not been supplied.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| F-SRC-001 | Programme request, 2026-12-08. | Request received; programme approval evidence not supplied. |
| F-SRC-002 | [Microsoft Learn: Azure Files introduction](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-introduction). | Checked during authoring 2026-12-08: managed shares and SMB/NFS with conditional compatibility only. Does not verify a specific client, identity, backup or region. |
| F-SRC-003 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files inspected; revision unrecorded. GR-001 applies to connecting networks, not merely the data register. |
| F-SRC-004 | [Template](../../../template/reference-architecture-template.md) and [pattern index](../../patterns/README.md). | Repository files inspected; revision unrecorded. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| F-REQ-001 | Provide managed file-share interfaces to compatible consumers (F-SRC-001/002). | F-DEC-001; SMB/NFS candidates; pattern gap. | Client, protocol version and mount tests unverified; platform and consumer. |
| F-REQ-002 | Define network, authentication and share-access boundaries (F-SRC-003). | F-DEC-002; GR-001/002; F-RISK-001/002. | Client access, DNS, transport and negative tests not run; security and network. |
| F-REQ-003 | Define share protection and recovery (F-SRC-001/003). | F-DEC-003; GR-002; F-RISK-003. | RPO/RTO, backup and protocol compatibility and restore tests unverified; service and data owners. |
| F-REQ-004 | Address capacity, performance and cost allocation (F-SRC-001/003). | F-DEC-004; GR-003. | Usage profile, quotas, budgets and tag validation unverified; platform and finance. |
| F-REQ-005 | Define operations and consumer lifecycle (F-SRC-001/004). | F-DEC-005; operating model. | Support, runbooks, alerts and handover unverified; operations. |
| F-REQ-006 | Trace implementation and controls before promotion (F-SRC-003/004). | F-DEC-005; deployment and guardrail table. | Implementation, tests and enforcement unverified; engineering and security. |

Canonical requirement and decision records are this pending owner
agreement; no shared machine-readable traceability model or tested revision
is evidenced. F-DEC records are local recommendations, not ADRs. Guardrails and
register are canonical for their own IDs; the
[ADR catalogue](../../adrs/README.md) records ADR-0001 as Recommended.
Files patterns, components, tests and deployment evidence are missing;
engineering and security owners must establish provenance and versions.
Links are not proof of implementation or approval.

## Platform architecture

### Topology and flows

**Diagram placeholder:** After owner agreement, create an editable
context and logical flow view following the repository diagram standard.
Show separate consumer and operator boundaries, recommended shared file
platform, protocol-labelled client paths, identity, DNS, network, monitoring
and protection dependencies, trust crossings and optional components. No
editable source or rendered diagram exists or has been visually inspected.

Text view: a client initiates a share connection over the selected compatible
protocol across network and authorisation boundaries. Operators initiate
management changes across a separate privileged boundary. Telemetry would
flow to an enterprise monitoring service; protection and identity services
are external dependencies. An SMB design may have identity dependencies
different from an NFS design; validate each. Account, share and permission
boundaries must be designed explicitly rather than assumed to isolate
consumers. No element is asserted deployed.

A second resource model, `Microsoft.FileShares`, is for NFS only. Microsoft
recommends it for new NFS deployments
([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)).
Check its feature, tooling and control support separately; this does not assess
it.

**NFS access and data-loss warnings**
([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)):

- NFS shares have no user-based authentication. Network access rules
  authenticate clients, so treat any client on an allowed network path as
  admitted. Design isolation per share or account and use root squash.
- Azure file share backup is not supported for NFS. Use a separate, tested copy
  or backup method.
- NFS shares do not support geo-redundant (GRS) or geo-zone-redundant (GZRS)
  storage.
- Soft delete applies to classic file shares only.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed file shares and account | Shared file capability, F-REQ-001–004. | SMB or NFS as conditional candidates per F-SRC-002; account, client, version and feature compatibility unverified. | Platform; configuration evidence absent. |
| Identity and share access | Consumer and operator authorisation, F-REQ-002. | Protocol-specific authentication and permissions need verification; GR-002 preference applies only where supported. | Identity/security and consumer; unverified. |
| Network and DNS | Controlled client reachability, F-REQ-002. | GR-001 private endpoint and public-access defaults conditional on support; recommended [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md). | Network owner; client paths and name resolution unverified. |
| Protection and telemetry | Recovery and operations, F-REQ-003/005. | Backup, monitoring and key dependencies supplied as selected; compatibility with share protocol and configuration unverified. | Data protection, monitoring and platform; no configuration evidence. |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise provides placement and governance scope; platform defines accounts and shares; consumer supplies requirements. | Region, placement and isolation unverified. |
| Identity | Identity team provides supporting identity services; platform and consumer agree share and file permissions. | Protocol-specific authentication, identity mapping and access review unverified. |
| Networking | Network team provides connectivity and DNS; platform configures service boundary; consumer tests actual clients. | Protocol paths, private support and resolution unverified. |
| Governance | Governance owns policy and exceptions; platform maintains applicable tags; consumer supplies classification and allocation. | Scope, tag catalogue and approvals unverified. |
| Monitoring | Monitoring team provides collection and routing; platform handles service incidents; consumer handles client/application failures. | Signals, retention, routing and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| F-DEC-001 | F-REQ-001 | Offer only individually validated SMB or NFS variants; protocol choice depends on client, identity and feature needs. Other file services or object storage may fit better. | Recommended; platform architect, authority unverified. |
| F-DEC-002 | F-REQ-002 | Apply GR-001/002 with protocol-appropriate encrypted transport and authorisation; private path where supported, with controlled exceptions. For SMB, a restricted network alone does not authorise a client. For NFS, the network rules are the access control (see NFS warnings above). | Recommended; security and network owners unverified. ADR-0001 is Recommended. |
| F-DEC-003 | F-REQ-003 | Select share protection and recovery for agreed scenarios and protocol; redundancy alone is not a tested restore. NFS has no Azure file share backup or geo-redundant storage, so it needs a separate tested copy. More protection can add cost and constraints. | Recommended; service and data protection owners unverified. |
| F-DEC-004 | F-REQ-004 | Select account, share performance and billing variants after profiling clients and validating compatibility; capacity and performance may increase cost. | Recommended; platform and finance owners unverified. |
| F-DEC-005 | F-REQ-005/006 | Establish ownership, lifecycle and evidence before promotion; defer implementation to engineering. | Recommended; operations and engineering owners unverified. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| SMB share candidate | F-REQ-001/002, F-DEC-001/002 | For a compatible SMB client and identity arrangement; validate protocol, permissions, encryption and supported features before offering. |
| NFS share candidate | F-REQ-001/002, F-DEC-001/002 | For a compatible NFS client; network rules authenticate clients. Validate identity mapping, network, encrypted transport and feature support separately. Do not assume SMB controls transfer unchanged. |
| Other file or object platform | F-REQ-001, F-DEC-001 | Evaluate where required semantics, dual-protocol behaviour or client support cannot be established; see storage selection guide. |
| Private or controlled public path | F-REQ-002, F-DEC-002 | Private is the GR-001 default where supported; public requires approved exception, compensating controls, owner and review date. Validate each protocol and client path. |
| Protection and performance variants | F-REQ-003/004, F-DEC-003/004 | Candidates only; region, protocol, account, backup and feature combinations require independent validation before support is offered. |

## Security and threat model

Assets include files, share permissions, client credentials, configuration,
keys and telemetry. Trust boundaries include client-to-share,
operator-to-management and platform-to-external dependencies. A formal
threat model and risk acceptance are missing; security owner to lead review.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| F-RISK-001: unauthorised share or file access | F-REQ-002; GR-001/002 | Design protocol-specific authorisation, least privilege and network restrictions; for NFS, isolate by share or account, restrict network paths and use root squash; security, platform and consumer. | Test authorised and denied clients and permissions; evidence absent. Identity mapping or configuration errors remain; acceptance unverified. |
| F-RISK-002: interception or credential exposure | F-REQ-002; GR-002 | Verify approved encrypted transport and supported credential handling for each client/protocol; security and identity. | End-to-end protocol tests absent. Incompatible clients and credential theft remain; risk owner and acceptance unverified. |
| F-RISK-003: deletion, corruption or unavailable key | F-REQ-003; GR-002 | Agree share protection, key ownership and recovery; platform and data owner. | Restore and key recovery tests absent; data loss remains; risk owner and acceptance unverified. |
| F-RISK-004: cross-consumer impact or capacity exhaustion | F-REQ-004/005; GR-003 | Agree isolation, capacity monitoring and allocation; platform and finance. | Load and incident tests absent; shared contention remains; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| F-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable. | No Azure Files golden component, protocol variants or supported parameters recorded. Engineering and architecture owners must define and verify them; connectivity and identity remain external. |

## Well-Architected Framework and evidence

Platform assessment only, not certification. The
[WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. F-SRC-002 supports
managed shares and conditional protocols, not the operational recommendations below.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | F-REQ-003, F-DEC-003 | Failure scenarios, region, backup compatibility and restore evidence missing; protection can increase cost. |
| Security | F-REQ-002, F-DEC-002 | Per-protocol access and encrypted paths need verification; added dependencies complicate operations. |
| Cost Optimization | F-REQ-004, F-DEC-004 | Capacity, billing model, client usage and allocation unverified; lower cost may limit performance. |
| Operational Excellence | F-REQ-005/006, F-DEC-005 | Mount diagnostics, alerts, escalation and tested changes missing; shared operations add coordination. |
| Performance Efficiency | F-REQ-004, F-DEC-004 | File sizes, concurrency, latency, throughput and load tests unknown; performance choices can increase cost. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review client protocol, identity, access, network and protection inputs; agree contract. | Supply classification, client compatibility, usage and recovery needs; test mount and permissions. | Intake and acceptance unverified. |
| Operations | Monitor share capacity, access, performance, cost and health; coordinate incidents and restoration. | Own client configuration, application alerts and data validation; enterprise teams support dependencies. | Runbooks, escalation, targets and restore exercises missing. |
| Change and transition | Assess protocol/client, permission, dependency and control compatibility; plan migration, communication and rollback triggers. | Test mounts, file permissions and transfer; approve cutover. | Migration plan absent; destructive changes may not be reversible without verified recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry; recommend notice and retirement process. | Risk owner accepts explicitly; consumer plans migration. | No exception approval or schedule evidenced. |
| Offboarding | Revoke access and retire shares only after authorised retention/disposal and dependency review. | Data owner confirms export, retention, deletion and recovery obligations. | Procedure and evidence unverified. |

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| F-REQ-001–006 | Files pattern and component missing. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a composition location, not a verified Files root; no Files Terragrunt entrypoint identified. State/backend, provider versions, identity, network, protection and operator inputs unverified. | No deployment or test evidence; engineering owner to coordinate. Cross-domain composition belongs in the reference landing zone; modules remain flat. |

The repository policy inventory was inspected for this design. Its ACR and
VNet controls are scoped to those resources; they do not establish Files
coverage. No storage-specific controls were found in that inventory.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| F-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled network paths | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Protocol paths, DNS and exceptions require manual validation; network, security and policy owners. |
| F-REQ-002/003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and identity | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Protocol transport, identity and key lifecycle unverified; security and engineering. |
| F-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): cost tags | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Tag support, values and allocation need review; governance and engineering. |

No lifecycle test command, result, revision, Azure assignment or enforcement
evidence is available. Coordinate control implementation with the repository
owner; manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner; all remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Architecture, threat model, security, protocol trade-offs, exceptions and operations accepted separately. | Architecture, security, engineering and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, per-protocol tests, guardrails, dependencies and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, mounts, access and recovery in the intended environment. | Environment owner and operators: unverified; not a prerequisite for general architectural approval. |

## Validation checklist

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review architecture, boundaries, threat model and residual risk.
- [ ] Verify region, protocol, client, authentication, backup and feature compatibility with current primary sources.
- [ ] Verify patterns, implementation and all guardrail lifecycle evidence.
- [ ] Exercise onboarding, mounts, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| F-OPEN-001 | F-REQ-001–006 | Confirm programme source, baseline, targets, service contract and accountable owners. | Programme and platform owners | Open; evidence and review date unverified. |
| F-OPEN-002 | F-DEC-001–004 | Independently verify region, protocol/client, authentication, encrypted transport, backup and feature compatibility against current Microsoft Learn; request evidence-verifier review. | Evidence verifier and platform | Open; no verification result. |
| F-OPEN-003 | F-RISK-001–004 | Complete threat model, share isolation, protocol and recovery tests, and residual-risk acceptance. | Security and data owners | Open; evidence absent. |
| F-OPEN-004 | F-REQ-006 | Develop pattern, root and guardrail lifecycle coverage through responsible owners. | Engineering and policy owners | Open; no implementation evidence. |
| F-OPEN-005 | F-REQ-005 | Agree runbooks, service expectations, ownership and diagrams. | Operations and platform | Open; no acceptance or rendered figure. |

## Related artefacts and sources

See F-SRC-001–004, the [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md),
[ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md).
No Azure Files service guide or consuming workload composition has been identified.
The [diagram standard](../../diagrams/README.md) governs the placeholder;
no diagram is supplied.
