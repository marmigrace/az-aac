---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Batch platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; exception candidate, not deployable |
| Version | 0.1 |
| Domain | Compute; data, networking and operations dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-08; repository context only |

## Business need and applicability

The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
identifies Azure Batch as an architecture-review candidate for batch or
high-performance computing. This design recommends a reusable job execution
platform, not a workload scheduler design or an approved exception. Validate
job, parallelism, data, image, licence and network requirements against
current service capabilities before selection. Baseline, target, region and
demand are unknown.

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams submit and monitor jobs and tasks through agreed APIs or tooling; interface versions, tenancy and eligibility TBD. |
| Variants and prerequisites | Assess pool, node image, size, allocation, scaling and data-staging choices against quota, region and service support. Consumer provides task package, data access, dependencies, security classification and workload recovery needs. No variant agreed. Excluded (BT-SRC-004): Azure Disk Encryption for pools, which retires on 15 September 2028, and classic node communication, whose 31 March 2026 retirement date has passed. |
| Expectations | Queue time, throughput, availability, support, retention, RPO/RTO and budget TBD; no SLO agreed. |
| Ownership | Platform recommends account, pool and access governance; consumers own jobs, task logic and result verification; data and network owners provide dependencies. Node patching, provider boundary and incident hand-offs require agreement. |

## Requirements and traceability

BT-SRC-001: linked compute guide and authoring request; BT-SRC-002:
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), read
2026-12-08. BT-SRC-003:
[Azure Batch overview](https://learn.microsoft.com/azure/batch/batch-technical-overview);
BT-SRC-004:
[Batch security best practices](https://learn.microsoft.com/azure/batch/security-best-practices).
External sources were opened and checked 2026-12-08. Configuration-specific
product claims, service limits and availability remain **unverified**. The
authoring request is not an approved versioned requirement.

| Requirement and source | Response | Acceptance and evidence gap |
| --- | --- | --- |
| BT-REQ-001; 001, 003: expose a managed job execution interface. | BT-DEC-001; contract, pools and jobs. | Test task submission, node/image compatibility and quotas; platform/consumer owners. |
| BT-REQ-002; 002: protect job, data, identities and paths. | BT-DEC-002; GR-001/002. | Test allowed/denied access, encryption and transport; security/network owners. |
| BT-REQ-003; 001: recover jobs and data. | BT-DEC-003. | Agree retry, checkpoint, RTO/RPO and recovery tests; operations/consumer owners. |
| BT-REQ-004; 001–002: manage throughput, capacity and cost attribution. | BT-DEC-004; GR-003. | Representative load, quota, budget and effective tag tests missing; platform/FinOps owners. |
| BT-REQ-005; 001: operate job lifecycle and change. | BT-DEC-003/004. | Monitoring, image maintenance, rollback and offboarding evidence missing; operations owner. |

IDs are local to v0.1; canonical requirements, decision authority, repository
revision and shared machine-readable traceability are unverified.

## Platform architecture and decisions

**Diagram placeholders:** context and deployment views of job submitter,
Batch account, pools/nodes, input/output storage, identity, network, telemetry
and external services; show directional flows, trust and ownership boundaries
and recommended versus external elements. Editable source and render missing;
follow [diagram standard](../../diagrams/README.md).

Consumers submit jobs through a management boundary. Recommended pools provide
compute nodes for tasks, which retrieve packages and input data and write
results to external stores. Separate identities and network paths protect
submission, node provisioning, data staging and output. Logs and metrics
cross to external monitoring. Job scheduling, node connectivity, data
movement and retry semantics must be checked for the chosen configuration;
none is evidence of a deployed platform.

**Batch is public by default** (BT-SRC-004). A Batch account has a publicly
accessible endpoint, and pool nodes are assigned public IP addresses. Private
endpoint use needs the account configured appropriately when it is created, with
public network access disabled. Recommended for BT-DEC-002: disable public
network access at account creation, use pools without public IP addresses and
design an explicit outbound path for those nodes.

| Component | Role and dependency |
| --- | --- |
| Account, jobs and tasks | Submission and execution control, BT-REQ-001/005; interface version and tenancy unverified. |
| Pools and nodes | Compute capacity, BT-REQ-001/004; image, size, quota, lifecycle and scaling support unverified. |
| Data and packages | External inputs, outputs and executable supply, BT-REQ-002/003; storage and provenance owners must validate access and recovery. |
| Identity, network and monitoring | BT-REQ-002/005; enterprise supplies scoped access, DNS, paths, alerts and incident routing. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| BT-DEC-001 | Constrain pool and image variants after workload review; a smaller catalogue simplifies support but limits specialised workloads. | Recommended; platform owner unconfirmed. |
| BT-DEC-002 | Separate submission, node and data permissions; validate each path and secret lifecycle. | Recommended; security/network owners. |
| BT-DEC-003 | Agree task retry, checkpoint and output recovery with consumers; retries can repeat side effects and incur cost. | Recommended; operations/consumer owners. |
| BT-DEC-004 | Test pool capacity, queue time and cost under representative load; capacity headroom costs more. | Recommended; platform/FinOps owners. |

Landing zone, governance, identity, data, network and telemetry are external
dependencies with unagreed owners. No Batch pattern or component identified in
[compute patterns](../../patterns/compute/README.md).

## Security and Well-Architected assessment

Threat model and risk acceptance missing. Untrusted task packages can compromise
nodes and data (BT-REQ-002): release and security owners should validate
provenance and least privilege. Excessive job submission can exhaust capacity
and cost (BT-REQ-004): platform owner should test quotas, alerts and access.
Node or data-store failure can lose results (BT-REQ-003): consumer and
operations owners should exercise checkpoint, retry and restore. Residual risk
and accountable approver unverified.

| Pillar | Response and gap |
| --- | --- |
| Reliability | BT-REQ-003: exercise node, task and data failures; recovery objectives missing. |
| Security | BT-REQ-002: separate identities and data paths; threat review and controls missing. |
| Cost Optimization | BT-REQ-004: assess pool utilisation and idle capacity; pricing and demand unverified. |
| Operational Excellence | BT-REQ-005: monitor job failures and image lifecycle; runbooks and ownership missing. |
| Performance Efficiency | BT-REQ-004: test concurrency, node capacity and data staging bottlenecks; limits unverified. |

## Operating model, deployment and guardrails

Onboarding: consumer supplies packages, licence, data and throughput needs;
platform checks pool support, quota and grants. Operations: monitor job
failures, node health, spend and dependencies. Change: assess image and API
compatibility, drain or coordinate jobs, validate rollback and recover outputs
separately. Offboarding: stop jobs, revoke access and dispose or retain
packages and results under agreed authority. Runbooks, support, review dates
and retention unagreed.

No Batch component or runnable root identified; the
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Engineering must identify implementation, versions,
inputs, state ownership and tests.

| Guardrail and requirement | Checkov / OPA and tests / Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, BT-REQ-002 | No Batch-specific lifecycle coverage identified. | Validate node, control and data flows, DNS and assignment; policy/network owners. |
| GR-002, BT-REQ-002 | No Batch-specific lifecycle coverage identified. | Verify encryption, transport and credentials; security/policy owners. |
| GR-003, BT-REQ-004 | No Batch-specific lifecycle coverage identified. | Verify taggable resources and cost attribution; governance/policy owners. |

[Control inventory](../../../infra/policy-as-code/README.md) records partial
ACR controls, not Batch enforcement. No live assignment or test is inferred.

## Promotion gates and open items

Recommended gates: **design**—platform architect checks sources and contract;
**architecture**—architecture, security, engineering and operations review
design, threats and exception; **deployable**—engineering and operations
verify implementation, controls, tests and runbooks. Environment-specific
deployment verification is separate. All acceptance is missing.

BT-OPEN-001: architecture owner assess exception and consumer contract.
BT-OPEN-002: evidence owner verify BT-SRC-003/004 and selected variants.
BT-OPEN-003: security/policy owners assess threats and control coverage.
BT-OPEN-004: engineering/operations provide implementation, diagrams, job
recovery and test evidence. All open; review dates unverified. No checks,
cloud deployment or approval recorded.

## Additional sources

- [BT-SRC-004] — [Batch security best practices](https://learn.microsoft.com/en-us/azure/batch/security-best-practices)
