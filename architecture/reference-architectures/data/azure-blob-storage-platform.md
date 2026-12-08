---
type: reference-architecture
maturity: guidance
sources_checked: null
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

Azure Blob Storage is Microsoft's object storage service. It holds large amounts
of unstructured data, such as documents, media files and application backups
([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
This design is for a platform team that offers Blob Storage to several workload
teams. It gives a starting point for access, protection and operations, not a
workload data model. For file shares or attached block storage, choose something
else with the
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md).

Nothing here is built, tested or approved. No business case, baseline, target
estate, funding or approval evidence has been supplied.

### Start here

1. Read [data loss, one-way choices and retirements](#data-loss-one-way-choices-and-retirements).
2. Read the [Blob Storage standard](../../standards/blob-storage.md). If you
   provision Blob Storage, meet every line or record an exception your
   organisation approves. Nothing checks it.
3. Collect the inputs listed in the
   [Blob pattern](../../patterns/data/blob-standard.md#operator-inputs). Consumer
   teams supply data classification, load, identities and recovery needs. The
   adopting organisation supplies region, retention, targets, tags and budget.
4. Make the [choices](#choices-to-make) before you create an account.
5. Create the account, private endpoint, private DNS records, data role
   assignments, protection settings and diagnostic setting. This repository has
   no Blob Storage Terraform or deployment steps, so you write your own.
6. Run the [validation checklist](#validation-checklist). Do not onboard
   consumers until access, denial, logging and restore tests pass.

## Applicability and boundaries

Use it when consumers need object interfaces. This is not a file-share platform,
data lake design, application integration design or migration plan. The
[Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md)
covers the data lake namespace, access and recovery.

Consumer teams own object meaning, classification, application access and
workload recovery requirements. The design assumes the organisation can provide
shared identity, connectivity, DNS, governance and monitoring services. Their
owners, readiness and availability are unverified. No existing or target
deployment is evidenced.

### Data loss, one-way choices and retirements

**Data-loss warning:** protection held inside a storage account does not survive
deletion of that account. Deleting the account destroys its containers and
blobs, and soft delete cannot recover them
([soft delete for blobs](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)).
Soft delete keeps deleted data recoverable for a set number of days. Do all of
the following:

- Turn on blob and container soft delete with at least seven days of retention.
  The adopting organisation chooses the period, up to 365 days.
- Put a `CanNotDelete` lock on the account. The lock does not stop containers or
  blobs being deleted or overwritten
  ([data protection overview](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview)).
- Keep a copy outside the account. For account deletion and ransomware, use
  Azure Backup **vaulted** backup, which copies data to a Backup vault
  ([blob backup](https://learn.microsoft.com/en-us/azure/backup/blob-backup-overview)).
- Do not rely on operational (continuous) backup for this. It keeps its data in
  the source account, so it gives no copy after the account is deleted.

Vaulted backup has limits
([support matrix](https://learn.microsoft.com/en-us/azure/backup/blob-backup-support-matrix)):

- It backs up only block blobs in standard general-purpose v2 (GPv2) accounts.
- It does not back up archive tier blobs.
- It does not support accounts that use NFS 3.0 or SFTP, accounts in a network
  security perimeter, or containers with a legal hold.
- It does not support blobs uploaded through Data Lake Storage APIs. The first
  backup might include them, but it does not capture later changes. Do not rely
  on it for these blobs, and exclude them from your recovery plan.
- It protects up to 1,000 containers per account.
- It restores to a different storage account only
  ([blob backup](https://learn.microsoft.com/en-us/azure/backup/blob-backup-overview)).

If it cannot protect your data, record the gap and get the data owner's
decision. Read the support matrix for the other limits.

If an account is deleted, try
[account recovery](https://learn.microsoft.com/en-us/azure/storage/common/storage-account-recover)
at once. It may work only within 14 days, and only if no new account has taken
the same name. Do not recreate the name. Recovery is best effort and does not
recreate private endpoints, so it is not a protection measure.

**Failover warning:** geo-replication is asynchronous, so an unplanned failover
can lose recent writes
([Blob reliability](https://learn.microsoft.com/azure/reliability/reliability-storage-blob)).
The account is then locally redundant, and Microsoft does
not support converting it to zone redundancy. To add zone redundancy, use a
manual migration (copy to a new account)
([redundancy migration](https://learn.microsoft.com/azure/storage/common/redundancy-migration)).
Agree who decides to fail over. Never drill with unplanned failover on a
production account.

**Hard-to-reverse choices:**

- Account type cannot be changed after creation
  ([Blob service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)).
- A hierarchical namespace (real directories, used for data lakes) cannot be
  removed after an upgrade
  ([upgrade guidance](https://learn.microsoft.com/azure/storage/blobs/upgrade-to-data-lake-storage-gen2)).
- Soft delete on a flat-namespace account blocks that upgrade until you turn it
  off
  ([soft delete for blobs](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)).

The [Blob pattern](../../patterns/data/blob-standard.md#data-loss-and-one-way-choices)
lists more, including encryption settings and customer-managed keys.

**Retirement and cost warning:** two older account types are retired.

- General-purpose v1 (GPv1): Microsoft states that accounts not migrated by
  October 2026 are automatically migrated to GPv2, which may raise bills
  ([GPv1 migration overview](https://learn.microsoft.com/en-us/azure/storage/common/general-purpose-version-1-account-migration-overview)).
- Legacy `BlobStorage`: after 13 October 2026, accounts not migrated are
  automatically migrated to GPv2, which may raise bills. Billing changes start
  in November 2026
  ([legacy account retirement](https://learn.microsoft.com/en-us/azure/storage/common/legacy-blob-storage-account-migration-overview)).

Whether either automatic migration has finished is unverified. Inventory
existing accounts, check their type and review cost.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams use object interfaces, including REST and supported client libraries; exact API versions and eligible consumers TBD. | Platform and consumer roles recommended; B-SRC-002. |
| Variants and prerequisites | Blob access, account configuration, redundancy and protection options are candidates, not an approved service catalogue. Client identity, network, classification and recovery needs are inputs. Validate region, authentication, backup and feature compatibility separately. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, capacity, recovery point objective (RPO, how much data you can lose), recovery time objective (RTO, how long recovery can take), retention and price or allocation targets are unverified. | Service and business owners to agree; no service level objective (SLO) evidence. |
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
| B-SRC-003 | Repository guardrails, which apply to every resource: [GR-001](../../standards/all-resources/GR-001-network-isolation.md) (keep it off the public internet), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) (encrypt it and use secure TLS), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) (tag it for cost and ownership). | Repository files inspected for this design; revision unrecorded. GR-001 also applies to the networks that connect to the service, not only to the data service. |
| B-SRC-004 | [Template](../../../template/reference-architecture-template.md) and [pattern index](../../patterns/README.md). | Repository files inspected; revision unrecorded. |
| B-SRC-005 | [Blob Storage service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) and [data protection overview](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview). | Read 2026-12-08; Microsoft recommendations, not tested here. |
| B-SRC-006 | [Blob Storage standard](../../standards/blob-storage.md) and [Blob pattern](../../patterns/data/blob-standard.md). | Repository files; recommended, not approved. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| B-REQ-001 | Provide a shared object interface (B-SRC-001, 002). | B-DEC-001; object platform; Blob pattern (guidance only). | Interface versions and consumer tests unverified; platform and consumer. |
| B-REQ-002 | Define access and network boundaries (B-SRC-003). | B-DEC-002; GR-001/002; B-RISK-001/002. | Positive and negative access, DNS and transport tests not run; security and network owners. |
| B-REQ-003 | Define protection and recovery by consumer need (B-SRC-001, 003). | B-DEC-003; GR-002; B-RISK-003. | RPO/RTO, backup compatibility and restore test unverified; service and data owners. |
| B-REQ-004 | Address capacity, performance and cost allocation (B-SRC-001, 003). | B-DEC-004; GR-003. | Workload profile, limits, budgets and effective tag validation unverified; platform and finance. |
| B-REQ-005 | Define ownership, monitoring and lifecycle (B-SRC-001, 004). | B-DEC-005; operating model. | Runbooks, alerts, support and handover unverified; operations owner. |
| B-REQ-006 | Trace implementation and controls before promotion to a higher maturity (B-SRC-003, 004). | B-DEC-005; deployment and guardrail table. | Implementation, tests and live enforcement unverified; engineering and security. |

This document is the only record of the B-REQ and B-DEC items until owners agree
them. No shared machine-readable traceability model or tested revision is
evidenced. B-DEC records are local recommendations, not architecture decision
records (ADRs). Repository guardrails are canonical for their own IDs. The
[ADR catalogue](../../standards/decisions/README.md) records ADR-0001 as
Recommended. A Blob [pattern](../../patterns/data/blob-standard.md) exists as
guidance only. Components, control tests and deployment evidence for Blob are
missing. Engineering and security owners must establish their provenance and
versions. Links do not prove implementation or approval.

## Platform architecture

### Topology and flows

**Diagram placeholder:** this document has no diagram of its own. The Blob
pattern has a
[logical view](../../patterns/data/blob-standard.md#topology-and-flows)
([source](../../diagrams/blob-standard-logical.mmd)), which has not been
rendered or visually reviewed. After owner agreement, create an editable context
and logical flow view under the repository diagram standard. It must show:

- the recommended shared object platform
- consumer and operator boundaries
- external identity, DNS, network, monitoring and protection services
- data, management and telemetry flows
- trust crossings and optional paths.

Text view:

- A consumer sends object requests to Blob Storage across an agreed network and
  identity boundary.
- Operators make management changes across a separate privileged boundary.
- Service telemetry flows to a monitoring service that another team owns.
- A separate protection service, such as Azure Backup, may be needed.
- DNS, identity and connectivity are external dependencies.

Sharing an account or endpoint does not isolate consumers from each other.
Decide the resource and permission boundaries before onboarding. No component is
asserted deployed.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Blob service and storage account | Object service and configuration, B-REQ-001–004. | Object interfaces per B-SRC-002; selected account type, versions and feature combinations unverified. | Platform; configuration evidence missing. |
| Identity and authorisation | Separate operator and consumer access, B-REQ-002. | Microsoft Entra ID with least-privilege data roles (GR-002), and managed identities preferred where supported. Shared Key (account access keys) and anonymous access disallowed. Only Shared Key may have an approved, time-limited exception (BLOB-STD-002). Role scope and client support still need validation. | Identity/security and platform; unverified. |
| Network and DNS | Controlled reachability, B-REQ-002. | Private endpoint for the blob service, with private DNS, and public access off (GR-001, BLOB-STD-001). Follow the [private connectivity pattern](../../patterns/networking/privatelink-standard.md) and recommended [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md). | Network owner; endpoint, DNS and client tests missing. |
| Protection and telemetry | Recovery and operations, B-REQ-003/005. | Soft delete, versioning, lock, backup, diagnostic setting and keys; compatibility unverified. | Data protection, monitoring and platform; no configuration evidence. |

Operator and consumer separation needs more than data roles. The Owner,
Contributor and Storage Account Contributor roles can list the account keys,
which give access to all data while Shared Key is allowed
([permissions note](https://learn.microsoft.com/en-us/azure/storage/common/transport-layer-security-configure-minimum-version)).
The same roles can change account settings. Restrict them and alert on changes.

Create the private endpoint and DNS records and test them first. Only then turn
off public access
([network security FAQ](https://learn.microsoft.com/troubleshoot/azure/azure-storage/blobs/networking/storage-network-security-faq)).
A private endpoint alone does not block the public endpoint
([storage private endpoints](https://learn.microsoft.com/azure/storage/common/storage-private-endpoints)).

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies placement and governance scope; platform defines account boundaries; consumer supplies data needs. | Placement and region unverified. Account isolation default is recommended, not agreed (B-DEC-001). |
| Identity | Identity team provides identities; platform grants scoped access; consumer manages its application identities. | Roles, authentication, reviews and emergency access unverified. |
| Networking | Network team provides paths and DNS; platform configures service boundary; consumer tests its client. | Private access support and end-to-end resolution unverified. |
| Governance | Governance sets assignments and exceptions; platform maintains tags; consumers supply classification and cost ownership. | Policy scope, tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing; platform handles service incidents; consumers handle application symptoms. | Signals, retention, alert routing and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| B-DEC-001 | B-REQ-001 | Offer object access; use file or block alternatives where object semantics do not fit. Default to one account per workload team and environment, with the sharing conditions in [BLS-DEC-001](../../patterns/data/blob-standard.md#technical-design-and-decisions). | Recommended; platform architect, authority unverified. |
| B-DEC-002 | B-REQ-002 | Private path with public access off, Entra authorisation only, secure transfer and TLS 1.2 minimum (BLOB-STD-001 to 003). Use least-privilege scoped data roles (GR-002). Allow only the approved exceptions the standard permits. Role scope and client support still need validation. Public access may reduce network complexity but increases exposure. | Recommended; security and network owners unverified. ADR-0001 is Recommended. |
| B-DEC-003 | B-REQ-003 | Zone redundancy, soft delete, versioning and account lock (BLOB-STD-004 to 006, 010). Require vaulted backup where account deletion or ransomware is a threat. Redundancy is not a substitute for a tested restore. Higher protection may cost more. | Recommended; service and data protection owners unverified. |
| B-DEC-004 | B-REQ-004 | Select account, performance and access tier after measuring workload profiles and feature compatibility; cost and latency may conflict. | Recommended; platform and finance owners unverified. |
| B-DEC-005 | B-REQ-005/006 | Establish operational ownership, logging, threat detection, tags, lifecycle and evidence before promotion (BLOB-STD-007, 008, 011); defer unsupported automation to engineering. | Recommended; operations and engineering owners unverified. |

### Choices to make

| Choice | Options and when each fits | Starting point | Can it change later? |
| --- | --- | --- | --- |
| Account type and performance | Standard GPv2 fits most cases. Premium block blob fits high transaction rates, small objects and consistently low latency ([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)). Vaulted backup does not support premium. | Standard GPv2. | No. |
| Redundancy (applies to the whole account) | Zone-redundant storage (ZRS) survives a zone failure. Geo-zone-redundant storage (GZRS) adds a paired region at more cost. Locally redundant storage (LRS) gives less resilience. | ZRS. Use GZRS for a regional recovery need. LRS only under the BLOB-STD-004 exceptions. | Usually, with limits. Rehydrate archived blobs first. After an unplanned failover, conversion to zone redundancy is not supported. Use a manual migration (copy to a new account). |
| Access tier | Hot for frequent access. Cool and cold for less frequent access, with early deletion penalties. Archive is offline, takes hours to retrieve and is not supported on ZRS or GZRS ([access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)). | Gap: choose from a measured access profile. | Yes, and it may cost money. |
| Account isolation | One account per team and environment, or a shared account where teams share a trust boundary, redundancy and protection settings. | One per team and environment (B-DEC-001). | Moving data means a migration (design inference). |
| Namespace | Flat for object storage. Hierarchical is the data lake design, and versioning does not support it. | Flat. | Upgrade is one-way. |
| Authorisation | Entra ID. Shared Key only for a client that cannot use Entra ID, as a time-limited exception. | Entra ID only. | Yes. Inventory key and shared access signature (SAS) clients first. |

Disallowing Shared Key also stops account SAS and service SAS tokens
([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)).
A SAS is a token in a URL that grants access to whoever holds it. Avoid SAS. If
a user delegation SAS (signed with Entra credentials) is needed, limit its scope
and expiry. Require secure transfer, which makes HTTP requests fail. Set the
minimum TLS version to 1.2 explicitly.

Microsoft also recommends point-in-time restore, which restores block blobs to
an earlier state, and immutability policies for critical objects
([service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)).
Neither versioning nor point-in-time restore supports hierarchical namespace
accounts
([data protection overview](https://learn.microsoft.com/en-us/azure/storage/blobs/data-protection-overview)).
The standard does not require point-in-time restore or immutability policies.

The Blob pattern differs from the standard in two places. It leaves versioning
off and does not include Microsoft Defender for Storage. Follow the standard
until the owners resolve this (B-OPEN-006).

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Object storage | B-REQ-001, B-DEC-001 | Candidate for object-oriented consumers; API and SDK compatibility must be tested. |
| File share or block storage | B-REQ-001, B-DEC-001 | Consider when file semantics or attached block storage are needed; outside this platform. |
| Private or controlled public path | B-REQ-002, B-DEC-002 | Private is the GR-001 default where supported; public requires an approved exception, compensating controls, owner and review date. Neither route proves authorisation. |
| Account, redundancy and protection variants | B-REQ-003/004, B-DEC-003/004 | Candidate options only; service, region, account, feature and recovery compatibility require independent verification before support is offered. |

## Security and threat model

Assets include objects, credentials, configuration, keys and telemetry.
Trust boundaries are consumer-to-service, operator-to-management and
platform-to-external dependencies. A formal threat model and risk acceptance
are missing. The security owner is to lead the assessment.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| B-RISK-001: unauthorised object or administrative access | B-REQ-002; GR-001/002 | Disallow Shared Key and anonymous access, turn off public access, separate privileges and review access; security and platform. | Test allowed access, and that anonymous, Shared Key and public-network requests fail; evidence absent. Misconfiguration or compromised identity remains; risk owner and acceptance unverified. |
| B-RISK-002: interception or exposed credentials | B-REQ-002; GR-002 | Require secure transfer and TLS 1.2. Use managed identities. Where a client cannot, keep its credential in a managed secret store with least privilege and rotation. Limit SAS scope and expiry; security and identity. | Verify actual clients and endpoints, and that HTTP requests fail; no test evidence. Unsupported clients and credential leakage remain; acceptance unverified. |
| B-RISK-003: deletion, corruption, ransomware or lost key | B-REQ-003; GR-002 | Soft delete, versioning, delete lock and a copy outside the account (vaulted backup, not operational backup); agree key ownership and independent recovery; platform and data owner. | Restore and key recovery tests absent; recovery failure and data loss remain, including changes since the last recovery point; risk owner and acceptance unverified. |
| B-RISK-004: cross-consumer impact or cost exhaustion | B-REQ-004/005; GR-003 | Agree isolation, monitoring and budgets; platform and finance. | Load, allocation and incident tests absent; shared-resource contention remains; acceptance unverified. |

The pattern records further risks, such as
[data copied to another account](../../patterns/data/blob-standard.md#security-and-threat-model).

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| B-REQ-001–006 | [Private shared object storage with Azure Blob Storage](../../patterns/data/blob-standard.md): guidance only, not deployable. | No module, policy controls or Azure test. Engineering and architecture owners must build and verify them; networking and protection dependencies remain external. |

## Well-Architected Framework and evidence

Platform assessment only, not certification. The Azure Well-Architected
Framework (WAF)
[pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. The
[Blob service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage)
gives Microsoft's recommendations for each pillar. B-SRC-002 supports only the
basic object capability.

The pattern holds
[limits](../../patterns/data/blob-standard.md#limits),
[cost drivers](../../patterns/data/blob-standard.md#well-architected-framework-and-evidence)
and
[availability and recovery behaviour](../../patterns/data/blob-standard.md#availability-and-recovery).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | B-REQ-003, B-DEC-003 | Availability, failure scenarios, region and restore evidence missing; greater protection may cost more. |
| Security | B-REQ-002, B-DEC-002 | Private access and least privilege add dependencies; identity, transport and threat tests missing. |
| Cost Optimization | B-REQ-004, B-DEC-004 | Capacity and transaction profile, budgets and allocation unverified; cheaper options may affect performance. |
| Operational Excellence | B-REQ-005/006, B-DEC-005 | Runbooks, telemetry, escalation and tested changes missing; central ownership adds coordination. |
| Performance Efficiency | B-REQ-004, B-DEC-004 | Client concurrency, throughput, limits and load tests unknown; provisioned capacity and architecture choices affect cost. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

Before onboarding, the platform team creates a diagnostic setting on the blob
service for read, write and delete request logs, with alerts. Azure does not
store resource logs without a diagnostic setting
([monitor Blob Storage](https://learn.microsoft.com/azure/storage/blobs/monitor-blob-storage)).
The pattern lists
[minimum signals to watch](../../patterns/data/blob-standard.md#operating-model-and-consumer-lifecycle).

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review isolation, access, networking and protection inputs; agree contract. | Supply classification, usage profile, identity, region and recovery needs; test client. | Intake and acceptance unverified. |
| Operations | Monitor access, capacity, cost, health and incidents; coordinate restoration and key lifecycle. | Own data, application alerts and recovery validation; enterprise teams support dependencies. | Runbooks, escalation, targets and restore exercises missing. |
| Change and transition | Assess interface, feature, dependency and control compatibility; plan migration, communication and rollback triggers. Before an account failover with vaulted backup, follow the pause and resume sequence in the [support matrix](https://learn.microsoft.com/en-us/azure/backup/blob-backup-support-matrix). | Test application and data transfer; approve cutover. | Baseline and transition plan absent; destructive changes may not be reversible without verified recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry; recommend notice and retirement process. | Risk owner accepts explicitly; consumer plans migration. | No exceptions, approval or schedule evidenced. |
| Offboarding | Revoke access and retire resources only after authorised retention/disposal and dependency review. | Data owner confirms export, retention, deletion and recovery obligations. | Procedure and evidence unverified. |

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| B-REQ-001–006 | [Blob pattern](../../patterns/data/blob-standard.md) is guidance only; no Blob Terraform module. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a composition location, not a verified Blob root; no Blob Terragrunt entrypoint identified. State/backend, provider versions, identity, network, protection and operator inputs unverified. | No deployment or test evidence; engineering owner to coordinate. Cross-domain composition belongs in the reference landing zone; modules remain flat. |

The repository policy inventory was inspected for this design. Its ACR and
VNet controls are scoped to those resources. They do not establish Blob
coverage. No storage-specific controls were found in that inventory. OPA below
means Open Policy Agent.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| B-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): controlled network paths | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | DNS, reachability and exceptions require manual validation; network, security and policy owners. |
| B-REQ-002/003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption and identity | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Secure transfer, TLS minimum, Entra access, encryption and key lifecycle unverified; security and engineering. |
| B-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): cost tags | Storage check not found. | Storage policy and tests not found. | Storage definition and live assignment not evidenced. | Tag support, values and allocation need review; governance and engineering. |

No lifecycle test command, result, revision, Azure assignment or enforcement
evidence is available. Coordinate control implementation with the repository
owner. Manual review is not an implemented control.

## Promotion gates and acceptance

A gate is a review the design passes before its maturity is raised. These
suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Architecture, threat model, security, trade-offs, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, control tests, dependencies and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, client paths and recovery for the intended environment. | Environment owner and operators: unverified; not a prerequisite for general architectural approval. |

## Validation checklist

Design and governance:

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review architecture, boundaries, threat model and residual risk.
- [ ] Verify region, identity, protection and feature compatibility with current primary sources.
- [ ] Verify patterns, implementation and all guardrail lifecycle evidence.
- [ ] Exercise onboarding, operations, change, recovery and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

In each environment, each test passes only if the stated result happens:

- [ ] A client resolves the account name to the private address and reads and writes a blob.
- [ ] Public-network, anonymous, Shared Key and HTTP requests fail.
- [ ] A test blob and a test container are deleted and restored.
- [ ] Deleting a test account that has the lock is refused.
- [ ] Where vaulted backup is used, a restore into a different account returns the data.
- [ ] Read, write and delete logs arrive, and a test alert reaches its responder.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| B-OPEN-001 | B-REQ-001–006 | Confirm programme source, baseline, targets, service contract and accountable owners. | Programme and platform owners | Open; evidence and review date unverified. |
| B-OPEN-002 | B-DEC-002/003/004 | Independently verify region, authentication, backup, account and feature compatibility against current Microsoft Learn; request evidence-verifier review. | Evidence verifier and platform | Open; no verification result. |
| B-OPEN-003 | B-RISK-001–004 | Complete threat model, isolation and recovery tests, and residual-risk acceptance. | Security and data owners | Open; evidence absent. |
| B-OPEN-004 | B-REQ-006 | Build the Blob module, root and guardrail lifecycle coverage through responsible owners. The pattern is guidance only. | Engineering and policy owners | Open; no implementation evidence. |
| B-OPEN-005 | B-REQ-005 | Agree runbooks, service expectations, ownership and diagrams. | Operations and platform | Open; no acceptance or rendered figure. |
| B-OPEN-006 | B-DEC-003/005 | Align the Blob pattern with the standard on versioning (BLOB-STD-010) and Defender for Storage (BLOB-STD-011). Check that versioning, vaulted backup, failover and disallowing cross-tenant object replication (BLOB-STD-009) work together; unverified. | Storage platform, security and data protection owners | Open. |

## Related artefacts and sources

See B-SRC-001–006, the [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md),
the [Blob Storage standard](../../standards/blob-storage.md), the
[Blob pattern](../../patterns/data/blob-standard.md),
[ADR catalogue](../../standards/decisions/README.md) and [data patterns](../../patterns/data/README.md).
No consuming workload composition has been identified.
The [diagram standard](../../diagrams/README.md) governs the placeholder.
This document supplies no diagram of its own.
