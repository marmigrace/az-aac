---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Container Apps technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not verified end-to-end |
| Version | 0.1 |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml); networking, identity, security and governance dependencies |
| Owner | Platform owner unverified |
| Last reviewed | 2026-12-08; repository context and authoring source check |

## Business need and platform outcome

The programme request asks for a reusable Azure Container Apps platform
architecture (SRC-001). The recommended outcome is a managed serverless container
service with a clear consumer and operating contract. This is not a workload,
application or data design. Business sponsor, current baseline, future
deployment and success measures are unverified.

## Applicability and boundaries

Consider this platform for consumers seeking managed serverless containers;
evaluate [AKS](azure-kubernetes-service-platform.md) when a Kubernetes-facing
platform contract or specific controls are needed. Neither is approved.
Ingress and scaling are platform capabilities to assess, not a workload's
chosen traffic or scale design. Builds, application logic, data stores and
consumer-specific service levels remain external.

Assume landing-zone placement, identity, network, DNS, registry, telemetry and
support can be supplied by enterprise owners. Validate each assumption before
onboarding. Region, service variant, traffic, classification, quota and
compliance requirements are unknown; this is a recommended direction, not an
observed or implemented target.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Authorised teams submit container app configuration through agreed management interfaces; clients use separately approved ingress paths. Interface versions, eligibility and tenancy TBD. | Platform, identity and consumer owners; agreement missing. |
| Variants and prerequisites | Assess environment, ingress and scaling choices for intended consumers; verify available variants and constraints, identity, registry, connectivity, quota and region. No variant is yet supported by contract. | Platform and dependency owners; configuration and compatibility unverified. |
| Service expectations | Availability, support hours, response times, SLO, RTO, RPO, capacity and retention are TBD; no commitment. | Accountable owner and agreement unverified. |
| Ownership | Platform recommends to operate the shared service, access and integrations; consumers own images, app configuration and workload recovery; enterprise teams own shared dependencies. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

Requirements are design responses to the task and existing repository
guardrails, not separately approved organisational targets. The request is
not a versioned requirements record.
In tables below, bare three-digit numbers denote ACA-REQ identifiers.

| Source ID | Source and status |
| --- | --- |
| SRC-001 | Programme task, 2026-12-08: two platform designs, contracts, traceability, threats, operations and evidence gaps; no approval of this design stated. |
| SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): repository requirements, subject to actual resource and path applicability. |
| SRC-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md), both Recommended, dated 2026-12-07. |
| SRC-004 | [Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview): opened and checked 2026-12-08; describes managed serverless containers and ingress and scaling features. |

| Requirement | Source and acceptance | Response and pattern | Validation / owner |
| --- | --- | --- | --- |
| ACA-REQ-001 | Offer a reusable service and consumer interface, SRC-001; eligibility and versions TBD. | ACA-DEC-001; contract; runtime pattern gap. | Consumer access and configuration tests missing; platform owner. |
| ACA-REQ-002 | Control ingress, egress and network paths, SRC-002; flows and exceptions TBD. | ACA-DEC-002; GR-001; VNet pattern may contribute, integration pattern gap. | Positive and negative path and DNS tests missing; network owner. |
| ACA-REQ-003 | Protect data and identities, SRC-002; TLS, key and access criteria TBD. | ACA-DEC-003; GR-002; identity and security patterns unverified. | Verify encryption, transport, roles and denied access; security/identity owners. |
| ACA-REQ-004 | Apply cost metadata to taggable resources, SRC-002; approved values TBD. | ACA-DEC-004; GR-003. | Inspect tags and reconcile costs; governance owner. |
| ACA-REQ-005 | Operate and recover the shared service, SRC-001; SLO, RTO, RPO and retention TBD. | ACA-DEC-005; operating model. | Recovery exercise and operational acceptance missing; operations owner. |
| ACA-REQ-006 | Manage scaling, performance and cost, SRC-001 and SRC-004; demand, limits and budget TBD. | ACA-DEC-006; WAF assessment. | Representative load and cost tests missing; platform owner. |
| ACA-REQ-007 | Control image consumption, SRC-001 and SRC-003; release criteria TBD. | ACA-DEC-007; external [private ACR pattern](../../patterns/containers/private-acr.md), buildable. | Verify identity, path, provenance and digest support; release/platform owners. |

| Record | Version, provenance and source of truth | Trace and verification |
| --- | --- | --- |
| ACA-REQ-001–007 and ACA-DEC-001–007 | This design 0.1; canonical requirements and approval record unverified. | Trace below; owner and acceptance missing. |
| ADR-0001/0002 | Repository ADRs, 2026-12-07, Recommended; not accepted. | ACA-DEC-002/007; applicability needs review. |
| Pattern and controls | [Pattern index](../../patterns/README.md), [control inventory](../../../infra/policy-as-code/README.md), working-tree revision unverified. | No Container Apps golden component identified; see deployment and guardrails. |
| Tests and evidence | No Container Apps test report, tested revision or deployed evidence identified. | Engineering and security to establish evidence; shared machine-readable traceability model not identified. |

## Platform architecture

### Topology and flows

**Diagram placeholders — pending, not rendered.** Request a context
and logical view for platform architects, and a deployment/network view once
environment and connectivity decisions are confirmed. Show recommended platform
and external services, responsibility and trust boundaries, direction of
flows, and unknown regions and paths. Editable source and rendered figures
do not exist; owner and review date are unverified. Follow the
[diagram standard](../../diagrams/README.md).

Recommended flows, not evidence of deployment:

1. An authorised operator manages platform environments; a consumer submits
   container configuration through the agreed management boundary.
2. The platform accesses an external image registry using separately provided
   identity, DNS and connectivity; release approval remains external.
3. Clients enter through an approved ingress boundary; outbound and
   inter-consumer paths cross separately designed network boundaries.
4. Platform telemetry goes to external monitoring and incident services;
   governance evaluates resources at agreed scopes.

Environment sharing, isolation, ingress exposure, egress, DNS, regional layout
and identity paths are unresolved. Do not assume a private endpoint is
available for each path or that an ingress choice secures all traffic.

**Decide the network design before creating an environment**
([ACA-SRC-005](https://learn.microsoft.com/en-us/azure/container-apps/networking)):

- By default an environment is publicly accessible from the internet.
- The network type cannot be changed after the environment is created.
- The legacy Consumption-only environment does not support user-defined routes
  or egress through a NAT gateway.

Recommended: use a workload profiles environment, choose an internal
environment unless public ingress is justified and approved, and have the
network owner size the dedicated subnet before creation.

### Components, standards and interfaces

| Building block | Role and requirement | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| Container Apps platform and environment | Managed serverless container capability, ACA-REQ-001, 005–006 | Management and consumer configuration interfaces; environment variants and versions unverified. | Platform owner; SRC-004 supports only overview claims. |
| Ingress and scaling | Recommended platform options, ACA-REQ-002, 006 | Client entry and scaling configuration; actual modes, limits and compatibility to verify. | Platform and network owners; no selected configuration. |
| Identity and connectivity | Trust, DNS and routes, ACA-REQ-002–003 | Enterprise identity, authorisation and network services; GR-002 prefers managed identity where supported. | Identity/network owners; capability and assignments unverified. |
| Registry and release | Image supply, ACA-REQ-007 | External registry and release process; verify digest references and access. | Release/registry owners; [ACR platform](azure-container-registry-platform.md) is design. |
| Telemetry and governance | Monitoring and allocation, ACA-REQ-004–006 | External signals, alert routes, tags and policy scopes. | Operations/governance owners; integration unverified. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and shared services; platform checks quota and region. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. |
| Identity | Identity owner supplies identities and access lifecycle; consumer requests least privilege. | Supported identity paths and assignments unverified. |
| Networking | Network owner defines allowed ingress, egress, DNS, segmentation and shared paths; consumers validate. | Environment network options and ADR-0001 applicability unverified. |
| Governance | Governance owner agrees tags, scopes, exceptions and policies; platform supplies inventory. | Policy assignment and effects unverified. |
| Monitoring | Operations supplies signals, retention, alert routing and escalation; consumers own workload observability. | Runbooks and integration unverified. |

## Technical design and decisions

All local decisions are **recommendations**, not accepted ADRs. Decision-makers are
unconfirmed roles. Details beyond SRC-004 need current primary-source
verification.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| ACA-DEC-001 | 001, 005 | Define a managed container service contract and evaluate environment boundaries per trust and operating needs. Shared environments may reduce duplication but require isolation assessment. | Recommended; SRC-004; platform owner. |
| ACA-DEC-002 | 002 | Select ingress exposure, egress, DNS and segmentation after confirming context and service support; apply GR-001 and assess ADR-0001. | Open; network/platform owners. |
| ACA-DEC-003 | 003 | Separate operator, consumer and runtime access and protect data and paths under GR-002; verify supported identity, encryption, key and TLS choices. | Recommended; security/identity owners. |
| ACA-DEC-004 | 004 | Apply GR-003 tags to supported resources and establish attribution for others. | Recommended; governance owner. |
| ACA-DEC-005 | 005 | Agree monitoring, recovery and change boundaries with consumers and enterprise operators; validate dependencies. | Open; operations owner. |
| ACA-DEC-006 | 006 | Offer only verified scaling options and limits after representative testing; assess cost and capacity alongside responsiveness. | Recommended; platform owner. |
| ACA-DEC-007 | 007 | Assess ADR-0002's recorded digest and provenance flow with an external registry; verify compatibility and delivery path. | Recommended ADR, not a runtime capability claim; release owner. |

**Scale-to-zero can strand an app.** The default minimum is 0 replicas. If
ingress is disabled and neither `minReplicas` nor a custom
scale rule is set, the app scales to zero and cannot start again
([ACA-SRC-006](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)).
Recommended for ACA-DEC-006: require one of those two settings for every app
without ingress.

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| Shared environment | 001–003, 005; assess for consumers with compatible trust and operating needs. | Fewer shared services may simplify operations but increase shared-failure and isolation concerns; service behaviour unverified. |
| Separate environments | 001–003, 005; assess where boundaries or lifecycle needs differ. | More resources and coordination; isolation and cost must be validated, not assumed. |
| AKS | 001, 006; consider where a Kubernetes-facing interface or control need drives selection. | Different service contract and operating burden; compare [AKS design](azure-kubernetes-service-platform.md); no selection approved. |

## Security and threat model

Assets include environment configuration, identities, image references,
consumer traffic, secrets and telemetry. Trust boundaries and flows are
described above. No platform threat model or risk acceptance was identified;
security owner must conduct one. The following are candidate threats only.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests / residual risk |
| --- | --- | --- | --- |
| ACA-TH-001: unauthorised management or tenant access | 001, 003; GR-002 | Separate privileges and review environment sharing; identity/security owners. | Negative access and isolation tests missing; residual risk acceptance unverified. |
| ACA-TH-002: unintended ingress or egress | 002; GR-001 | Approve exposure and allowed paths, verify DNS and segmentation; network/platform owners. | Reachability and denial tests missing; exposure and exception acceptance unverified. |
| ACA-TH-003: compromised image or pull identity | 003, 007; GR-002; ADR-0002 Recommended | Verify provenance and digest and protect pull path and identity; release/security owners. | Integration tests missing; digest does not establish trust. |
| ACA-TH-004: secret disclosure or service disruption | 003, 005; GR-002 | Assess secret handling, encrypted transport, telemetry and recovery; security/operations owners. | Configuration and recovery tests missing; risk owner and acceptance unverified. |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–006 | No Container Apps runtime golden pattern identified in [containers index](../../patterns/containers/README.md). | Platform and engineering owners to define environment variants and component; not deployment-ready. |
| 002–004 | [Virtual Network](../../patterns/networking/virtual-network.md), buildable, not verified in Azure. | Assess only if a VNet is needed; it does not establish routing, DNS or isolation. Network owner must confirm integration. |
| 007; 002–003 | [Private ACR](../../patterns/containers/private-acr.md), buildable, not verified in Azure. | Optional external registry, not Container Apps implementation; endpoint, DNS, identity and release inputs are external. Review fixed import bypass and CMK limitations. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. SRC-004 supports the
overview, not detailed configuration or operational recommendations below.

| Pillar | Requirements / decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005; ACA-DEC-005 | Shared dependencies and recovery versus duplication and cost; targets and exercises missing. |
| Security | 002–003, 007; ACA-DEC-002/003/007 | Isolation and ingress restrictions versus consumer access; threat review and tests missing. |
| Cost Optimisation | 004, 006; ACA-DEC-004/006 | Scaling and environment choices affect spend; pricing, budget and attribution unverified. |
| Operational Excellence | 001, 005; ACA-DEC-001/005 | Managed service reduces some operational concerns but does not remove consumer and integration duties; runbooks and ownership missing. |
| Performance Efficiency | 006; ACA-DEC-006 | Scaling responsiveness versus capacity and cost; limits, profiles and test evidence missing. |

Pillar lens: [Microsoft Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/pillars);
service guidance: SRC-004. Cited sources were opened and checked 2026-12-08.
Detailed service behaviour, regional availability, limits and current versions
remain unverified.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer / dependency responsibility | Evidence |
| --- | --- | --- | --- |
| Onboarding | Define environment eligibility, access, ingress, capacity and hand-off. | Supply owner, image, network and scaling needs; test access. | Contract and onboarding runbook missing. |
| Operations | Monitor service, scaling, capacity, incidents and cost; maintain and recover integrations. | Own workload behaviour and alerts; shared-service owners resolve dependencies. | Alert routes, on-call, support boundaries and exercises missing. |
| Change and transition | Assess environment and interface compatibility, controls, dependency and consumer impact; stage change, communicate and define rollback triggers. | Test workload compatibility and migration. | Baseline, version compatibility and rollback feasibility unverified; define forward recovery where rollback is impossible. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review/expiry; recommend notice and retirement process. | Authorised risk owner accepts; consumers migrate. | No approved exception, schedule or acceptance. |
| Offboarding | Revoke access, retire resources and follow agreed retention/disposal process. | Authorise handover and removal of consumer assets. | Runbook and verification missing. |

## Deployment and guardrails

No Container Apps module, runnable root or Terragrunt unit was identified in
the register or containers pattern inventory. Inputs, provider versions,
state and backend ownership are unverified. Engineering must define and test
them; a module is not a deployment root. Cross-domain composition belongs
only in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently a scaffold. The external
[ACR root](../../../infra/terraform/examples/container-registry/README.md)
is registry-only, not a Container Apps entrypoint; protected state and
dependencies are the registry operator's responsibility.

| Requirements | Pattern / component / entrypoint | Inputs, evidence and owner |
| --- | --- | --- |
| 001–006 | No Container Apps pattern, component or root identified. | Region, environment, networking, identities, tags, versions and protected backend TBD; engineering owner. |
| 002–004 | Optional VNet pattern, buildable, not verified in Azure. | Address management and external network dependencies TBD; network/engineering owners check control notes before use. |
| 007 | Optional private ACR pattern, buildable, and registry-only root above. | Existing resource group, name, location and tags; network and identity external. Local reports are in the pattern, tested revision missing; no runtime integration evidence. |

The following are partial lifecycle mappings, not evidence of equivalent
coverage or enforcement. No Container Apps-specific controls were identified.
For a separately supplied registry consult ACR notes; VNet controls apply
only to managed VNets, not Container Apps.

| Requirement / guardrail | Checkov | OPA and tests | Azure Policy / assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../guardrails/GR-001-network-isolation.md) | No Container Apps check identified; [ACR check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) checks registry public access only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); assignment unverified. | Ingress, egress, DNS and isolation need design and tests; network/policy owners. |
| 003 / [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | No Container Apps check identified; [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), admin only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); assignment unverified. | Neither Container Apps encryption, TLS nor identity is covered. ACR omission/default Deny concern requires Azure testing before assignment; security/policy owners. |
| 004 / [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | No Container Apps check identified; [VNet](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [ACR](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py) checks are resource-specific. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego); [ACR policy](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego). | [VNet](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [ACR](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json); assignments unverified. | Check actual taggable resources, approved values and attribution; governance/policy owners. |

See [ACR controls](../../../infra/policy-as-code/ACR.md) and
[VNet controls](../../../infra/policy-as-code/VNet.md) for scope and known
limitations. This author ran no control tests; prior reported local tests do
not prove live Azure assignment or runtime enforcement.

## Promotion gates and acceptance

Recommended gates, subject to repository owner agreement; all remain open.

| Gate | Evidence / accountable reviewers |
| --- | --- |
| Design review | Platform architect and repository owner review scope, sources, requirements and open items; acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations independently review decisions, threat model, exceptions and responsibilities; acceptances missing. |
| Deployable | Engineering, security and operations verify implementation, entrypoint, controls, tests and runbooks for intended use; evidence missing. |
| Environment verification | Separately authorised operators verify placement, integrations, policy assignment and operations for the environment; no deployment requested or performed. |

Architecture approval does not prove deployability or deployment; deployability
does not prove live enforcement or operational acceptance.

## Validation checklist

- [ ] Confirm requirements, owners, acceptance criteria and trace provenance.
- [ ] Verify environment options, ingress, scaling, network, identity and interfaces.
- [ ] Review threats, guardrails, controls, tests and residual risks.
- [ ] Check all WAF pillars, capacity, operations, recovery and lifecycle.
- [ ] Verify patterns, roots, state, policy scope and separate gate acceptances.
- [ ] Produce and inspect the requested diagrams; validate links and sources.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| ACA-OPEN-001 | 001, 006; ACA-DEC-001/006 | Confirm consumers, environment variants, scaling, region, limits and versions using current primary sources. | Platform and evidence-verifier | Review and source dates missing; open. |
| ACA-OPEN-002 | 002–003; ACA-DEC-002/003 | Decide ingress, egress, network, identity, TLS and key responsibilities. | Network and security owners | Approved flows and tests missing; open. |
| ACA-OPEN-003 | 004–006; ACA-DEC-004/005/006 | Agree targets, capacity, costs, support, recovery and ownership. | Platform/operations/governance | Agreement and exercises missing; open. |
| ACA-OPEN-004 | 001–007 | Define runtime pattern, entrypoint, lifecycle controls and security assessment. | Engineering/security | Tests, threat model and acceptance missing; open. |
| ACA-OPEN-005 | 007, ACA-DEC-007 | Verify registry path, identity, digest and provenance integration. | Release/registry owners | Integration evidence missing; open. |

## Related artefacts and sources

- [Domain register](../../capabilities/azure-domain-register.yaml), version 1:
  the containers domain has no Container Apps implementation; coordinate
  register changes with the repository owner.
- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md);
  Container Apps-specific service guide and runtime pattern not identified.
- [ACR service guide](../../service-guides/containers/azure-container-registry.md)
  is design; it concerns an optional external dependency.
- [ADR catalogue](../../adrs/README.md); ADR-0001 and ADR-0002 are Recommended.
- [Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview),
  opened and checked 2026-12-08 as stated in SRC-004.
- [ACA-SRC-005] — [Container Apps networking](https://learn.microsoft.com/en-us/azure/container-apps/networking)
  (evidence review 2026-12-08).
- [ACA-SRC-006] — [Set scaling rules](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)
  (evidence review 2026-12-08).
- No workload composition, Azure deployment, independent security review or
  independent evidence-verifier review is claimed for this design.
