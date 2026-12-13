---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Cloud security posture and threat protection platform

This is guidance for running Microsoft Defender for Cloud as a shared Azure
service. It is for the teams that own cloud security, governance and the
workloads being assessed. It is not deployable, and nothing here is approved.

- **Cloud security posture management (CSPM)** checks how resources are
  configured and recommends fixes.
- **Workload protection** detects threats against workloads such as servers,
  storage and databases, and raises alerts. It needs paid Defender plans.

You decide the scope, the paid plans, who pays, who receives findings and alerts,
and which portal manages plans. Then follow [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Security. Depends on governance, management, identity and networking |
| Owner | Cloud security platform owner recommended, accountability unverified |
| Last reviewed | 2026-12-08, authoring review |

## Start here

Read these warnings before you change anything.

- **Free foundational CSPM raises no threat alerts.** Security alerts and
  incidents need a workload protection plan (CSP-SRC-004).
- **Paid plans cost money.** Charges can start before day 30. See the
  [cost warning](#technical-design-and-decisions).
- **Do not select Enable all** unless every plan is approved. It turns on all
  plans and deploys their monitoring components to protected resources
  (CSP-SRC-005).
- **Do not move plan management to the Defender portal without cost owner
  review.** The move is in preview. It changes billing and does not keep
  resource-level plan settings (CSP-SRC-011).

Then do these steps. The order is a repository recommendation.

1. Name the approvers, the subscriptions or management group in scope, and the
   cost owner. Done when each is recorded with a name.
2. Ask your identity team for the [roles](#roles-and-access) you need. Done when
   each person can open the scope with their role.
3. Turn on foundational CSPM. For one subscription, open **Microsoft Defender
   for Cloud** in the Azure portal while that subscription is in scope. Opening
   it enables the basic features (CSP-SRC-005). For a management group, use the
   [management group steps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/onboard-management-group) (CSP-SRC-008). Done
   when asset inventory and recommendations show the subscription.
4. Compare asset inventory with your own resource list. Done when every gap has
   an owner.
5. Set [alert and finding delivery](#alert-and-finding-delivery).
6. Assess paid plans against the [plan table](#plans-to-choose-from). Complete
   the [checks before you enable a plan](#checks-before-you-enable-a-plan).
7. Enable only the approved plans. Done when **Environment settings** shows the
   approved list and no other paid plan. That check is for plans managed in the
   Azure portal. For plans managed in the
   [Defender portal](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/manage-plans-defender-portal)
   (preview), check each environment's plan status there.
8. Test delivery with [sample alerts](https://learn.microsoft.com/en-us/azure/defender-for-cloud/alert-validation) (CSP-SRC-010). The
   person who creates them needs the Subscription Contributor role. Done
   when the named responder receives one on every configured route. Sample alerts
   use simulated resources, so they do not prove detection works.

Until step 7 covers a workload, it has no Defender for Cloud threat alerts. Name
a risk owner to accept that gap, or record the other service that covers it.

## Business need and platform outcome

The [programme](../../../COVERAGE.md) calls for reusable cloud security posture
and threat protection. This design recommends one platform service to assess
posture, receive protection signals and route findings to accountable
responders. The intended outcome is visibility you can act on and coordinated
response. It does not guarantee threat prevention or compliance. Actual estate,
business outcomes, sponsor, requirements and service targets are unverified.
This is not a workload threat model or incident response design.

## Applicability and boundaries

Use this for Azure platform and workload scopes where security, governance and
consumers can agree assessment coverage and response ownership. A consumer is a
team whose resources are assessed. Other clouds, endpoints and service-specific
protection need a separate eligibility and support assessment.

This platform does not replace workload security controls, policy enforcement,
identity governance or an incident response service. Findings and alerts are not
proof that every resource, threat or control is covered.

This design assumes you already have:

- a landing zone hierarchy (management groups and subscriptions)
- authorised security administrators
- a resource inventory
- somewhere to send monitoring and response data

Security and governance owners must confirm scope, consent, data handling,
product support and operating capacity before onboarding. Baseline coverage and
target configuration are unknown. All components are recommended.

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload owners request onboarding, posture findings, threat alerts, exceptions and incident routing. Interfaces, versions and eligible resources TBD. | Security platform and consumers. Agreement missing. |
| Variants and prerequisites | Assess posture and workload protection separately. Consumer supplies inventory, scope, owner, classification and response contacts. Coverage, product plans and prerequisites unverified. | Security, governance and consumer owners. Support matrix missing. |
| Service expectations | Coverage, assessment freshness, alert delivery, response time, availability, support hours, recovery time and recovery point objectives (RTO/RPO) and retention TBD. No service level objective (SLO) agreed. | Security operations and consumer owners. Agreement missing. |
| Ownership and boundaries | Security platform would manage shared configuration and coverage. Workload owners fix their own resources. Incident responders investigate. Provider and external service responsibilities need agreement. | Roles and escalation unverified. |

## Requirements and traceability

The programme topics are not detailed enterprise requirements. These are
recommended platform requirements. The exception is repository guardrails
(GR-001 to GR-003), which apply within their own scope. Acceptance, risk
appetite and a shared machine-readable traceability model are unverified.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| CSP-SRC-001 | [Programme](../../../COVERAGE.md). | Repository reviewed 2026-12-08. Requirements and estate details unverified. |
| CSP-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository guardrail intent, revision unrecorded. |
| CSP-SRC-003 | [ADR catalogue](../../standards/decisions/README.md) (architecture decision records) and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), dated 2026-12-07. | Catalogue candidates and network ADR Recommended. No posture or protection ADR accepted. |
| CSP-SRC-004 | [Microsoft Defender for Cloud introduction](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction). | Checked 2026-12-08 for CSPM, workload protection, plan list and which features need a plan. No independent evidence-verifier review. Plan coverage, availability, network and security behaviour unverified here. |
| CSP-SRC-005 | [Connect your Azure subscriptions to Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription). | Checked 2026-12-08 for free foundational CSPM, charging triggers, plan scope and deployed components. |
| CSP-SRC-006 | [Check the status of your free trial](https://learn.microsoft.com/en-us/azure/defender-for-cloud/free-trial). | Checked 2026-12-08 for trial length, usage limits and per-plan trials. |
| CSP-SRC-007 | [User roles and permissions](https://learn.microsoft.com/en-us/azure/defender-for-cloud/permissions). | Checked 2026-12-08 for roles and identities. |
| CSP-SRC-008 | [Enable Defender for Cloud on a management group](https://learn.microsoft.com/en-us/azure/defender-for-cloud/onboard-management-group). | Checked 2026-12-08 for policy-based enablement. |
| CSP-SRC-009 | [Email notifications](https://learn.microsoft.com/en-us/azure/defender-for-cloud/configure-email-notifications) and [continuous export](https://learn.microsoft.com/en-us/azure/defender-for-cloud/continuous-export). | Checked 2026-12-08 for delivery options. |
| CSP-SRC-010 | [Validate alerts](https://learn.microsoft.com/en-us/azure/defender-for-cloud/alert-validation). | Checked 2026-12-08 for sample alerts. |
| CSP-SRC-011 | [Plan management changes in the Defender portal](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/plan-management-changes-defender-portal) (preview). | Checked 2026-12-08 for billing and configuration changes. |
| CSP-SRC-012 | [Disable Defender for Cloud plans](https://learn.microsoft.com/en-us/azure/defender-for-cloud/disable-plans). | Checked 2026-12-08 for disabling and billing checks. |

| Requirement ID | Requirement and source | Target or acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| CSP-REQ-001 | Provide an inventory-linked posture assessment interface for agreed scopes (CSP-SRC-001, 004). | Eligible resources, coverage and freshness TBD. | CSP-DEC-001. No posture pattern written. | Security and consumers reconcile inventory with assessed scope. Missing. |
| CSP-REQ-002 | Provide workload-protection signals and route them to accountable responders (CSP-SRC-001, 004). | Coverage, alert delivery and response targets TBD. Not met by foundational CSPM alone. | CSP-DEC-001–002. No protection pattern written. | Security and operations test a representative alert and incident path. Missing. |
| CSP-REQ-003 | Protect access, data and relevant network paths (CSP-SRC-002). | GR-001/002 apply to relevant paths and data. Scope, baseline and exceptions TBD. | CSP-DEC-003. Identity and monitoring dependencies. | Security and network verify permissions, data paths and protection. Missing. |
| CSP-REQ-004 | Govern findings, remediation, exceptions and service recovery (CSP-SRC-001, 003). | Ownership, retention, support and recovery targets TBD. | CSP-DEC-002–003. Operating model. | Security and consumers exercise remediation, exception and recovery. Missing. |
| CSP-REQ-005 | Manage capacity, cost and attribution (CSP-SRC-001–002). | Inventory scale, budget and cost model TBD. GR-003 tags on taggable resources. | CSP-DEC-003. No component. | Security and FinOps (cloud cost management) review plans, volumes and allocation. Missing. |

| Artefact or record | Version and source of truth | Related IDs | Owner and verification |
| --- | --- | --- | --- |
| CSP-REQ-001–005, CSP-DEC-001–003 | This document v0.1. Local recommended traceability, not an automated model. Tested revision unverified. | CSP-SRC-001–012 and tables below. | Repository and security owners confirm source of truth and acceptance. |
| ADR-0001 and catalogue | CSP-SRC-003. ADR Recommended, catalogue candidates only. | CSP-DEC-003 for relevant network dependencies. | Architecture and security owners. Specific posture decision and acceptance missing. |
| GR-001–003 | CSP-SRC-002, revision unrecorded. | CSP-REQ-003, 005 and the lifecycle table below. | Security and policy owners verify scope and controls. |
| Pattern, deployment and evidence | The [Defender for Cloud standard](../../standards/defender-for-cloud.md) covers plan selection. The [Defender operating pattern](../../patterns/security/defender-standard.md) supplies guidance and [operator checks](../../runbooks/defender-for-cloud-operations.md). No Defender deployment root or live coverage evidence is established. | CSP-REQ-001–005. | Engineering and security owners establish versions, tests and provenance. |

## Platform architecture

### Topology and flows

1. Governance supplies the authorised scopes and resource inventory.
2. Security configures the recommended service, subject to approvals.
3. Assessment results and alerts go to the security operations team.
4. Responders triage them and route findings to resource owners.
5. Owners fix the problem or request a reviewed exception, then return evidence.

Privileged operators manage configuration through an identity boundary. A
separately owned telemetry boundary holds audit and incident records. Verify the
collection method, coverage, permissions and delivery paths for each resource.

**Logical view.** Guidance only, 12 December 2026. Posture findings and optional paid workload-protection alerts reach responders through separate capabilities. The scope and signals need verification.
[Editable source](../../diagrams/cloud-security-posture-threat-protection-platform-logical.mmd). Rendered visual review pending.

```mermaid
flowchart LR
  gov["External: governance and inventory"]
  ops["Privileged operator"]
  subgraph scope["Approved subscription scope"]
    res["Consumer resources"]
  end
  subgraph svc["Microsoft Defender for Cloud"]
    posture["Posture assessment"]
    protect["Optional: paid workload protection plans"]
  end
  soc["External: security operations"]
  tel["Optional: telemetry or SIEM"]
  own["External: resource owner"]
  gov -->|"approved scope"| posture
  ops -->|"configure plans"| protect
  res -->|"configuration and inventory"| posture
  res -.->|"supported workload signals"| protect
  posture -->|"findings"| soc
  protect -.->|"threat alerts"| soc
  soc -.->|"export selected records"| tel
  soc -->|"route findings"| own
  own -->|"remediate"| res
  own -->|"return evidence"| soc
```

Security operations routes findings to owners, who return remediation evidence. The optional export path needs separate delivery testing.

### Components, standards and interfaces

| Building block | Platform role and requirement IDs | Interface and dependency | Owner and evidence |
| --- | --- | --- | --- |
| Posture and protection service | Candidate for CSP-REQ-001–002, 004–005. | Microsoft Defender for Cloud provides CSPM and workload protection (CSP-SRC-004). Assess each capability and plan independently. | Security platform owner. No deployment or coverage evidence. |
| Inventory and governance | Scope and accountability, CSP-REQ-001, 004–005. | Resource inventory, policy scopes, exception register and ownership data. Assessment is not enforcement. | Governance and consumer owners. Inventory completeness unverified. |
| Identity and protected paths | Management, signal and evidence access, CSP-REQ-003. | [Roles](#roles-and-access) with scoped authorisation, transport, storage and GR-001/002 where applicable. Service support (including network) and the agreed access model TBD. | Identity, security and network owners. Tests missing. |
| Response and telemetry | Triage, remediation and recovery, CSP-REQ-002–005. | [Delivery options](#alert-and-finding-delivery), incident queue, retention, evidence exchange and consumer escalation. Interfaces and versions TBD. | Security operations and consumers use the [operations runbook](../../runbooks/defender-for-cloud-operations.md). Delivery and response remain untested. |

### Enterprise integration

| Area | Interface and dependency | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Hierarchy, enrolled scopes, inventory and access. | Governance provides scope. Security verifies coverage. Consumers identify owners. | The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) runs a documented networking subset. It does not compose this service. |
| Identity | Administration, investigation and service access. | Identity supplies grants. Security reviews. Consumers approve resource access. | Agreed access model and emergency procedure missing. |
| Networking | Management and telemetry paths where relevant. | Network and security validate required flows. GR-001 applies to those paths, not as a blanket control on the posture service. | Path and feature support unverified. |
| Governance | Control scope, exceptions and remediation authority. | Governance owns policy. Security triages. Resource owners remediate. | Assessment is not policy assignment. Operating agreement missing. |
| Monitoring | Findings, alerts, retention, privacy and incident handoff. | Monitoring operates destinations. Security responds. Consumers support remediation. | Delivery, retention and response tests missing. |

## Technical design and decisions

Microsoft states that Defender for Cloud is expanding to the Defender portal
and lists DevSecOps (development security operations) among its core components
(CSP-SRC-004). DevSecOps is not designed here. Confirm which portal operators and
responders will use.

All choices are recommended. A consequential posture or protection decision needs
owner review and potentially an ADR. Neither the catalogue nor ADR-0001 accepts
it. Exceptions need scope, risk, compensating controls, accountable approval and
a review or expiry date. None is approved here.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| CSP-DEC-001 | CSP-REQ-001–002, 005 | Use Defender for Cloud for CSPM and workload protection (CSP-SRC-004), assessing scope and coverage separately for each. Begin with free foundational CSPM and enable paid plans only after cost approval (CSP-SRC-005). Foundational CSPM is posture only, so CSP-REQ-002 is unmet until a protection plan is approved and enabled. A risk owner must accept that gap. A shared service may simplify oversight but concentrates cost and operating dependency. | Recommended. No plan or selection accepted. | Security architect. |
| CSP-DEC-002 | CSP-REQ-001–002, 004 | Reconcile assessed resources with inventory and assign finding and alert owners. Keep detection, policy enforcement, remediation and risk acceptance separate. Completeness and triage create ongoing work. | Recommended. No coverage or workflow evidence. | Security operations and governance. |
| CSP-DEC-003 | CSP-REQ-003–005 | Protect access and evidence. Agree service recovery, capacity and cost allocation before onboarding. Central telemetry aids response but increases data and service dependencies. | Recommended. GR-001–003 where applicable. Settings unverified. | Security, identity, operations and FinOps. |

**Cost warning: enabling Defender plans starts charges (CSP-SRC-005).**

- Foundational CSPM is free.
- A paid plan's free trial lasts 30 days, or until its usage limit for certain
  plans, whichever comes first. Charges then start (CSP-SRC-006).
- For plans managed in the Azure portal, each subscription has its own trial, and
  each newly activated plan gets its own 30 days (CSP-SRC-006).
- Malware scanning in Defender for Storage is not part of the free trial and is
  charged from the first day.
- A plan enabled on a subscription protects the other resources in that
  subscription, not only the ones you had in mind. It can bill for them. The billing
  effect is an inference from that scope. Check current pricing.
- In the Defender portal (preview), the trial needs explicit opt-in. If you
  enable plans without starting it, billing starts immediately and the trial is
  lost for those environments.
- The Defender portal trial is one 30-day trial that covers all eligible plans in
  an environment. A plan enabled later does not get a new trial there. Moving
  plan management does not create, extend or reset eligibility. An environment
  that already used its trial gets no other. See
  [manage plans in the Defender portal](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/manage-plans-defender-portal).
- New resources and exported data can raise cost. Export destinations have their
  own pricing, which is not verified here.

Agree the plans, scope, budget and cost owner before enabling them. Estimate with
the [cost calculator](https://learn.microsoft.com/en-us/azure/defender-for-cloud/cost-calculator) and the
[pricing page](https://azure.microsoft.com/pricing/details/defender-for-cloud/).

### Plans to choose from

Foundational CSPM gives recommendations, asset inventory, secure score,
workbooks and checks against the Microsoft cloud security benchmark
(CSP-SRC-005). It is not a workload protection plan.

| Plan (CSP-SRC-004) | What it covers |
| --- | --- |
| Defender CSPM | Advanced posture, such as agentless vulnerability scanning, data-aware posture and attack paths. Do not count findings as proof of runtime threat detection. |
| Defender for Servers | Windows and Linux machines |
| Defender for Containers | Kubernetes clusters and nodes, and container vulnerability assessment |
| Defender for Resource Manager | Resource management operations |
| Defender for Storage | Storage accounts, including malware and token misuse |
| Defender for App Service | Applications on App Service |
| Defender for Databases | Azure SQL, SQL Server on machines, open-source relational databases and Cosmos DB |
| Defender for Key Vault | Key vaults |
| Defender for APIs | APIs |
| AI services | Generative AI applications |

For Container Apps and Container Instances, [serverless container posture](https://learn.microsoft.com/azure/defender-for-cloud/posture-for-serverless-containers)
requires Defender CSPM, and full feature coverage also needs registry access.
It is posture only, not runtime threat detection or active response. Check
supported cloud, registry access, discovery and actual vulnerability findings.
Record the remaining runtime-detection gap and compensate with appropriate
application and platform telemetry. For AKS, verify the protection components
and observed signals separately from the subscription plan setting.

New subscriptions get DNS alerts through Defender for Servers Plan 2. Existing
standalone Defender for DNS subscriptions can continue (CSP-SRC-004).

Billing units differ by plan. Before any move to the Defender portal, Microsoft
lists these units (CSP-SRC-011):

- Storage, Key Vault and Resource Manager: per transaction
- Containers: per vCPU
- Kubernetes Service: per vCore
- Container Registry: per image

Defender for App Service bills per App Service plan (CSP-SRC-012). Units for
other plans are unverified here.

### Portal choice changes billing (preview)

You can move Azure plan management to the Defender portal. This is in preview
(CSP-SRC-011). After a subscription moves:

- plan settings are view-only in the Azure portal
- billing uses Defender Workload Units (DWUs)
- resource-level plan settings are replaced by management group or subscription
  settings
- some plans are consolidated or measured differently
- Defender CSPM includes serverless protections with no opt-out, billed by usage
- standalone Defender for DNS is not carried forward

Whether a move can be reversed is unverified. Treat it as one-way until you
confirm otherwise. Before moving, export current per-resource settings and
exceptions and model the subscription-wide inherited coverage and DWU costs.
Obtain cost and security owner approval for every affected subscription, including
resources previously excluded. Review the new configuration and reconcile it
against inventory and the usage report after migration. A resource-level
exception cannot be assumed to survive. A tenant-level plan setting in the Defender portal moves all connected
environments automatically. Moving all management also stops you managing those
capabilities in the Azure portal. Plan management there needs a Microsoft Entra
role or Defender permission, not only an Azure role. See
[manage plans in the Defender portal](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/manage-plans-defender-portal).

### Roles and access

Microsoft documents these roles (CSP-SRC-007):

| Task | Built-in roles that can do it |
| --- | --- |
| View alerts and recommendations | Security Reader, Reader, Security Admin, Contributor, Owner |
| Enable or disable plans, dismiss alerts | Security Admin, subscription Contributor, subscription Owner |
| Edit security policy, exempt recommendations | Security Admin, subscription Owner |
| Enable all capabilities of a plan | Owner |
| Create sample alerts (CSP-SRC-010) | Subscription Contributor |

Recommendation, not a Microsoft requirement: give responders Security Reader at
the agreed scope. Give plan and policy administrators time-limited elevation.
Remember that subscription Contributors can also disable plans and dismiss
alerts.

Defender for Cloud can create managed identities (service principals) with
subscription-level roles to configure agents and extensions. Some of those roles
include Contributor (CSP-SRC-007). Review them for each plan.

### Alert and finding delivery

Choose at least one tested route to a named responder.

| Option | Use when | Limits and source |
| --- | --- | --- |
| Defender portal | Responders already work there. Alerts appear there automatically. | CSP-SRC-005 |
| Email notifications | You need to notify people or roles. By default, subscription owners get high-severity alerts. | Daily email volume per address is capped, so email is not a complete record. [Configure](https://learn.microsoft.com/en-us/azure/defender-for-cloud/configure-email-notifications) (CSP-SRC-009) |
| Continuous export to Log Analytics or Event Hubs | You need stored records, or a third-party SIEM (security information and event management) system through Event Hubs. | [Set up](https://learn.microsoft.com/en-us/azure/defender-for-cloud/continuous-export) (CSP-SRC-009) |
| Microsoft Sentinel connector | Sentinel is your SIEM. | [Alerts overview](https://learn.microsoft.com/en-us/azure/defender-for-cloud/alerts-overview). Not verified for this design. |

Before onboarding, test the route. Agree the workspace region, retention and
audit log retention. These are your organisation's inputs.

### Checks before you enable a plan

Enabling a plan can change workloads (CSP-SRC-005, 007). For each plan, record:

1. What it installs, reads or scans. For example,
   [agentless machine scanning](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-agentless-data-collection)
   in Defender CSPM or Defender for Servers Plan 2 takes virtual machine disk
   snapshots. It adds scanner permissions to the subscription.
2. Which identities and role assignments it creates.
3. Where its data goes and who can read it.
4. That affected consumers approve the change.

Behaviour of other plans is unverified here. Record, per resource type and plan,
whether the capability is available, configured, collecting data, delivering a
finding or alert, and assigned to a responder. Verify a representative real
signal through the full path. A sample alert proves routing, not sensor coverage.
Reconcile new resources and inherited settings with the approved inventory.

### Decisions the adopting organisation must make

| Decision | Candidate options | Recommended owner |
| --- | --- | --- |
| Enablement scope | Each subscription, or a management group policy with a remediation task (CSP-SRC-008). The built-in policy enables no paid plan by default. Confirm how new subscriptions are picked up. | Governance |
| Roles | See [roles and access](#roles-and-access) | Identity |
| Alert and export path | See [delivery](#alert-and-finding-delivery) | Security operations |
| Workspace region and retention | TBD | Security and privacy |
| Health checks | Coverage workbook (CSP-SRC-005), delivery test (CSP-SRC-010), inventory reconciliation. Frequency TBD. | Security platform |

### Alternatives and variants

| Alternative | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared CSPM and protection candidate | CSP-REQ-001–002, 005; CSP-DEC-001 | Assess for shared Azure scopes. Central visibility versus shared failure and cost. Plans and capabilities need current verification. |
| Posture-only assessment | CSP-REQ-001, 004; CSP-DEC-001–002 | Where a separately owned protection service exists. Simpler scope, but document detection gaps and handoffs. |
| Separate specialist or decentralised services | CSP-REQ-001–002, 004; CSP-DEC-001–002 | Where coverage, autonomy or obligations require them. Review duplicated tooling, inconsistent inventory and integration effort. Vendor and feature claims unverified. |
| Manual review | CSP-REQ-001, 004; CSP-DEC-002 | Narrow or unsupported scope. May cover gaps but is slower and cannot imply continuous detection. Define cadence and accountable reviewer. |

## Security and threat model

Assets include inventory, configuration, findings, alerts, evidence and
privileged identities. Trust boundaries include assessed resource scopes,
security management, telemetry and consumer remediation. Security must complete a
formal threat model and risk acceptance. The mitigations below are
recommendations.

| Threat / risk ID | Requirements and controls | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| CSP-THR-001: unassessed resources or unsupported threats create blind spots | CSP-REQ-001–002. GR-009 and GR-012. Coverage and effective assessment remain unverified. | Security and governance reconcile inventory, supported coverage and exclusions. | Inventory reconciliation and representative detection tests missing. | Unknown or unsupported threats remain. Risk owner and acceptance unverified. |
| CSP-THR-002: privileged actor disables assessment or changes routing | CSP-REQ-003–004. GR-005, GR-007, GR-011 and GR-012 apply. Enforcement remains unverified. | Identity and security restrict privileges, alert on and audit changes, and review coverage drift. None is implemented. | Access, change and alert tests missing. | Privileged compromise remains. Acceptance unverified. |
| CSP-THR-003: sensitive findings or evidence exposed | CSP-REQ-003–004; GR-002. | Security and privacy protect transport and storage, minimise data and restrict access. | Endpoint, access and retention tests missing. | Data exposure and provider dependencies remain. Acceptance unverified. |
| CSP-THR-004: alert loss, overload or stalled remediation | CSP-REQ-002, 004–005. | Security operations assign triage, escalation, capacity and recovery ownership. | Delivery, surge and incident exercises missing. | Delayed detection and response remain. Acceptance unverified. |

## Pattern selection

| Requirement | Pattern and readiness | Platform fit | Dependencies and gap |
| --- | --- | --- | --- |
| CSP-REQ-001–005 | [Defender operating pattern](../../patterns/security/defender-standard.md), guidance only. CSP-REQ-001–005 inherit CSP-STD-001–015 from the standard. | Platform defines coverage and response contracts. | Use the [operations runbook](../../runbooks/defender-for-cloud-operations.md). Verify selected plans, coverage, routing and response separately. |
| CSP-REQ-003 | [Identity design](platform-identity-access.md) and [secrets design](secrets-key-management-platform.md) link to buildable components, partial controls and recorded component tests. | Potential access and credential dependencies. | Defender integration, permissions, actual coverage and response are not established by those tests. |

## Well-Architected Framework and evidence

This is a platform view only, not certification. CSP-SRC-004 supports the limited
CSPM and workload protection claim. Specific coverage and product behaviour need
verification.

| Pillar | Requirement and decision IDs and evidence | Trade-off or gap | Guidance |
| --- | --- | --- | --- |
| Reliability | CSP-REQ-002, 004; CSP-DEC-003. | Alert delivery and response dependencies, recovery and freshness untested. | CSP-SRC-004. Availability behaviour unverified. |
| Security | CSP-REQ-001–004; CSP-DEC-001–003; GR-001/002. | Broader visibility versus access and privacy risk. Detection is not complete coverage. | CSP-SRC-004. Plan-specific controls unverified. |
| Cost Optimization | CSP-REQ-005; CSP-DEC-003; GR-003. | Protection scope, telemetry and operations costs require inventory and budgets. Paid plans charge after 30 days or a trial usage limit, whichever is first. Some features charge from the first day. | CSP-SRC-005–006. Pricing amounts unverified. |
| Operational Excellence | CSP-REQ-002, 004; CSP-DEC-002–003. | Central triage needs ownership, response capacity and remediation handoffs. | Runbooks and response targets missing. |
| Performance Efficiency | CSP-REQ-001–002, 005; CSP-DEC-001–003. | Assessment freshness, volume and integrations require measurement. | Product limits and performance unverified. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review scope, inventory, access, protection options, data handling, response routing and what each plan deploys. | Supply ownership, resources, contacts and remediation authority. Approve changes to their resources. | Follow [Start here](#start-here). Eligibility, contract and runbook missing. |
| Operations | Reconcile coverage, monitor health and alerts, triage, track remediation, capacity, cost and recovery. | Resource owners investigate and remediate. Incident responders coordinate incidents. | Cadence, retention, response targets and exercises missing. |
| Change and transition | Assess scope, feature, interface, version, cost and control changes. Stage them, communicate and set rollback triggers. | Test affected integrations and migrate ownership. | Baseline and compatibility plan missing. If evidence or configuration cannot be restored, stop and escalate. |
| Exceptions and deprecation | Track risk, compensation, approval and expiry. Communicate retirement and support period. | Risk owner accepts exceptions. Consumers migrate and close findings. | Approval and notice period unverified. |
| Offboarding | Follow the steps below. Remove authorised scope access and integrations. Keep or dispose of findings under agreed policy. | Confirm ownership transfer, remaining coverage and authorisation. | Retention and disposal evidence missing. |

Offboarding removes threat detection. Agree what covers the resources next.

Steps 2 to 4 are only for subscriptions whose plans are managed in the Azure
portal. If plans are managed in the Defender portal (preview), disable them in
the [Defender portal](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-portal/manage-plans-defender-portal).
Include any inherited or global setting at management group or tenant scope.
Using only the Azure portal steps there may leave billing running. Whether step 4
is also needed there is unverified.

Follow the [disable plans page](https://learn.microsoft.com/en-us/azure/defender-for-cloud/disable-plans) (CSP-SRC-012):

1. List the extensions and other resources the plans created. Turning a plan off
   does not uninstall extensions (CSP-SRC-005).
2. Turn off each plan on each subscription, and on each workspace where set.
3. Turn off resource-level settings. They can keep charging after the
   subscription plan is off.
4. Turn off autoprovisioning and remove the policy assignments that redeploy
   components.
5. Remove unwanted extensions. Delete a plan's workspace or storage account only
   after the retention decision, because deletion can destroy records.
6. Check **Cost Management + Billing** for Defender meters. Done when no new
   charges appear and the coverage workbook shows no coverage.

## Deployment and guardrails

| Requirement | Pattern and component | Root / entrypoint | Inputs, version and evidence |
| --- | --- | --- | --- |
| CSP-REQ-001–005 | [Defender operating guidance](../../patterns/security/defender-standard.md) and [runbook](../../runbooks/defender-for-cloud-operations.md). No deployment component. | The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) runs a documented networking subset. It does not compose this service. No Defender-specific root identified. | Scope, inventory, plan, identity, interfaces and versions unverified. Engineering and operations must agree protected state, backend, ownership, locking, backup and recovery. |

Keep modules flat and independent, with cross-domain composition only in the
reference landing zone. Avoid duplicate state ownership or local-state fallback.
Coordinate implementation through the repository owner.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Coverage, evidence and owner |
| --- | --- | --- | --- | --- |
| CSP-REQ-003, GR-001: relevant network paths | No posture or protection-path check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | [ACR controls](../../../infra/policy-as-code/ACR.md) are ACR-specific, not coverage of these paths. Network, security and policy owners verify flows and commission controls. |
| CSP-REQ-003, GR-002: transport and data | No posture or protection-specific check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | ACR admin controls do not establish TLS or data protection for this capability. Security and policy owners verify actual paths and stores. |
| CSP-REQ-005, GR-003: taggable resources | No posture or protection-resource check identified. | No relevant rule or test identified. | No relevant definition or assignment evidence identified. | [Coverage register](../../standards/all-resources/coverage.yaml) lists partial checks for other services, such as [VNet](../../../infra/policy-as-code/VNet.md) and [ACR](../../../infra/policy-as-code/ACR.md). None covers posture or protection resources. Governance and policy owners verify tag support, values and allocation. |

No control tests, Azure assignment or enforcement are evidenced here. A file
existing does not prove the control works. Command, result, date and tested
revision are missing. Manual review does not replace the required control
lifecycle.

### Current guardrail applicability

Apply the current [guardrail coverage register](../../standards/all-resources/coverage.yaml) alongside the original GR-001 to GR-003 mappings.
Configuration checks do not prove assignment, effective access or operational outcomes.

| Requirement and threat | Current guardrail and standard | Evidence still required |
| --- | --- | --- |
| CSP-REQ-003, CSP-THR-002 | [GR-005](../../standards/all-resources/GR-005-least-privilege.md) and [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), CSP-STD-002/003/013 | Scoped roles, denied changes and approved suppression or disablement. |
| CSP-REQ-002/004, CSP-THR-003/004 | [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), CSP-STD-004/005/008 | Protected records, alert delivery and responder exercise. |
| CSP-REQ-001/002/005, CSP-THR-001/002 | [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) and [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md), CSP-STD-007/009/010/012 | Inventory, supported assessment coverage, drift and stale-evidence review. |
| CSP-REQ-003/004 | [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) and [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Assess identity, export credentials, configuration recovery and evidence location for each selected integration. |

## Promotion gates and acceptance

Example gates, subject to owner agreement, not approvals:

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, contract, sources and risks reviewed. | Security architecture owner. Acceptance missing. |
| Architecture approval | Threat model, coverage, choices, exceptions and operational responsibilities accepted separately. | Architecture, security, engineering and operations. All outstanding. |
| Deployable | Pattern, root, controls, tests, versions and response arrangements verified. | Engineering, security and operations. All outstanding. |

Environment-specific deployment authorisation, Azure verification and operational
acceptance are separate. None is recorded.

## Validation checklist

First onboarding:

- [ ] Each enrolled subscription appears in asset inventory with recommendations.
- [ ] Enabled paid plans match the approved list exactly.
- [ ] A sample alert reaches the named responder, if a protection plan is approved.
      The person who creates it needs the Subscription Contributor role.
- [ ] Every uncovered workload has a named risk owner.

Before acceptance:

- [ ] Confirm requirements, criteria, source of truth and traceability.
- [ ] Agree contract, inventory, coverage, integration and five pillar trade-offs.
- [ ] Review threat model, residual risks, exceptions and access boundaries.
- [ ] Verify patterns, entrypoints, lifecycle controls and actual Azure scope.
- [ ] Rehearse onboarding, triage, change, recovery and offboarding. Obtain separate gate acceptances.
- [ ] Validate links and diagrams, recording revision, commands and evidence.

On 2026-12-08 a manual check matched the relative link targets in this and its
domain index against repository listings. None were missing. This was not an
automated link check, and no tested revision or command is recorded. External
links, diagrams, controls and Azure were not tested during authoring.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| CSP-OPEN-001 | CSP-REQ-001–005 | Baseline, business source, eligible scope, criteria, SLO and ownership unknown. | Repository and security owner. | Confirm contract and dated acceptance. Review date TBD. | Open |
| CSP-OPEN-002 | CSP-DEC-001 | Plan, resource and threat coverage, regional availability, prerequisites and feature behaviour unverified. | Security architect / evidence-verifier. | Check current primary sources and compare options. Independent verifier not available during authoring. | Open |
| CSP-OPEN-003 | CSP-THR-001–004 | Threat model, detection tests, privacy and residual risk acceptance missing. | Security, privacy and operations owners. | Produce assessment, inventory reconciliation and incident exercises. | Open |
| CSP-OPEN-004 | CSP-REQ-001–005 | Operating pattern and procedure exist. Deployment, control lifecycle, response evidence and gate approvals remain unverified. | Engineering, policy and operations owners. | Supply tested revision, results, assignments and separate acceptance. | Open |
| CSP-OPEN-005 | CSP-REQ-001–005 | Editable logical source and deployment drawing exist above. Rendered and semantic inspection remain pending. | Diagram owner. | Inspect views against repository standard after boundary decisions. | Open |

## Related artefacts and sources

- [Platform identity](platform-identity-access.md), [secrets and key management](secrets-key-management-platform.md), [network inspection](../networking/network-security-inspection-platform.md).
- [Security patterns](../../patterns/security/README.md), [ADR catalogue](../../standards/decisions/README.md). The operating pattern exists. No accepted posture-specific ADR is identified.
- [Microsoft Defender for Cloud introduction](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction), CSP-SRC-004.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars): framework reference, opened and checked 2026-12-08.
- CSP-SRC-005: [Connect your Azure subscriptions to Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription), checked 2026-12-08.
- CSP-SRC-006 to CSP-SRC-012: see the [source table](#requirements-and-traceability).
- Workload compositions consuming this platform: none identified.
