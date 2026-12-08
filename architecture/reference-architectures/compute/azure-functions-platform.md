---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Functions platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; integration, security and operations dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-08; repository context only |

## Business need and applicability

The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
identifies Functions for event-driven code and short-lived processes. This
recommends a shared hosting and integration contract, not function,
event schema or application design. Workloads must verify trigger behaviour,
execution duration, dependencies and operating constraints for their chosen
plan; the guide's illustrations are not universal limits. Sponsor, deployed
baseline, target and demand are unknown.

### Platform service contract

| Element | Recommended interface or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams deploy function apps and configure approved triggers and bindings through agreed interfaces. Clients, API versions and eligibility TBD. |
| Variants and prerequisites | Candidate hosting plans and supported runtimes, including container hosting where appropriate, require compatibility checks. Recommended default for new serverless apps: the Flex Consumption plan, as Microsoft recommends (FN-SRC-004). The Consumption plan is legacy. Linux Consumption is excluded: it is retiring on 30 September 2028, and the source's table also describes it as retired. Flex Consumption supports Linux only and has no deployment slots (FN-SRC-004), so Windows or .NET Framework apps need another plan. Also excluded: the .NET in-process model, whose support ended on 10 November 2026 (FN-SRC-005); move such apps to the isolated worker model. Consumers provide event source, runtime, identity, dependency, capacity and recovery needs. No variant is agreed. |
| Expectations | Support hours, availability, latency, throughput, RPO/RTO and execution targets TBD; no SLO agreed. |
| Ownership | Platform recommends hosting, deployment access and platform telemetry. Consumer owns code, trigger semantics, event handling and application recovery; source, storage and provider responsibilities must be agreed. |

## Requirements and traceability

FN-SRC-001: linked guide and authoring request; FN-SRC-002:
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md),
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), read
2026-12-08. FN-SRC-003:
[Functions overview](https://learn.microsoft.com/azure/azure-functions/functions-overview);
FN-SRC-004:
[hosting options](https://learn.microsoft.com/azure/azure-functions/functions-scale).
External sources were opened and checked 2026-12-08. Configuration-specific
product behaviour, plan differences and support remain **unverified**. The
authoring request is not a versioned requirement or approval.

| Requirement and source | Design response | Acceptance and evidence gap |
| --- | --- | --- |
| FN-REQ-001; 001, 003–004: provide a versioned execution and event interface. | FN-DEC-001, contract. | Verify runtimes, triggers, plan, region and limits; platform/consumer owners. |
| FN-REQ-002; 002: protect identities, event paths and data. | FN-DEC-002; GR-001/002. | Test allowed/denied access, encryption and transport; security/network owners. |
| FN-REQ-003; 001: establish recovery and delivery responsibilities. | FN-DEC-003. | Agree RTO/RPO, retry and replay ownership; exercise failure and recovery; operations/consumer owners. |
| FN-REQ-004; 001–002: manage scale, spend and attribution. | FN-DEC-004; GR-003. | Load, concurrency, budget and tag tests missing; platform/FinOps owners. |
| FN-REQ-005; 001: operate deployment and dependency changes. | FN-DEC-003/004. | Version, rollback and monitoring runbooks missing; operations/release owners. |

IDs are local to v0.1; canonical enterprise requirements, repository revision
and machine-readable traceability are unverified. Acceptance is not agreed.

## Platform architecture and decisions

**Diagram placeholders:** context and deployment views showing event sources,
function app and hosting plan, storage, identity, network, monitoring and
external data dependencies, trust boundaries and directional flows; editable
source and render missing. Follow the [diagram standard](../../diagrams/README.md).

Operators and consumers cross the management boundary to configure and deploy
the app. Events cross a source-to-trigger boundary, then execution accesses
external data and secrets over independently controlled paths. Telemetry flows
to an external operations service. Storage and event infrastructure are
dependencies, not assumed to be supplied by this platform. Trigger delivery,
duplicates, ordering, retries, dead-lettering and replay are source- and
configuration-specific; consumer and source owners must verify them.

| Component | Role and dependency |
| --- | --- |
| Function app and hosting plan | Execution interface and capacity, FN-REQ-001/004; runtime, version, scale, duration and networking support unverified. |
| Trigger, binding and storage | Event and state interfaces, FN-REQ-001/003; compatibility, storage ownership and failure semantics TBD. |
| Identity, network and secrets | FN-REQ-002; enterprise owners supply scoped permissions, DNS, network paths and secrets. |
| Telemetry and release | FN-REQ-005; external monitoring, deployment, registry if applicable and rollback dependencies are unverified. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| FN-DEC-001 | Default new serverless apps to Flex Consumption (FN-SRC-004); confirm plan and runtime through trigger and dependency compatibility review, and record why another plan is needed. Flex is Linux only and without deployment slots, so plan release rollback another way. Simpler operations may restrict control. | Recommended; platform owner unconfirmed. |
| FN-DEC-002 | Specify identity and path per trigger and downstream service; controls and plan-dependent connectivity require validation. | Recommended; security/network owners. |
| FN-DEC-003 | Agree retry, idempotency, replay and state recovery with the event and consumer owners; retries may increase downstream load. | Recommended; operations/consumer owners. |
| FN-DEC-004 | Measure scale, cold-start and cost for representative demand; provisioned capacity or different plans can change spend and latency. | Recommended; platform/FinOps owners. |

Landing-zone, governance, identity, DNS, monitoring, event and data services
are externally supplied, not implemented here. No Functions pattern or
component identified in [compute patterns](../../patterns/compute/README.md);
if images are used, assess the buildable, not verified in Azure,
[private ACR pattern](../../patterns/containers/private-acr.md) separately.

## Security and Well-Architected assessment

Threat model and risk acceptance missing. Compromised event or deployment
identity could cause malicious executions (FN-REQ-002/005); identity and
release owners should test scoped access and provenance. Event loss, duplicates
or replay can corrupt state (FN-REQ-003); consumer and event owners should
test failure paths and reconcile data. Secrets or payloads in logs threaten
confidentiality (FN-REQ-002); security and operations owners must review
telemetry and access. Residual risks and accountable approver unverified.

| Pillar | Response and gap |
| --- | --- |
| Reliability | FN-REQ-003: test retries, recovery and dependency failures; targets and evidence missing. |
| Security | FN-REQ-002: restrict access and protect event/data paths; integrations and threat review unverified. |
| Cost Optimization | FN-REQ-004: compare plan and execution costs; demand and budget unknown. |
| Operational Excellence | FN-REQ-005: version runtime and deployment, monitor triggers and failures; runbooks missing. |
| Performance Efficiency | FN-REQ-004: measure startup, concurrency and downstream capacity; plan limits unverified. |

## Operating model, deployment and guardrails

Onboarding: consumer supplies triggers, dependencies and ownership; platform
checks compatibility and permissions. Operations: monitor executions,
backlogs, failures and spend with event-source owners. Change: test runtime,
trigger and binding versions; roll back code and coordinate replay or data
repair where rollback alone is insufficient. Offboarding: stop event delivery,
revoke grants and arrange data retention or disposal. Runbooks, support,
escalation and exception review are unagreed.

No Functions component or runnable root identified; the
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Engineering must determine implementation, state owner,
inputs, versions and tests.

| Guardrail and requirement | Checkov / OPA and tests / Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, FN-REQ-002 | No Functions-specific lifecycle coverage identified. | Check triggers, DNS, egress, access and assignment; policy/network owners. |
| GR-002, FN-REQ-002 | No Functions-specific lifecycle coverage identified. | Verify encryption, TLS and identity for all dependencies; security/policy owners. |
| GR-003, FN-REQ-004 | No Functions-specific lifecycle coverage identified. | Verify tags and cost allocation; governance/policy owners. |

[Control inventory](../../../infra/policy-as-code/README.md) describes
partial ACR coverage, not Functions enforcement. No live assignment or test
result is inferred.

## Promotion gates and open items

Recommended gates: **design**—platform architect checks scope, trace and sources;
**architecture**—architecture, security, engineering and operations review
threats and responsibility split; **deployable**—engineering and operations
verify implementation, controls, tests and runbooks. Environment-specific
deployment verification is separate; all acceptance is missing.

FN-OPEN-001: platform and consumers agree contract, triggers and targets.
FN-OPEN-002: evidence owner verify FN-SRC-003/004 and plan-specific behaviour.
FN-OPEN-003: security/policy owners assess threats and controls.
FN-OPEN-004: engineering/operations provide diagrams, implementation,
recovery and test evidence. All open; review dates unverified. No checks,
cloud deployment or approval recorded.

## Additional sources

- [FN-SRC-004] — [Hosting options](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale)
- [FN-SRC-005] — [.NET isolated worker guide](https://learn.microsoft.com/en-us/azure/azure-functions/dotnet-isolated-process-guide)
  (evidence review 2026-12-08, for the in-process end of support date).
