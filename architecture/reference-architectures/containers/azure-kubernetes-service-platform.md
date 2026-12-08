---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Kubernetes Service technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not verified end-to-end |
| Version | 0.1 |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml); networking, identity, security and governance dependencies |
| Owner | Platform owner unverified |
| Last reviewed | 2026-12-08; repository context and authoring source check |

## Business need and platform outcome

The programme request asks for a reusable AKS platform architecture (SRC-001).
The recommended outcome is an operable container platform service with an
explicit consumer contract, rather than a design for any one application.
Business sponsor, baseline, target deployment, demand and measures of success
are unverified.

## Applicability and boundaries

Consider AKS when consumers need a Kubernetes platform and accept the
associated platform interfaces and operational responsibilities. Consider
[Azure Container Apps](azure-container-apps-platform.md) when a managed
serverless container service is a better fit. Neither choice is approved.
Application topology, data design, build pipelines and workload-specific
availability are outside scope.

Assume enterprise landing-zone placement, network, DNS, identity, image
registry, telemetry and support services can be supplied. Owners must confirm
their availability and compatibility; their absence blocks a usable service.
Region, classification, demand, compliance obligations and current deployed
baseline are unknown. This design recommends a target direction, not a deployment.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform operators manage the service; authorised workload teams use a Kubernetes-facing deployment and management interface. Access methods, API versions, tenancy and eligibility are unverified. | Platform, identity and consumer owners to agree; no contract evidence. |
| Variants and prerequisites | Assess Automatic first; assess Standard for specific control needs. Service compatibility, placement, identity, registry, DNS, networking, quota and tooling are prerequisites to verify. | Platform and dependency owners; no supported variant is agreed. |
| Service expectations | Availability, support hours, response times, SLO, RTO, RPO, capacity and maintenance windows are TBD; no commitment. | Accountable owner and agreement unverified. |
| Ownership | Platform recommends to operate shared infrastructure and access; consumers own workloads, image and application recovery; enterprise teams supply shared services. Provider boundary and escalation require confirmation. | Roles and hand-offs unverified. |

## Requirements and traceability

The request is not a versioned requirements record.
These are design requirements and existing repository guardrail
requirements, not invented organisational targets.
In tables below, bare three-digit numbers denote AKS-REQ identifiers.

| Source ID | Source and status |
| --- | --- |
| SRC-001 | Programme task, 2026-12-08: two platform designs, contracts, traceability, threats, operations and evidence gaps; approval of this design not stated. |
| SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): repository requirements; applicability depends on actual resources and paths. |
| SRC-003 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) and [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md), both Recommended, dated 2026-12-07. |
| SRC-004 | [AKS overview](https://learn.microsoft.com/en-us/azure/aks/what-is-aks): opened and checked 2026-12-08; Microsoft recommends Automatic for most teams and Standard for specific control requirements, including Windows node pools. |

| Requirement | Source and acceptance | Response and pattern | Validation / owner |
| --- | --- | --- | --- |
| AKS-REQ-001 | Reusable service and consumer interface, SRC-001; eligibility and versions TBD. | AKS-DEC-001; contract; [private AKS pattern](../../patterns/containers/private-aks.md), guidance, AKS Standard mode; its [module](../../../infra/terraform/modules/containers/kubernetes-service/README.md) has no automated policy checks. | Consumer interface and compatibility tests unverified; platform owner. |
| AKS-REQ-002 | Controlled network paths, SRC-002; approved flows and exceptions TBD. | AKS-DEC-002; GR-001; VNet pattern may contribute; [private AKS pattern](../../patterns/containers/private-aks.md), guidance, AKS Standard mode; its [module](../../../infra/terraform/modules/containers/kubernetes-service/README.md) has no automated policy checks. | Positive and negative access, egress and DNS tests unverified; network owner. |
| AKS-REQ-003 | Protect data and identities, SRC-002; TLS, key and access criteria TBD. | AKS-DEC-003; GR-002; identity and security patterns unverified. | Verify encryption, transport, roles and denied access; security and identity owners. |
| AKS-REQ-004 | Apply cost metadata to taggable resources, SRC-002; approved values TBD. | AKS-DEC-004; GR-003. | Inspect effective tags and reconcile costs; governance owner. |
| AKS-REQ-005 | Recoverable service and operations, SRC-001; SLO, RTO, RPO and retention TBD. | AKS-DEC-005; operating model. | Recovery exercise and operational acceptance missing; operations owner. |
| AKS-REQ-006 | Capacity, performance and cost management, SRC-001; demand and budget TBD. | AKS-DEC-005; WAF assessment. | Representative tests and cost review missing; platform owner. |
| AKS-REQ-007 | Controlled image consumption, SRC-001 and SRC-003; release criteria TBD. | AKS-DEC-006; external [private ACR pattern](../../patterns/containers/private-acr.md), planned. | Verify identity, path, provenance and digest support; release and platform owners. |

| Record | Version, provenance and source of truth | Trace and verification |
| --- | --- | --- |
| AKS-REQ-001–007 and AKS-DEC-001–006 | This design 0.1; canonical requirements and approval record unverified. | Trace below; accountable owners and acceptance missing. |
| ADR-0001/0002 | Repository ADRs, 2026-12-07, Recommended; not approved. | AKS-DEC-002/006; validate applicability. |
| Pattern and controls | [Pattern index](../../patterns/README.md), [control inventory](../../../infra/policy-as-code/README.md), working-tree revision unverified. | An AKS module and single-service root exist, without automated policy checks; see deployment and guardrails. |
| Tests and evidence | Mock-provider tests exist for the AKS module and root. No AKS test report, tested revision or deployed evidence identified. | Engineering and security to establish evidence; no shared machine-readable traceability model identified. |

## Platform architecture

### Topology and flows

**Diagram placeholders — pending, not rendered.** Request a context
and logical view for platform architects, plus a deployment/network view after
the placement decision. Show recommended versus external elements, trust
boundaries, regions only when known, direction and purpose of flows, and
unknowns. Editable source and rendered figures do not yet exist; diagram
owner and review date are unverified. Follow the
[diagram standard](../../diagrams/README.md).

Recommended logical flows, not deployed paths:

1. Operators cross the enterprise identity and management boundary to manage
   the platform; consumers cross a separately authorised boundary to deploy.
2. The runtime obtains approved images from an external registry through
   independently supplied identity, DNS and connectivity.
3. Consumer traffic crosses an ingress boundary; egress and inter-consumer
   paths cross network trust boundaries. Exposure and segmentation are not
   decided.
4. Platform signals flow to external telemetry and incident services; policy
   and governance systems evaluate resources within agreed scopes.

API access, network topology, control-plane reachability, egress, regional
layout and management flow are unresolved, including at Day 0. A private
endpoint is not assumed to be available for every AKS path.

### Components, standards and interfaces

| Building block | Role and requirement | Interface / dependency | Owner and evidence |
| --- | --- | --- | --- |
| AKS | Kubernetes platform, AKS-REQ-001, 005–006 | Management and Kubernetes interfaces; versions and service-specific constraints unverified. | Platform owner; SRC-004 supports the mode starting point only. |
| Identity and access | Operator, consumer and runtime trust, AKS-REQ-003 | Enterprise identity, authorisation and lifecycle; prefer managed identity where supported under GR-002. | Identity/security owners; support and assignments unverified. |
| Connectivity | API, ingress, egress, DNS and registry paths, AKS-REQ-002 | Network and DNS services; protocols and topology TBD. | Network owner; no flow design or tests. |
| Registry and release | Image supply, AKS-REQ-007 | External registry and release process; verify digest references and access. | Release and registry owners; [ACR platform](azure-container-registry-platform.md) is design. |
| Telemetry and governance | Monitoring and allocation, AKS-REQ-004–006 | External signals, alert routes, tags and policy scopes. | Operations/governance owners; integration unverified. |

### Enterprise integration

| Area | Dependency and recommended responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies placement and shared services; platform checks quotas and regional compatibility. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffolding only. |
| Identity | Identity owner supplies identities and access lifecycle; consumers request only required access. | Roles, federation, credentials and access review unverified. |
| Networking | Network owner designs allowed paths, DNS, routing, segmentation and egress; platform and consumers validate. | Day-0 API and data paths undecided; ADR-0001 Recommended. |
| Governance | Governance owner agrees scopes, tags, exceptions and policies; platform supplies inventory. | Assignment, exceptions and effect unverified. |
| Monitoring | Operations supplies telemetry, retention, alert routing and escalation; consumers supply workload signals. | Runbooks and integration unverified. |

## Technical design and decisions

All local decisions below are **recommendations**, not accepted ADRs. Decision-makers
are unconfirmed platform roles. Product features, mode differences and
compatibility beyond SRC-004 need current primary-source verification.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| AKS-DEC-001 | 001, 006 | Start compatibility assessment with Automatic, Microsoft's recommended starting point for most teams; consider Standard for specific control requirements. Validate required features and operations before selection. | Recommended; SRC-004; platform owner. |
| AKS-DEC-002 | 002 | Decide Day-0 API access, network model, ingress, egress, DNS and segmentation only after context and supported options are confirmed. Apply GR-001 and assess recommended ADR-0001. | Open; network/platform owners; no approved topology. |
| AKS-DEC-003 | 003 | Separate operator, consumer and runtime privileges; protect data and paths under GR-002. Verify service support, key ownership and TLS baseline. | Recommended; security/identity owners. |
| AKS-DEC-004 | 004 | Supply GR-003 tags on taggable resources; investigate attribution for unsupported resources. | Recommended; governance owner. |
| AKS-DEC-005 | 005–006 | Agree topology, capacity, monitoring, recovery, upgrade and budget with consumers; test representative demand. More redundancy and operational controls may increase cost. | Open; platform/operations owners. |
| AKS-DEC-006 | 007 | Assess recommended ADR-0002's recorded digest and provenance flow with an external registry; verify runtime compatibility and delivery path. | Recommended ADR, not a runtime capability claim; release owner. |

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| AKS Automatic | 001, 006; Microsoft-recommended starting point for most teams, subject to compatibility. | Check capabilities, limits and operational control for the intended context; not selected. |
| AKS Standard | 001, 006; assess where specific control requirements exist. Use Standard for Windows node pools (SRC-004). | Additional control may require different operating responsibilities; details unverified, not selected. |
| Container Apps | 001, 005–006; consider serverless platform consumers instead of Kubernetes-facing requirements. | Different contract and responsibilities; compare [design](azure-container-apps-platform.md), no selection approved. |

### Automatic variant: recommended service design

The [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
identifies AKS Automatic as the Kubernetes exception candidate, subject to
architecture justification. This subsection expands AKS-DEC-001; it does
not approve that exception or establish a supported service. Its source is
the guide and the 2026-12-08 authoring request (AKS-AUTO-SRC-001), alongside
SRC-002 and SRC-004 above. The primary
[AKS Automatic overview](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)
(AKS-AUTO-SRC-002) was opened and checked 2026-12-08. Windows node pools need
AKS Standard ([what is AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)).
Other Automatic-specific behaviour, restrictions, region, versions and limits
below are **unverified**; request evidence verification before selecting a
variant. The recommendations in this subsection are not verified by these
sources.

| Requirement | Recommended response and acceptance gap |
| --- | --- |
| AKS-AUTO-REQ-001; AKS-AUTO-SRC-001/002, AKS-REQ-001/006 | Offer an Automatic-specific Kubernetes interface and compatibility catalogue. Verify supported cluster configuration, APIs, workload features and regional quota; consumer and platform owners. |
| AKS-AUTO-REQ-002; AKS-AUTO-SRC-001/002, AKS-REQ-002/003 | Document Automatic networking, identity and isolation choices and their constraints. Test API, ingress, egress, DNS, inter-workload and denied access; network/security owners. |
| AKS-AUTO-REQ-003; AKS-AUTO-SRC-001/002, AKS-REQ-005/006 | Agree the provider/platform/consumer split for provisioning, scaling, upgrades and recovery. Verify maintenance behaviour, version compatibility and failure recovery; operations/platform owners. |
| AKS-AUTO-REQ-004; AKS-AUTO-SRC-001, AKS-REQ-004/007 | Govern image supply, cost and capacity. Test pull identity, provenance, resource limits, load and attribution; release/FinOps owners. |

Contract variant: authorised teams would submit Kubernetes workloads to an
Automatic cluster; they supply images, resource requests, access, service
dependencies, availability and recovery needs. The platform owner would
govern cluster onboarding, tenant boundaries, configuration and operations;
consumers own workload manifests, images, alerts and data recovery. Provider
versus operator responsibilities for node provisioning, scaling, patching
and upgrades must be confirmed from current documentation and service terms.
Interface versions, eligibility, support hours, SLO, RTO, RPO and capacity
commitments remain unagreed.

Recommended flow: operators configure the cluster through the Azure management
boundary; authorised consumers deploy through the Kubernetes API. The runtime
pulls images across a separate registry boundary, serves client traffic through
an approved ingress path and reaches external services through controlled
egress. Cluster and workload signals reach external monitoring. Network
topology, node configuration, isolation and which controls can be customised
in Automatic are unresolved; namespace separation alone is not evidence of
adequate isolation for a regulated boundary.

| Design area | Automatic-specific assessment and trade-off |
| --- | --- |
| Configuration and nodes | Compare the permitted node, scheduling and configuration choices with workload requirements before selecting Automatic. Managed defaults may reduce administration while limiting customisation; confirm what is provider-managed rather than assuming it. |
| Network and identity | Map management plane, API, ingress, egress, DNS, image pull and inter-workload flows to actual supported settings. Test isolation and GR-001/002 exceptions for the selected mode and region. |
| Scaling and capacity | Determine how workload resource requests and platform/node scaling interact for the chosen version. Test scale-out, quota exhaustion, cold capacity and cost; no scaling behaviour or target is established here. |
| Maintenance and resilience | Verify who initiates and controls node and cluster upgrades, maintenance windows and disruption handling. Exercise workload readiness, availability and recovery with consumers; do not assume upgrade rollback is available. |
| Security and operations | Validate supported policies, logging, runtime protection, workload identities and release paths. Monitor workload and platform signals separately; agree incident routing and access to diagnostics. |

Compare Standard if a verified Automatic limitation blocks an essential
control, and Container Apps if Kubernetes-facing operations are unnecessary.
The [WAF assessment](#well-architected-framework-and-evidence), threat
table and operating model below apply to this variant, but each must be
revalidated for the chosen mode. No Automatic pattern exists. The
[private AKS pattern](../../patterns/containers/private-aks.md) and its Terraform
module build an AKS Standard mode cluster (`Base` SKU, `Standard` tier), and the
pattern records this as a deviation from AKS-DEC-001's starting point. No
Automatic-specific deployment root, Checkov check, OPA policy/test or Azure
Policy coverage was identified; the lifecycle gaps below remain open. No
mode-specific control or environment test has been run.

**Automatic gates and open items:** platform and consumers must establish
compatibility and a service contract; evidence owner must check
AKS-AUTO-SRC-002 and applicable mode limitations; security and network owners
must review trust boundaries and exceptions; engineering and operations must
provide implementation, upgrade, recovery, load and control evidence. These
are inputs to the separate design, architecture and deployability gates below,
not approvals. Mode-specific diagrams must extend the existing placeholders
with node-management, maintenance and responsibility boundaries; editable
source and render are missing.

## Security and threat model

Assets include platform configuration, management and Kubernetes access,
identities, images, consumer traffic and telemetry. Trust boundaries and flows
are described above. No platform threat model or risk acceptance was found;
security owner must conduct one. These are candidate threats, not a completed
review.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests / residual risk |
| --- | --- | --- | --- |
| AKS-TH-001: unauthorised management or consumer access | 001, 003; GR-002 | Separate identities and least privilege; identity/security owners. | Negative access and audit tests missing; privilege escalation risk and acceptance unverified. |
| AKS-TH-002: exposed API or unintended lateral/egress path | 002; GR-001 | Approve flows and restrict paths; network/platform owners. | Reachability and denial tests missing; exposure and exception acceptance unverified. |
| AKS-TH-003: compromised image or pull path | 003, 007; GR-002; ADR-0002 Recommended | Verify provenance and digest and protect pull identity/transport; release/security owners. | Integration and security tests missing; digest alone does not establish trust. |
| AKS-TH-004: data disclosure or service disruption | 003, 005; GR-002 | Assess encryption, keys, telemetry and recovery; security/operations owners. | Configuration and recovery tests missing; residual risk owner and acceptance unverified. |

## Pattern selection

| Requirements | Pattern / readiness | Fit and gap |
| --- | --- | --- |
| 001–006 | [Private AKS](../../patterns/containers/private-aks.md), guidance; AKS Standard mode, as built by the [module](../../../infra/terraform/modules/containers/kubernetes-service/README.md), with no automated policy checks. | Deviates from the Automatic starting point; platform owner to accept or assess Automatic. No deployment readiness. |
| 002–004 | [Virtual Network](../../patterns/networking/virtual-network.md), planned; no verified entrypoint. | Assess only if a VNet is needed; it does not establish routing, DNS or isolation. Network owner must confirm implementation status and integration. |
| 007; 002–003 | [Private ACR](../../patterns/containers/private-acr.md), planned, not verified end-to-end. | Optional external registry, not AKS implementation; endpoint, DNS, identity and release inputs remain external. Its fixed import bypass and CMK limitations require review. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. SRC-004 supports the
starting-point decision, not the detailed operating recommendations below.

| Pillar | Requirements / decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 005; AKS-DEC-005 | Recovery and regional design versus cost; targets and exercises missing. |
| Security | 002–003, 007; AKS-DEC-002/003/006 | Isolation versus access and operational complexity; threat review and tests missing. |
| Cost Optimisation | 004, 006; AKS-DEC-004/005 | Capacity and resilience choices affect spend; budget and attribution unverified. |
| Operational Excellence | 001, 005; AKS-DEC-001/005 | Mode choice affects operating contract; ownership, upgrade and incident runbooks missing. |
| Performance Efficiency | 006; AKS-DEC-001/005 | Capacity versus cost; quotas, load profiles and performance evidence missing. |

Pillar lens: [Microsoft Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/pillars);
service guidance: SRC-004. Cited sources were opened and checked 2026-12-08.
Detailed service behaviour, regional availability, limits and current versions
remain unverified.

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer / dependency responsibility | Evidence |
| --- | --- | --- | --- |
| Onboarding | Define eligibility, access, capacity and hand-off. | Supply owners, image, connectivity and support needs; test access. | Contract and onboarding runbook missing. |
| Operations | Monitor platform, capacity, security events and cost; triage, maintain and recover. | Own workloads and workload alerts; shared-service owners resolve dependencies. | Alerts, on-call, support boundaries and recovery exercises missing. |
| Change and transition | Assess mode and version compatibility, controls, dependencies and consumer impact; stage rollout, communicate and define rollback triggers. | Test workload compatibility and migration. | Baseline, migration plan, supported versions and rollback feasibility unverified; define forward recovery where rollback is impossible. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review/expiry; recommend notice and retirement process. | Risk owner accepts where authorised; consumers migrate. | No approved exception, schedule or acceptance. |
| Offboarding | Revoke access, retire platform resources and follow agreed retention/disposal process. | Authorise handover and removal of consumer assets. | Runbook and verification missing. |

## Deployment and guardrails

An [AKS module](../../../infra/terraform/modules/containers/kubernetes-service/README.md)
and [single-service root](../../../infra/terraform/examples/kubernetes-service/README.md)
exist; no Terragrunt unit does. They build the private AKS Standard mode cluster
that the pattern describes, with its own system and user node pools, and have
mock-provider tests only. Nothing has been deployed and no automated policy
checks exist, so maturity stays guidance. State and backend ownership are
unverified. Engineering must define and test these. Cross-domain composition belongs only in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
currently a scaffold. External [ACR root](../../../infra/terraform/examples/container-registry/README.md)
is registry-only, not an AKS entrypoint. Its protected state and dependencies
are the registry operator's responsibility.

| Requirements | Pattern / component / entrypoint | Inputs, evidence and owner |
| --- | --- | --- |
| 001–006 | [Private AKS pattern](../../patterns/containers/private-aks.md), guidance; AKS Standard mode module and single-service root, without automated policy checks. | Operator supplies region, network, outbound path, identity, administrator groups, VM sizes and tags. Mode decision and protected backend TBD; engineering owner. |
| 002–004 | Optional planned VNet pattern; no verified entrypoint. | Address management and external network dependencies TBD; network/engineering owners must resolve pattern and control-note status before use. |
| 007 | Optional planned private ACR pattern and registry-only root above. | Existing resource group, name, location and tags; network and identity external. Local reports are in the pattern, tested revision missing; no runtime integration evidence. |

The following are partial lifecycle mappings, not claims of equivalent
coverage or enforcement. No AKS-specific controls were identified. For a
separately supplied registry, consult the linked ACR control notes; VNet
controls apply only to managed VNets, not AKS.

| Requirement / guardrail | Checkov | OPA and tests | Azure Policy / assignment | Gap and owner |
| --- | --- | --- | --- | --- |
| 002 / [GR-001](../../guardrails/GR-001-network-isolation.md) | No AKS check identified; [ACR check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) checks registry public access only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), registry only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); assignment unverified. | API, ingress, egress, DNS and isolation need design and tests; network/policy owners. |
| 003 / [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | No AKS check identified; [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) only. | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), admin only. | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); assignment unverified. | Neither AKS encryption, TLS nor identity is covered. ACR omission/default Deny concern requires Azure testing before assignment; security/policy owners. |
| 004 / [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | No AKS check identified; [VNet](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) and [ACR](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py) checks are resource-specific. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego); [ACR policy](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego). | [VNet](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json), [ACR](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json); assignments unverified. | Check actual taggable resources, approved values and attribution; governance/policy owners. |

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
- [ ] Verify mode compatibility, Day-0 API access, network, identity and interfaces.
- [ ] Review threats, guardrails, controls, tests and residual risks.
- [ ] Check all WAF pillars, capacity, operations, recovery and lifecycle.
- [ ] Verify patterns, roots, state, policy scope and separate gate acceptances.
- [ ] Produce and inspect the requested diagrams; validate links and sources.

## Open items

| ID | Related IDs | Gap / action | Owner | Evidence / status |
| --- | --- | --- | --- | --- |
| AKS-OPEN-001 | 001, AKS-DEC-001 | Confirm consumers, mode compatibility, region, limits and versions using current primary sources. | Platform and evidence-verifier | Review and source dates missing; open. |
| AKS-OPEN-002 | 002–003, AKS-DEC-002/003 | Decide Day-0 API access, network, egress, identity, TLS and key responsibilities. | Network and security owners | Approved flows and tests missing; open. |
| AKS-OPEN-003 | 004–006, AKS-DEC-004/005 | Agree targets, capacity, costs, support, recovery and ownership. | Platform/operations/governance | Agreement and exercises missing; open. |
| AKS-OPEN-004 | 001–007 | Agree whether to accept the pattern's AKS Standard mode or design Automatic, and add lifecycle controls and a security assessment. | Engineering/security | Tests, threat model and acceptance missing; open. |
| AKS-OPEN-005 | 007, AKS-DEC-006 | Verify registry path, identity, digest and provenance integration. | Release/registry owners | Integration evidence missing; open. |

## Related artefacts and sources

- [Domain register](../../capabilities/azure-domain-register.yaml), version 1:
  containers currently covers registry and promotion, not an AKS implementation;
  coordinate any register change with the repository owner.
- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md);
  AKS-specific service guide not identified. A guidance-level
  [private AKS pattern](../../patterns/containers/private-aks.md) and an
  [AKS module](../../../infra/terraform/modules/containers/kubernetes-service/README.md)
  exist, without automated policy checks.
- [ACR service guide](../../service-guides/containers/azure-container-registry.md)
  is design; it concerns an optional external dependency.
- [ADR catalogue](../../adrs/README.md); ADR-0001 and ADR-0002 are Recommended.
- [AKS overview](https://learn.microsoft.com/en-us/azure/aks/what-is-aks),
  opened and checked 2026-12-08 as stated in SRC-004.
- No workload composition, Azure deployment, independent security review or
  independent evidence-verifier review is claimed for this design.
