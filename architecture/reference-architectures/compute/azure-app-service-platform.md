---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure App Service platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; containers, network, security and operations dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-08; repository context only |

## Business need and applicability

The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
routes suitable web applications to App Service, including Web App for
Containers. This design recommends a reusable hosting service for workload
teams, not an application design. Use it when the workload's runtime, network
and operating needs fit; assess [VMs](azure-virtual-machine-platform.md) for
OS control or [AKS](../containers/azure-kubernetes-service-platform.md) for
Kubernetes requirements. Baseline, demand and organisational target are
unknown. Verify region, plan, operating system, image, feature and quota
compatibility before selection.

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams request an app and deploy code or an image through agreed management and deployment interfaces; client and API versions, tenancy and eligibility are unverified. |
| Variants and prerequisites | Code-based web app and custom-container web app are candidates, not supported commitments. Consumer supplies runtime or image, ownership, traffic, data, dependencies and recovery needs; platform checks plan and region compatibility. Docker Compose multi-container apps are excluded; the feature retires on 31 March 2027 (AS-SRC-004). |
| Expectations | Availability, support hours, deployment time, RPO, RTO, capacity and cost targets TBD; no SLO agreed. |
| Responsibility | Platform recommends plan, common access and monitoring configuration; consumer owns code or image, application configuration and recovery validation. Provider/platform OS, runtime, patching and container maintenance boundaries need confirmation per variant. |

## Requirements and traceability

Sources: AS-SRC-001 is the linked compute guide and the authoring request;
AS-SRC-002 comprises [GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). Repository
sources read 2026-12-08. AS-SRC-003 is the primary
[App Service overview](https://learn.microsoft.com/azure/app-service/overview);
AS-SRC-004 is the primary
[custom container guidance](https://learn.microsoft.com/azure/app-service/configure-custom-container).
AS-SRC-005 is the primary
[hosting plans overview](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans).
External sources were opened and checked 2026-12-08. Configuration-specific
product behaviour and availability remain **unverified**, including guide
comparisons. The authoring request is not a versioned requirements record.

| ID and source | Requirement and design response | Acceptance and evidence gap |
| --- | --- | --- |
| AS-REQ-001; 001, 003–004 | Offer code and custom-container hosting with an explicit contract; AS-DEC-001. | Confirm API, runtime, image and plan compatibility; platform owner. |
| AS-REQ-002; 002 | Control paths, identities, data and transport; AS-DEC-002, GR-001/002. | Flow, TLS, encryption, authorised and denied access tests missing; security/network owners. |
| AS-REQ-003; 001 | Define availability, deployment and recovery; AS-DEC-003. | Agree SLO/RTO/RPO, perform failure and restore tests; operations/consumer owners. |
| AS-REQ-004; 001–002 | Manage capacity, cost and allocation; AS-DEC-004, GR-003. | Plan-level load tests, budget and effective tag reconciliation missing; platform/FinOps owners. |
| AS-REQ-005; 001 | Operate releases and external dependencies; AS-DEC-003/004. | Onboarding, observability and rollback runbooks and exercises missing; operations/release owners. |

Requirement and decision IDs are local to this v0.1 design; repository revision,
enterprise source of truth and machine-readable traceability are unverified.
Criteria and decision authority need owner agreement.

## Platform architecture and decisions

**Diagram placeholders:** context and deployment views showing consumers,
plans, apps, container registry, identity, network, telemetry and data services,
directional flows and recommended versus external boundaries. Editable source and
render missing; [diagram standard](../../diagrams/README.md).

Consumers submit code or a container reference to the management/deployment
interface. A recommended app runs in a plan; apps in the same plan share its
instances (AS-SRC-005) and therefore require noisy-neighbour and cost
assessment. A
container variant needs a separately governed image registry and pull path;
validate image authentication, network reachability, startup, port and image
update behaviour rather than assume support. Clients cross ingress; app
outbound traffic crosses a separate network boundary to external services.
Telemetry and secrets cross separately owned management boundaries.

Two prerequisites apply to pulls from Azure Container Registry (AS-SRC-004).
The registry must allow ARM audience tokens, or image pulls fail; check this
before applying the registry hardening discussed in the
[ACR platform](../containers/azure-container-registry-platform.md). A
network-protected registry also needs the pull routed through the virtual
network with the `vnetImagePullEnabled` site setting.

| Component | Role and dependency |
| --- | --- |
| App and plan | Hosting and shared capacity, AS-REQ-001/004; plan tier, OS and runtime/version matrix unverified. |
| Registry and release | Container image supply, AS-REQ-005; [ACR platform](../containers/azure-container-registry-platform.md) is a design; pull permissions and network path require tests. |
| Identity, network and secrets | AS-REQ-002; enterprise owners supply access, DNS, approved ingress/egress and secret lifecycle; feature support per plan unverified. |
| Telemetry and recovery | AS-REQ-003/005; operators supply alert routing and protection; consumer validates app and data restoration. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| AS-DEC-001 | Assess code and custom-container variants against a bounded plan catalogue; container portability adds image maintenance and registry dependencies. | Recommended; platform owner unconfirmed. |
| AS-DEC-002 | Segregate access and document ingress, egress and identities; private connectivity and public-access controls must be verified for each path and tier. | Recommended; network/security owners. |
| AS-DEC-003 | Assess staged deployment and rollback against the chosen plan and protect external state separately; slots and recovery are not assumed available. | Recommended; operations/consumer owners. |
| AS-DEC-004 | Size and allocate shared plans against measured demand; isolation can cost more but reduces contention. | Recommended; platform/FinOps owners. |

Landing-zone placement, identity, network, governance, telemetry and recovery
are external dependencies. Ownership, supported versions and integration
evidence are unagreed. Existing baseline and implemented topology are unknown.
No App Service pattern or golden component was identified in the
[compute patterns](../../patterns/compute/README.md); the
[private ACR pattern](../../patterns/containers/private-acr.md) is buildable,
not verified in Azure, and applies only if that registry is selected.

## Security and Well-Architected assessment

No threat model or risk acceptance exists for this recommendation. Image or deployment
substitution threatens application integrity (AS-REQ-002/005): release and
security owners should validate provenance, access and rollback. Misconfigured
ingress or compromised credentials threaten data (AS-REQ-002): network and
identity owners should test approved and denied paths, TLS and credential
lifecycle. Shared-plan exhaustion threatens availability (AS-REQ-003/004):
platform owner should test isolation and alerting. Residual risk and acceptance
authority are unverified.

| Pillar | Response, trade-off and evidence gap |
| --- | --- |
| Reliability | AS-REQ-003: assess plan redundancy and restore; topology and failure tests unverified. |
| Security | AS-REQ-002/005: least privilege and controlled paths; feature support and threat review missing. |
| Cost Optimization | AS-REQ-004: shared plans improve utilisation but complicate attribution; test actual costs. |
| Operational Excellence | AS-REQ-005: version releases and monitor dependencies; runbooks and patch hand-offs missing. |
| Performance Efficiency | AS-REQ-004: measure plan contention and scale under representative load; limits and quotas unverified. |

## Operating model, deployment and guardrails

Onboarding: platform validates prerequisites and access; consumer supplies
runtime/image and traffic needs. Operations: platform monitors plan health,
capacity and incidents; consumer monitors app behaviour and validates data
recovery. Change: test compatibility, slot or other rollout support and
rollback; maintain a separate data recovery plan. Offboarding: revoke access,
retain or dispose of data and images under agreed authority. Owners, runbooks,
retention, migration, escalation and exception expiry are unverified.

No App Service component or runnable root was identified; the
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is a scaffold, not deployment evidence. Engineering must identify component,
version, state owner, inputs and tests.

| Guardrail and requirement | Checkov / OPA and tests / Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, AS-REQ-002 | No App Service-specific lifecycle coverage identified. | Flow, DNS, private support and assignment tests missing; policy/network owners. |
| GR-002, AS-REQ-002 | No App Service-specific lifecycle coverage identified. | Verify encryption, TLS and identity across paths; security/policy owners. |
| GR-003, AS-REQ-004 | No App Service-specific lifecycle coverage identified. | Verify effective tags and attribution; governance/policy owners. |

The [control inventory](../../../infra/policy-as-code/README.md) describes
partial ACR controls, not evidence for App Service. File existence does not
establish scope, test results or live assignment.

## Promotion gates and open items

Recommended gates, not agreed: **design**—platform architect checks sources,
contract and traceability; **architecture**—architecture, security,
engineering and operations separately review design, threat model and risks;
**deployable**—engineering and operations verify component, controls,
runbooks and tests. Environment deployment and live verification are separate.
All acceptances are missing.

AS-OPEN-001: platform owner confirm variants, SLOs and contract.
AS-OPEN-002: evidence owner verify AS-SRC-003/004, plan and region details.
AS-OPEN-003: security/network and policy owners assess threats and control
coverage. AS-OPEN-004: engineering/operations provide implementation,
diagrams, recovery and test evidence. All open; dates and reviewers unverified.
No checks, deployment or approval are recorded in this design.

## Additional sources

- [AS-SRC-004] — [Configure a custom container](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container)
