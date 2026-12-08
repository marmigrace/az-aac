---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Container Instances technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Containers; networking, identity, security and management dependencies |
| Owner | Container platform owner recommended; accountable owner unverified |
| Last reviewed | 2026-12-08; repository context and authoring source check, not an independent evidence review |

## Business need and platform outcome

The [programme](../../../TODO.md) and task request (ACI-SRC-001) call for a reusable container execution platform, not a workload architecture. The recommended outcome is a controlled interface for short-lived or other suitable container execution without operating VMs. The [Azure Container Instances overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview) describes managed Linux and Windows container execution without VM administration or a higher-level service (ACI-SRC-003). Sponsor, baseline, targets and success measures are unverified.

## Applicability and boundaries

Consider ACI when consumers need individual container execution and can accommodate its actual networking, lifecycle, scale and operational limits. Verify fit rather than assume it provides a scheduler, service platform, persistent storage, stable endpoints or orchestration equivalent to AKS or Container Apps. Builds, application logic, data stores, workload availability and workload-specific security remain external.

Assume an authorised landing zone, identity, DNS, image registry, monitoring and support can be supplied. Verify Linux/Windows image compatibility and licensing, region, quotas, container group capacity, networking and service dependencies before onboarding. Public/private exposure, subnet integration, DNS, address lifecycle, registry pull and runtime administration support are not established here; confirm for each candidate variant. Baseline and implemented target are unknown.

Known limits from the overview (ACI-SRC-003):

- A container group deployed into a virtual network must use a NAT gateway for outbound connectivity; this is the only supported configuration. A design that forces egress through a firewall with a user-defined route therefore does not fit (inference from that statement). Agree this before selecting a network-integrated group.
- Multiple containers per group and volume mounting are currently restricted to Linux containers.
- Credentials passed through the command line are stored as plain text in the service back end. Recommended: do not pass secrets that way.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised teams request container groups and supply approved configuration; operators use a versioned management/deployment interface. Client and API versions, tenancy and eligibility TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Candidate Linux or Windows execution, isolated or shared groups and public or network-integrated paths, subject to verified service support. No variant is currently supported by contract. Supply image, registry access, capacity, flow and data requirements. | Platform, network, release and consumer owners; compatibility matrix missing. |
| Service expectations | Availability, support hours, provisioning, restart, RTO/RPO, retention and capacity targets TBD; no SLO committed. | Accountable owner and agreement unverified. |
| Ownership | Platform recommends provisioning and common access controls; consumers own image, configuration, workload data and recovery acceptance; enterprise owners provide dependencies. Runtime access and escalation boundary require agreement. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

These are design needs derived from the request and guardrails, not separately approved targets. Bare numbers in later tables denote ACI-REQ identifiers.

| Source ID | Source and verification |
| --- | --- |
| ACI-SRC-001 | [Programme](../../../TODO.md), agreed 2026-12-08, and task request; no approval of this design. |
| ACI-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), read 2026-12-08. GR-001 applies to workload and shared network paths even though not listed for containers. |
| ACI-SRC-003 | [ACI overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview), opened and checked 2026-12-08 for managed Linux/Windows container execution without VM administration or a higher-level service. An evidence review the same day added the outbound, Linux-only and credential limits. |
| ACI-SRC-004 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md), Recommended 2026-12-07; [container patterns](../../patterns/containers/README.md) and [landing zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md), read 2026-12-08. |

| Requirement | Source and acceptance | Response / pattern | Validation and owner |
| --- | --- | --- | --- |
| ACI-REQ-001 | Offer controlled container execution and consumer interface, SRC-001/003; versions and eligibility TBD. | ACI-DEC-001; runtime pattern gap. | Verify OS, group and deployment compatibility; platform owner. |
| ACI-REQ-002 | Restrict network paths and protect identity and data, SRC-002; flows, access and exceptions TBD. | ACI-DEC-002; GR-001/002; network pattern may contribute. | Positive and negative network, identity, encryption and admin tests; security/network owners. |
| ACI-REQ-003 | Operate and recover execution, SRC-001; availability, RTO, RPO and retention TBD. | ACI-DEC-003; recovery and runtime pattern gaps. | Restart, dependency and data restore exercises; operations/consumer owners. |
| ACI-REQ-004 | Manage capacity, performance and cost allocation, SRC-001/002; quotas, budget and tag values TBD. | ACI-DEC-004; GR-003. | Load, limit, tagging and billing tests; platform/FinOps owners. |
| ACI-REQ-005 | Control image supply and lifecycle, SRC-001/004; provenance and release criteria TBD. | ACI-DEC-005; [private ACR pattern](../../patterns/containers/private-acr.md) buildable. | Validate pull identity, path, digest and provenance; release/platform owners. |

| Record | Version, provenance and source of truth | Trace and action |
| --- | --- | --- |
| ACI-REQ-001–005 and ACI-DEC-001–005 | This design v0.1; enterprise requirements, decision authority and approval record unverified. | Platform owner to agree criteria and review choices. |
| ADRs and patterns | ACI-SRC-004, repository working-tree revision unrecorded; both ADRs Recommended. | 002, 005; verify applicability, versions and dependencies. |
| Controls and evidence | ACI-SRC-002; [control inventory](../../../infra/policy-as-code/README.md); tested revision unrecorded. | 002, 004–005; security and engineering to establish scoped coverage and evidence. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. Repository owner to confirm provenance and tested revision; file existence is not deployment evidence.

## Platform architecture

### Topology and flows

**Diagram placeholders:** context/logical view and, after networking selection, deployment/network view for platform architects. Show consumers, management and runtime boundaries, container groups, registry, identity, network, telemetry and external data services; include unknown region and directional flows, ownership and recommended versus external elements. Editable source and rendered figures are missing; follow the [diagram standard](../../diagrams/README.md).

Recommended flows, not deployment evidence:

1. A consumer requests execution with an approved image and configuration; authorised operator or deployment identity crosses the Azure management-plane boundary. Protect configuration, state and permissions.
2. The container execution service retrieves an image from an external registry using a supported identity and network path. Registry and runtime owners must validate DNS, reachability and pull authorisation; the management path is not automatically the image data path.
3. Container groups exchange traffic with clients and external data/services only through agreed ingress and egress boundaries. Validate network mode, group communication, DNS and address lifecycle for the chosen variant; do not infer private access or fixed addresses.
4. Runtime and platform telemetry goes to external monitoring; application data, if any, crosses a separate storage boundary. Operators need supported logs, diagnostics and incident access without assuming host or interactive shell access is always available.

All elements are recommended or externally supplied. Regional placement, runtime isolation, endpoints, service-specific private connectivity and control/data paths remain unverified.

### Components, standards and interfaces

| Building block | Role and requirements | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| ACI and container groups | Managed container execution; 001, 003–004 | Management configuration, OS and resources; current versions, limits and group behaviour to verify. | Platform owner; overview SRC-003 only. |
| Registry and release | Approved image supply; 005 | External registry and release process; verify identity, digest reference support and pull path. | Registry/release owners; [ACR platform](azure-container-registry-platform.md) design. |
| Identity and network | Management, image and workload trust paths; 002 | Enterprise access, DNS, routes and connectivity; verify actual runtime integrations. | Identity/network owners; assignments and modes unknown. |
| Data and secrets | External data and sensitive configuration; 002–003 | Approved stores, encrypted transport and recovery; service integration and lifecycle unverified. | Consumer/security/data owners. |
| Telemetry and governance | Incident and cost handling; 003–004 | Collection, retention, alert routing, tag catalogue and policy scopes externally supplied. | Operations/governance owners; evidence missing. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies scope and shared services; platform checks region, quotas and placement. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) scaffold only. |
| Identity | Identity owner provides scoped deployment and pull identities; consumer requests workload access. | Managed identity and registry integration for each configuration unverified. |
| Networking | Network owner supplies flow matrix, DNS, egress and segmentation; consumer specifies traffic. | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; ACI network mode limitations and private pull path unverified. |
| Governance | Governance owner agrees tags, policy scopes and exceptions; engineering implements controls. | GR-001–003; live assignments unknown. |
| Monitoring and recovery | Operations routes platform alerts; consumer owns application telemetry and validates data recovery. | Runtime diagnostics, retention and restore runbooks unverified. |

## Technical design and decisions

All local decisions are recommendations; decision authority and acceptance are unverified. Product-specific behaviours and limits beyond SRC-003 require current primary-source verification.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| ACI-DEC-001 | 001, 003 | Offer a constrained container group interface where simple execution fits; avoids VM management but does not promise a higher-level orchestrator. | Recommended; platform owner. |
| ACI-DEC-002 | 002 | Document and restrict management, ingress, egress, image and data paths under GR-001/002; assess ADR-0001 only where service supports the design. | Recommended; security/network owners. |
| ACI-DEC-003 | 003 | Agree restart, monitoring, recovery and data ownership before onboarding; application recovery remains a consumer responsibility. | Recommended; operations/consumer owners. |
| ACI-DEC-004 | 004 | Set catalogue limits only after regional, quota and representative testing; tag supported resources under GR-003. | Recommended; platform/FinOps owners. |
| ACI-DEC-005 | 005 | Assess ADR-0002's recommended recorded digest and provenance process with an external registry; verify runtime and private pull compatibility. | Recommended; release/platform owners. |

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| Linux or Windows containers | 001, 004–005; candidates where image, licence and regional support fit. | Limits, features and networking may differ; verify each combination, no variant approved. |
| Public or network-integrated group | 002–003; assess reachability and exposure needs. | A network-integrated group needs a NAT gateway for outbound traffic. Service support, egress, address and DNS constraints must be checked; public exposure requires documented justification and any required exception. Neither selected. |
| [AKS](azure-kubernetes-service-platform.md) | 001, 003–004; evaluate when Kubernetes-facing orchestration or controls are required. | Different API, operations and responsibility model; no equivalence or selection implied. |
| [Container Apps](azure-container-apps-platform.md) | 001, 003–004; evaluate when a managed application platform is required. | Different ingress, scaling and environment contract; verify fit independently, no equivalence implied. |

## Security and threat model

Assets include images, registry permissions, deployment configuration and state, runtime identities, secrets, data and logs. Trust boundaries and flows are above. No threat model or risk acceptance was identified; security owner to assess.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests and residual risk |
| --- | --- | --- | --- |
| ACI-TH-001: unauthorised management or runtime access | 001–002; GR-002 | Separate deployment, pull and workload access; minimise privilege and verify supported operational access; identity/security owners. | Negative access and audit tests missing; privilege misuse remains unaccepted. |
| ACI-TH-002: unexpected ingress, egress or lateral access | 002; GR-001 | Review exposure, DNS, group boundaries and allowed paths; network owner. | Reachability and denial tests missing; shared network risk unaccepted. |
| ACI-TH-003: malicious or substituted image | 005; GR-002, ADR-0002 Recommended | Verify provenance, digest and pull permissions; release/security owners. | Runtime digest and integration tests missing; digest alone does not establish safety. |
| ACI-TH-004: secret disclosure or data loss | 002–003; GR-002 | Protect configuration, logs and data paths; define external persistence and restore. | Secret, encryption and recovery tests missing; residual risk owner and acceptance unknown. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| 001–004 | [Container patterns](../../patterns/containers/README.md): no ACI runtime pattern. | No golden runtime component or supported variants; engineering owner to recommend. |
| 005 | [Private ACR](../../patterns/containers/private-acr.md) v0.5, buildable, not verified in Azure. | External registry component only; Premium, private endpoint/DNS and pull identity dependencies; ACI compatibility and digest support unverified. |
| 002 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable, not verified in Azure. | Potential network dependency only; does not establish ACI subnet, NAT gateway, routing, DNS or registry connectivity. |

## Well-Architected Framework and evidence

Platform lens, not certification. [Microsoft WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars) are a reference, opened and checked 2026-12-08.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 003; DEC-003 | Restart, dependency failures and state recovery need explicit design; no recovery targets or exercises. |
| Security | 002, 005; DEC-002/005 | Tight paths and limited privileges add integration effort; image, network and admin controls need threat review. |
| Cost Optimization | 004; DEC-004 | Capacity and execution duration affect costs; prices, licence, utilisation and attribution are unverified. |
| Operational Excellence | 003, 005; DEC-003/005 | Simpler VM operations do not remove image, logs, incident and change duties; diagnostic access and runbooks missing. |
| Performance Efficiency | 001, 004; DEC-001/004 | Resource and regional limits, provisioning latency and demand need representative tests; no scale guarantee. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Check OS, region, quota, network mode, image access, licence and approved inputs. | Supply image provenance, capacity, flows, data and operational contacts; validate compatibility. | Agreement and support matrix missing. |
| Operations | Monitor provisioning, execution and shared dependencies; define incident access, escalation and cost review. | Diagnose application, maintain image and data, validate recovery; registry/network owners support dependencies. | Logs, supported diagnostics, retention and runbooks TBD. |
| Change and transition | Version deployment inputs and images; assess API, OS, identity, DNS and consumer impact; stage rollout and define rollback triggers. | Test image and application compatibility; approve migration and data recovery. | Rollback may not reverse external data changes; define restore before rollout. |
| Exceptions and deprecation | Record scope, risk, compensation, approver, review/expiry and notices. | Risk owner accepts any exception and plans migration. | No exception, schedule or approval evidenced. |
| Offboarding | Revoke grants and retire groups after authorisation; coordinate state, log and secret retention. | Confirm data export, disposal and closure. | Evidence and runbook missing. |

## Deployment and guardrails

No ACI pattern, module, Terraform root or Terragrunt unit was identified. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. Cross-domain composition belongs there; modules are not roots. Engineering must establish versions, protected state/backend ownership and dependencies before implementation.

| Requirements | Pattern / component and entrypoint | Inputs and evidence |
| --- | --- | --- |
| 001–004 | No ACI component or runnable root identified. | OS, region, image, capacity, network and identities TBD; no tested revision or Azure evidence; engineering owner. |
| 005 | [ACR module and single-service root](../../../infra/terraform/examples/container-registry/README.md); [Terragrunt unit](../../../infra/terragrunt/examples/container-registry/terragrunt.hcl). | Registry only, not ACI; root defaults to local state, unit expects existing protected backend. ACR pattern documents Terraform/provider versions and external network, DNS and identity inputs. Backend, Azure and runtime pull unverified. |

| Requirements / guardrail | Checkov | OPA and tests | Azure Policy | Coverage and action |
| --- | --- | --- | --- | --- |
| 002 / GR-001 network boundaries | [ACR public-access check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); assignment unverified. | Partial ACR setting, not ACI paths, DNS or network isolation; network/policy owners. |
| 002, 005 / GR-002 encryption, TLS and identity | [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); assignment unverified. | Admin setting is not complete encryption, TLS or identity control; ACI coverage missing; security/policy owners. |
| 004 / GR-003 tags | [ACR check](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), registry only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_003.rego), [test](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json); assignment unverified. | Partial tag-key coverage, not ACI resources or approved values; policy owner. |

See [ACR control inventory](../../../infra/policy-as-code/ACR.md) for scope and known issues. File existence does not prove equivalence, test success or enforcement. No tests were run for this design; command, result, revision, date and live assignment evidence are missing. Route implementation gaps to Terraform/policy owners via repository owner.

## Promotion gates and acceptance

Recommended only; repository owner must agree decision rights and evidence.

| Gate | Required evidence / accountable reviewers |
| --- | --- |
| Design review | Platform owner reviews scope, requirements, contract, sources and gaps; acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations separately review threat model, trade-offs and handoffs; all approvals missing. |
| Deployable | Engineering, security and operations verify implementation, prerequisites, control coverage, tests and runbooks; evidence missing. |
| Environment verification | Separately authorised operators verify region, quota, OS, pull path, runtime access, policy and recovery for the intended environment; no Azure operation authorised or performed. |

Architecture approval is not deployability, deployment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, acceptance criteria, traceability and service contract.
- [ ] Verify primary sources, region, OS, quotas, network modes and operational limitations.
- [ ] Review threat model, integration flows, guardrails and all WAF trade-offs.
- [ ] Verify patterns, entrypoints, controls, test revision and live assignments separately.
- [ ] Agree operations, recovery, consumer lifecycle and separate promotion approvals.

## Open items

| Item | Related IDs | Gap / action | Owner | Status |
| --- | --- | --- | --- | --- |
| ACI-OPEN-001 | 001, 004 | Confirm consumers, OS, region, quota, licence, capacity and supported variants against current Microsoft sources. | Platform owner | Open |
| ACI-OPEN-002 | 002, 005 | Verify network mode, DNS, address, egress, registry pull, digest and identity compatibility; test paths. | Network/release owner | Open |
| ACI-OPEN-003 | 002–003 | Verify supported diagnostics and operational access; complete threat model, data recovery and runbooks. | Security/operations owner | Open |
| ACI-OPEN-004 | 001–005 | Establish runtime pattern, controls, tested revision, policy scope and separate approvals. | Engineering/policy/repository owner | Open |
| ACI-OPEN-005 | 001–005 | Primary sources opened and checked 2026-12-08; verify product behaviour, limits and WAF evidence for the intended context. | Evidence verifier / repository owner | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md); [AKS](azure-kubernetes-service-platform.md), [Container Apps](azure-container-apps-platform.md) and [ACR](azure-container-registry-platform.md) designs.
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md) Recommended; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- [Microsoft ACI overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview), opened and checked 2026-12-08; [ACR service guide](../../service-guides/containers/azure-container-registry.md) design. No ACI service guide, deployment evidence or workload composition identified.
