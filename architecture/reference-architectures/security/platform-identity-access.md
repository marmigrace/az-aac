---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure platform identity and access

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployed |
| Version | 0.1 |
| Domain | Security and identity; governance, networking and management |
| Owner | Identity platform owner, recommended; accountability unverified |
| Last reviewed | 2026-12-08; authoring review only |

## Business need and platform outcome

The [programme](../../../TODO.md) calls for a reusable platform identity and
access architecture, not a workload solution. Recommend a shared capability
for accountable human and non-human access to Azure management and service
interfaces. Consumers are platform operators, service teams and workload
owners. The intended outcome is scoped, auditable access with a manageable
identity lifecycle (I-S01, I-S02); no organisation-specific outcome or
service-level agreement has been supplied.

## Applicability and boundaries

Use for Azure platform access and the identity interfaces offered to
workloads. Microsoft Entra ID is an external identity dependency; Azure
resource authorisation and each service's data authorisation are separate
boundaries. This does not design applications, workforce HR processes,
tenant creation, a complete conditional-access configuration, or identity
for every external service. Workload owners select and validate their own
service permissions and application authorisation.

Assume an existing tenant, authoritative identity lifecycle, authorised
administrators and landing-zone scopes. Identity, governance and security
owners must confirm each assumption, available licences and service support;
otherwise onboarding and privileged operations cannot be committed. Existing
estate, tenant settings and target configuration are unverified.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Human sign-in and privileged administration; workload identity and federated trust where supported; Azure management and service-specific authorisation. Interface versions and supported clients TBD. | Identity platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Managed identity or federation where supported; controlled credential fallback if not. Consumer supplies owner, purpose, scope, lifecycle and recovery dependencies. Licensing, tenant, trust and compatibility are prerequisites to verify. | Identity and service owners; no validated support matrix. |
| Service expectations | Availability, support hours, access fulfilment time, recovery time and recovery point targets TBD. No measurable SLO is agreed. | Platform service owner and consumers; agreement missing. |
| Ownership and boundaries | Identity team operates identity and access lifecycle; resource owners approve and validate service permissions; security reviews risk; provider operates its service boundary under its terms. Escalation and emergency authority TBD. | Recommended roles; no operating agreement. |

## Requirements and traceability

Local IDs identify recommended design requirements, not approved organisational
requirements. Repository guardrails are architecture requirements in their
stated scope; they do not prove a control is deployed.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| I-S01 | [Programme](../../../TODO.md), agreed 2026-12-08; [domain register](../../capabilities/azure-domain-register.yaml) v1. | Repository files read 2026-12-08. |
| I-S02 | [Microsoft identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access). | Checked during authoring on 2026-12-08 for least privilege, audited access and use-case specificity; not independently verified by the author. Not an organisational requirement. |
| I-S03 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md). | Repository files read 2026-12-08; apply only where relevant. |
| I-S04 | [ADR catalogue](../../adrs/README.md), identity and privileged access candidate. | Repository file read 2026-12-08; candidate only, not an accepted ADR. |
| I-S05 | [Mandatory multifactor authentication](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication). | Checked 2026-12-08 for Azure sign-in enforcement, including emergency-access accounts and command-line and automation tools. |

| Requirement ID | Recommended requirement and source | Target or acceptance | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| I-R01 | Identify humans and non-human actors and bound grants to use cases (I-S02, I-S04). | Owner-approved inventory and scope matrix; criteria TBD. | I-D01, I-D02. | Access review and allowed/denied tests; identity and resource owners; evidence missing. |
| I-R02 | Audit grants and privileged access and respond to misuse (I-S02). | Event coverage, retention and detection targets TBD. | I-D01, I-D04. | Security tests and incident exercise; evidence missing. |
| I-R03 | Protect credential and transport paths, preferring supported managed identity (I-S03 GR-002). | Approved baseline and fallback criteria TBD. | I-D02; [secrets platform design](secrets-key-management-platform.md). | Compatibility and transport tests; evidence missing. |
| I-R04 | Provide recovery of critical access and dependency failure response (I-S01, I-S04). | Availability, RTO/RPO and emergency access exercise criteria TBD. | I-D03. | Identity and operations owners exercise recovery; evidence missing. |
| I-R05 | Bound onboarding, change, offboarding and support interfaces (I-S01, I-S04). | Contract, version and fulfilment targets TBD. | I-D01, I-D04. | Consumer acceptance and lifecycle rehearsal; evidence missing. |
| I-R06 | Plan capacity and cost attribution (I-S01, I-S03 GR-003 for taggable Azure resources). | Scale, latency, cost and allocation targets TBD. | I-D04. | Forecast and allocation review; finance and identity owners; evidence missing. |

| Artefact or record | Revision and source of truth | Related IDs and links | Owner and verification |
| --- | --- | --- | --- |
| I-R01–I-R06, I-D01–I-D04 | This design v0.1; recommended local traceability, not a shared automated model. | I-S01–I-S04; tables below. | Identity architect; owner confirmation and review pending. |
| GR-002, GR-003 | Repository guardrail files, revision unrecorded. | I-R03, I-R06; lifecycle table below. | Security and policy owners; actual coverage and revision pending. |
| Identity candidate | ADR catalogue, not an ADR number or approval. | I-D01–I-D03. | Architecture and identity decision owners to confirm; consequential ADR needed. |
| Pattern, deployment and evidence | No security pattern or identity deployment root documented; tested revision and evidence absent. | I-R01–I-R06; pattern and deployment tables below. | Engineering and identity owners to provide records. |

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical trust-boundary view
showing human operators and workload identities, external identity provider,
Azure management plane, service data planes, governance and monitoring.
Label recommended elements, direction, responsibilities and access boundaries;
show emergency access and credential fallback without sensitive identifiers.
Editable source and rendered diagram do not yet exist.

1. A human requests an identity and scoped access; the identity provider
   authenticates, then the target management or service interface separately
   authorises the request. Approval and grant mechanisms are recommended, not
   shown as implemented.
2. A workload obtains an identity or federates through a supported trust;
   it presents an appropriate token to the target, whose owner grants and
   verifies only the required operations. Compatibility remains unverified.
3. Authorised operators change grants or trust settings; audit signals flow
   to an independently owned monitoring boundary. Coverage and routing must
   be tested, including failure and denied access.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Identity provider | Human and non-human identity, I-R01–I-R05. | Entra tenant, authentication and identity lifecycle; exact methods and versions TBD. | Identity owner; configuration unverified. |
| Azure and service authorisation | Scoped management and service access, I-R01–I-R03. | Azure role assignments and service-specific data access; management access must not be assumed to grant or restrict data access. | Resource/service owners; tests missing. |
| Workload trust | Reduce persistent credentials, I-R01, I-R03. | Managed identity or federation subject to support; fallback to managed secrets. | Identity and consumer owners; compatibility unverified. |
| Audit and operations | Access events, response and recovery, I-R02, I-R04–I-R06. | Monitoring, retention, support and emergency procedures. | Security and operations owners; agreement missing. |

### Enterprise integration

| Integration | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Tenant, hierarchy and resource scopes. | Governance defines scopes; resource owners approve grants. | Existing placement unverified. |
| Identity | Source identities, trust, lifecycle and emergency access. | Identity owner operates; consumers supply identity ownership. | Licence, trust and recovery design unverified. |
| Networking | Approved paths for administration and identity dependencies. | Network owner validates flows; identity owner validates reachability. | GR-001 applies to relevant network paths, not to an Entra tenant as a generic resource control; flow design missing. |
| Governance | Role design, separation of duties and exceptions. | Governance and security owners agree approvals and review cadence. | Scope and approval authority unverified. |
| Monitoring | Access, grant and trust events, retention and incident routing. | Monitoring owner operates collection; security responds; resource owners investigate. | Event coverage and destinations unverified. |

## Managed identities

[Managed identities for Azure resources](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
let supported Azure compute and hosting resources get Microsoft Entra tokens
without managing credentials. The target must support Entra authentication.
Microsoft states:

- A system-assigned identity belongs to one resource and is deleted with it.
- A user-assigned identity is a separate resource that several resources can
  share. It must be deleted explicitly.
- An identity has no use until it is authorised on the target.
- A managed identity can be a federated credential on an Entra application.
- Microsoft recommends user-assigned identities for Microsoft services.

Recommended (I-D02): choose the type by lifecycle and isolation. Use
user-assigned identities where access must exist before deployment or survive
resource replacement; use system-assigned identities where one resource needs
its own. Sharing an identity shares its permissions, so name an owner, grant
least privilege and remove unused identities and role assignments. Service
support must be checked for each integration.

## Technical design and decisions

The following are recommended community defaults informed by I-S02 and the
repository candidate, not Microsoft mandates or accepted organisation
decisions. Use independently owned identities, purpose-specific grants and
reviewed trust boundaries; avoid assuming a single role covers both
management and data access. Agree how privileges are granted, removed,
monitored and recovered before offering an interface.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| I-D01 | I-R01, I-R02, I-R05 | Individual accountability, least privilege and time-bounded elevation where feasible; standing access only with reviewed justification. More review and operational latency than broad persistent access. | Recommended; I-S02, I-S04; no acceptance or specific ADR. | Identity and security architects. |
| I-D02 | I-R01, I-R03 | Prefer supported managed identities or federation; managed secret fallback with restricted access, rotation and monitoring. Federation adds trust maintenance; fallback adds credential exposure. | Recommended; I-S03, I-S04; service support unverified. | Identity and consumer owners. |
| I-D03 | I-R04 | Separately controlled, tested emergency access and dependency recovery; avoid sole reliance on an ordinary administrator path. Dedicated controls add maintenance and concentrated risk. | Recommended; I-S04; no exercise or approval. | Identity operations and security. |
| I-D04 | I-R02, I-R05, I-R06 | Inventory access and route audit signals to an agreed operations service; periodically review privileges, capacity and cost. Centralisation adds dependency and telemetry cost. | Recommended; I-S02, I-S04; no contract. | Identity and monitoring owners. |

**Warning: Azure mandatory multifactor authentication (MFA) applies to
emergency access and user-based automation (I-S05).** Emergency-access (break
glass) accounts must also sign in with MFA once enforcement begins. Enforcement
covers create, update and delete operations through tools including Azure CLI,
Azure PowerShell, infrastructure as code tools and REST API endpoints.
Recommended (I-D02, I-D03): give each emergency-access account a
passkey (FIDO2) or certificate-based MFA and test sign-in, and move automation
that signs in as a user to workload identities. Otherwise recovery or
deployment can fail.

Consequential identity choices need an ADR through the repository owner;
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) remains
Recommended for network design, not an identity decision. Exceptions need scope,
reason, compensating controls, risk owner, approval evidence and review or
expiry date; none are recorded or approved.

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Standing broad privileges | I-R01, I-D01 | May be necessary for a documented operational constraint; increases exposure and review burden. Not the recommended default. |
| Managed identity / federation | I-R03, I-D02 | Prefer where both ends support the trust; confirm lifecycle, permissions and failure recovery per integration. |
| Managed credential fallback | I-R03, I-D02 | Use only where supported identity approaches do not fit; ownership, rotation and secret-store dependency are required, not yet agreed. |

## Security and threat model

Assets are identities, grants, trust configurations, credentials and audit
records. The principal trust transitions are identity provider to Azure,
operator to management plane and workload to service data plane. A formal
threat model has not been supplied; security owner must complete and accept
one. The mitigations below are recommendations, not evidence of protection.

| Threat / risk ID | Requirements and controls | Recommended mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| I-T01: compromised privileged identity changes resources | I-R01, I-R02; no identity-specific guardrail. | Scoped, time-bounded access and audit; identity/security owners. | Elevation and alert tests missing. | Privileged session or approval compromise remains; risk owner and acceptance unverified. |
| I-T02: stolen workload credential or abused federation trust | I-R01, I-R03; GR-002. | Prefer supported credentialless trust, restrict scope and rotate fallback; identity and consumer owners. | Trust and revocation tests missing. | Token or trust compromise remains; security acceptance unverified. |
| I-T03: audit loss or emergency-access misuse | I-R02, I-R04; no specific guardrail. | Separate monitoring and emergency controls, periodic exercises; security/operations owners. | Detection and recovery exercise missing. | Provider or monitoring outage and privileged misuse remain; acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| I-R01–I-R05 | [Security patterns](../../patterns/security/README.md): none documented or deployable. | Identity and trust building blocks need a service-level pattern. | Identity and engineering owners to define interfaces, tests and controls; no golden component. |
| I-R03 | [Secrets platform design](secrets-key-management-platform.md), not a pattern. | Credential fallback dependency. | No supported or deployed secret-store contract yet. |

## Well-Architected Framework and evidence

Platform-level assessment only, not certification. I-S02 was checked during
authoring on 2026-12-08 for the stated identity guidance only; it was not
independently verified by the author. Other product-specific behaviours,
limits and availability need primary-source verification.

| Pillar | Requirements, decisions and evidence | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | I-R04, I-D03; exercise evidence missing. | Emergency path and upstream provider failure recovery TBD. | I-S02; recovery details unverified. |
| Security | I-R01–I-R03, I-D01–I-D02; I-S02. | Privilege restrictions versus operational delay; no tenant control evidence. | I-S02. |
| Cost Optimization | I-R06, I-D04; no cost baseline. | Identity features, telemetry and support can add cost; licences unverified. | I-S01, I-S04; service pricing unverified. |
| Operational Excellence | I-R02, I-R05, I-D04; no runbooks. | Central audit supports response but increases dependencies. | I-S02 for audited access. |
| Performance Efficiency | I-R05–I-R06, I-D02; no load evidence. | Token acquisition and trust dependencies may affect consumers; limits unverified. | I-S01; product limits require verification. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Verify owner, use case, access scope and supported trust; establish escalation. | Request minimal operations and test allowed and denied access. | Contract, approval and runbook missing. |
| Operations | Review grants and trust, monitor events, incidents, capacity and cost; exercise recovery. | Report ownership and dependency changes; respond to service-level alerts. | Cadence, retention and targets TBD. |
| Change and transition | Assess affected grants, trust, clients, versions and controls; communicate, stage, test and define rollback triggers. | Test compatibility, migrate and confirm access. | Plan and approval missing; revoked credentials may not be recoverable, so define replacement and recovery before change. |
| Exceptions and deprecation | Record scope, risk, compensating control, owner, approval and expiry; agree notice and retirement period. | Accept risk through authorised owner and migrate before retirement. | None approved; schedule TBD. |
| Offboarding | Revoke grants and trusts, preserve authorised audit records and verify removal. | Identify dependencies and hand over ownership. | Retention and deletion approvals missing. |

## Deployment and guardrails

There is no documented identity deployment root, component, version or
Terragrunt unit for this capability. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Future engineering must agree protected backend/state
ownership, deployment identity, versioned inputs, testing and recovery; state
and plans may be sensitive. Flat independent modules and cross-domain
composition only in that landing-zone root remain repository constraints.

| Requirement | Pattern and component | Root / entrypoint | Inputs and evidence |
| --- | --- | --- | --- |
| I-R01–I-R06 | No documented identity pattern or component. | None identified; landing zone not runnable. | Tenant, roles, trusts, state, versions and test results unverified; engineering owner. |

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| I-R03, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): transport and secure identity fallback | No identity-specific check identified. | No identity-specific policy or test identified. | No relevant identity-specific definition or assignment evidence. | [ACR admin check](../../../infra/policy-as-code/ACR.md) is ACR-only and does not check identity trusts, grants, TLS or secrets. Identity, security and policy owners must verify manually and commission controls. |
| I-R06, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): taggable resources | No identity-specific check identified. | No identity-specific policy or test identified. | No relevant definition or assignment evidence. | [VNet](../../../infra/policy-as-code/VNet.md) and [ACR](../../../infra/policy-as-code/ACR.md) tag checks are resource-scoped partial checks, not Entra or other resource coverage. Confirm tag support and allocation; governance/policy owners. |
| Applicable network dependencies, [GR-001](../../guardrails/GR-001-network-isolation.md) | No identity-path check identified. | No identity-path policy or test identified. | No relevant definition or assignment evidence. | ACR public-access check is not identity network-path coverage. Network and policy owners verify relevant flows separately. |

No commands were run, test revision or result is available, nor is live
assignment or enforcement evidenced. Coordinate controls through the
repository owner; do not infer them from a guardrail or similarly named file.

## Promotion gates and acceptance

Example gates only, subject to owner agreement; no approval is recorded.

| Gate | Required evidence | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, source provenance, contract, traceability and open risks reviewed. | Identity architect and repository owner; outstanding. |
| Architecture approval | Decisions, threat model, exceptions and responsibilities accepted separately. | Architecture, security, identity and operations; all outstanding. |
| Deployable | Pattern, root, versions, controls, tests and operational arrangements reviewed. | Engineering, security and operations; all outstanding. |
| Environment verification | Separately authorised scope, live access tests, assignments and operations handover. | Environment owner and security; not requested or performed. |

Architecture approval, deployability and environment verification are
distinct; no environment deployment is a prerequisite for architecture
approval or general deployability.

## Validation checklist

- [ ] Confirm source-of-truth, requirement targets, decisions and owner.
- [ ] Agree contract, trust boundaries, dependencies and interfaces.
- [ ] Complete threat model, test controls and accept residual risks.
- [ ] Verify five-pillar trade-offs and primary product sources.
- [ ] Verify patterns, roots, control lifecycle and versioned test evidence.
- [ ] Exercise onboarding, change, recovery and offboarding.
- [ ] Agree gates and record separate reviewer decisions.

## Open items

| ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| I-O01 | I-R01–I-R06, I-D01–I-D04 | No accepted requirements, service contract, targets or decision authority. | Repository and identity owners. | Agree requirements, owners and ADR; date TBD. | Open |
| I-O02 | I-R01–I-R04, I-T01–I-T03 | Product support, emergency access, threat model and residual risk not verified. | Security and identity owners. | Request evidence-verifier to check current primary sources; exercise controls and record acceptance; date TBD. | Open |
| I-O03 | I-R02, I-R05–I-R06 | No runbooks, capacity, monitoring or lifecycle agreements. | Operations and consumer owners. | Agree and rehearse; evidence and date TBD. | Open |
| I-O04 | I-R01–I-R06, GR-001–GR-003 | No relevant identity implementation, complete controls or test/assignment evidence. | Engineering and policy owners via repository owner. | Define scope, test revision and coverage; separately authorise any Azure validation. | Open |
| I-O05 | I-R01–I-R06 | Figure, service guide and shared traceability model missing. | Architecture owner. | Request diagram and agree model and source-of-truth; date TBD. | Open |

## Related artefacts and sources

- [Security patterns](../../patterns/security/README.md); identity service
  guide and selection guide not present.
- [ADR catalogue](../../adrs/README.md), [domain register](../../capabilities/azure-domain-register.yaml),
  [guardrails](../../guardrails/GR-002-encryption-and-tls.md) and
  [secrets platform design](secrets-key-management-platform.md).
- No workload composition or deployment evidence identified.
- [Microsoft identity and access guidance](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access):
  checked during authoring on 2026-12-08 as described in I-S02; not
  independently verified by the author.
- [I-S05] — [Mandatory multifactor authentication](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-mandatory-multifactor-authentication):
  checked 2026-12-08 as described in I-S05.
