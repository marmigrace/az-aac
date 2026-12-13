---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Container Registry technology platform

Azure Container Registry (ACR) is an Azure service that stores and serves
container images and related artefacts. This page is a recommended design for
one private ACR registry shared by build, release and runtime consumers. Use it
if you run that registry or depend on it. It is guidance, not a deployed or
approved service. To begin, go to [Start here](#start-here).

The [11 December Azure test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md)
created and removed a Premium registry. It did not create a private endpoint,
configure DNS or connect clients. Test those paths before relying on this design.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. ACR and networking work is partial and not yet verified end to end |
| Version | 0.1 |
| Domain | Containers, with network, security and governance dependencies |
| Owner | TBD |
| Last reviewed | 2026-12-08, repository sources and independent evidence-verifier review |

## Start here

1. Check that the design fits under [applicability](#applicability).
2. Make these decisions, in this order. The roles are recommended and nobody is
   assigned. TBD means to be decided.

   | Decision | Recommended role | Where to read |
   | --- | --- | --- |
   | Whether you need a customer-managed encryption key (CMK). **Fixed when the registry is created**, and this module does not support it | Security owner | [Encryption](#promotion-and-encryption-assessment) |
   | Registry name, region and resource group. **Changing any of them replaces the registry** | Platform owner | [Recovery](#recovery) |
   | How images are built, and the scan severity that blocks release | Security and build owners | [Private baseline](#effects-of-the-private-baseline) |
   | Role assignment mode, repository tokens and accepted token audience | Identity and security owners | [Identity and access](#identity-and-access) |
   | Whether and how images are copied between registries, and whether to disable export | Release, network and security owners | [Promotion](#promotion-and-encryption-assessment) |
   | Soft delete, retention and an image restore source | Operations owner with platform and consumer owners | [Recovery](#recovery) |
   | Break-glass release when your build pipeline is unavailable | Adopter decision, no role recommended | [Release protection](#release-and-artefact-protection) |

3. Collect the [runbook prerequisites](../../runbooks/acr.md#prerequisites). No
   runbook step has been tested.
4. Follow the
   [pattern deployment entrypoint](../../patterns/containers/private-acr.md#deployment-entrypoint).
5. Set the controls the module does not set: a private endpoint with DNS, a
   `CanNotDelete` lock and resource logs. See the
   [Container Registry standard](../../standards/container-registry.md). The
   standard also requires a Defender for Cloud CLI scan in the build pipeline
   before release ([runbook](../../runbooks/acr.md#release-an-image)).
6. Judge the result against the
   [acceptance criteria](#recommended-acceptance-criteria). It has worked only
   when each applicable criterion has recorded evidence.

## Problem

Build, release and runtime consumers need a reusable, private registry
capability with traceable artefact release, independent of any deployment
(SRC-001). Business targets and accountable sponsors are unverified.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable private registry with clear consumer boundaries | SRC-001 | Reference design assumption |
| Network isolation | SRC-002, GR-001 | Repository guardrail |
| Encryption and TLS | SRC-002, GR-002 | Repository guardrail |
| Admin account and anonymous pull | SRC-004, [ACR-STD-004 and ACR-STD-005](../../standards/container-registry.md) | Registry standard |
| Cost metadata | SRC-002, GR-003 | Repository guardrail |
| Traceable artefact release | SRC-001, SRC-003 | ADR-0002 (architecture decision record) is Recommended |
| Operability and recorded evidence gaps | SRC-001 | Reference design assumption |

GR means guardrail, a repository rule with policy checks. SRC identifies a
source listed under [requirements](#requirements-and-traceability).

## Benefits

Expected, not measured:

- one shared service contract for build, release and runtime consumers
- a registry baseline with public access, the admin account and anonymous pull
  disabled
- recorded ownership boundaries, control gaps and evidence needed.

The recommended outcome is a service contract, not a completed application,
pipeline or workload architecture.

## Scope

### Applicability

Use this design when consumers need an Azure registry and can supply approved
private connectivity, identity, release and operational dependencies. Assess
another design if any of these apply:

- a CMK is mandatory
- public access is needed
- geo-replication (copies of the registry in other regions) is needed
- more than one registry is needed
- the required promotion path cannot be reconciled with the baseline.

The design assumes eligible clients can:

- resolve and reach both the registry endpoint (the login server) and the data
  endpoint (which serves image layers)
- authenticate with authorised identities
- use approved digests where supported. A digest is the content hash that
  identifies one image.

None of these is verified. Region, traffic, classification, availability and
compliance obligations are TBD. Owners must confirm them before use.

### Inclusions

A recommended single-registry service: the registry, its consumer interface,
platform-level design choices, dependencies, control coverage and operating
boundaries.

### Exclusions

Multi-registry and workload compositions are external. So are the private
endpoint, Domain Name System (DNS) records, routes, identities, role
assignments, build and release pipelines, runtime, monitoring and policy
assignment. The [workload design](private-acr-image-release.md) illustrates a
consumer flow but is not this platform reference architecture.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Release and promotion path, including copy or import | ACR-REQ-005, 015–016, ACR-OPEN-004 | Release and security roles, TBD |
| Recovery design and exercise | ACR-REQ-006, 017–018, ACR-OPEN-005 | Operations role, TBD |
| Monitoring and alerting | ACR-REQ-006–007, 018–019, ACR-OPEN-005 | Operations role, TBD |
| Image build route and scanning pipeline for the private baseline | ACR-REQ-001–002, 005, 012, 016 | Security and build owners, TBD |
| Set the role assignment mode explicitly in the module | ACR-REQ-014 | Engineering role, TBD |
| Inventory and saved-plan provenance workflow | ACR-OPEN-008 | TBD |
| CMK design, only if a requirement is confirmed | ACR-REQ-003, ACR-OPEN-003 | Security role, TBD |
| Lock, purge and retention operations | ACR-REQ-010, 017, 021 | Platform and release roles, TBD |
| Tag catalogue and cost reconciliation | ACR-REQ-011, 022 | Governance/FinOps role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Build pushes. Release records and verifies artefacts. Runtimes pull. The registry login server and a separately assigned identity are the intended interfaces. API and client versions and eligibility are TBD. | All owners TBD. Consumer agreements unverified. |
| Variants and prerequisites | One Premium private registry. Module source disables public access, the admin account, anonymous pull and the trusted-services bypass (which lets some Azure services pass network rules). External endpoint, DNS, routes, identities, roles, tags and resource group required. No verified alternative variant. | Owners TBD. [Pattern](../../patterns/containers/private-acr.md). Private connectivity remains untested. |
| Service expectations | Availability, support hours, response times, service level objective (SLO), recovery time objective (RTO), recovery point objective (RPO), capacity and retention are TBD. No commitment is offered. | Owner and agreement TBD. |
| Ownership and boundaries | The platform team would manage the registry. Network, identity, governance, release and consumer teams would provide their own dependencies. Exact hand-offs and escalation TBD. | All owners and acceptance TBD. |

The interface is recommended, not a service commitment. The module exposes the
registry ID and login server. It does not supply client credentials, a
pipeline, runtime, network or operational service. The Terraform root also
requires operator-supplied deployment inputs and protected state.

These remain undecided: consumer eligibility, repository tenancy and isolation,
supported client and API versions, onboarding and support channels, change
notice and service hours.

No target has been agreed for availability, latency, throughput, capacity,
incident response or resolution time, recovery time or point, retention period,
backup frequency, budget or support. Owners must set and record targets and
measurement windows before accepting a service commitment. None is implied by
the checks below.

## Requirements and traceability

The IDs describe the reusable design. The linked guardrails define the
repository controls. Record local service targets, owners, evidence and
approval in the adopting organisation's requirements register.

| Source ID | Source | Verification status |
| --- | --- | --- |
| SRC-001 | Design scope for a shared private registry | The original request is not a versioned or approved requirements record |
| SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability reviewed for this recommendation |
| SRC-003 | [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) | Recommended, not accepted. Not implementation evidence |
| SRC-004 | [Private ACR pattern](../../patterns/containers/private-acr.md) and its cited evidence | Module available. The Azure test covered a registry without its private access path |

TLS means Transport Layer Security. DEC identifies a
[decision](#variants-and-key-decisions) in this document.

| Requirement ID | Requirement and source | Target or acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| ACR-REQ-001 | Offer a registry interface and clear consumer boundaries (SRC-001) | Interface versions and acceptance TBD | Contract, DEC-001, [pattern](../../patterns/containers/private-acr.md) | Consumer access and hand-off tests unverified. Owner TBD |
| ACR-REQ-002 | Reach the registry over private paths (SRC-002) | GR-001. Approved flows and criteria TBD | DEC-001. Endpoint external | Positive and negative connectivity tests missing. Owner TBD |
| ACR-REQ-003 | Encrypt registry data at rest (SRC-002) | GR-002. Approved key requirements TBD | DEC-001. Service default | Encryption unverified. Owner TBD |
| ACR-REQ-004 | Record meaningful cost metadata (SRC-002) | GR-003 keys. Approved values TBD | DEC-001, registry tags | Reconcile effective tags and costs. Evidence missing. Owner TBD |
| ACR-REQ-005 | Record release digest and provenance (SRC-001, SRC-003) | Record and release acceptance TBD | DEC-002. External release process | No release record evidence. Owner TBD |
| ACR-REQ-006 | Agree recovery objectives (SRC-001) | SLO, RTO and RPO TBD | Operating model. Recovery design missing | Agreement missing. Owner TBD |
| ACR-REQ-007 | Size for demand and performance (SRC-001) | Demand, latency and throughput TBD | Premium recommendation, WAF assessment | Representative load tests missing. Owner TBD |
| ACR-REQ-008 | Disable public network access (SRC-002, SRC-004) | Setting disabled | DEC-001, module setting | See the [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) for the value read back. |
| ACR-REQ-009 | Disable the admin account (SRC-004) | Setting disabled | DEC-001, module setting | See the [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) for the value read back. |
| ACR-REQ-010 | Lock tag and manifest of approved content (SRC-003) | Content in scope TBD | DEC-002. External release process | Lock state untested. Owner TBD |
| ACR-REQ-011 | Use catalogue tag values (SRC-002) | Approved catalogue TBD | DEC-001, registry tags | No value check. Owner TBD |
| ACR-REQ-012 | Resolve registry and data endpoints privately (SRC-002) | GR-001. Intended client networks TBD | DEC-001. DNS external | Resolution tests missing. Owner TBD |
| ACR-REQ-013 | Encrypt registry data in transit (SRC-002) | GR-002. Approved TLS baseline TBD | DEC-001. Service endpoint | TLS unverified. Owner TBD |
| ACR-REQ-014 | Limit identity access to what tasks need (SRC-001, SRC-003) | Role mode and permissions TBD | DEC-001. Identity external | Roles and denied access unverified. Owner TBD |
| ACR-REQ-015 | Verify the digest of any copy (SRC-003) | Applies only where content is copied | DEC-002. External release process | No copy test. Owner TBD |
| ACR-REQ-016 | Deploy by approved digest where supported (SRC-003) | Supported runtimes TBD | DEC-002. External release process | No pull-by-digest evidence. Owner TBD |
| ACR-REQ-017 | Apply an agreed retention period (SRC-001) | Retention period TBD | Operating model. Retention design missing | No retention evidence. Owner TBD |
| ACR-REQ-018 | Test the recovery procedure (SRC-001) | Exercise against ACR-REQ-006 objectives | Operating model. Recovery design missing | Recovery exercise missing. Owner TBD |
| ACR-REQ-019 | Keep cost within budget (SRC-001) | Budget TBD | Premium recommendation, WAF assessment | Cost evidence missing. Owner TBD |
| ACR-REQ-020 | Disable anonymous pull (SRC-004) | Setting disabled | DEC-001, module setting | See the [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) for the value read back. |
| ACR-REQ-021 | Document lock, purge and retention authority (SRC-003) | Authorised roles TBD | DEC-002. Operating model | No authority record. Owner TBD |
| ACR-REQ-022 | Reconcile tags with cost reporting (SRC-002) | Allocation method TBD | DEC-001, registry tags | No reconciliation evidence. Owner TBD |

### Recommended acceptance criteria

These are observable review and test criteria derived from the requirements
above, not new approved obligations or numerical service targets. Each
reviewer and owner is recommended. Agreement, evidence and outcomes are
unverified. Record the tested revision, configuration, method, result and
date with each evidence item. A local check cannot substitute for a live
integration or operational exercise.

| Requirement | Recommended criterion and evidence | Recommended accountable role |
| --- | --- | --- |
| ACR-REQ-001 | Contract identifies eligible consumers, interface versions, inputs, outputs, dependencies and support boundary. For each accepted consumer type, an integration record demonstrates authorised push or pull as applicable, and denied access for an unauthorised identity. | Container platform owner with consumer and identity owners |
| ACR-REQ-002 | Approved flow inventory covers build, release, runtime and management paths. For each applicable client network, record connectivity for approved paths and expected denials for unapproved paths. Check endpoint approval and routes. | Network owner with security and consumer owners |
| ACR-REQ-003 | Security review records the encryption-at-rest and key choice and verifies the deployed configuration against the agreed baseline. | Security owner |
| ACR-REQ-004 | Compare the four GR-003 keys and effective values on each in-scope taggable resource against the approved catalogue. Record any exceptions and reconcile attribution with the agreed cost allocation method. | Governance/FinOps owner with resource owners |
| ACR-REQ-005 | For each release path, retain the approved digest and provenance record. | Release owner with security owner |
| ACR-REQ-006 | Owner-agreed RTO and RPO are recorded. Until they exist, this criterion cannot pass. | Operations owner with platform and consumer owners |
| ACR-REQ-007 | Record representative demand and agreed capacity, latency and throughput criteria. Compare representative measurements against them. Identify bottlenecks and remediation. No performance threshold is yet agreed. | Platform capacity owner with consumers |
| ACR-REQ-008 | The deployed registry shows public network access disabled. | Platform owner with security owner |
| ACR-REQ-009 | The deployed registry shows the admin account disabled. Test and resolve the GR-002 policy finding before assignment. | Platform owner with policy owner |
| ACR-REQ-010 | For approved release content, both the tag and the manifest show the intended lock attributes. | Release owner |
| ACR-REQ-011 | Compare effective tag values with the approved catalogue and record exceptions. | Governance owner with resource owners |
| ACR-REQ-012 | For each intended client network, registry and data endpoint names resolve to private endpoint addresses. | Network owner with consumer owners |
| ACR-REQ-013 | Observed client connections meet the agreed transport baseline, and connections below it are refused where the service allows that test. | Security owner |
| ACR-REQ-014 | Role mode and per-identity permissions are recorded. Intended access succeeds and access beyond the task is denied. | Identity owner with security owner |
| ACR-REQ-015 | Where content is copied, source and destination digests match and a mismatch stops the release. | Release owner |
| ACR-REQ-016 | The runtime selects the approved digest where supported. Record any unsupported client and its owner decision. | Release owner with consumer owners |
| ACR-REQ-017 | The agreed retention period is recorded, and release content within it remains available. | Operations owner with release owner |
| ACR-REQ-018 | Runbook identifies incident routing, recovery dependencies and authority. Exercise the procedure, compare observed recovery and data loss with the agreed RTO and RPO, and record operational acceptance. | Operations owner with platform and consumer owners |
| ACR-REQ-019 | Compare allocated registry cost with the agreed budget. No budget is yet agreed. | FinOps owner |
| ACR-REQ-020 | The deployed registry shows anonymous pull disabled. | Platform owner with security owner |
| ACR-REQ-021 | A record names who may lock, unlock, purge and set retention for release content. | Platform owner with release owner |
| ACR-REQ-022 | Cost reporting attributes registry cost according to the effective tag values and the agreed allocation method. | FinOps owner with resource owners |

Some lines of the
[Container Registry standard](../../standards/container-registry.md) have no
requirement ID here. Record these as acceptance evidence too:

- ACR-STD-001: the deployed registry uses the Premium tier. No exception is
  allowed. The module sets it, and no policy check covers it.
- ACR-STD-006: the deployed registry sends its resource logs to a Log Analytics
  workspace. No exception is allowed. You set it, and no policy check covers it.
- ACR-STD-007: the deployed registry has a `CanNotDelete` lock. No exception is
  allowed. You set it, and no policy check covers it.
- ACR-STD-009: the build pipeline scans each image with the Defender for Cloud
  CLI before release, and findings above the security owner's severity block it.
  The only exception is a non-production environment where the security owner
  accepts the risk. You set it, and no policy check covers it. See the
  [private baseline](#effects-of-the-private-baseline).

The criteria identify evidence needed for the appropriate gate or
environment. They do not require a live deployment for architecture approval.
Test cases, representative clients, approval authority and the records that
will hold results require owner agreement.

| Artefact or record | Version or revision and provenance | Related IDs and verification |
| --- | --- | --- |
| Design requirements ACR-REQ-001–022 | This design, 0.1. SRC-001–004 above | Criteria and owner agreement TBD. The [resource standard](../../standards/container-registry.md) lists ACR-REQ-002, 004, 008, 009 and 020 as the former IDs of ACR-STD musts. It lists the other IDs under Also required, as this repository's own requirements, not Microsoft recommendations |
| ADR-0002 | Dated 2026-12-07. The [ADR record](../../standards/decisions/0002-immutable-container-promotion-acr.md) is authoritative | ACR-REQ-005, 010, 013–016, 021, DEC-002. Recommended |
| Pattern and module | Pattern 0.5. [Module source](../../../infra/terraform/modules/containers/container-registry/main.tf), standalone registry tested at commit `013890e` | ACR-REQ-001, 004, 008–009, 020. Standalone registry verified in the [11 December Azure test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md). Private connectivity and end-to-end release unverified |
| Guardrails and controls | [Control notes](../../../infra/policy-as-code/ACR.md), working tree revision TBD | ACR-REQ-004, 008–009, 020. Partial checks, see the [pattern mapping](../../patterns/containers/private-acr.md#guardrail-lifecycle-mapping) |
| Test evidence | [Pattern test report](../../patterns/containers/private-acr.md#tests-and-validation) (2026-12-08 local reports), [11 December Azure test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) and [12 December diagnostics exercise](../../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md) (stopped before login) | Local tests and standalone registry runs do not establish private client integration, log delivery or operational evidence |

## Diagrams

Both views are recommendations, not evidence of deployment or integration.
Version 0.1, 2026-12-08, owner TBD. They have not been rendered or visually
reviewed, and use generic shapes rather than Azure icons.

Legend: "In source" and a thick border mean the item exists in repository
code. "External" means another party must provide it. "Recommended" and a dashed
border mean it is not designed or configured. Dotted arrows are management,
record or evaluation flows.

### Context and logical view

**ACR platform, context and logical view.** The registry was tested separately. The client paths shown here still need verification.
[Source](../../diagrams/acr-platform-logical.mmd).

```mermaid
flowchart LR
  subgraph clients["Trust boundary: consumer networks (external)"]
    build["External: build client"]
    release["External: release process"]
    runtime["External: runtime"]
  end

  subgraph vnet["Trust boundary: virtual network (external)"]
    subgraph subnet["Private endpoint subnet"]
      pe["External: private endpoint"]
    end
  end

  subgraph service["Trust boundary: Azure Container Registry service, outside the subnet"]
    acr["Premium registry: tested component"]
  end

  subgraph enterprise["Enterprise services (external)"]
    dns["External: private DNS"]
    identity["External: identities and role assignments"]
    monitor["Recommended: monitoring and alerting"]
    governance["Recommended: policy assignment"]
  end

  operator["External: authorised operator"]
  record["Recommended: digest and provenance record"]

  build -->|"push image"| pe
  release -->|"verify digest"| pe
  runtime -->|"pull by digest"| pe
  pe -->|"Private Link connection"| acr
  clients -->|"resolve registry and data endpoint names"| dns
  clients -->|"authenticate"| identity
  release -.->|"record digest"| record
  operator -.->|"manage through management plane"| acr
  acr -.->|"send signals"| monitor
  governance -.->|"evaluate configuration"| acr

  classDef insource stroke-width:4px
  classDef external stroke-width:1px
  classDef recommended stroke-dasharray:4 4
  class acr insource
  class build,release,runtime,pe,dns,identity,operator external
  class monitor,governance,record recommended
```

Text description: external build, release and runtime clients resolve names
through private DNS, authenticate with external identities, and reach the
registry service through a private endpoint. The endpoint is in a subnet. The
registry service is outside it. An operator manages the registry. Monitoring,
policy assignment and the digest record are recommendations.

Provenance is the record of where an image came from and how it was built. The
recommended flows are:

1. An external build identity pushes an image to the registry over a
   separately provided private network and DNS path. The external release
   process records its digest and provenance.
2. The release process approves the recorded digest. Where a copy is needed,
   an external mechanism must preserve and verify it before release. Stop on
   mismatch. See the [import limitation](#promotion-and-encryption-assessment).
3. An external runtime identity resolves the registry and data endpoints,
   authenticates and pulls the approved digest where supported.
4. An authorised operator uses the management interface to manage the
   registry. External monitoring and governance consume independently
   configured signals and policy results. None is provisioned or verified by
   this architecture.

Trust transitions are build/release to network, network to registry data
plane, runtime to registry and operator to management plane. Identity,
network access and operational authority remain separate.

### Deployment view

**ACR platform, deployment view.** The registry was tested separately. The client paths shown here still need verification.
[Source](../../diagrams/acr-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph workstation["Trust boundary: operator environment (external)"]
    operator["External: authorised operator"]
    root["In source: Terraform single-service root"]
    module["In source: container registry module"]
    scanner["In source: plan scanner"]
  end

  subgraph subscription["Trust boundary: Azure subscription, selected at run time, region TBD"]
    subgraph rg["External: existing resource group"]
      acr["Premium registry: tested component"]
    end
  end

  subgraph supplied["Externally supplied: subscription placement is an adopter input"]
    state["External: protected state backend"]
    subgraph vnet["External: virtual network"]
      subgraph subnet["Private endpoint subnet"]
        pe["External: private endpoint"]
      end
    end
    dns["External: private DNS"]
    policy["Recommended: Azure Policy assignment"]
  end

  arm["External: Azure management plane"]

  operator -->|"run"| root
  root -->|"call"| module
  operator -->|"scan saved plan"| scanner
  root -->|"read and write state"| state
  root -->|"send approved changes"| arm
  arm -->|"create or update"| acr
  pe -->|"Private Link connection"| acr
  dns -.->|"resolve to"| pe
  policy -.->|"evaluate requests"| arm

  classDef insource stroke-width:4px
  classDef external stroke-width:1px
  classDef recommended stroke-dasharray:4 4
  class root,module,scanner,acr insource
  class operator,arm,state,pe,dns external
  class policy recommended
```

Text description: an operator runs the Terraform root, which calls the
module, and separately scans the saved plan. Approved
changes go through the Azure management plane to a registry in an existing
resource group. The private endpoint, DNS, virtual network and state backend
are provided externally. Their placement, the subscription layout and the
region are TBD. The root declares a partial AzureRM backend, so the operator
supplies the backend settings at `terraform init`.

The module source is a baseline of intended configuration, not an observed
deployed baseline. Regional topology and target state are unverified.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| DEC-001 | ACR-REQ-001–004, 006–009, 011–014, 017–020, 022 | Recommend one Premium registry with private client paths and public access disabled separately. Operational dependencies remain external. Premium and networking add cost and complexity. | Recommended. [Pattern](../../patterns/containers/private-acr.md). Standalone registry tested on 11 December 2026. No approval or end-to-end Azure validation. | TBD |
| DEC-002 | ACR-REQ-005, 010, 015–016, 021 | Prefer a recorded digest and provenance, verify any copy, and pull by digest where supported. Tags alone are insufficient. | [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) **Recommended**, not approved or implemented. | TBD |

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| One private registry | DEC-001, ACR-REQ-001–004, 008–009, 012–014, 020 | Recommended baseline. Private dependencies and recovery remain external. |
| Multiple registries | DEC-002, ACR-REQ-005–006, 015, 018 | Could support isolation or recovery. Copying, cost and governance are external and unverified. Azure-managed import conflicts with the fixed bypass. |
| Geo-replication | ACR-REQ-006, 018–019 | Premium feature that keeps registry data available from the other replica regions during a regional outage. If the home region is down, management operations and ACR Tasks are unavailable. The module does not support it. Each replica region is billed, with transfer charges between regions. It is not an independent recovery point for deleted or corrupted artefacts ([reliability in ACR](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-registry)). |
| Other registry | ACR-REQ-001 | Assess the [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md). A separate design is required. |
| Tags alone for release | DEC-002, ACR-REQ-005, 015–016 | Not preferred: tags do not establish artefact identity or provenance. |

No exception is approved. Any exception needs documented scope, rationale,
compensation, accountable approver, review or expiry and evidence.

## Platform design

### Building blocks and interfaces

| Building block | Platform role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| ACR | Registry, ACR-REQ-001–022 | Registry login server, push/pull and management. [Container Registry standard](../../standards/container-registry.md) | Owner TBD. The [module](../../../infra/terraform/modules/containers/container-registry/README.md) exists |
| Private endpoint and DNS | Private client paths, ACR-REQ-002, 012 | Separate network and DNS services | Owner TBD. External and unverified |
| Identity and roles | Authorised access, ACR-REQ-014 | External identities and ACR authorisation mode | Owner TBD. Not configured by the module |
| Release and runtime | Artefact traceability, ACR-REQ-005, 010, 015–016, 021 | External digest and provenance records, client support | Owner TBD. No integration evidence |
| Telemetry and governance | Operations and cost, ACR-REQ-004, 006–007, 011, 017–019, 022 | External diagnostics, alerting, tags and policy | Owner TBD. No integration evidence |

### Tiers and capacity

Premium is chosen for private endpoint support. Check current regional
availability, limits, pricing and the private endpoint and DNS design before
adoption ([service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus),
[private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
Demand, capacity, latency, throughput and budget are TBD (ACR-REQ-007, 019).
The platform capacity and FinOps owner with consumers must set them.

Request rate limits apply per registry and, for most operation categories, per
identity per registry. Excess requests receive HTTP 429 with `Retry-After`.
Microsoft describes the published rates as approximate, with no service level
agreement (SLA), and warns of lower throughput during a sudden ramp from a low
baseline
([SKU features and limits](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-skus)).
For scale-out:

1. Include shared pull identities, signature lookups and scanners in load tests.
2. Honour `Retry-After`, back off with jitter and stagger large deployments.
3. Monitor throttled `Transactions`.

### Networking

The network owner supplies the private endpoint, approval, routes and DNS.
Provide DNS records for both the registry and data endpoints for intended
clients ([Private Endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns)).
A private endpoint does not itself disable public access, so disable it
separately. Test resolution and reachability from each client network,
including expected denials.

Microsoft-hosted Azure DevOps agents do not support private endpoints. Use a
self-hosted agent with network line of sight where this integration is needed
([private endpoints](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)).

The [ACR overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access)
labels private endpoints preview. The feature-specific
[private endpoint documentation](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
and [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits)
describe support without that qualifier. This is a source inconsistency, not
a definitive lifecycle status. Verify the target scenario before adoption.

### Effects of the private baseline

The baseline disables public network access and sets the trusted-services
bypass to `None`. Plan for the following effects
([ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)):

- Users outside the connected network cannot list repositories or tags through
  the portal, CLI or other tools. An Azure role alone cannot provide a route.
  Give developers, pipeline runners and emergency operators a private path.
  Test DNS, listing and the required push or pull from each location.
- Services that rely on the trusted-services bypass cannot use that route.
- `az acr build` no longer works without a dedicated agent pool or a firewall
  option.

For ACR-REQ-001, 002 and 005, use a build runner with private network
access. Record the digest returned by the push. Match the scan and release
approval to that digest, then verify that the runtime can pull it. If you need ACR Tasks, assess a
dedicated agent pool and prove connectivity in your region before adoption. Any firewall opening or bypass change
needs the GR-001 assessment and exception process. None is designed or approved
here.

**Scanning route.** The registry stays private. The build pipeline scans each
image with the Microsoft Defender for Cloud CLI before release, and findings
above a severity the security owner sets block release (ACR-STD-009). This is
the repository owner's decision. The only exception is a non-production
environment where the security owner accepts the risk.

The CLI runs in CI/CD pipelines and terminals, scans container images, uploads
results to Defender for Cloud, and returns exit codes for pipeline gating. It
authenticates with an Azure DevOps or GitHub connector, or with a token. Microsoft documents these capabilities. The adopting team still needs to test its
connector, private network path, scan result and release gate
([Defender CLI](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-cli-overview)).
No pipeline is supplied or tested.

Two points are open (ACR-OPEN-011):

- Microsoft pages disagree about agentless scanning of a private registry. One
  says a network-restricted registry needs "allow trusted Microsoft services"
  ([scan images](https://learn.microsoft.com/azure/container-registry/scan-images-defender)).
  Another says private registries get access automatically
  ([network access](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-containers-network-access)).
  With bypass set to `None`, verify that Defender produces an assessment for a
  known private image digest before relying on agentless scanning.
- Pre-release scanning does not cover vulnerabilities disclosed after release.
  Keep an inventory of deployed digests and schedule rescans of retained
  approved images through a private runner if agentless assessment cannot be
  demonstrated. Route new findings to the image owner for triage, rebuild,
  re-approval and rollout. The security owner chooses the rescan interval and
  remediation objectives. Test this path without opening public access.

### Identity and access

Prefer managed identity where supported, with separate build/push, promotion
and runtime/pull permissions and no admin credentials (repository
recommendation, see
[ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication)).
ACR permissions depend on the
[role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview).
The actual mode, assignments and access remain unverified.

With the admin account disabled, you cannot use the Azure portal flow that
deploys an image from the registry directly to Azure App Service, Azure
Container Instances or Azure Container Apps
([ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication)).
Deploy those consumers with an identity, using the command line or
infrastructure code, and test it.

**Repository tokens.** ACR also offers repository-scoped tokens that do not use
Microsoft Entra ID
([ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication)).
Disabling the admin account does not block them, and no repository check covers
them. This design does not include them. The security owner decides whether to
permit them. If permitted, we recommend requiring expiry, rotation, secret
storage and access review.

**Repository-scoped permissions.** The *RBAC Registry + ABAC Repository
Permissions* mode combines role-based access control (RBAC) with
attribute-based access control (ABAC). It allows role conditions on repository
names or prefixes
([ABAC permissions](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-abac-repository-permissions)).
Microsoft says this mode will become the default and gives no date. It
recommends migrating existing registries to it. Limits to assess:

- `AcrPull`, `AcrPush` and `AcrDelete` are not honoured, and Owner, Contributor
  and Reader give no image access
- an assignment without a condition is registry-wide, and the separate catalogue
  lister role cannot be scoped
- ACR Tasks and quick builds lose default access, and ACR Transfer is not
  supported
- switching an existing registry rejects cached credentials until clients
  refresh them.

The mode and repository naming are adopter decisions. The module does not set
the mode. If you stay on RBAC-only mode, record it as a justified deviation from
Microsoft's recommendation.

**ARM-audience tokens.** A registry accepts Microsoft Entra tokens scoped to
Azure Resource Manager (ARM) as well as tokens scoped to ACR, by default.
Microsoft recommends accepting only ACR-scoped tokens. However, App Service
image pulls rely on ARM-scoped credentials and fail when the setting is
disabled
([authentication scopes](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-disable-authentication-as-arm),
[App Service custom containers](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container)).
Container Apps also requires the registry to
[allow ARM audience tokens for managed identity pulls](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull).
No equivalent statement for Azure Kubernetes Service (AKS) was found in the
pages checked. Test every pulling service before changing it.

### Promotion and encryption assessment

**`az acr import`, the Azure-managed import, does not work with this baseline
registry as source or target.** Microsoft
[import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images),
independently checked by the evidence-verifier on 2026-12-08, requires
trusted-services bypass for a network-restricted source or target. The module
fixes `network_rule_bypass_option` to `None`.

This design uses one registry, so copying is only relevant if a separate
registry is required. For ACR-REQ-002 and 005, assess these external options
before selecting a multi-registry release path. If neither is approved, stop:
no copy path exists.

| Option | Fit and trade-off | Validation and decision |
| --- | --- | --- |
| Controlled copy by an external client over approved private paths | Keeps the module's bypass at `None`. Needs a client with access to both registries, private DNS and routes, and authorised pull and push. Staging, bandwidth and operational ownership depend on the chosen tool. | Network and release owners must test both paths, permissions, manifest and destination digest, failure handling and any intermediate storage. No tool or private copy is implemented or verified here. |
| ACR-managed import with trusted-services bypass | Avoids operating a copy client, but adds a trusted-services network access path and conflicts with the fixed baseline. | Security and network owners assess the source and target restrictions and scope. For any required GR-001 exception they document rationale, compensating controls, accountable approver and review or expiry. Engineering must authorise any source change. No exception or change is approved. |

These restrictions matter only if an exception allows managed import. The bypass
alone is not enough
([import guidance](https://learn.microsoft.com/azure/container-registry/container-registry-import-images)):

- the limit is 50 manifests per imported image
- a source ACR must use its home-region (global) endpoint
- a same-tenant source with public access disabled is specified by its resource
  ID
- cross-tenant import from a source with public access disabled is not
  supported.

An authorised change would need security assessment, engineering work and any
required guardrail exception. The bypass is not private-only traffic. An
external controlled copy is an alternative to assess, not an implemented
capability. Test its identity, paths and destination digest.

**Encryption at rest.** For ACR-REQ-003 and 013 and GR-002, we recommend
service-managed encryption as the repository default. Use a CMK only for a
documented regulatory, contractual or risk requirement. This is not a Microsoft
mandate. ACR uses service-managed encryption at rest by default and offers CMK
for Premium, which must be enabled at registry creation. The module does not
support CMK. The evidence-verifier checked
[Microsoft's CMK guidance](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys)
on 2026-12-08.

Assess key requirements before creation. If a CMK is required, coordinate an
alternative design with the repository owner and establish key access, rotation,
recovery and availability responsibilities. Existing registries requiring CMK
need a separately assessed transition, not an assumed in-place toggle.

**Encryption in transit.** ACR
[supports access over HTTPS](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access),
but no ACR-specific minimum TLS statement was found. The minimum TLS version is
unverified: test the approved baseline and client identity. See the
[Container Registry standard](../../standards/container-registry.md).

**Disabling export.** A Premium registry with public access disabled can also
disable artefact export. This blocks import of its content into another registry
and blocks export pipelines. Authorised clients on the network can still pull
([data loss prevention](https://learn.microsoft.com/en-us/azure/container-registry/data-loss-prevention)).
Export is enabled by default. Check the promotion and backup routes before
disabling it.

### Release and artefact protection

Record each approved digest and its provenance, and deploy by digest where
supported (DEC-002, Recommended). A digest identifies content but does not
establish trusted provenance. Microsoft recommends unique deployment tags and
locking in its
[tagging guidance](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version).
Digest promotion is the repository's recommendation.

Protect approved artefacts using appropriate
[image locks](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock)
only after testing lock and unlock authority and cleanup effects. Tag and
manifest attributes are distinct, so assess and test each intended protection.
A manifest is the record that lists an image's content. Lock both the tag and
the manifest. Locks are reversible operational controls, not universal or
irreversible immutability. `acr purge --include-locked` can unlock locked
artefacts, so review purge tasks and who may run or change them
([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
No lock or purge configuration is implemented (ACR-REQ-010, 021).

**Untagged manifests and digest pulls.** Do not apply untagged-manifest
retention or purge to content that systems pull by digest. Microsoft warns that
deletion stops those pulls. The retention policy is a Premium preview, applies
only to manifests untagged after it is enabled, and does not support Open
Container Initiative (OCI) manifests
([retention policy](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-retention-policy)).
Under DEC-002, give every digest still deployable a unique tag, and set
`delete-enabled` to false on both the tag and the manifest. A tag alone does not
protect it, because a moved or purged tag can leave the manifest untagged.

**Signing and referrers.** Docker Content Trust is to be removed on
31 March 2028. Microsoft offers Notary Project signing instead
([transition](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-content-trust-deprecation)).
Signatures and software bills of materials (SBOMs) are stored as artefacts that
refer to the image, called referrers. Notation, the Notary Project signing tool,
uses the referrers tag schema by default
([signing](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tutorial-sign-build-push)).
Copy and retention tests must include referrers
([supply chain artefacts](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-manage-artifact)).
Signing alone does not stop an unsigned image running:

| Runtime | Verification at deployment, as checked |
| --- | --- |
| AKS, self-managed Ratify with Azure Policy | Documented, with `Audit` or `Deny` ([Ratify](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tutorial-verify-with-ratify-aks)). ABAC mode needs an ABAC-compatible reader role in place of the tutorial's `AcrPull`. |
| AKS Image Integrity | Preview, `Audit` only. The cluster supports at most 200 unique signatures concurrently. Budget across all teams. Unsuitable for production enforcement ([Image Integrity](https://learn.microsoft.com/en-us/azure/aks/image-integrity)). |
| App Service and Container Apps | No platform verification guidance found. Unverified. Verify in the release process. |

**Withdrawing a bad digest.** Setting `read-enabled` to false prevents pulls of
an image or repository and keeps the content for investigation
([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
The [runbook](../../runbooks/acr.md#failure-and-recovery) does not yet include
this step. These untested steps are our recommendation:

1. Set `read-enabled` to false on the affected manifest.
2. Try to pull the digest with a consumer identity. The pull must be refused.
3. Redeploy each consumer to an approved digest. Blocking reads does not stop
   running containers.
4. Check the cached copies below.

| Consumer | What may still be held |
| --- | --- |
| App Service | Layers stay on the instance disk. Restart performs a pull, and new instances pull all layers ([custom containers](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container)). Restart behaviour after a blocked read is unverified. |
| Container Apps | Cache behaviour was not found in Learn. Unverified. An update with an unchanged image reference skips pull validation, so success does not show the image is still pullable ([pull failures](https://learn.microsoft.com/en-us/azure/container-apps/troubleshoot-image-pull-failures)). |
| AKS | Nodes keep pulled images, and `IfNotPresent` does not pull one already present ([pull errors](https://learn.microsoft.com/en-us/troubleshoot/azure/azure-kubernetes/connectivity/cannot-pull-image-from-acr-to-aks-cluster)). In automatic mode, Image Cleaner removes only unused images with detected vulnerabilities. To remove a named image, apply a manual `ImageList`, which removes it only if unused. Image Cleaner does not support Windows node pools or virtual nodes ([Image Cleaner](https://learn.microsoft.com/en-us/azure/aks/image-cleaner)). |

**Break-glass release when CI is unavailable.** No Microsoft Learn guidance was
found for an emergency release when continuous integration (CI) is down. It is
an adopter decision:

- who may declare it
- which temporary identity may push or deploy
- which already-approved digests may be used
- which checks cannot be skipped
- what is recorded
- how access is removed and the release reconciled afterwards.

It does not authorise enabling public access or the admin account.

### Image intake, types and lineage

The following types are this document's recommended labels, not Microsoft terms:

| Type | Meaning | Record |
| --- | --- | --- |
| External | Acquired from outside the organisation | Source reference, digest, validation result |
| Built | Produced from the organisation's source | Source revision, base image digest, build record |
| Derived | Changed from another image, for example by patching | Parent digest, change and approval |

For external images, Microsoft's supply chain framework recommends:

1. Import into a controlled registry.
2. Quarantine until validated (signatures, SBOM, provenance, vulnerabilities and
   malware).
3. Sign and publish
   ([acquire stage](https://learn.microsoft.com/en-us/azure/security/container-secure-supply-chain/articles/container-secure-supply-chain-implementation/acquire-overview)).

The
[Quarantine pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/quarantine)
separates untrusted and trusted stores. ACR's own quarantine mode is preview
([ACR FAQ](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-faq)).
This single-registry baseline provides no intake path, and its import constraint
is described [above](#promotion-and-encryption-assessment).

Microsoft also recommends a catalogue of approved base images, rescanned and
retired when out of support
([catalogue stage](https://learn.microsoft.com/en-us/azure/security/container-secure-supply-chain/articles/container-secure-supply-chain-implementation/catalog-overview)),
and building only from it after verification
([build stage](https://learn.microsoft.com/en-us/azure/security/container-secure-supply-chain/articles/container-secure-supply-chain-implementation/build-overview)).
ACR Tasks can rebuild when a base image with a stable tag changes, but does not
track multi-stage build-time images
([base image updates](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tasks-base-images)).
Whether Tasks is usable depends on the
[private baseline](#effects-of-the-private-baseline). Catalogue location, owner
and lineage store are adopter inputs.

### Recovery

**Deleting the registry deletes its images.** Changing `name`, `location` or
`resource_group_name` in Terraform replaces the registry. Whether a deleted
registry can be recovered is unverified, so assume it cannot.

The module sets `prevent_destroy`, which has limits. It does not stop deletion
in the portal, command line or API, or apply if you remove the module block.
The standard requires a `CanNotDelete` lock on the registry (ACR-STD-007). The
module does not create it, so apply and own it outside the module. Image locks
do not protect the registry itself. Read
[protect the registry from deletion](../../runbooks/acr.md#protect-the-registry-from-deletion)
before any destructive change.

The recovery options below are design guidance (ACR-REQ-006, 017–018), not an
implemented recovery capability. One registry and external paths do not
establish recovery. RTO, RPO, retention and an image restore source
are TBD. The operations owner with platform and consumer owners must set them.

**Zone failure.** Registries in regions with availability zones are
zone-redundant by default and this cannot be disabled, although
`zoneRedundancy` may still show `false`. Replication between zones is
asynchronous. In a zone outage, in-flight requests need retry. Recent writes
might be lost until the zone recovers, typically less than 15 minutes of data
but not guaranteed. Tasks are not zone-redundant
([reliability in ACR](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-registry)).
This does not cover a region outage.

**Deleted content.** Deletion is unrecoverable
([delete images](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-delete))
unless the soft delete preview was enabled before the deletion. You can enable
or disable it at any time. The module does not set it. Do not plan production
recovery around this preview without an approved decision.

Soft delete keeps artefacts for 1 to 90 days, does not support geo-replication
or artifact cache, and cannot be combined with untagged-manifest retention.
Include deleted artefacts in the storage estimate at the active tier's rate
for as long as they remain recoverable. Restoring an image does not restore its referrers or a manifest list's children
([soft delete](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy)).

Geo-replication is not an independent recovery point. Microsoft advises copying
critical artefacts to external storage or another registry
([reliability in ACR](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-registry)).

Choose a recovery path for each release class. For critical releases, keep
an independently protected copy and practise pulling it by digest.

| Failure | Recovery choice | What to prove |
| --- | --- | --- |
| A region is unavailable | Use another geo-replica for pulls. | Test network access from the recovery region. A replicated deletion can still remove the image. |
| An image is deleted or the registry is unavailable | Keep a copy in a separately administered registry. | Restore access, verify the digest and signatures, and test the alternate pull path. |
| Both registry copies are unavailable | Keep the release bundle and its attestations in independent storage. | Reimport into a clean registry, verify references and time the recovery. |
| The release can be recreated | Rebuild from pinned sources and dependencies. | A rebuild may yield a different digest. Re-scan, sign and approve it as a new release if it differs. |

### Observability

No diagnostics, thresholds or alert routes are configured. The standard requires
registry resource logs to go to a Log Analytics workspace (ACR-STD-006). You set
this, and nothing checks it. The operations owner must define the rest. The
[runbook](../../runbooks/acr.md#monitoring-signals-to-define) lists the signals.

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Operator provides existing resource group, approved placement and subscription. Platform and enterprise ownership TBD. | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and does not compose the registry. |
| Identity | Identity owner supplies identities and roles. Consumers use their assigned identities. | Role mode, assignments and tests unverified. |
| Networking | Network owner supplies private endpoint, approval, routing and DNS. Consumers validate their paths. | Reachability and DNS unverified. |
| Governance | Governance owner reviews tags, policy scope, assignment and exceptions. | No assignment or evaluated effect evidenced. |
| Monitoring | Operations owner supplies diagnostics, retention, alert routing and support. | Targets and integration TBD. The [runbook](../../runbooks/acr.md) is untested. |

All roles above are recommended responsibilities, not assigned owners or
implemented enterprise integrations.

#### Recommended hand-off records

| From → to | Input or output to hand over | Acceptance or unresolved boundary |
| --- | --- | --- |
| Landing-zone operator → platform and engineering | Resource group, approved placement, runtime subscription selection, backend and state ownership | Confirm access, state protection and resource ownership. No backend acceptance evidenced. |
| Platform → network, then network → consumers | Registry ID, then endpoint approval, DNS and approved routes | Network owner records paths and resolution. Consumers test their own networks. Cross-domain composition is not supplied. |
| Consumer → identity, then identity → platform and consumer | Identity purpose and requested access, then role mode and assignments | Security reviews least privilege. Each consumer tests allowed and denied access. Role mode and owners are undecided. |
| Platform and release → operations and consumers | Login server, release reference and provenance, support and escalation procedure | Release owner validates digest. Operations accepts monitoring, retention and recovery responsibilities. No handover or runbook accepted. |
| Governance and policy → platform and operations | Tag catalogue, policy scope and effects, exceptions and compliance routing | Resource owners verify effective values. Policy owner tests definitions and assignments. Neither assignment nor exception approval is evidenced. |

## Security and threat model

Assets include images, digests, provenance, credentials, registry configuration
and state. Trust boundaries and flows are described under [diagrams](#diagrams).
This preliminary assessment is not an approved threat model or security review.
A formal assessment and residual-risk acceptance are missing. All owners are
TBD.

| Threat / risk ID | Requirements and controls | Recommended mitigation | Evidence and residual risk |
| --- | --- | --- | --- |
| ACR-RISK-001: unauthorised network access or outage | ACR-REQ-002, 008, 012, GR-001 | Private paths, disabled public access and identity checks | Standalone registry setting tested. DNS, routes and denied paths untested. Misrouting or outage remains. Acceptance TBD. |
| ACR-RISK-002: credential misuse or insecure transport | ACR-REQ-003, 009, 013–014, 020, GR-002 | Separate least-privilege identities, encryption and approved TLS | Admin check is partial. Roles, encryption and TLS unverified. Repository tokens are not checked. Compromise or non-compliance remains. Acceptance TBD. |
| ACR-RISK-003: tampered or lost artefact, or deleted registry | ACR-REQ-005–006, 010, 015–018, 021, ADR-0002, ACR-STD-006–007 | Record provenance and digest, verify copy, controlled locks and recovery. Put a `CanNotDelete` lock on the registry and collect resource logs | No pipeline, image lock, registry lock, resource log or recovery test. Digest does not prove trustworthy origin. Locks are reversible. Acceptance TBD. |
| ACR-RISK-004: unsupported import workaround | ACR-REQ-002, 015 | Assess authorised bypass or controlled copy before adoption | Neither assessed nor tested. Bypass expands trusted access. Acceptance TBD. |
| ACR-RISK-005: policy misconfiguration or incomplete tags | ACR-REQ-004, 009, 011, 022, GR-002–003 | Test definitions and meaningful values before reliance | GR-002 omission/default issue unresolved. Policies unassigned and partial. Acceptance TBD. |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Private ACR](../../patterns/containers/private-acr.md), buildable | [Tiers](#tiers-and-capacity), [networking](#networking) and [private baseline](#effects-of-the-private-baseline), [identity](#identity-and-access), [encryption](#promotion-and-encryption-assessment) | Module-set fields and external obligations are separated in the current inheritance table. Release, recovery, identity, transport and retention obligations remain inherited where applicable ([inheritance table](../../patterns/containers/private-acr.md#requirement-inheritance)) | Endpoint, DNS, identity, policy and monitoring external. CMK unsupported. |
| No release or recovery pattern identified | [Release and artefact protection](#release-and-artefact-protection), [recovery](#recovery) | ACR-REQ-005–006, 010, 015–018, 021 | External processes needed. No verified promotion, recovery or platform operating design. Owner TBD. |

A buildable pattern is not verified in Azure and is not an end-to-end deployable platform.

## Well-Architected Framework and evidence

This is a platform-level assessment against the Azure Well-Architected Framework
(WAF) only, not a certification. Service recommendations are in the
[Container Registry standard](../../standards/container-registry.md). See
Microsoft's [WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars).
The independent evidence-verifier checked the specific product claims listed
in [sources](#related-artefacts-and-sources) on 2026-12-08. Other limits,
regional availability and the minimum TLS version remain unverified by that
review. It does not verify deployed configuration.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | ACR-REQ-006, 017–018, DEC-001 | One registry and external paths do not establish recovery. Targets and exercises missing. |
| Security | ACR-REQ-002–003, 005, 008–009, 012–016, 020, DEC-001–002 | Isolation and identity are complementary. Import bypass, TLS, provenance and partial controls require review. |
| Cost Optimization | ACR-REQ-004, 011, 019, 022, DEC-001 | Fixed by the design: Premium and private connectivity. Depending on your choices: private endpoints per client network, a self-hosted agent or dedicated agent pool for builds, pipeline image scanning, storage growth where content is locked or never purged, soft-deleted storage, and any copy or backup target. Budget, utilisation and tag allocation unverified. |
| Operational Excellence | ACR-REQ-005–006, 010, 017–018, 021, DEC-002 | Digest governance needs people and runbooks. The runbook is untested. Monitoring, escalation and ownership missing. |
| Performance Efficiency | ACR-REQ-007, DEC-001 | Private path and tier capacity must meet load. Demand, limits and load evidence TBD. |

## Operating model and consumer lifecycle

The [runbook](../../runbooks/acr.md) has steps for
[onboarding](../../runbooks/acr.md#onboard-a-consumer),
[change](../../runbooks/acr.md#change-the-registry),
[release](../../runbooks/acr.md#release-an-image),
[failures](../../runbooks/acr.md#failure-and-recovery) and
[rollback](../../runbooks/acr.md#rollback). None has been tested.

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree service scope, region, access and acceptance. Coordinate registry and dependencies. | Provide demand, classification, approved tags, identity and path needs. Test push/pull and denied access. | Runbook steps untested. No accepted owner. |
| Operations | Monitor capacity, access, drift, retention and incidents. Exercise recovery. | Provide telemetry and incident routing. Consumer validates its client. | SLO, RTO, RPO and support hours TBD. Runbook untested. |
| Change and transition | Assess client, dependency, control and version impact. Plan communications, migration and rollback. | Test compatibility and adoption. Approve workload impact. | Plan, triggers and approvals missing. A bypass or CMK change is not a routine toggle in this module. |
| Exceptions and deprecation | Record risk, compensation, approver, expiry, notice and retirement plan. | Accept applicable risk and migrate clients. | No exception, schedule or approval recorded. |
| Offboarding | Revoke access and retire resources only after authorised retention and disposal review. | Identify required artefacts and confirm handover. | Retention and disposal evidence missing. |

Plan state migration separately. Do not point two independent state files at the
same resources. Rollback or recovery may be impossible after irreversible
deletion. Test and approve safeguards before change.

## Deployment and guardrails

| Requirement IDs | Pattern and component | Root or entrypoint | Inputs, dependencies and evidence |
| --- | --- | --- | --- |
| ACR-REQ-001, 004, 008–009, 020 | [Pattern](../../patterns/containers/private-acr.md), [module](../../../infra/terraform/modules/containers/container-registry/README.md) | [Single-service root](../../../infra/terraform/examples/container-registry/README.md) | Versions, inputs, state and saved-plan limits are in the [pattern entrypoint](../../patterns/containers/private-acr.md#deployment-entrypoint). |
| ACR-REQ-002–003, 005–007, 010–019, 021–022 | External network, identity, release and operations | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking only for this design | Cross-domain composition, dependencies, state responsibilities and integration validation missing. Owner TBD. |

The [pattern](../../patterns/containers/private-acr.md#guardrail-lifecycle-mapping)
owns the lifecycle mapping, mandatory plan scanner and known policy issues,
including the unanswered finding on the legacy GR-002 admin definition. Its
[test report](../../patterns/containers/private-acr.md#tests-and-validation)
records reported local results. Local unit and mock tests do not prove Azure
behaviour. The separate Azure test did not prove runtime policy assignment or client access.

The plan scanner requires five results per registry from each engine, Checkov and Open Policy Agent (OPA).
Both engines retain the legacy admin check alongside ACR-STD-004. Count the setting once.
The Azure Policy definitions for ACR-STD-004 and ACR-STD-005 are Audit-only.
The repository assigns neither definition.

| Requirement and guardrail | Platform-level coverage gap | Owner |
| --- | --- | --- |
| ACR-REQ-002, 008, 012, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Checks cover public access only. No endpoint, approval, DNS, routes or flow testing. | Network and policy owners TBD |
| ACR-REQ-003, 013, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | No registry check covers TLS, encryption or CMK. The legacy GR-002 result covers only the admin account. | Policy owner TBD |
| ACR-STD-004 (formerly ACR-REQ-009) | `CKV_AAC_ACR_STD_004` and OPA check that the admin account is disabled. Role assignments (ACR-REQ-014) remain unchecked. | Policy owner TBD |
| ACR-STD-005 (formerly ACR-REQ-020) | `CKV_AAC_ACR_STD_005` and OPA check that anonymous pull is disabled. Test unauthenticated pulls separately from a connected client. | Policy owner TBD |
| ACR-REQ-004, 011, 022, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Four required keys. Approved or sensitive values and other resources are not checked. | Governance and policy owners TBD |
| All three guardrails, registries declared with `azapi` or other tools | Checkov and OPA do not match them, so such a plan can pass both with no registry check. The [plan scanner](../../../infra/policy-as-code/ACR.md) is required. It rejects `azapi_resource` and `azapi_update_resource` registries. | Policy owner TBD |

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to images, release records and runtime configuration. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Applies to container images. Release owners compare approved digests, scans and runtime support before rollout. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to images, release records and runtime configuration. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Promotion gates and acceptance

These are recommended gates, not an approved governance model. Names and
decision rights require agreement with the repository owner.

| Gate | Required evidence | Review and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability and open risks | Architecture owner TBD. Review unverified. |
| Architecture approval | Contract, criteria, integration and operating boundaries reviewed. Threat assessment, decisions and any exceptions recorded | Recommended architecture, security, engineering and operations reviewers each record a dated decision. All unverified, open. This does not certify implementation. |
| Deployable | Versioned entrypoint and inputs, relevant local tests, control gaps, backend and provenance safeguards and operational arrangements reviewed for intended use | Recommended engineering, security and operations reviewers each record evidence and acceptance. Unverified, open. Not proof of a deployed environment. |
| Environment verification | Separately authorised checks against applicable criteria for deployed configuration, client paths, identity, policy, release and operations | Recommended environment, network, security, operations and consumer owners record results. Open, no deployment performed. |

## Validation checklist

- [ ] Agree contract, sources, requirements, targets and owners.
- [ ] Recheck current Microsoft sources and region, tier and client compatibility.
- [ ] Review threat model, partial controls, exceptions and residual risks.
- [ ] Verify endpoint, DNS, roles, TLS and positive and negative client paths.
- [ ] Confirm the registry `CanNotDelete` lock and resource logs are in place.
- [ ] Resolve import and CMK constraints. Test release and recovery.
- [ ] Independently establish exact ACR inventory and saved-plan provenance.
      Run the mandatory plan scanner before relying on either engine.
- [ ] Verify tests, backend, policy assignment, effects and operational acceptance.
- [ ] Render and review the diagrams against the architecture.
- [ ] Review all five WAF pillars, gates and separately required environment evidence.

## Open items

A fail-closed workflow stops when it cannot verify something.

| Item ID | Related IDs | Gap or risk and action | Owner | Evidence and status |
| --- | --- | --- | --- | --- |
| ACR-OPEN-001 | All | Agree owners, source of truth, acceptance and service targets. Define model traceability. | TBD, repository owner to coordinate | Agreements missing. Open. |
| ACR-OPEN-002 | ACR-REQ-002–003, 012–014 | Verify enterprise connectivity, identity, TLS and encryption, including negative tests. | TBD | Integration evidence missing. Open. |
| ACR-OPEN-003 | ACR-REQ-003, 009, GR-002 | Assess CMK need and resolve omitted/false/true policy finding before assignment. | TBD, security and policy roles | Design and non-production evaluation missing. Open. |
| ACR-OPEN-004 | ACR-REQ-005, 010, 015–016, 021, ADR-0002 | Decide and test release/copy path and digest handling. No bypass approval assumed. | TBD, release and security roles | Decision and test missing. Open. |
| ACR-OPEN-005 | ACR-REQ-006–007, 017–019 | Establish SLO, RTO, RPO, monitoring, recovery, load and cost targets and exercise them. | TBD, operations and consumer roles | Runbook untested and test evidence missing. Open. |
| ACR-OPEN-006 | All | Verify remaining product claims, TLS minimum, regional availability, limits and private endpoint lifecycle for the intended context. | TBD | Independent evidence-verifier review checked the specified claims on 2026-12-08. Conflicting lifecycle sources and target environment unverified. Open. |
| ACR-OPEN-007 | All | Render and review the logical and deployment diagrams. Complete formal threat assessment, promotion reviews and versioned evidence. | TBD | Diagram source exists, not rendered or reviewed. No approval or end-to-end deployment test. Open. |
| ACR-OPEN-008 | ACR-REQ-004, 008–009, 020 | Establish independently verified inventory and a fail-closed saved-plan provenance and backend workflow. Coordinate with engineering. | TBD | Scanner and backend hook do not verify embedded backend or plan provenance. Open. |
| ACR-OPEN-009 | ACR-REQ-001–022 | Decide consumer eligibility and repository isolation, interface/client versions, support and escalation channels, service targets and measurement windows. Agree criteria and gate decision rights. | Recommended container platform and operations owners, repository owner to coordinate | Contract and reviewer agreements missing. Open. |
| ACR-OPEN-010 | ACR-REQ-002–006, 010–018, 021–022 | Agree dependency hand-offs and accountable owners for network, identity, state, policy, release, monitoring and recovery, including offboarding and disposal authority. | Recommended platform owner with enterprise and consumer owners | Accepted hand-off records missing and runbook untested. Open. |
| ACR-OPEN-011 | ACR-STD-009 | Resolve the conflicting Microsoft pages on agentless scanning of a private registry. Decide how released images are rescanned for new vulnerabilities. | TBD, security role | No scan pipeline, rescan route or verification. Open. |

## Related artefacts and sources

- [Container Registry standard](../../standards/container-registry.md),
  [pattern](../../patterns/containers/private-acr.md),
  [workload design](private-acr-image-release.md).
- [Selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
  and
  [ADR-0002, Recommended](../../standards/decisions/0002-immutable-container-promotion-acr.md).
- Microsoft Learn, independently checked by the evidence-verifier on 2026-12-08:
  - [private endpoints](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
    (Microsoft-hosted Azure DevOps agents do not support private endpoints, and
    self-hosted agents need network line of sight)
  - [import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images)
    (restricted-registry bypass, 50 manifests per imported image, source
    home-region/global endpoint and same-tenant resource ID and cross-tenant
    restrictions)
  - [CMK](https://learn.microsoft.com/azure/container-registry/tutorial-customer-managed-keys)
    (service-managed default, Premium CMK at creation)
  - [RBAC roles](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview)
    (permissions depend on role mode)
  - [image tagging](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version)
    (unique deployment tags and locking recommended, while digest promotion is
    this repository's recommendation).
- The verifier also identified the private endpoint lifecycle inconsistency
  between the [overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access),
  [feature-specific guidance](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints)
  and [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits).
- Earlier requester-reported checks covered private endpoint Premium support,
  separate public access and DNS, [authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [image locks](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock)
  and [service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus).
- [Private Endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
- Earlier evidence-verifier findings are summarised in the pattern. Neither
  documentation review establishes deployment, compliance or approval. No
  cloud evaluation occurred.
- Microsoft Learn sources were opened and checked 2026-12-08, including the
  private baseline effects above. Behaviour and limits remain unverified in
  Azure. Recheck current guidance before implementation.
- Sources linked for rate limits, repository permissions, token audiences,
  export, retention, signing, withdrawal, intake, lineage, zone failure and
  deleted content were opened 2026-12-08 by the author, not by the
  evidence-verifier. So were the pages behind the admin account, repository
  token, default role mode, geo-replication and Image Cleaner statements.
  Preview status and limits change. Recheck before use.
- [Runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md) and
  [resource standard](../../standards/container-registry.md).
