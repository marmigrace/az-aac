---
type: reference-architecture
status: draft
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Container Registry technology platform

## Document information

| Field | Value |
| --- | --- |
| Status | Draft; not approved or verified end-to-end. ACR and networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml); network, security and governance dependencies |
| Owner | TBD |
| Last reviewed | 2026-12-08, repository sources and independent evidence-verifier review |

## Business need and platform outcome

The pilot requests a reusable, private registry capability with traceable
artifact release, independent of any deployment (SRC-001). The proposed
outcome is a shared service contract for build, release and runtime consumers,
not a completed application, pipeline or workload architecture. Business
targets and accountable sponsors are unverified.

## Applicability and boundaries

Use this design when consumers need an Azure registry and can supply approved
private connectivity, identity, release and operational dependencies. Assess
another design if CMK is mandatory, public access is needed, or the required
promotion path cannot be reconciled with the baseline. This is a proposed
single-registry service; multi-registry and workload compositions are external.
The [workload draft](private-acr-image-release.md) illustrates a consumer
flow but is not this platform RA.

Assumptions: eligible clients can resolve and reach both registry and data
endpoints, authenticate with authorised identities, and use approved digests
where supported. None is verified. Region, traffic, classification, availability
and compliance obligations are TBD. Owners must confirm them before use.

### Platform service contract

| Contract element | Proposed scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Build pushes; release records and verifies artifacts; runtimes pull. Registry login server and separately assigned identity are the intended interfaces. API/client versions and eligibility TBD. | All owners TBD; consumer agreements unverified. |
| Variants and prerequisites | One Premium private registry, with public access, admin, anonymous pull and trusted-services bypass disabled in module source. External endpoint, DNS, routes, identities, roles, tags and resource group required; no verified alternative variant. | Owners TBD; [pattern](../../patterns/containers/private-acr.md); no deployed evidence. |
| Service expectations | Availability, support hours, response times, SLO, RTO, RPO, capacity and retention are TBD; no commitment is offered. | Owner and agreement TBD. |
| Ownership and boundaries | Platform would manage the registry; network, identity, governance, release and consumer teams would provide their own dependencies. Exact hand-offs and escalation TBD. | All owners and acceptance TBD. |

The interface is proposed, not a service commitment. The module exposes the
registry ID and login server; it does not supply client credentials, a
pipeline, runtime, network or operational service. The root also requires
operator-supplied deployment inputs and protected state. Consumer eligibility,
repository tenancy and isolation, supported client/API versions, onboarding
and support channels, change notice and service hours remain undecided.
No availability, latency, throughput, capacity, incident response or
resolution time, recovery time or point, retention period, backup frequency,
budget or support target has been agreed. Owners must set and record targets
and measurement windows before accepting a service commitment; none is
implied by the checks below.

## Requirements and traceability

These are pilot-scoped architecture requirements, not independently approved
enterprise obligations. Guardrails are existing requirements; measurable
acceptance criteria are not agreed. Their source of truth is the linked file;
the pilot request is not a versioned repository record.

| Source ID | Source | Verification status |
| --- | --- | --- |
| SRC-001 | Public-safe pilot request: private registry platform, traceability, operations and evidence gaps | Request context, 2026-12-08; no separate approved requirements record |
| SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability reviewed for this proposal |
| SRC-003 | [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md) | Proposed, not accepted; not implementation evidence |
| SRC-004 | [Private ACR pattern](../../patterns/containers/private-acr.md) and its cited evidence | Planned; selected prior local checks reported, no Azure deployment |

| Requirement ID | Requirement and source | Target or acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| ACR-REQ-001 | Offer a registry interface and clear consumer boundaries (SRC-001) | Interface versions and acceptance TBD | Contract, DEC-001, [pattern](../../patterns/containers/private-acr.md) | Consumer access and hand-off tests unverified; owner TBD |
| ACR-REQ-002 | Control network access and private paths (SRC-002) | GR-001; approved flows and criteria TBD | DEC-001; endpoint and DNS external | Positive and negative DNS and connectivity tests missing; owner TBD |
| ACR-REQ-003 | Protect data and control identities (SRC-002) | GR-002; approved TLS and key requirements TBD | DEC-001; identity external | Encryption, TLS, roles and denied access unverified; owner TBD |
| ACR-REQ-004 | Record meaningful cost metadata (SRC-002) | GR-003 keys; approved values TBD | DEC-001, registry tags | Reconcile effective tags and costs; evidence missing; owner TBD |
| ACR-REQ-005 | Trace release artifacts (SRC-001, SRC-003) | Digest, provenance and release acceptance TBD | DEC-002; external release process | Verify copy and pull by digest where supported; no evidence; owner TBD |
| ACR-REQ-006 | Provide recoverable operations (SRC-001) | SLO, RTO, RPO and retention TBD | Operating model; recovery design missing | Recovery exercise and operational acceptance missing; owner TBD |
| ACR-REQ-007 | Manage capacity, performance and cost (SRC-001) | Demand, latency, throughput and budget TBD | Premium proposal, WAF assessment | Representative load and cost tests missing; owner TBD |

### Proposed acceptance criteria

These are observable review and test criteria derived from the requirements
above, not new approved obligations or numerical service targets. Each
reviewer and owner is proposed; agreement, evidence and outcomes are
unverified. Record the tested revision, configuration, method, result and
date with each evidence item. A local check cannot substitute for a live
integration or operational exercise.

| Requirement | Proposed criterion and evidence | Proposed accountable role |
| --- | --- | --- |
| ACR-REQ-001 | Contract identifies eligible consumers, interface versions, inputs, outputs, dependencies and support boundary. For each accepted consumer type, an integration record demonstrates authorised push or pull as applicable, and denied access for an unauthorised identity. | Container platform owner with consumer and identity owners |
| ACR-REQ-002 | Approved flow inventory covers build, release, runtime and management paths. For each applicable client network, record registry and data endpoint resolution and connectivity for approved paths and expected denials for unapproved paths; check endpoint approval, routes and public-access setting. | Network owner with security and consumer owners |
| ACR-REQ-003 | Security review records encryption and key choice, applicable transport baseline, role mode and per-identity permissions. Evidence demonstrates intended access and denied unauthorised access and verifies encryption and transport against the agreed baseline; test and resolve the GR-002 policy finding before assignment. | Security owner with identity and policy owners |
| ACR-REQ-004 | Compare the four GR-003 keys and effective values on each in-scope taggable resource against the approved catalogue; record any exceptions and reconcile attribution with the agreed cost allocation method. | Governance/FinOps owner with resource owners |
| ACR-REQ-005 | For each release path, retain the approved digest and provenance record and show that the runtime selects that digest where supported. If copying is selected, compare source and destination digests and demonstrate mismatch stops release. Record any unsupported client and its owner decision. | Release owner with consumer and security owners |
| ACR-REQ-006 | Runbook identifies incident routing, retention, recovery dependencies and authority. Exercise the selected recovery procedure and compare observed recovery and data loss with owner-agreed RTO and RPO; record outcome and operational acceptance. Until targets and procedure exist, this criterion cannot pass. | Operations owner with platform and consumer owners |
| ACR-REQ-007 | Record representative demand, cost scope, budget and agreed capacity, latency and throughput criteria. Compare representative measurements and cost allocation against those criteria; identify bottlenecks and remediation. No performance or cost threshold is yet agreed. | Platform capacity/FinOps owner with consumers |

The criteria identify evidence needed for the appropriate gate or
environment; they do not require a live deployment for architecture approval.
Test cases, representative clients, approval authority and the records that
will hold results require owner agreement.

| Artefact or record | Version or revision and provenance | Related IDs and verification |
| --- | --- | --- |
| Pilot requirements ACR-REQ-001–007 | This draft, 0.1; SRC-001–004 above | Criteria and owner agreement TBD. The [requirement register](../../requirements/acr.yaml) traces these as proposed requirements and adds ACR-REQ-008–011 |
| ADR-0002 | Dated 2026-12-07; [ADR record](../../adrs/0002-immutable-container-promotion-acr.md) is authoritative | ACR-REQ-005, DEC-002; Proposed |
| Pattern and module | Pattern 0.5; [module source](../../../infra/terraform/modules/containers/container-registry/main.tf), working tree revision TBD | ACR-REQ-001–005; actual deployment unverified |
| Guardrails and controls | [Control notes](../../../infra/policy-as-code/ACR.md), working tree revision TBD | ACR-REQ-002–004; partial checks, see lifecycle table |
| Test evidence | [Pattern test report](../../patterns/containers/private-acr.md#tests-and-validation), 2026-12-08; engineering and requester reports; tested revision and artefacts missing | Local tests are not cloud, integration or operational evidence |

## Platform architecture

### Topology and flows

**Logical platform diagram placeholder — pending.** Show the proposed registry
service boundary, external build/release and runtime consumers, and the
direction of authenticated push and pull flows. Its purpose is to explain
trust boundaries and platform responsibilities. Identify the externally
provided private endpoint, network paths, DNS, identities and permissions,
release process and monitoring; distinguish them from the registry component.
Show management and control flows where known and mark unknowns.

The logical and deployment diagrams remain pending; owner and date TBD.
The proposed flows below are not evidence of deployment or integration:

1. External build identity pushes an image to the registry over a
   separately provided private network and DNS path. The external release
   process records its digest and provenance.
2. The release process approves the recorded digest; where a copy is needed,
   an external mechanism must preserve and verify it before release. Stop on
   mismatch. The current import limitation is described below.
3. An external runtime identity resolves the registry and data endpoints,
   authenticates and pulls the approved digest where supported.
4. An authorised operator uses the management interface to manage the
   registry; external monitoring and governance consume independently
   configured signals and policy results. None is provisioned or verified by
   this architecture.

Trust transitions are build/release to network, network to registry data
plane, runtime to registry and operator to management plane. Identity,
network access and operational authority remain separate. The module source
is a baseline of intended configuration, not an observed deployed baseline;
regional topology and target state are unverified.

### Components, standards and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| ACR | Registry, ACR-REQ-001–007 | Registry login server, push/pull and management; [service guide](../../service-guides/containers/azure-container-registry.md) | Owner TBD; [module](../../../infra/terraform/modules/containers/container-registry/README.md) exists |
| Private endpoint and DNS | Private client paths, ACR-REQ-002 | Separate network and DNS services | Owner TBD; external and unverified |
| Identity and roles | Authorised access, ACR-REQ-003 | External identities and ACR authorisation mode | Owner TBD; not configured by module |
| Release and runtime | Artifact traceability, ACR-REQ-005 | External digest and provenance records; client support | Owner TBD; no integration evidence |
| Telemetry and governance | Operations and cost, ACR-REQ-004, 006–007 | External diagnostics, alerting, tags and policy | Owner TBD; no integration evidence |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Operator provides existing resource group, approved placement and subscription; platform and enterprise ownership TBD. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold, not composition. |
| Identity | Identity owner supplies identities and roles; consumers use their assigned identities. | Role mode, assignments and tests unverified. |
| Networking | Network owner supplies private endpoint, approval, routing and DNS; consumers validate their paths. | Reachability and DNS unverified. |
| Governance | Governance owner reviews tags, policy scope, assignment and exceptions. | No assignment or evaluated effect evidenced. |
| Monitoring | Operations owner supplies diagnostics, retention, alert routing and support. | Targets, integration and runbooks TBD. |

All roles above are proposed responsibilities, not assigned owners or
implemented enterprise integrations.

### Proposed hand-off records

| From → to | Input or output to hand over | Acceptance or unresolved boundary |
| --- | --- | --- |
| Landing-zone operator → platform and engineering | Resource group, approved placement, runtime subscription selection, backend and state ownership | Confirm access, state protection and resource ownership; no backend acceptance evidenced. |
| Platform → network; network → consumers | Registry ID, then endpoint approval, DNS and approved routes | Network owner records paths and resolution; consumers test their own networks. Cross-domain composition is not supplied. |
| Consumer → identity; identity → platform and consumer | Identity purpose and requested access, then role mode and assignments | Security reviews least privilege; each consumer tests allowed and denied access. Role mode and owners are undecided. |
| Platform and release → operations and consumers | Login server, release reference and provenance, support and escalation procedure | Release owner validates digest; operations accepts monitoring, retention and recovery responsibilities. No handover or runbook accepted. |
| Governance and policy → platform and operations | Tag catalogue, policy scope/effects, exceptions and compliance routing | Resource owners verify effective values; policy owner tests definitions and assignments. Neither assignment nor exception approval is evidenced. |

## Technical design and decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DEC-001 | ACR-REQ-001–004, 006–007 | Propose one Premium registry with private client paths and separate public-access disablement; operational dependencies remain external. Premium and networking add cost and complexity. | Proposed; [pattern](../../patterns/containers/private-acr.md), module source only; no approval or Azure validation. | TBD |
| DEC-002 | ACR-REQ-005 | Prefer recorded digest and provenance, verify any copy, pull by digest where supported; tags alone are insufficient. | [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md) **Proposed**, not approved or implemented. | TBD |

### Effects of the private baseline

Disabling public network access with the trusted-services bypass set to `None`
also blocks trusted Azure services, including Defender for Cloud, and
`az acr build` no longer works without a dedicated agent pool or a firewall
option ([ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
For ACR-REQ-001, 002 and 005, consumers cannot assume hosted builds or
service-side scanning. Security and build owners must choose and test an
alternative; any firewall opening or bypass change needs the GR-001 assessment
and exception process. None is designed or approved here.

### Promotion and encryption assessment

The pilot contains one registry: copying is only relevant if a separate
registry is required. For ACR-REQ-002 and 005, assess these external options
before selecting a multi-registry release path:

| Option | Fit and trade-off | Validation and decision |
| --- | --- | --- |
| Controlled copy by an external client over approved private paths | Keeps the module's bypass at `None`; needs a client with access to both registries, private DNS and routes, and authorised pull and push. Staging, bandwidth and operational ownership depend on the chosen tool. | Network and release owners must test both paths, permissions, manifest and destination digest, failure handling and any intermediate storage. No tool or private copy is implemented or verified here. |
| ACR-managed import with trusted-services bypass | Avoids operating a copy client, but adds a trusted-services network access path and conflicts with the fixed baseline. | Security and network owners assess the source and target restrictions and scope, and document rationale, compensating controls, accountable approver and review or expiry for any required GR-001 exception. Engineering must authorise any source change. No exception or change is approved. |

The module fixes `network_rule_bypass_option` to `None`. Microsoft
[import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images),
independently checked by the evidence-verifier on 2026-12-08, requires
trusted-services bypass for a network-restricted source or target. Thus
Azure-managed import involving this baseline registry is incompatible.
Bypass alone is insufficient: the limit is 50 manifests per imported image,
a source ACR must use its home-region/global endpoint, and a same-tenant source
with public access disabled uses its resource ID. Cross-tenant import from a
source with public access disabled is not supported.
An authorised change would need security assessment, engineering work and
any required guardrail exception; bypass is not private-only traffic. An
external controlled copy is an alternative to assess, not an implemented
capability. Test its identity, paths and destination digest.

For ACR-REQ-003 and GR-002, recommend service-managed encryption as the
repository default; use CMK only for a documented regulatory, contractual or
risk requirement. This is not a Microsoft mandate. ACR uses service-managed
encryption at rest by default and offers CMK for Premium, which must be enabled
at registry creation; the module does not support CMK. The evidence-verifier
checked [Microsoft's CMK guidance](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys)
on 2026-12-08. Assess key requirements before creation; if required, coordinate
an alternative design with the repository owner and establish key access,
rotation, recovery and availability responsibilities. Existing registries
requiring CMK need a separately assessed transition, not an assumed in-place
toggle. No minimum TLS version is verified. See the
[service guide](../../service-guides/containers/azure-container-registry.md).

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| One private registry | DEC-001, ACR-REQ-001–004 | Proposed baseline; private dependencies and recovery remain external. |
| Multiple registries | DEC-002, ACR-REQ-005–006 | Could support isolation or recovery; copying, cost and governance are external and unverified; import conflicts with fixed bypass. |
| Other registry | ACR-REQ-001 | Assess the [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md); separate design required. |
| Tags alone for release | DEC-002, ACR-REQ-005 | Not preferred: tags do not establish artifact identity or provenance. |

No exception is approved. Any exception needs documented scope, rationale,
compensation, accountable approver, review or expiry and evidence.

## Security and threat model

Assets include images, digests, provenance, credentials, registry configuration
and state. Trust boundaries and flows are described above. This preliminary
assessment is not an approved threat model or security review; a formal
assessment and residual-risk acceptance are missing. All owners are TBD.

| Threat / risk ID | Requirements and controls | Proposed mitigation | Evidence and residual risk |
| --- | --- | --- | --- |
| ACR-RISK-001: unauthorised network access or outage | ACR-REQ-002, GR-001 | Private paths, disabled public access and identity checks | Source setting only; DNS, routes and denied paths untested. Misrouting or outage remains; acceptance TBD. |
| ACR-RISK-002: credential misuse or insecure transport | ACR-REQ-003, GR-002 | Separate least-privilege identities, encryption and approved TLS | Admin check is partial; roles, encryption and TLS unverified. Compromise or non-compliance remains; acceptance TBD. |
| ACR-RISK-003: tampered or lost artifact | ACR-REQ-005–006, ADR-0002 | Record provenance and digest, verify copy, controlled locks and recovery | No pipeline, lock or recovery test. Digest does not prove trustworthy origin; locks are reversible. Acceptance TBD. |
| ACR-RISK-004: unsupported import workaround | ACR-REQ-002, 005 | Assess authorised bypass or controlled copy before adoption | Neither assessed nor tested; bypass expands trusted access. Acceptance TBD. |
| ACR-RISK-005: policy misconfiguration or incomplete tags | ACR-REQ-003–004, GR-002–003 | Test definitions and meaningful values before reliance | GR-002 omission/default issue unresolved; policies unassigned and partial. Acceptance TBD. |

## Pattern selection

| Requirement ID | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| ACR-REQ-001–004, 007 | [Private ACR](../../patterns/containers/private-acr.md), planned | One registry baseline | Endpoint, DNS, identity, policy and monitoring external; CMK unsupported. |
| ACR-REQ-005–006 | No release or recovery pattern identified | External processes needed | No verified promotion, recovery or platform operating design; owner TBD. |

## Well-Architected Framework and evidence

Platform-level assessment only, not a certification. Service recommendations
are in the [ACR guide](../../service-guides/containers/azure-container-registry.md);
see Microsoft's [WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars).
The independent evidence-verifier checked the specific product claims listed
in [sources](#related-artefacts-and-sources) on 2026-12-08. Other limits,
regional availability and the minimum TLS version remain unverified by that
review; it does not verify deployed configuration.

The [ACR overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access)
labels private endpoints preview, while the feature-specific
[private endpoint documentation](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
and [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits)
describe support without that qualifier. This is a source inconsistency, not
a definitive lifecycle status; verify the target scenario before adoption.
Microsoft-hosted Azure DevOps agents do not support private endpoints; use a
self-hosted agent with network line of sight where this integration is needed.
ACR permissions depend on the [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview);
actual mode, assignments and access remain unverified.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | ACR-REQ-006, DEC-001 | One registry and external paths do not establish recovery; targets and exercises missing. |
| Security | ACR-REQ-002–003, 005, DEC-001–002 | Isolation and identity are complementary; import bypass, TLS, provenance and partial controls require review. |
| Cost Optimization | ACR-REQ-004, 007, DEC-001 | Premium and private connectivity add cost; budget, utilisation and tag allocation unverified. |
| Operational Excellence | ACR-REQ-005–006, DEC-002 | Digest governance needs people and runbooks; monitoring, escalation and ownership missing. |
| Performance Efficiency | ACR-REQ-007, DEC-001 | Private path and tier capacity must meet load; demand, limits and load evidence TBD. |

## Operating model and consumer lifecycle

| Activity | Proposed platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree service scope, region, access and acceptance; coordinate registry and dependencies. | Provide demand, classification, approved tags, identity and path needs; test push/pull and denied access. | No onboarding runbook or accepted owner. |
| Operations | Monitor capacity, access, drift, retention and incidents; exercise recovery. | Provide telemetry and incident routing; consumer validates its client. | SLO, RTO, RPO, support hours and runbooks TBD. |
| Change and transition | Assess client, dependency, control and version impact; plan communications, migration and rollback. | Test compatibility and adoption; approve workload impact. | Plan, triggers and approvals missing. A bypass or CMK change is not a routine toggle in this module. |
| Exceptions and deprecation | Record risk, compensation, approver, expiry, notice and retirement plan. | Accept applicable risk and migrate clients. | No exception, schedule or approval recorded. |
| Offboarding | Revoke access and retire resources only after authorised retention and disposal review. | Identify required artifacts and confirm handover. | Retention and disposal evidence missing. |

State migration must be planned separately; do not point two independent state
files at the same resources. Rollback or recovery may be impossible after
irreversible deletion; test and approve safeguards before change.

## Deployment and guardrails

| Requirement IDs | Pattern and component | Root or entrypoint | Inputs, dependencies and evidence |
| --- | --- | --- | --- |
| ACR-REQ-001–004 | [Pattern](../../patterns/containers/private-acr.md), [module](../../../infra/terraform/modules/containers/container-registry/README.md) | [Single-service root](../../../infra/terraform/examples/container-registry/README.md); [Terragrunt unit](../../../infra/terragrunt/examples/container-registry/terragrunt.hcl) | Terraform root: 1.7+, locked azurerm 4.x; name, location, resource group, tags and runtime subscription. Terragrunt: Terraform 1.10.5, Terragrunt 0.72.9, existing operator-supplied Azure Storage backend. Root defaults to local state; shared state requires an approved protected backend. Backend owner and actual initialisation TBD. |
| ACR-REQ-002–003, 005–006 | External network, identity, release and operations | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) scaffold only | Cross-domain composition, dependencies, state responsibilities and integration validation missing; owner TBD. |

The component is not a deployment root. On 2026-12-08 the tag engineer
reported 8 Terraform mock, 11 OPA, 3 Checkov and 16 scanner tests passing,
and the whitespace fixture failing as expected. The requester independently
reported 16 scanner, 11 OPA and 3 Checkov Python unit tests passing on the
current working tree.
See the [pattern test report](../../patterns/containers/private-acr.md#tests-and-validation).
Earlier counts there are labelled historical. These were not rerun by this
author; no commit or tested revision was provided for the current working-tree
reruns, and engineer commands, tested revision and retained evidence are
missing. Local unit and mock tests do not prove Azure
behaviour. No Azure backend initialisation, deployment, policy assignment or
cloud evaluation occurred.

For an ACR plan scan, use the [scanner](../../../infra/policy-as-code/acr/scan_plan.py)
before either engine, as specified by the
[control notes](../../../infra/policy-as-code/ACR.md). It requires Terraform
show JSON format 1.2, `complete: true`, `errored: false`, and an independently
supplied, non-empty inventory of every exact managed ACR instance address.
It rejects targeted or deferred plans, ACR deletion-only changes, inventory
mismatches, unsupported addresses, and unknown or inconsistent policy
fields; no-op plans are accepted. It uses a trusted `terraform show -json`
and runs both engines on one private snapshot only after validation; all
three Checkov checks must pass for every expected ACR, with no skipped
checks or OPA denials. It is not inventory discovery or full guardrail
enforcement.

The scanner cannot verify saved-plan provenance, backend or target
subscription; the Terragrunt backend hook checks current working metadata,
not the backend embedded in a saved plan. Operators must independently
verify provenance and target backend, use a protected fresh plan, and not
apply an untrusted or stale plan. A fail-closed provenance workflow remains
missing; see the [backend guidance](../../../infra/terraform/examples/container-registry/README.md#working-directory-and-lockfile).

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy | Actual coverage, gap and owner |
| --- | --- | --- | --- | --- |
| ACR-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | [CKV_AAC_ACR_001](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) | [GR-001](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json) | Public access only; no endpoint, approval, DNS, routes or flow testing. Network and policy owners TBD. |
| ACR-REQ-003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | [CKV_AAC_ACR_002](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) | [GR-002](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json) | Admin disabled only; TLS, encryption, CMK and roles not checked. Policy owner TBD. |
| ACR-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | [CKV_AAC_ACR_003](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py) | [GR-003](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json) | Four required keys; local checks reject blank values. Azure Policy compares missing and empty values, with whitespace behaviour unverified. Approved or sensitive values and other resources are not checked. Governance and policy owners TBD. |

The definitions offer Audit, Deny or Disabled, default Audit; actual
assignment, scope and effect are unverified, as are Azure evaluation and
schema validation. The GR-002 `notEquals false` expression may deny an
omitted admin property under Deny even if a service default applies. This
security-review finding is **unanswered**, not an observed Azure result.
Before assignment, the policy owner must test omitted, false and true values
across supported API versions and intended request paths in non-production.
The module, Checkov and OPA source checks reject whitespace-only required
values but non-blank values with surrounding whitespace can pass; this does
not prove value quality. Checkov also rejects strings containing `${` as
potentially unresolved. The unchanged Azure definition has no explicit
whitespace-only comparison; its actual Azure behaviour needs testing.
Terraform key matching and Azure tag-key matching differ in case sensitivity.
Checkov source scans cannot resolve `var.tags`; an empty scan is not
compliance evidence. See [control notes](../../../infra/policy-as-code/ACR.md)
for scanner operation and remaining limitations.

## Promotion gates and acceptance

These are proposed gates, not an approved governance model. Names and
decision rights require agreement with the repository owner.

| Gate | Required evidence | Review and outcome |
| --- | --- | --- |
| Draft | Scope, sources, traceability and open risks | Architecture owner TBD; review unverified. |
| Architecture approval | Contract, criteria, integration and operating boundaries reviewed; threat assessment, decisions and any exceptions recorded | Proposed architecture, security, engineering and operations reviewers each record a dated decision; all unverified, open. This does not certify implementation. |
| Deployable | Versioned entrypoint and inputs, relevant local tests, control gaps, backend/provenance safeguards and operational arrangements reviewed for intended use | Proposed engineering, security and operations reviewers each record evidence and acceptance; unverified, open. Not proof of a deployed environment. |
| Environment verification | Separately authorised checks against applicable criteria for deployed configuration, client paths, identity, policy, release and operations | Proposed environment, network, security, operations and consumer owners record results; open, no deployment performed. |

## Validation checklist

- [ ] Agree contract, sources, requirements, targets and owners.
- [ ] Recheck current Microsoft sources and region, tier and client compatibility.
- [ ] Review threat model, partial controls, exceptions and residual risks.
- [ ] Verify endpoint, DNS, roles, TLS and positive and negative client paths.
- [ ] Resolve import and CMK constraints; test release and recovery.
- [ ] Independently establish exact ACR inventory and saved-plan provenance;
      run the mandatory plan scanner before relying on either engine.
- [ ] Verify tests, backend, policy assignment, effects and operational acceptance.
- [ ] Review all five WAF pillars, gates and separately required environment evidence.

## Open items

| Item ID | Related IDs | Gap or risk and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| ACR-OPEN-001 | All | Agree owners, source of truth, acceptance and service targets; define model traceability. | TBD; repository owner to coordinate | Agreements missing; open. |
| ACR-OPEN-002 | ACR-REQ-002–003 | Verify enterprise connectivity, identity, TLS and encryption, including negative tests. | TBD | Integration evidence missing; open. |
| ACR-OPEN-003 | ACR-REQ-003, GR-002 | Assess CMK need and resolve omitted/false/true policy finding before assignment. | TBD; security and policy roles | Design and non-production evaluation missing; open. |
| ACR-OPEN-004 | ACR-REQ-005, ADR-0002 | Decide and test release/copy path and digest handling; no bypass approval assumed. | TBD; release and security roles | Decision and test missing; open. |
| ACR-OPEN-005 | ACR-REQ-006–007 | Establish SLO, RTO, RPO, monitoring, recovery, load and cost targets and exercise them. | TBD; operations and consumer roles | Runbooks and test evidence missing; open. |
| ACR-OPEN-006 | All | Verify remaining product claims, TLS minimum, regional availability, limits and private endpoint lifecycle for the intended context. | TBD | Independent evidence-verifier review checked the specified claims on 2026-12-08; conflicting lifecycle sources and target environment unverified; open. |
| ACR-OPEN-007 | All | Complete logical and deployment diagrams, formal threat assessment, promotion reviews and versioned evidence. | TBD | Diagrams pending; no approval or tested deployment; open. |
| ACR-OPEN-008 | ACR-REQ-002–004 | Establish independently verified inventory and a fail-closed saved-plan provenance and backend workflow; coordinate with engineering. | TBD | Scanner and backend hook do not verify embedded backend or plan provenance; open. |
| ACR-OPEN-009 | ACR-REQ-001–007 | Decide consumer eligibility and repository isolation, interface/client versions, support and escalation channels, service targets and measurement windows; agree criteria and gate decision rights. | Proposed container platform and operations owners, repository owner to coordinate | Contract and reviewer agreements missing; open. |
| ACR-OPEN-010 | ACR-REQ-002–006 | Agree dependency hand-offs and accountable owners for network, identity, state, policy, release, monitoring and recovery, including offboarding and disposal authority. | Proposed platform owner with enterprise and consumer owners | Accepted hand-off records and runbooks missing; open. |

## Related artefacts and sources

- [ACR service guide](../../service-guides/containers/azure-container-registry.md);
  [pattern](../../patterns/containers/private-acr.md);
  [workload draft](private-acr-image-release.md).
- [Selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md);
  [ADR-0002, Proposed](../../adrs/0002-immutable-container-promotion-acr.md).
- Microsoft Learn, independently checked by the evidence-verifier on 2026-12-08:
  [private endpoints](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
  (Microsoft-hosted Azure DevOps agents do not support private endpoints;
  self-hosted agents need network line of sight);
  [import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images)
  (restricted-registry bypass, 50 manifests per imported image, source home-region/global
  endpoint and same-tenant resource ID and cross-tenant restrictions);
  [CMK](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys)
  (service-managed default, Premium CMK at creation);
  [RBAC roles](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview)
  (permissions depend on role mode);
  [image tagging](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version)
  (unique deployment tags and locking recommended; digest promotion is this
  repository's proposal).
- The verifier also identified the private endpoint lifecycle inconsistency
  between the [overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access),
  [feature-specific guidance](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
  and [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits).
- Earlier requester-reported checks covered private endpoint Premium support,
  separate public access and DNS, [authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [image locks](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock)
  and [service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus).
- Earlier evidence-verifier findings are summarised in the pattern. Neither
  documentation review establishes deployment, compliance or approval; no
  cloud evaluation occurred.
- Microsoft Learn sources were opened and checked 2026-12-08, including the
  private baseline effects above. Behaviour and limits remain unverified in
  Azure; recheck current guidance before implementation.
- [Runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md) and
  [requirement register](../../requirements/acr.yaml).
