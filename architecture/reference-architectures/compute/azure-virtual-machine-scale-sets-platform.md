---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure virtual machine scale sets platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; networking, security, management and governance dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-08, repository context and authoring source check; no independent evidence-verifier review |

## Business need and platform outcome

The [programme](../../../TODO.md) and task request (SS-SRC-001) call for a reusable virtual machine scale sets platform. Recommend a service contract for a managed group lifecycle and capacity interface, not a workload architecture. Microsoft describes scale sets as scalable groups of VMs and the orchestration mode as chosen at creation (SS-SRC-003). Actual estate, baseline, sponsor and outcomes are unverified.

## Applicability and boundaries

Consider this platform when consumers need a coordinated VM group and can define capacity, health, rollout and instance-lifecycle expectations. For individually managed instances assess the [VM platform design](azure-virtual-machine-platform.md); for other compute models use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md). Grouping alone does not establish workload availability, safe scaling or recovery.

In scope: group creation, orchestration-mode selection, capacity change, image and configuration rollout, instance health and operational hand-offs. Workload traffic routing, health semantics, state handling, application deployment, performance targets and application recovery remain consumer design. No autoscale mechanism, health integration, orchestration mode or upgrade behaviour is promised until verified.

Assume landing zone, identity, network, approved images, monitoring and recovery services are externally supplied. Owners must verify region, quota, SKU, OS, licence, mode-specific capabilities, dependency compatibility and cost before selection. Unknown inputs block a supported contract.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload teams request and operate a VM group, capacity changes and authorised instance access. Management interface, versions, eligibility and ownership TBD. | Compute and consumer owners; agreement missing. |
| Variants and prerequisites | Flexible orchestration is the recommended default; Uniform needs a documented exception; verify mode-specific features, APIs, limits and regional support before inclusion. Consumer supplies image, capacity range, health, state, traffic, licence and recovery requirements. | Compute and consumer owners; supported matrix unverified. |
| Service expectations | Availability, group convergence, support hours, provisioning and scale latency, RPO/RTO and safe rollout targets TBD; no SLO agreed. | Service and consumer owners; acceptance missing. |
| Ownership | Platform recommends group configuration, capacity interface and baseline; consumer owns application health, readiness, state, traffic and workload recovery. Guest patching, incident response and provider escalation split TBD. | Roles recommended, not assigned. |

## Requirements and traceability

These are design needs derived from the request and repository guidance, not approved enterprise requirements. Guardrail intent is not proof of enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SS-SRC-001 | [Programme](../../../TODO.md) and task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| SS-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08; GR-001 applies to network paths despite its absence from compute register entry. |
| SS-SRC-003 | [Scale sets overview](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview) | Checked during authoring 2026-12-08 for scalable VM groups and orchestration mode chosen at creation; no independent verifier review. |
| SS-SRC-004 | [Compute patterns](../../patterns/compute/README.md), [ADR catalogue](../../adrs/README.md), [landing zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) | Repository context read 2026-12-08; revisions unrecorded. |
| SS-SRC-005 | [Orchestration modes](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes) | Opened and checked 2026-12-08: Microsoft recommends Flexible; the mode cannot be changed after creation. An evidence review on 2026-12-08 also used its Flexible feature limits. |
| SS-SRC-006 | [Automatic OS image upgrades](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-upgrade) | Evidence review 2026-12-08: Flexible support is preview; upgrades overwrite provisioning data. |
| SS-SRC-007 | [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview) | Evidence review 2026-12-08: retirement on 15 September 2028. |
| SS-SRC-008 | [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) | Evidence review 2026-12-08: private subnet default and explicit outbound. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| SS-REQ-001 | Offer a bounded group lifecycle and mode selection interface (SS-SRC-001, 003). | Supported modes, API versions and eligibility TBD. | SS-DEC-001; no compute pattern. | Mode and onboarding tests missing; compute owner. |
| SS-REQ-002 | Control capacity changes and protect instance lifecycle (SS-SRC-001). | Capacity bounds, scale latency, health and safe removal criteria TBD. | SS-DEC-002; no compute pattern. | Scale-out/in, drain and failure tests missing; compute and consumer owners. |
| SS-REQ-003 | Protect group, guest, data and access paths (SS-SRC-002). | GR-001 flows and GR-002 data and transport controls; approval and exceptions TBD. | SS-DEC-003; no compute pattern. | Allowed/denied path, encryption, guest and image tests missing; security and network owners. |
| SS-REQ-004 | Provide controlled rollout, recovery and operations (SS-SRC-001). | Availability, RPO/RTO, rollout limits, patch and incident ownership TBD. | SS-DEC-004; no compute pattern. | Upgrade, rollback and restore exercises missing; operations and consumer owners. |
| SS-REQ-005 | Plan group performance, quota and cost attribution (SS-SRC-001, 002). | Demand, limits and budget TBD; GR-003 tag keys apply to taggable resources. | SS-DEC-005; no compute pattern. | Load, quota and cost reconciliation missing; compute and finance owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| SS-REQ-001–005, SS-DEC-001–005 | This design v0.1; SS-SRC-001–008; enterprise source of truth and decision authority unverified. | Compute owner to agree criteria and review consequential choices. |
| Pattern, component and deployment | SS-SRC-004; no scale-set pattern, component or deployment root identified; landing zone is scaffold only. | SS-REQ-001–005; engineering to define versions, root and test evidence. |
| Guardrails, controls and evidence | SS-SRC-002, working-tree revision unrecorded; [control inventory](../../../infra/policy-as-code/README.md). | SS-REQ-003, 005; policy owner to verify resource-specific scope, tests and assignment. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. Repository owner to confirm provenance and tested revision; a link is not deployment evidence.

## Platform architecture

### Topology and flows

**Diagram placeholder:** logical context and separate deployment view showing group control and instance boundaries, orchestration mode, images, scaling signals, optional traffic and health dependencies, network, identity, telemetry, recovery and regions. Show directional flows and recommended versus external elements. Editable source and render are missing.

1. Consumer submits group, mode, image and capacity inputs through an authorised management interface; management requests cross the identity and Azure control-plane boundary.
2. Recommended platform provisions a group and instances using agreed image, networking and disks. Image provenance and guest bootstrap cross the supply-chain and guest boundaries.
3. Consumer health and demand signals inform an agreed capacity process; a manual or automated mechanism is a candidate, not an established integration. Instance creation and removal affect workload traffic and state; the consumer defines readiness, draining and safe removal.
4. Group and guest telemetry flow to external monitoring and incident services; authorised restoration crosses to a separate protection service. Consumers validate application and data recovery.

**Outbound access must be designed explicitly.** Flexible orchestration has no default outbound connectivity (SS-SRC-005). For API versions released after 31 March 2026, new virtual networks also default to private subnets, which need an explicit outbound method; without one, services such as Windows activation and Windows Update do not work. Older API versions leave the `defaultOutboundAccess` setting null, which still allows implicit outbound access (SS-SRC-008). Recommended: require private subnets and an explicit outbound path, such as a NAT gateway or firewall, as a network-owner input.

No region, placement, health probe, traffic manager, scaling mechanism or baseline is evidenced. Instance count changes do not by themselves guarantee healthy service.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Scale set and instances | Group lifecycle and mode; SS-REQ-001–002 | Mode is selected at creation and cannot be changed (SS-SRC-003, 005); feature and migration behaviour require separate verification. | Compute owner; support matrix missing. |
| Image and guest baseline | Versioned configuration and patch coordination; SS-REQ-003–004 | Image source, rollout method, OS and licence versions TBD. | Compute and consumer owners; compatibility unknown. |
| Capacity and health | Change capacity based on agreed inputs; SS-REQ-002, 005 | Health, readiness, demand signals, scale-in safety and any autoscale integration are unverified. | Compute and consumer owners; tests missing. |
| Network, identity, disks and recovery | Access, flows and data protection; SS-REQ-003–004 | Separately provided scopes, connectivity, encryption and recovery interfaces; verify compatibility by mode. | Dependency owners; no implementation evidence. |
| Telemetry and governance | Group/instance visibility and attribution; SS-REQ-004–005 | Alert routing, tag catalogue and state management are external dependencies. | Operations and governance; interfaces unagreed. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Placement, quotas, policy scope and shared services supplied externally; compute specifies group needs. | [Scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only; baseline unknown. |
| Identity | Identity owner supplies grants; compute limits management and instance access; consumer owns workload permissions. | [Identity platform design](../security/platform-identity-access.md); unimplemented dependency for this design. |
| Networking | Network owner supplies segmentation, DNS and permitted flows; consumer defines traffic and health dependencies. | [Hub-spoke platform design](../networking/hub-spoke-platform.md), [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; no actual topology evidenced. |
| Governance | Governance owner agrees policy, tagging and exceptions; engineering implements lifecycle controls. | GR-001–003; assignments and exception authority unknown. |
| Monitoring and recovery | Operations routes group/instance alerts and coordinates restore; consumers test workload recovery. | [Monitor](../management/azure-monitor-platform.md) and [Backup](../management/azure-backup-platform.md) designs; support for selected group and guest configuration unverified. |
| Secrets and keys | Security owner supplies lifecycle where required; consumers identify sensitive paths. | [Secrets platform design](../security/secrets-key-management-platform.md); integration unknown. |

## Technical design and decisions

Choices are recommendations, not accepted ADRs. Mode-specific behaviour, API support, capacity, quotas, placement, upgrades and recovery need current primary-source checks and environment verification. [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended and does not decide scale-set mode.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| SS-DEC-001 | SS-REQ-001 | Default to Flexible orchestration, as Microsoft recommends (SS-SRC-005). Allow Uniform only as a documented exception with its consumer need and trade-offs. The mode cannot be changed after creation, so a change means migrating to a new scale set. | Recommended; compute architect and decision authority unverified. |
| SS-DEC-002 | SS-REQ-002, 005 | Agree minimum/maximum capacity, scale triggers and safe instance removal with consumer. Manual capacity is simpler; automated changes need signal, quota and failure safeguards. | Recommended; compute and consumer owners. |
| SS-DEC-003 | SS-REQ-003 | Restrict management and data paths and protect images, disks and transport. Security controls add guest and dependency operations. | Recommended; security and network owners. |
| SS-DEC-004 | SS-REQ-004 | Version group configuration and image; plan staged changes, health checks, recovery and rollback. Staging reduces blast radius but extends rollout and may need extra capacity. | Recommended; compute and operations owners. |
| SS-DEC-005 | SS-REQ-005 | Forecast instance, disk, network and operational cost against expected demand and quotas; headroom improves responsiveness but costs more. | Recommended; compute and finance owners. |

Flexible orchestration has trade-offs to check before accepting SS-DEC-001:

- Image-based automatic OS upgrades: Microsoft pages disagree. The automatic upgrade page says Flexible support is in preview (SS-SRC-006); the orchestration modes page lists it as unsupported (SS-SRC-005). Recommended: do not rely on it for production, and plan another image rollout and patching method.
- Where automatic OS upgrade is used, it overwrites the VM's provisioning data, including administrator credentials and custom data, with the scale set model (SS-SRC-006).
- System-assigned managed identity is not supported, and application health monitoring needs the health extension rather than a load balancer probe (SS-SRC-005).

**Do not use Azure Disk Encryption.** It retires on 15 September 2028. After that date, workloads that use it keep running, but their encrypted disks fail to unlock after a VM reboot (SS-SRC-007). Recommended for SS-DEC-003: use encryption at host, after checking size and region support, and plan the migration of any existing encrypted instances and their backups well before that date.

### Alternatives and variants

| Variant | IDs | Fit and trade-off |
| --- | --- | --- |
| Flexible or Uniform orchestration | SS-REQ-001; SS-DEC-001 | Flexible is the recommended default; Uniform is a documented exception. Mode is fixed at creation. Known Flexible limits are listed above; other differences in supported features, instance management, upgrades and migration are unverified for the selected configuration, so do not promise them until checked. |
| Manual or automated capacity | SS-REQ-002, 005; SS-DEC-002 | Manual changes provide direct control; automation may respond faster but needs validated signal, bounds, permissions and incident handling. Service support is unverified. |
| Separate VMs | SS-REQ-001; SS-DEC-001 | Useful where per-instance lifecycles matter more than group management; greater coordination burden. See [VM design](azure-virtual-machine-platform.md). |

## Security and threat model

Assets include group configuration, images, instance identities and credentials, disks, deployment state, health signals and telemetry. Trust boundaries and flows are described above. No threat model or security review was identified; security owner to assess risks and acceptance authority.

| Threat ID | Requirement and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- | --- |
| SS-TH-001: privileged change or scale abuse | SS-REQ-001–003; GR-001, GR-002 | Scope grants, protect management and review capacity changes; identity and compute owners. | Permission and abuse tests missing; cost or availability impact remains unaccepted. |
| SS-TH-002: compromised image propagates to group | SS-REQ-003–004; control gap | Verify image provenance and stage rollout; compute and consumer owners. | Image and rollout tests missing; group-wide compromise remains unaccepted. |
| SS-TH-003: unsafe scale-in or corrupt health signal | SS-REQ-002, 004; control gap | Agree health, drain, data/state and removal safeguards; consumer and operations owners. | Scale and failure tests missing; data loss or outage risk unaccepted. |
| SS-TH-004: lateral movement or data disclosure | SS-REQ-003; GR-001, GR-002 | Restrict flows and protect disk and transport; network and security owners. | Path, encryption and key recovery tests missing; residual risk owner unknown. |

## Pattern selection

| Requirement IDs | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| SS-REQ-001–005 | [Compute patterns](../../patterns/compute/README.md): none documented or deployable. | No golden scale-set component, parameters or supported modes; engineering owner to recommend. |
| SS-REQ-003 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable, not verified in Azure. | Potential network dependency only, not a scale-set implementation. |

## Well-Architected Framework and evidence

Platform lens only; not a certification. SS-SRC-003 and SS-SRC-005 to 008 support only the claims that cite them. Other product capabilities and compatibility below are unverified and require evidence-verifier review; these are design recommendations, not Microsoft mandates.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | SS-REQ-002, 004; SS-DEC-002, 004 | Group size, health and rollout safeguards trade cost for resilience; placement and recovery support unverified. |
| Security | SS-REQ-003; SS-DEC-003 | Image and access controls add operations; group-wide blast radius and control coverage unreviewed. |
| Cost Optimization | SS-REQ-005; SS-DEC-005 | Capacity headroom improves responsiveness but raises spend; quota, scale and allocation evidence missing. |
| Operational Excellence | SS-REQ-004; SS-DEC-004 | Staged updates and image versions add coordination; patch, rollback and incident runbooks missing. |
| Performance Efficiency | SS-REQ-002, 005; SS-DEC-002 | Scaling may help variable demand but convergence, warm-up, quotas and workload benchmarks are unknown. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Review mode, image, quota, policy, interfaces and capacity. | Supply health, state, traffic, licence, capacity, security and recovery inputs. | Supported-mode matrix and contract missing. |
| Operations | Monitor group and instances; coordinate capacity, patching, incidents, cost and recovery. | Own health semantics, safe drain, workload state and recovery acceptance; agree guest patch split. | Runbooks, alerts, support hours and exercises missing. |
| Change and transition | Assess mode, API, image, dependencies and controls; stage rollout with agreed stop/rollback criteria and recovery option. Orchestration mode cannot be changed after creation; plan migration to a new scale set and verify the migration approach. | Test compatibility, state and traffic hand-off, approve workload cutover. | Migration, rollback and recovery plans missing; image rollback may not reverse data or guest changes. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry and retirement notice. | Risk owner accepts exceptions and plans migration. | Authority, approvals, support period and schedule unknown. |
| Offboarding | Remove access, retire group and handle data retention/disposal as agreed. | Authorise export, retention and deletion; confirm no required state remains. | Disposal and retention evidence missing. |

## Deployment and guardrails

No scale-set pattern, module, root or Terragrunt unit was identified. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), currently scaffold only; modules must be flat and independent.

| Requirement IDs | Pattern and component | Root, inputs and version | Validation, state and owner |
| --- | --- | --- | --- |
| SS-REQ-001–005 | No scale-set pattern or component identified. | No root; mode, image, size, capacity, health, placement, identity, network, disks, tags and versions TBD. | Engineering to define state/backend ownership and secure access, tests and tested revision; no deployment evidence. |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| SS-REQ-003; [GR-001](../../guardrails/GR-001-network-isolation.md), approved paths | No scale-set-specific check identified. | No scale-set-specific policy or test identified. | No scale-set-specific definition or assignment evidence identified. | Group, guest and network path coverage unverified; policy and network owners. |
| SS-REQ-003; [GR-002](../../guardrails/GR-002-encryption-and-tls.md), encryption and transport | No scale-set-specific check identified. | No scale-set-specific policy or test identified. | No scale-set-specific definition or assignment evidence identified. | Disk, guest transport and key lifecycle coverage unverified; security and policy owners. |
| SS-REQ-005; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), cost tags | No scale-set-specific check identified. | No scale-set-specific policy or test identified. | No scale-set-specific definition or assignment evidence identified. | Confirm effective `cost_centre`, `owner`, `environment`, `data_classification` and approved values for each taggable resource; policy and finance owners. |

[Existing controls](../../../infra/policy-as-code/README.md) target other services and are not evidence of scale-set coverage. No control tests, live assignment or enforcement have been verified for this design. Engineering and policy owners must establish lifecycle coverage and record commands, dates, results and tested revisions.

## Promotion gates and acceptance

Recommended gates require repository-owner agreement; none is passed.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and risks reviewed. | Compute architect and repository owner; review missing. |
| Architecture approval | Mode decisions, threat model, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations; all acceptance missing. |
| Deployable | Versioned root, supported variants, dependencies, tests, control coverage, state and runbooks reviewed. | Engineering, security and operations; evidence missing. |
| Environment verification | Separately authorised environment-specific validation, assignment and operational handover. | Environment owner and operators; no authorisation or Azure evidence. |

Architecture approval does not prove deployability or deployment; deployability does not prove live enforcement.

## Validation checklist

- [ ] Agree sourced needs, criteria, contract, owners and canonical records.
- [ ] Verify modes, support, limits, primary sources, threat model and residual risk.
- [ ] Exercise scale, rollout, recovery and all WAF trade-offs; verify controls.
- [ ] Record tested revisions, commands, results and separate gate acceptances.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| SS-OPEN-001 | SS-REQ-001–005 | Agree requirements, baseline, service targets, mode variants and ownership; record authority and criteria. | Compute service owner; unassigned | Open |
| SS-OPEN-002 | SS-DEC-001–005 | Verify mode differences, transitions, scaling, upgrades, region/SKU limits, OS, image and recovery support against current Microsoft sources; request evidence-verifier review. | Compute architect and evidence verifier | Open |
| SS-OPEN-003 | SS-REQ-002–004 | Threat model, scale-in safeguards, control lifecycle, assignment, recovery and risk acceptance evidence absent. | Security, policy, operations and consumer owners | Open |
| SS-OPEN-004 | SS-REQ-001–005 | Implement pattern and root through repository owner; agree state, dependency interfaces, runbooks and test revision. | Engineering and operations owners | Open |
| SS-OPEN-005 | SS-REQ-004 | Agree promotion gates, exception authority and canonical traceability model. | Repository owner and reviewers | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md); no scale-set service guide identified.
- [Compute pattern index](../../patterns/compute/README.md); no deployable scale-set pattern.
- [VM platform design](azure-virtual-machine-platform.md); complementary individual-instance capability, not a deployed dependency.
- [Scale sets overview](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview), checked during authoring 2026-12-08 as described in SS-SRC-003.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars): reference only; opened and checked 2026-12-08.
- [Scale set orchestration modes](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes), opened and checked 2026-12-08 as described in SS-SRC-005.
- [SS-SRC-006] — [Automatic OS image upgrades](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-upgrade)
- [SS-SRC-007] — [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- [SS-SRC-008] — [Default outbound access in Azure](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
