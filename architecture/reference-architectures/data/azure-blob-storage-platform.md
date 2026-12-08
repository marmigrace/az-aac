---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Blob Storage platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data; dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A reusable shared object-storage capability is recommended for multiple workload
teams. It offers an architectural starting point for access, protection and
operations rather than a workload data model. The programme requested this
design (B-SRC-001); its business case, baseline, target estate, funding and
approval evidence have not been supplied.

## Applicability and boundaries

Use for consumers needing object interfaces; use the
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
to assess file, block and other candidates. This is not a file-share platform,
data lake design, application integration design or migration plan. The
[Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md)
addresses the lake-specific namespace, access and recovery boundary.
Consumer
teams own object semantics, classification, application access and workload
recovery requirements. Assume shared enterprise identity, connectivity, DNS,
governance and monitoring services can be provided; their owners, readiness
and availability are unverified. No existing or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams use object interfaces, including REST and supported client libraries; exact API versions and eligible consumers TBD. | Platform and consumer roles recommended; B-SRC-002. |
| Variants and prerequisites | Blob access, account configuration, redundancy and protection options are candidates, not an approved service catalogue. Client identity, network, classification and recovery needs are inputs. Validate region, authentication, backup and feature compatibility separately. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, capacity, RPO, RTO, retention and price or allocation targets are unverified. | Service and business owners to agree; no SLO evidence. |
| Responsibilities | Platform recommends account provisioning, access boundaries and service operations; consumers own data, authorisation requests and application tests; enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

The programme request identifies the capability, not a signed requirements
baseline. B-REQ-001–006 are **design requirements**, derived from the
request and repository guidance, subject to owner agreement. No workload
acceptance criteria are supplied.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| B-SRC-001 | Programme request, 2026-12-08. | Request received; programme approval evidence not supplied. |
| B-SRC-002 | [Microsoft Learn: Blob Storage overview](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-overview). | Checked during authoring 2026-12-08: object data and interfaces only; not evidence for configuration, region or protection features. |
| B-SRC-003 | [Domain register](../../capabilities/azure-domain-register.yaml), version 1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files inspected for this design; revision unrecorded. GR-001 applies to connecting networks, not merely the data register. |
| B-SRC-004 | [Template](../../../template/reference-architecture-template.md) and [pattern index](../../patterns/README.md). | Repository files inspected; revision unrecorded. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| B-REQ-001 | Provide a shared object interface (B-SRC-001, 002). | B-DEC-001; object platform; data pattern gap. | Interface versions and consumer tests unverified; platform and consumer. |
| B-REQ-002 | Define access and network boundaries (B-SRC-003). | B-DEC-002; GR-001/002; B-RISK-001/002. | Positive and negative access, DNS and transport tests not run; security and network owners. |
| B-REQ-003 | Define protection and recovery by consumer need (B-SRC-001, 003). | B-DEC-003; GR-002; B-RISK-003. | RPO/RTO, backup compatibility and restore test unverified; service and data owners. |
| B-REQ-004 | Address capacity, performance and cost allocation (B-SRC-001, 003). | B-DEC-004; GR-003. | Workload profile, limits, budgets and effective tag validation unverified; platform and finance. |
| B-REQ-005 | Define ownership, monitoring and lifecycle (B-SRC-001, 004). | B-DEC-005; operating model. | Runbooks, alerts, support and handover unverified; operations owner. |
| B-REQ-006 | Trace implementation and controls before promotion (B-SRC-003, 004). | B-DEC-005; deployment and guardrail table. | Implementation, tests and live enforcement unverified; engineering and security. |

Canonical requirement and decision records are this pending owner
agreement; no shared machine-readable traceability model or tested revision
is evidenced. B-DEC records below are local recommendations, not ADRs. Repository
guardrails and the register are canonical for their own IDs; the
[ADR catalogue](../../adrs/README.md) records ADR-0001 as Recommended.
Patterns, components, control tests and deployment evidence for Blob are
missing; engineering and security owners must establish their provenance and
versions. Links do not prove implementation or approval.

## Platform architecture

### Topology and flows

**Diagram placeholder:** Create an editable context and logical
flow view under the repository diagram standard after owner agreement. Show
recommended shared object platform, consumer and operator boundaries, external
identity, DNS, network, monitoring and protection services; label data,
management and telemetry flows, trust crossings and optional paths. No
editable source or rendered diagram exists or has been visually inspected.

Text view: a consumer initiates object requests across an agreed network and
identity boundary to the recommended Blob interface. Operators initiate
management changes across a separate privileged boundary. Service telemetry
would flow to an externally owned monitoring capability; an independently
designed protection service may be needed. DNS, identity and connectivity
are external dependencies. Sharing an account or endpoint is not itself
consumer isolation; determine the resource and permission boundaries before
onboarding. No component is asserted deployed.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Blob service and storage account | Object service and configuration, B-REQ-001–004. | Object interfaces per B-SRC-002; selected account type, versions and feature combinations unverified. | Platform; configuration evidence missing. |
| Identity and authorisation | Separate operator and consumer access, B-REQ-002. | Least privilege and managed identity preference where supported under GR-002; authentication methods and scope need product validation. | Identity/security and platform; unverified. |
| Network and DNS | Controlled reachability, B-REQ-002. | GR-001 private endpoint and public-access defaults conditional on support; recommended [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md). | Network owner; endpoint, DNS and client tests missing. |
| Protection and telemetry | Recovery and operations, B-REQ-003/005. | Operator-provided backup, monitoring and key dependencies as selected; compatibility unverified. | Data protection, monitoring and platform; no configuration evidence. |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement and governance scope; platform defines account boundaries; consumer supplies data needs. | Placement, region and account isolation unverified. |
| Identity | Identity team provides identities; platform grants scoped access; consumer manages its application identities. | Roles, authentication, reviews and emergency access unverified. |
| Networking | Network team provides paths and DNS; platform configures service boundary; consumer tests its client. | Private access support and end-to-end resolution unverified. |
| Governance | Governance sets assignments and exceptions; platform maintains tags; consumers supply classification and cost ownership. | Policy scope, tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing; platform handles service incidents; consumers handle application symptoms. | Signals, retention, alert routing and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| B-DEC-001 | B-REQ-001 | Offer object access; use file or block alternatives where object semantics do not fit. Account and container isolation model remains open. | Recommended; platform architect, authority unverified. |
| B-DEC-002 | B-REQ-002 | Apply GR-001/002: private path where supported, controlled exceptions, least privilege and encrypted transport; public access may reduce network complexity but increases exposure. | Recommended; security and network owners unverified. ADR-0001 is Recommended. |
| B-DEC-003 | B-REQ-003 | Select redundancy and independent recovery measures against agreed failure scenarios; redundancy is not a substitute for a tested restore. Higher protection may cost more. | Recommended; service and data protection owners unverified. |
| B-DEC-004 | B-REQ-004 | Select account, performance and access options after measuring workload profiles and feature compatibility; cost and latency may conflict. | Recommended; platform and finance owners unverified. |
| B-DEC-005 | B-REQ-005/006 | Establish operational ownership, lifecycle and evidence before promotion; defer unsupported automation to engineering. | Recommended; operations and engineering owners unverified. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Object storage | B-REQ-001, B-DEC-001 | Candidate for object-oriented consumers; API and SDK compatibility must be tested. |
| File share or block storage | B-REQ-001, B-DEC-001 | Consider when file semantics or attached block storage are needed; outside this platform. |
| Private or controlled public path | B-REQ-002, B-DEC-002 | Private is the GR-001 default where supported; public requires an approved exception, compensating controls, owner and review date. Neither route proves authorisation. |
| Account, redundancy and protection variants | B-REQ-003/004, B-DEC-003/004 | Candidate options only; service, region, account, feature and recovery compatibility require independent verification before support is offered. |

**Retirement and cost warning:** general-purpose v1 (GPv1) storage accounts
were fully retired in October 2026. Microsoft automatically migrates any that
remain to general-purpose v2, which may raise bills
([GPv1 migration overview](https://learn.microsoft.com/en-us/azure/storage/common/general-purpose-version-1-account-migration-overview)).
Inventory existing accounts, check their type and review cost. Check current
retirement guidance for legacy BlobStorage accounts too; their dates are not
confirmed here.

**Data-loss warning:** protection held inside a storage account does not survive
deletion of that account; its containers and blobs are not recoverable from soft
delete
([soft delete for blobs](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)).
Enable blob and container soft delete, put a delete lock on the account and keep
a copy outside it. Microsoft points to Azure Backup for account deletion.

## Security and threat model

Assets include objects, credentials, configuration, keys and telemetry.
Trust boundaries are consumer-to-service, operator-to-management and
platform-to-external dependencies. A formal threat model and risk acceptance
are missing; security owner to lead assessment.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| B-RISK-001: unauthorised object or administrative access | B-REQ-002; GR-001/002 | Separate privileges, restrict paths and review access; security and platform. | Test allowed and denied access; evidence absent. Misconfiguration or compromised identity remains; risk owner and acceptance unverified. |
| B-RISK-002: interception or exposed credentials | B-REQ-002; GR-002 | Approved encrypted transport, supported identity and managed secret fallback; security and identity. | Verify actual clients and endpoints; no test evidence. Unsupported clients and credential leakage remain; acceptance unverified. |
| B-RISK-003: deletion, corruption or lost key | B-REQ-003; GR-002 | Soft delete, delete lock and a copy outside the account; agree protection, key ownership and independent recovery; platform and data owner. | Restore and key recovery tests absent; recovery failure and data loss remain; risk owner and acceptance unverified. |
| B-RISK-004: cross-consumer impact or cost exhaustion | B-REQ-004/005; GR-003 | Agree isolation, monitoring and budgets; platform and finance. | Load, allocation and incident tests absent; shared-resource contention remains; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| B-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable. | No Blob golden component or supported parameters are recorded. Engineering and architecture owners must define and verify one; networking and protection dependencies remain external. |

## Well-Architected Framework and evidence

Platform assessment only, not certification. The
[WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. B-SRC-002 supports
the basic object capability, not the protection or operational recommendations below.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | B-REQ-003, B-DEC-003 | Availability, failure scenarios, region and restore evidence missing; greater protection may cost more. |
| Security | B-REQ-002, B-DEC-002 | Private access and least privilege add dependencies; identity, transport and threat tests missing. |
| Cost Optimization | B-REQ-004, B-DEC-004 | Capacity and transaction profile, budgets and allocation unverified; cheaper options may affect performance. |
| Operational Excellence | B-REQ-005/006, B-DEC-005 | Runbooks, telemetry, escalation and tested changes missing; central ownership adds coordination. |
| Performance Efficiency | B-REQ-004, B-DEC-004 | Client concurrency, throughput, limits and load tests unknown; provisioned capacity and architecture choices affect cost. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review isolation, access, networking and protection inputs; agree contract. | Supply classification, usage profile, identity, region and recovery needs; test client. | Intake and acceptance unverified. |
| Operations | Monitor access, capacity, cost, health and incidents; coordinate restoration and key lifecycle. | Own data, application alerts and recovery validation; enterprise teams support dependencies. | Runbooks, escalation, targets and restore exercises missing. |
| Change and transition | Assess interface, feature, dependency and control compatibility; plan migration, communication and rollback triggers. | Test application and data transfer; approve cutover. | Baseline and transition plan absent; destructive changes may not be reversible without verified recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry; recommend notice and retirement process. | Risk owner accepts explicitly; consumer plans migration. | No exceptions, approval or schedule evidenced. |
| Offboarding | Revoke access and retire resources only after authorised retention/disposal and dependency review. | Data owner confirms export, retention, deletion and recovery obligations. | Procedure and evidence unverified. |

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| B-REQ-001–006 | Blob pattern and component missing. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a composition location, not a verified Blob root; no Blob Terragrunt entrypoint identified. State/backend, provider versions, identity, network, protection and operator inputs unverified. | No deployment or test evidence; engineering owner to coordinate. Cross-domain composition belongs in the reference landing zone; modules remain flat. |

The repository policy inventory was inspected for this design. Its ACR and
VNet controls are scoped to those resources; they do not establish Blob
coverage. No storage-specific controls were found in that inventory.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| B-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled network paths | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | DNS, reachability and exceptions require manual validation; network, security and policy owners. |
| B-REQ-002/003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and identity | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Encryption, transport, identity and key lifecycle unverified; security and engineering. |
| B-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): cost tags | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Tag support, values and allocation need review; governance and engineering. |

No lifecycle test command, result, revision, Azure assignment or enforcement
evidence is available. Coordinate control implementation with the repository
owner; manual review is not an implemented control.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner; all remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Architecture, threat model, security, trade-offs, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, control tests, dependencies and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, client paths and recovery for the intended environment. | Environment owner and operators: unverified; not a prerequisite for general architectural approval. |

## Validation checklist

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review architecture, boundaries, threat model and residual risk.
- [ ] Verify region, identity, protection and feature compatibility with current primary sources.
- [ ] Verify patterns, implementation and all guardrail lifecycle evidence.
- [ ] Exercise onboarding, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| B-OPEN-001 | B-REQ-001–006 | Confirm programme source, baseline, targets, service contract and accountable owners. | Programme and platform owners | Open; evidence and review date unverified. |
| B-OPEN-002 | B-DEC-002/003/004 | Independently verify region, authentication, backup, account and feature compatibility against current Microsoft Learn; request evidence-verifier review. | Evidence verifier and platform | Open; no verification result. |
| B-OPEN-003 | B-RISK-001–004 | Complete threat model, isolation and recovery tests, and residual-risk acceptance. | Security and data owners | Open; evidence absent. |
| B-OPEN-004 | B-REQ-006 | Develop pattern, root and guardrail lifecycle coverage through responsible owners. | Engineering and policy owners | Open; no implementation evidence. |
| B-OPEN-005 | B-REQ-005 | Agree runbooks, service expectations, ownership and diagrams. | Operations and platform | Open; no acceptance or rendered figure. |

## Related artefacts and sources

See B-SRC-001–004, the [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md),
[ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md).
No Blob service guide or consuming workload composition has been identified.
The [diagram standard](../../diagrams/README.md) governs the placeholder;
no diagram is supplied.
