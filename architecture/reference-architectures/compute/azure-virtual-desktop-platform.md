---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Virtual Desktop technology platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; identity, networking, data, security and management dependencies |
| Owner | Compute platform owner recommended; accountable owner unverified |
| Last reviewed | 2026-12-08; repository context and authoring source check, not an independent evidence review |

## Business need and platform outcome

The [programme](../../../TODO.md) and task request (AVD-SRC-001) call for a reusable virtual desktop platform, not a desktop or application solution. The intended outcome is a governed service interface for delivering virtual desktops and applications to eligible consumers. The [Azure Virtual Desktop overview](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview) describes desktop and application virtualisation (AVD-SRC-003). Business sponsor, existing estate, agreed outcomes and target state are unverified.

## Applicability and boundaries

Consider this capability where remote access to virtual desktops or applications is needed and licensing, client, identity, network, region and operations requirements can be met. It is not a general replacement for all VM or container hosting. Workload teams own application compatibility, desktop experience, data classification and acceptance; platform teams recommend the common access, host and lifecycle contract. External identity, client devices, applications, profile storage, networking and monitoring remain dependencies.

Assume enterprise owners can supply an authorised landing zone, identity, DNS, approved connectivity and support. Validate eligibility and licensing for users, OS images and any external access, region and quota, host capacity, operating system support, service dependencies and costs before onboarding. Azure Virtual Desktop (classic) was retired on 30 September 2026 and connections are documented as blocked (AVD-SRC-003). Treat any remaining classic estate as urgent remediation. No baseline, migration scope or target deployment is evidenced.

Check client software before onboarding. The Remote Desktop client for Windows (MSI) reached end of support on 27 March 2026 for public cloud environments (AVD-SRC-005). Recommended: require Windows App, exclude the old MSI and Microsoft Store Remote Desktop clients, and migrate any remaining users.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Eligible teams request desktops or applications; end users connect using approved clients; operators manage the platform through agreed Azure management interfaces. Client, interface and API versions, tenancy and eligibility are TBD. | Platform, identity and consumer owners; agreement missing. |
| Variants and prerequisites | Assess pooled versus personal host arrangements and desktop versus application delivery; eligibility, supported images, licences, session limits, profiles and regional compatibility need verification. No variant is approved. | Compute, licence, identity and consumer owners; support matrix missing. |
| Service expectations | Availability, support hours, onboarding time, session performance, recovery time and retention targets are TBD; no SLO is committed. | Service owner and consumer agreement unverified. |
| Ownership | Platform recommends host and access lifecycle; consumers own applications, data and user acceptance; enterprise owners supply identity, network and shared services. Agree guest patching, profile protection, client support and provider escalation explicitly. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

The following are recommended design needs from the request and repository controls, not approved enterprise targets. Bare numbers in later tables refer to AVD-REQ identifiers. Guardrails apply by actual scope, not merely by register membership.

| Source ID | Source and verification |
| --- | --- |
| AVD-SRC-001 | [Programme](../../../TODO.md), agreed 2026-12-08, and task request; request is not a versioned requirements record. |
| AVD-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), repository context read 2026-12-08. GR-001 applies to relevant network paths although not listed under compute. |
| AVD-SRC-003 | [Azure Virtual Desktop overview](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview), checked during authoring 2026-12-08 for virtual desktops and apps, classic retirement on 30 September 2026 and blocked classic connections; not independently verified here. |
| AVD-SRC-004 | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md), Recommended 2026-12-07; [compute patterns](../../patterns/compute/README.md) and [landing zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md), read 2026-12-08. |
| AVD-SRC-005 | [What's new in the Remote Desktop client for Windows](https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows), evidence review 2026-12-08 for client end of support. |

| Requirement | Source and acceptance | Response / pattern | Validation and owner |
| --- | --- | --- | --- |
| AVD-REQ-001 | Define reusable access and onboarding contract, SRC-001, 003; eligible users, clients and interfaces TBD. | AVD-DEC-001; host and access pattern gap. | Validate client, authorisation and onboarding; compute/identity owners. |
| AVD-REQ-002 | Restrict access and paths and protect data, SRC-002; approved flows, encryption and exceptions TBD. | AVD-DEC-002; GR-001/002; network pattern may contribute. | Test allowed and denied access, transport and data protection; security/network owners. |
| AVD-REQ-003 | Provide recoverable operation, SRC-001; availability, RTO, RPO, profile and app recovery criteria TBD. | AVD-DEC-003; recovery integration gap. | Failure and restore exercises; operations and consumer owners. |
| AVD-REQ-004 | Manage capacity, cost and allocation, SRC-001/002; performance, budget and approved tag values TBD. | AVD-DEC-004; GR-003. | Load and capacity test, tag and cost reconciliation; compute/FinOps owners. |
| AVD-REQ-005 | Define image, host and consumer lifecycle, SRC-001; support and patch ownership TBD. | AVD-DEC-005; compute pattern gap. | Patch, rollout, rollback and offboarding tests; operations owner. |

| Record | Version, provenance and source of truth | Trace and action |
| --- | --- | --- |
| AVD-REQ-001–005 and AVD-DEC-001–005 | This design v0.1; canonical requirements, decision authority and approval record unverified. | Platform owner to agree criteria and review consequential decisions. |
| ADR and patterns | AVD-SRC-004; repository working-tree revision unrecorded; ADR-0001 Recommended. | 002–005; verify applicability, pattern version and dependencies. |
| Controls and evidence | AVD-SRC-002; [control inventory](../../../infra/policy-as-code/README.md); tested revision unrecorded. | 002, 004; security and engineering to establish service-specific coverage and evidence. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. Repository owner to confirm source of truth and tested revision; a link is not evidence of deployment.

## Platform architecture

### Topology and flows

**Diagram placeholders:** context/logical view and, after placement decisions, deployment/network view for platform architects. Show external clients and identity, recommended access service, host pools and session hosts, profiles, workload services, management, telemetry and recovery; regions, trust and ownership boundaries, directional flows and recommended versus external elements. Editable source and rendered figures are missing; follow the [diagram standard](../../diagrams/README.md).

Recommended flows, not deployed evidence:

1. A user on an external client authenticates through enterprise identity and requests an authorised desktop or application via the Virtual Desktop service boundary. Confirm client and authentication paths, policy and any public service dependencies.
2. The service connects the user to an eligible session host. The host accesses profile storage, application and data services across separately controlled network and identity boundaries. Network reachability alone does not grant authorisation.
3. An operator or deployment system crosses the management-plane boundary to configure the service, hosts and assignments. Guest administration is a separate access path; validate supported methods, emergency access and required outbound service connectivity rather than assume direct inbound access is required.
4. Hosts and service telemetry flow to external monitoring; protection and restoration of profiles and other data cross to separately owned services. Consumers validate application and user recovery.

Region placement, control/data paths, host management and supported private connectivity are unresolved; verify each path against current documentation. Do not equate private endpoints for supported dependencies with an entirely private Virtual Desktop service. Baseline and implemented topology are unknown.

### Components, standards and interfaces

| Building block | Role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Virtual Desktop service and host pools | Brokered desktop/app capability; 001, 003 | Management plane and user clients; service and host-pool modes need current verification. | Platform; overview SRC-003 only. |
| Session hosts and images | Guest capacity and lifecycle; 001, 004–005 | VM, OS image, licence, patch and access choices; validate compatibility. | Compute and consumer; operating split unagreed. |
| Identity and client | Authentication, assignment and user access; 001–002 | Enterprise identity, conditional access and approved client; support and policy TBD. | Identity and endpoint owners; integration unverified. |
| Profiles, application and data | External consumer dependencies; 002–003 | Storage and recovery, identity and network paths; profile solution not selected. | Data and consumer owners; compatibility and backup unverified. |
| Telemetry and governance | Operations and cost; 003–005 | Alerting, access audit, tags and policy scopes supplied externally. | Operations and governance; evidence missing. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies scope and shared services; platform checks region, host capacity and quota. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. |
| Identity | Identity owner supplies user and operator lifecycle; consumer identifies eligible users and approvals. | [Identity design](../security/platform-identity-access.md); assignments and client compatibility unverified. |
| Networking | Network owner supplies DNS, routes, egress and segmentation; consumer identifies application paths. | [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; service-specific flows and support unverified. |
| Governance | Governance owner agrees tag catalogue, policy scopes and exceptions; engineering implements controls. | GR-001–003; live assignments unknown. |
| Monitoring and recovery | Operations routes host, session and service incidents; storage and consumer owners define restore and validate user experience. | Runbooks, coverage and responsibility split unverified. |

## Technical design and decisions

All local decisions are recommendations; decision-maker authority and acceptance are unverified. Only the overview claims in SRC-003 have a reported product source check. Product-specific limitations, service configuration and supported variants require current primary-source checks.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status / owner |
| --- | --- | --- | --- |
| AVD-DEC-001 | 001, 005 | Offer a governed virtual desktop and app interface with a tested catalogue; a narrow catalogue simplifies support but limits consumer choice. | Recommended; compute owner. |
| AVD-DEC-002 | 002 | Separate user, operator and guest privileges; document every service, host and dependency path and apply GR-001/002. Private access is conditional on actual support. | Recommended; identity/security/network owners. |
| AVD-DEC-003 | 003 | Agree host replacement, profile/data protection and restore responsibilities; spare capacity and resilient dependencies cost more and do not alone prove user recovery. | Recommended; operations and consumer owners. |
| AVD-DEC-004 | 004 | Size and allocate capacity using measured concurrency and workload demand; tag supported resources under GR-003 and attribute other charges separately. | Recommended; compute/FinOps owners. |
| AVD-DEC-005 | 005 | Version images and changes; define patch windows, validation, rollback and user communications. Maintenance can interrupt sessions. | Recommended; compute/operations owners. |

### Alternatives and variants

| Option | IDs and fit | Trade-off / status |
| --- | --- | --- |
| Pooled or personal hosts | 001, 003–005; evaluate shared capacity versus individual user needs. | Isolation, persistence, cost, licensing and recovery implications require service-specific verification; neither is selected. |
| Desktop or application delivery | 001–002; assess user and app needs. | Different client and application validation; do not assume equivalent experience or access controls. |
| Individual [VM platform](azure-virtual-machine-platform.md) or physical endpoint | 001, 004–005; consider where a virtual desktop service contract is unnecessary. | Different access, user experience and operating responsibilities; no equivalence or selection implied. |

## Security and threat model

Assets include user sessions, host images and credentials, profiles, data, assignments and management state. Trust boundaries and flows are above. No threat model or risk acceptance was identified; security owner to conduct a review.

| Threat | Requirements / controls | Recommended mitigation and owner | Tests and residual risk |
| --- | --- | --- | --- |
| AVD-TH-001: unauthorised user or operator | 001–002; GR-002 | Separate least-privilege assignments, validate user and admin access; identity/security owners. | Negative access and session tests missing; credential compromise remains, acceptance unverified. |
| AVD-TH-002: exposed host or lateral movement | 002; GR-001 | Document and restrict host, service and application flows, including admin access; network owner. | DNS, reachability and denial tests missing; compromised host risk unaccepted. |
| AVD-TH-003: compromised image or unpatched guest | 001, 005; control gap | Verify provenance and assign patching and host replacement; compute owner. | Image and patch tests missing; residual risk owner and acceptance unknown. |
| AVD-TH-004: profile loss or disclosure | 002–003; GR-002 | Protect storage, transport and restore access; data/security owners. | Encryption and restore evidence missing; key or storage failure remains unaccepted. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| 001–005 | [Compute patterns](../../patterns/compute/README.md): none documented. | No Virtual Desktop golden component or supported configuration; engineering owner to recommend. |
| 002 | [VNet pattern](../../patterns/networking/virtual-network.md), buildable, not verified in Azure. | Potential external network dependency only; does not establish host isolation, routes or service connectivity. |
| 003 | No Virtual Desktop recovery pattern identified. | Profile, host and application recovery contracts and dependencies need separate design. |

## Well-Architected Framework and evidence

Platform lens, not certification. [Microsoft WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars) are a reference; opened and checked 2026-12-08.

| Pillar | Requirements / decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | 003; DEC-003 | Host capacity, profile storage and identity may fail independently; recovery targets and exercises missing. |
| Security | 002; DEC-002 | Tight access and segmentation add operational dependencies; client, host and management controls need threat review. |
| Cost Optimization | 004; DEC-004 | Spare capacity and licence choices affect cost; utilisation, licence eligibility and allocation evidence missing. |
| Operational Excellence | 005; DEC-005 | Image updates and host maintenance need coordinated windows, monitoring and rollback; runbooks missing. |
| Performance Efficiency | 001, 004; DEC-001/004 | Concurrency, region, client connectivity and app demand affect experience; representative tests and capacity limits missing. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence / action |
| --- | --- | --- | --- |
| Onboarding | Check identity, region, quotas, licence, supported image, client and network prerequisites; assign access. | Supply users, application, profile, classification and demand; verify entitlement. | Agreement, compatibility matrix and acceptance missing. |
| Operations | Monitor capacity and session/host health, coordinate incidents and guest maintenance; manage access and cost. | Application and profile owners validate their services; identity/network owners handle dependencies. | Alerts, escalation, patch and recovery runbooks TBD. |
| Change and transition | Assess client, image, OS, profile, licence and interface compatibility; stage, communicate and monitor rollout; define rollback triggers. | Test application and user experience; approve migration and recovery scope. | Classic estate unknown; any remaining classic estate needs urgent remediation, and its migration plan is missing. Rollback after irreversible data changes may require restore, verify first. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry and notices. | Risk owner accepts any exception and plans migration. | No exception, schedule or approval evidenced. |
| Offboarding | Remove assignments and retire hosts after authorisation; arrange retention and disposal. | Confirm data ownership, export, retention and closure. | Evidence and runbook missing. |

## Deployment and guardrails

No Virtual Desktop module, runtime pattern, Terraform root or Terragrunt unit was identified. The register's VM path is planned, not a Virtual Desktop implementation. [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. Cross-domain composition belongs there; modules are not roots. Engineering must define versions, interfaces, protected state/backend ownership and dependencies before implementation.

| Requirements | Pattern / component and entrypoint | Inputs and evidence |
| --- | --- | --- |
| 001–005 | No Virtual Desktop pattern, component or runnable root identified. | Hosts, images, licences, network, identity and operational inputs TBD; no tested revision or Azure evidence; engineering owner. |
| 002 | VNet pattern above is buildable, not verified in Azure; no Virtual Desktop integration root identified. | Network owner to validate service paths; module existence does not establish connectivity or enforcement. |

| Requirements / guardrail | Checkov | OPA and tests | Azure Policy | Coverage and action |
| --- | --- | --- | --- | --- |
| 002 / GR-001 network boundaries | No Virtual Desktop-specific check identified. | No Virtual Desktop-specific policy/test identified. | No Virtual Desktop-specific definition or assignment identified. | Document and test paths, private support and exceptions; network/policy owners. |
| 002 / GR-002 encryption, TLS, identity | No Virtual Desktop-specific check identified. | No Virtual Desktop-specific policy/test identified. | No Virtual Desktop-specific definition or assignment identified. | Verify hosts, profiles and every transport path; security/policy owners. |
| 004 / GR-003 tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) for VNet only. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [test](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego), VNet only. | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignment unverified. | Partial dependency coverage, not Virtual Desktop resources or value quality; policy owner to verify. |

Control files are not proof of equivalence or enforcement. No tests were run for this design; command, result, revision, date and live assignment evidence are missing. Route implementation to Terraform/policy owners via repository owner.

## Promotion gates and acceptance

Recommended only; repository owner must agree decision rights and evidence.

| Gate | Required evidence / accountable reviewers |
| --- | --- |
| Design review | Scope, requirements, contract, sources and open items reviewed by platform owner; acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations separately review design, threat model, exceptions and handoffs; all approvals missing. |
| Deployable | Engineering, security and operations verify implementation, prerequisites, controls, tests and runbooks; evidence missing. |
| Environment verification | Separately authorised operators verify region, licence, client, paths, policy assignment and recovery in intended environment; no Azure operation authorised or performed. |

Architecture approval is not deployability, deployment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, acceptance criteria, traceability and service contract.
- [ ] Verify sources, region, licences, service capabilities, limits, and remediate any remaining classic estate urgently.
- [ ] Review threat model, integration flows, guardrails and all WAF trade-offs.
- [ ] Verify patterns, entrypoints, controls, test revision and live assignments separately.
- [ ] Agree operations, recovery, consumer lifecycle and separate promotion approvals.

## Open items

| Item | Related IDs | Gap / action | Owner | Status |
| --- | --- | --- | --- | --- |
| AVD-OPEN-001 | 001, 004 | Confirm consumers, region, licences, supported clients and demand; obtain current Microsoft source and entitlement evidence. | Platform/licensing owner | Open |
| AVD-OPEN-002 | 002 | Verify identity, connectivity, guest admin and service limitations; threat model and exceptions. | Security/network owner | Open |
| AVD-OPEN-003 | 003, 005 | Agree profile protection, recovery targets, patching, urgent remediation of any remaining classic estate and rollback; exercise. | Operations/consumer owner | Open |
| AVD-OPEN-004 | 001–005 | Establish pattern, controls, tested revision, policy scope and separate approvals. | Engineering/policy/repository owner | Open |
| AVD-OPEN-005 | 001–005 | Cited links and WAF pillars opened and checked 2026-12-08; verify configuration-specific product claims and WAF evidence. | Evidence verifier / repository owner | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md); [VM platform design](azure-virtual-machine-platform.md).
- [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; [guardrails](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md).
- [Microsoft Azure Virtual Desktop overview](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview), checked during authoring 2026-12-08. Service guide, deployment evidence and workload composition for this capability not identified.
- [AVD-SRC-005] — [What's new in the Remote Desktop client for Windows](https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows)
