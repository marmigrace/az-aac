---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-15
review_by: 2027-06-08
---

# Azure virtual machine scale sets platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Compute, with networking, security, management and governance dependencies |
| Owner | Compute platform owner recommended, unassigned |
| Last reviewed | 2026-12-15, source claims checked. No independent evidence-verifier review |

## Business need and platform outcome

This is guidance for a shared platform that runs Azure Virtual Machine Scale Sets. A scale set is a group of virtual machines (VMs) that Azure creates and manages from one configuration, called the scale set model. It is for platform and workload teams that need such a group. The [Flexible scale set pattern](../../patterns/compute/compute-vmss-standard.md) has an offline example. Ownership and deployment approval remain open.

The [programme](../../../COVERAGE.md) and task request (SS-SRC-001) call for a reusable virtual machine scale sets platform. Recommended: offer a service contract for the group lifecycle and capacity interface, not a workload architecture. Microsoft describes scale sets as scalable groups of VMs, with the orchestration mode chosen at creation (SS-SRC-003). The orchestration mode sets how Azure manages the instances:

- **Flexible** manages standard Azure VMs, which you can also manage one by one. Microsoft recommends it, and local standard VMSS-STD-001 requires it for new scale sets (SS-SRC-005).
- **Uniform** creates identical instances from one profile and manages them mainly as a group (SS-SRC-005).

The actual estate, baseline, sponsor and outcomes are unverified.

## Start here

Read these four warnings first:

- The orchestration mode cannot be changed after creation (SS-SRC-005). A change means migrating to a new scale set.
- You can add availability zones to a scale set later, but you cannot remove them (SS-SRC-021).
- Scale-in deletes instances. The default automatic repair action, Replace, deletes the instance and does not keep its OS, data or temporary disks (SS-SRC-014). Keep no state on an instance that you cannot lose.
- Azure Disk Encryption retires on 15 September 2028. Do not use it. See [disk encryption](#disk-encryption).

Then work through these steps in order. The roles are recommended and unassigned. Record each answer in the onboarding record. While an owner or input is missing, record the gap and do not promise the service.

1. Consumer: supply capacity range, health endpoint, state, traffic, licence, security and recovery needs.
2. Compute architect: choose the orchestration mode (SS-DEC-001) and zone and fault domain spread (SS-DEC-007).
3. Identity and security owners: supply a user-assigned managed identity and the administration path (SS-DEC-003).
4. Network owner: supply a private subnet, permitted flows and an explicit outbound method.
5. Compute and consumer owners: choose the image, VM size and [patching method](#image-rollout-and-patching) (SS-DEC-004).
6. Consumer and operations owners: agree health, repair and scale-in rules (SS-DEC-006).
7. Compute and finance owners: approve maximum capacity, quota, budget and budget alert (SS-DEC-002, 005).
8. Engineering must review the [example](../../../infra/terraform/examples/vm-scale-sets/README.md) and agree state ownership before deployment (SS-OPEN-004).
9. Compute and operations owners: in an authorised non-production environment, run the [validation checks](#validation-checklist).

## Applicability and boundaries

Consider this platform when consumers need a coordinated VM group and can define capacity, health, rollout and instance-lifecycle expectations. For individually managed instances, assess the [VM platform design](azure-virtual-machine-platform.md). For other compute models, use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md). Grouping alone does not establish workload availability, safe scaling or recovery.

In scope:

- group creation and orchestration-mode selection
- capacity change
- image and configuration rollout
- instance health and operational hand-offs.

The consumer designs workload traffic routing, health semantics, state handling, application deployment, performance targets and application recovery. Do not promise any autoscale mechanism, health integration, orchestration mode or upgrade behaviour until it is verified for the selected configuration.

The landing zone, identity, network, approved images, monitoring and recovery services are assumed to come from outside this platform. Before selection, owners must verify region, quota, VM size (SKU), operating system (OS), licence, mode-specific capabilities, dependency compatibility and cost. Unknown inputs block a supported contract.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload teams request and operate a VM group, capacity changes and authorised instance access. Management interface, versions, eligibility and ownership TBD. | Compute and consumer owners. Agreement missing. |
| Variants and prerequisites | The local VMSS-STD-001 requires Flexible for new scale sets. Microsoft also recommends it. Uniform needs an approved exception. Verify mode-specific features, APIs, limits and regional support before inclusion. The consumer supplies image, capacity range, health, state, traffic, licence and recovery requirements. | Compute and consumer owners. Supported matrix unverified. |
| Service expectations | Availability, group convergence, support hours, provisioning and scale latency, recovery point and time objectives (RPO and RTO) and safe rollout targets TBD. No service level objective (SLO) is agreed. | Service and consumer owners. Acceptance missing. |
| Ownership | Recommended: the platform owns group configuration, capacity interface and baseline. The consumer owns application health, readiness, state, traffic and workload recovery. Guest patching, incident response and provider escalation split TBD. | Roles recommended, not assigned. |

## Requirements and traceability

For provisioning requirements and verification steps, see the [VM Scale Sets standard](../../standards/vm-scale-sets.md).

These design needs come from the request and repository guidance. They are not approved enterprise requirements. A guardrail states intent and does not prove enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| SS-SRC-001 | [Programme](../../../COVERAGE.md) and task request | Programme agreed 2026-12-08. The request is not a versioned requirements record. |
| SS-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08. |
| SS-SRC-003 | [Scale sets overview](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview) | Checked 2026-12-15 for scalable VM groups and orchestration mode chosen at creation. No independent verifier review. |
| SS-SRC-004 | [Compute patterns](../../patterns/compute/README.md), [ADR catalogue](../../standards/decisions/README.md), [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) | Repository context read 2026-12-08. Revisions unrecorded. |
| SS-SRC-005 | [Orchestration modes](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes) | Checked 2026-12-15: Microsoft recommends Flexible, the mode cannot be changed after creation, and the feature limits of each mode. |
| SS-SRC-006 | [Automatic OS image upgrades](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-upgrade) | Checked 2026-12-15: Flexible support is preview, and upgrades overwrite provisioning data. |
| SS-SRC-007 | [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview) | Evidence review 2026-12-08: retirement on 15 September 2028. |
| SS-SRC-008 | [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) | Checked 2026-12-08: private subnet default and explicit outbound. |
| SS-SRC-009 to 022 | New pages listed under [related artefacts and sources](#related-artefacts-and-sources) | Read during authoring 2026-12-08 for the claims that cite them. No independent verifier review. |
| SS-SRC-023 | [Well-Architected VM service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines) | Checked 2026-12-15: covers VMs and scale sets and excludes disk guidance. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| SS-REQ-001 | Offer a bounded group lifecycle and mode selection interface (SS-SRC-001, 003). | Supported modes, API versions and eligibility TBD. | SS-DEC-001, 007, [Flexible workers](#pattern-selection). | Mode and onboarding tests missing. Compute owner. |
| SS-REQ-002 | Control capacity changes and protect instance lifecycle (SS-SRC-001). | Capacity bounds, scale latency, health and safe removal criteria TBD. | SS-DEC-002, 006, 007, [Flexible workers](#pattern-selection). | Scale-out, scale-in, drain and failure tests missing. Compute and consumer owners. |
| SS-REQ-003 | Protect group, guest, data and access paths (SS-SRC-002). | GR-001 flows and GR-002 data and transport controls. Approval and exceptions TBD. | SS-DEC-003, [Flexible workers](#pattern-selection). | Live tests of allowed and denied paths, encryption, guest access and images remain outstanding. Security and network owners. |
| SS-REQ-004 | Provide controlled rollout, recovery and operations (SS-SRC-001). | Availability, RPO, RTO, rollout limits, patch and incident ownership TBD. | SS-DEC-004, 006, [Flexible workers](#pattern-selection). | Upgrade, rollback and restore exercises missing. Operations and consumer owners. |
| SS-REQ-005 | Plan group performance, quota and cost attribution (SS-SRC-001, 002). | Demand, limits and budget TBD. GR-003 tag keys apply to taggable resources. | SS-DEC-005, [Flexible workers](#pattern-selection). | Load, quota and cost reconciliation missing. Compute and finance owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| SS-REQ-001–005, SS-DEC-001–007 | This design v0.1 and SS-SRC-001–023. Enterprise source of truth and decision authority unverified. | Compute owner to agree criteria and review consequential choices. |
| Pattern, component and deployment | SS-SRC-004. The [Flexible profile](#deployment-and-guardrails) covers stateless workers. The landing zone provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification. | SS-REQ-001–005. Engineering must verify versions, state and live test results. |
| Guardrails, controls and evidence | SS-SRC-002, working-tree revision unrecorded, and the [control inventory](../../../infra/policy-as-code/README.md). | SS-REQ-003, 005. Policy owner to verify resource-specific scope, tests and assignment. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. The repository owner must confirm provenance and tested revision. A link is not deployment evidence.

## Platform architecture

### Topology and flows

Logical view, guidance, version 0.1, reviewed 2026-12-15, owner unassigned.
This logical view shows how the scale set model, instance health and capacity decisions affect workload instances. It is not a network deployment view.
Editable source: [virtual-machine-scale-sets-platform-logical.mmd](../../diagrams/virtual-machine-scale-sets-platform-logical.mmd).
Solid arrows are required in this view. Dashed arrows are optional.

```mermaid
flowchart LR
  accTitle: Azure virtual machine scale sets logical architecture
  accDescr: The scale set model creates instances. Health signals inform repairs and staged upgrades. Optional capacity signals and traffic are shown.
  operator["External: compute operator"]
  model["Scale set model and orchestration mode"]
  image["External: approved image version"]
  subgraph net["Customer workload network"]
    instances["Scale set VM instances"]
    health["Application Health extension"]
  end
  demand["External: capacity signals"]
  traffic["Optional: workload traffic entry"]
  monitor["External: Azure Monitor"]
  operator -->|"Set upgrade and repair policy"| model
  image -->|"Select image version"| model
  model -->|"Create or replace instances"| instances
  health -->|"Probe application"| instances
  health -->|"Report instance health"| model
  demand -.->|"Trigger autoscale if enabled"| model
  traffic -.->|"Route workload traffic"| instances
  instances -->|"Send telemetry"| monitor
```

The control plane applies the chosen model to instances. Health signals inform the selected rollout and repair process. The workload owns draining, state and recovery. See the deployment view below. The source rendered in Mermaid preview on 2026-12-15. Visual review remains open.

1. The consumer submits group, mode, image and capacity inputs through an authorised management interface. These requests cross the identity and Azure control-plane boundary.
2. The recommended platform provisions a group and instances using the agreed image, networking and disks. Image provenance and guest bootstrap cross the supply-chain and guest boundaries.
3. Consumer health and demand signals inform an agreed capacity process. A manual or automated mechanism is a candidate, not an established integration. Creating and removing instances affects workload traffic and state. The consumer defines readiness, draining and safe removal.
4. Group and guest telemetry flow to external monitoring and incident services. Authorised restoration crosses to a separate protection service. Consumers validate application and data recovery. Uniform instances do not support Azure Backup or Azure Site Recovery (SS-SRC-005).

**Always provide explicit outbound access.** Recommended: require private subnets and an explicit outbound method, such as a NAT gateway or firewall, supplied by the network owner.

- Instances in a Flexible scale set get no default outbound access (SS-SRC-005, 008).
- Uniform scale sets and other VMs can get default outbound access in a subnet that is not private (SS-SRC-005, 008).
- For API versions released after 31 March 2026, subnets in new virtual networks are private by default. Earlier API versions leave `defaultOutboundAccess` null, which still allows implicit outbound access. Existing virtual networks are not changed (SS-SRC-008).
- In a private subnet, services such as Windows activation and Windows Update need the explicit method (SS-SRC-008).

No region, placement, health probe, traffic manager, scaling mechanism or baseline is evidenced for any estate. A change in instance count does not by itself give a healthy service.

### Deployment view

Show model-driven instance creation, application health and optional workload ingress. Orchestration mode and zone placement are design inputs.

![Scale set placement and instance lifecycle. Show model-driven instance creation, application health and optional workload ingress. Orchestration mode and zone placement are design inputs.](../../diagrams/virtual-machine-scale-sets-platform-deployment.drawio.svg)

Flexible and Uniform differ. Confirm zone and SKU support, drain before removal and keep recoverable state separately.

[Editable Draw.io source](../../diagrams/virtual-machine-scale-sets-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Scale set and instances | Group lifecycle and mode. SS-REQ-001–002 | Mode is selected at creation and cannot be changed (SS-SRC-003, 005). Verify feature and migration behaviour separately. | Compute owner. Support matrix missing. |
| Image and guest baseline | Versioned configuration and patch coordination. SS-REQ-003–004 | Image source, rollout method, OS and licence versions TBD. | Compute and consumer owners. Compatibility unknown. |
| Capacity and health | Change capacity based on agreed inputs. SS-REQ-002, 005 | Health endpoint, readiness, demand signals, scale-in safety and any autoscale integration are unverified. | Compute and consumer owners. Tests missing. |
| Network, identity, disks and recovery | Access, flows and data protection. SS-REQ-003–004 | Separately provided scopes, connectivity, encryption and recovery interfaces. Verify compatibility by mode. | Dependency owners. No implementation evidence. |
| Telemetry and governance | Group and instance visibility and attribution. SS-REQ-004–005 | Alert routing, tag catalogue and state management are external dependencies. | Operations and governance. Interfaces unagreed. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Placement, quotas, policy scope and shared services are supplied externally. Compute specifies group needs. | [Network root](../../../infra/terraform/environments/reference-landing-zone/README.md) only. Baseline unknown. |
| Identity | The identity owner supplies grants. Compute limits management and instance access. The consumer owns workload permissions. | [Identity platform design](../security/platform-identity-access.md). Unimplemented dependency for this design. |
| Networking | The network owner supplies segmentation, DNS and permitted flows. The consumer defines traffic and health dependencies. | [Hub-spoke platform design](../networking/hub-spoke-platform.md), [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended. No actual topology evidenced. |
| Governance | The governance owner agrees policy, tagging and exceptions. Engineering implements lifecycle controls. | GR-001–003. Assignments and exception authority unknown. |
| Monitoring and recovery | Operations routes group and instance alerts and coordinates restore. Consumers test workload recovery. | [Monitor](../management/azure-monitor-platform.md) and [Backup](../management/azure-backup-platform.md) designs. Support for the selected group and guest configuration is unverified. |
| Secrets and keys | The security owner supplies lifecycle where required. Consumers identify sensitive paths. | [Secrets platform design](../security/secrets-key-management-platform.md). Integration unknown. |

## Technical design and decisions

These choices are local recommendations, not accepted architecture decision
records (ADRs). Where a repository standard sets a Must, meet that local
requirement or record its approved exception. It is not thereby a Microsoft
mandate. VMSS-STD-001 requires Flexible, VMSS-STD-006 requires encryption at
host for eligible new instances, and VMSS-STD-012 requires staged upgrades with
health checks. Check mode-specific behaviour, API support, capacity, quotas,
placement, upgrades and recovery against current Microsoft sources and your
environment. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended and does not decide scale-set mode.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| SS-DEC-001 | SS-REQ-001 | Choose Flexible orchestration as required by local VMSS-STD-001 and recommended by Microsoft (SS-SRC-005). Allow Uniform only as an approved exception with its consumer need and [trade-offs](#orchestration-mode-limits). The mode cannot be changed after creation, so a change means migrating to a new scale set. | Repository requirement. Compute architect. Decision authority unverified. |
| SS-DEC-002 | SS-REQ-002, 005 | Agree minimum and maximum capacity, scale triggers and safe instance removal with the consumer. Manual capacity is simpler. Automated changes need signal, quota and failure safeguards. | Recommended. Compute and consumer owners. |
| SS-DEC-003 | SS-REQ-003 | Restrict management and data paths and protect images, disks and transport. Local VMSS-STD-006 requires encryption at host for eligible new instances. This is a repository requirement, not a Microsoft mandate. Use the [access defaults](#identity-and-administration) and [disk encryption](#disk-encryption) below. | Repository requirement plus recommended controls. Security and network owners. |
| SS-DEC-004 | SS-REQ-004 | Version group configuration and image. Local VMSS-STD-012 requires staged changes with a health check between batches. Use the [patching method](#image-rollout-and-patching) below. Staging reduces blast radius but extends rollout and may need extra capacity. | Repository requirement. Compute and operations owners. |
| SS-DEC-005 | SS-REQ-005 | Forecast the [cost drivers](#cost-drivers-and-vm-sizes) against expected demand and quotas. Use VM size series in the Current lifecycle stage for new deployments, and Current or Extended when moving existing scale sets. Headroom improves responsiveness but costs more. | Recommended. Compute and finance owners. |
| SS-DEC-006 | SS-REQ-002, 004 | Monitor application health, rebuild failed instances from the image and hold automated scale-in until removal is safe. See [health, repair and removal](#health-repair-and-removal). | Recommended. Compute, operations and consumer owners. |
| SS-DEC-007 | SS-REQ-001, 002 | Choose [zones and fault domains](#zones-and-fault-domains) before creation. Recommended: spread across availability zones with max spreading, where the region, size and workload allow. | Recommended. Compute architect and consumer owner. |

### Orchestration mode limits

Check these before you accept SS-DEC-001 (SS-SRC-005).

Flexible orchestration:

- Allows up to 1,000 instances. The limit is 200 for sizes without memory preserving updates (including G, H, L, M and N-series) that use fixed spreading (`platformFaultDomainCount` greater than 1).
- Does not support Service Fabric, Azure Kubernetes Service (AKS) or InfiniBand networking.
- Does not support system-assigned managed identity. Use a user-assigned managed identity.
- Monitors application health with the Application Health extension, not a load balancer probe.
- Does not support overprovisioning, Basic Load Balancer, load balancer NAT pools or unmanaged disks.

Uniform instances do not support the standard VM API, Azure Backup or Azure Site Recovery. They also lack per-instance Azure Resource Manager tagging and role-based access control (RBAC). A Uniform exception must therefore name:

- the need that Flexible cannot meet, such as Service Fabric, InfiniBand or generally available image-based automatic OS upgrades
- another recovery method for SS-REQ-004
- how instance tagging (GR-003) and access control are handled without per-instance support.

### Zones and fault domains

A fault domain is a group of hardware that shares power, networking, cooling and maintenance.

- Max spreading (`platformFaultDomainCount` of 1) spreads instances across as many fault domains as possible. Microsoft recommends it for most scale sets, with several availability zones where you need separate hardware (SS-SRC-020).
- Fixed spreading uses the count you set. Allocation fails if Azure cannot meet it (SS-SRC-020). Fixed spreading in zonal Flexible scale sets is a preview and is not recommended for production (SS-SRC-020).
- You can add zones later but cannot remove them. Existing instances and their data do not move to the new zones (SS-SRC-021).
- Whether the fault domain count can change after creation is unverified. Treat it as fixed (SS-OPEN-006).

### Identity and administration

- Give instances a user-assigned managed identity with least-privilege role assignments. The identity owner supplies and scopes it. Do not store credentials on instances instead (GR-002).
- Do not put secrets in custom data (SS-SRC-019) or in images.
- Recommended: give instances no public IP addresses and open no RDP or SSH port to the internet. Administer through [Azure Bastion](../networking/azure-bastion-platform.md) or an approved private path.
- Recommended: send administration and sign-in audit logs to the monitoring platform.

### Image rollout and patching

A change to the scale set model does not always reach existing instances. The upgrade policy sets how it does (SS-SRC-012):

- **Manual:** existing instances change only when you upgrade them. New instances use the latest model.
- **Rolling:** Azure upgrades in batches. On Flexible it needs the Application Health extension.
- **Automatic:** all instances may go down together. Microsoft suits it to development and test.

Recommended starting point, to be confirmed by the compute, security and consumer owners:

| Image | Method | Trade-off |
| --- | --- | --- |
| Platform image on Microsoft's supported list | Automatic VM guest patching, with the Application Health extension (SS-SRC-018) | Installs only Critical and Security patches. On Flexible it can patch at any hour. Instances drift from the image. |
| Custom image, such as one from [VM Image Builder](azure-vm-image-builder-platform.md) | Publish a new image version, update the model, then replace instances in batches. Add new instances, confirm health, then delete the old ones by name. | Automatic VM guest patching does not support custom images (SS-SRC-018). The team must build, test and roll images on an agreed cadence. Replacement needs spare quota and addresses. |

The local VMSS-STD-012 requires staged upgrades with a health check between
batches. This repository requirement is not a Microsoft mandate. Microsoft's
upgrade-policy page supports Rolling on Flexible with Application Health
(SS-SRC-012), while the orchestration-modes page lists upgrade-policy support as
unavailable for Flexible (SS-SRC-005). Until the selected API and provider are
verified, use Manual mode and operator-controlled batches: check health and
capacity before continuing, and stop on an unhealthy batch. Model upgrades,
automatic OS image upgrades and guest patching are separate mechanisms.

Image-based automatic OS upgrades have a similar conflict. The automatic upgrade page says Flexible support is in preview (SS-SRC-006). The orchestration modes page lists it as unsupported (SS-SRC-005). Recommended: do not rely on it for production. Where automatic OS upgrade is used, it overwrites the VM's provisioning data, including administrator credentials and custom data, with the scale set model (SS-SRC-006).

### Health, repair and removal

The Application Health extension runs inside each instance and probes a local TCP, HTTP or HTTPS endpoint (SS-SRC-013). The consumer must provide that endpoint. With binary health states over HTTP or HTTPS, only a 200 response is healthy. Without a response the instance shows as unhealthy.

**Repair.** Automatic instance repair acts on unhealthy instances (SS-SRC-014):

- The default action is Replace. It deletes the instance and creates a new one from the current model. Reimage and Restart are the other actions. Reimage does not keep the OS disk.
- The grace period is 10 to 90 minutes, with a default of 10.
- Repairs run on at most 5% of instances at a time, or one at a time below 20 instances.
- Repairs are suspended if replacements stay unhealthy. Alert on that state.
- Protected instances are not repaired.
- Resource and subscription moves are not supported while automatic repair is on.

Recommended: prove the health endpoint first, then enable Replace for stateless instances and rebuild from the image. Where a consumer needs per-instance restore, keep repair manual and agree a Backup design.

**Scale-in.** The default policy balances zones, then fault domains, then deletes the highest instance ID (SS-SRC-015). `NewestVM` and `OldestVM` are the alternatives. Recommended: use no automated scale-in until instances are stateless or draining is tested. Then assess these safeguards:

- Terminate notification delays deletion by 5 to 15 minutes (SS-SRC-016). The application must read it from Scheduled Events and drain. Azure deletes the VM when the time ends. Spot instances cannot use it.
- Instance protection stops autoscale from removing a chosen instance. Flexible needs API version 2023-09-01 or later (SS-SRC-017). It does not block a user deleting the instance or the whole scale set.

### Disk encryption

**Do not use Azure Disk Encryption.** It retires on 15 September 2028. After that date, workloads that use it keep running, but their encrypted disks fail to unlock after a VM reboot (SS-SRC-007).

The local VMSS-STD-006 requires encryption at host for eligible new instances.
This repository requirement is not a Microsoft mandate.

1. Register the `EncryptionAtHost` feature of `Microsoft.Compute` on the subscription, and confirm the state is `Registered` (SS-SRC-010).
2. Check VM size and region support.
3. Enable it on the scale set. On an existing scale set, only VMs created afterwards are encrypted automatically (SS-SRC-010).

Existing Azure Disk Encryption instances cannot be converted in place. Encryption at host cannot be enabled on a VM or scale set that has, or ever had, Azure Disk Encryption (SS-SRC-010). Migration is a rebuild with new disks and VMs, and downtime (SS-SRC-009). For a scale set, plan a new scale set. Back up first, and migrate backups well before the retirement date. A scale-set-specific migration method is unverified (SS-OPEN-006). The [Managed Disks design](../data/azure-managed-disks-platform.md) describes the disk rules.

### Cost drivers and VM sizes

Estimate these:

- instance hours up to the autoscale maximum, which is the compute spend ceiling you approve
- extra instances during a rollout. Rolling upgrades with MaxSurge count against core quota and need subnet addresses. If the quota check fails, the upgrade continues in place (SS-SRC-022)
- disks, including disks kept after instances are deallocated or deleted
- outbound connectivity and traffic distribution services
- telemetry for each instance, and backup.

The adopting organisation supplies the approved maximum capacity, budget and budget alert. Recommended: leave Spot instances out of the offered variants until a consumer shows it can tolerate interruption. Commitment discounts are a finance input, not a platform variant.

Some older VM size series are retiring or have capacity growth restrictions (SS-SRC-011). New subscriptions cannot deploy restricted series, and existing subscriptions get no extra quota for them. That can block scale-out. Use Current series for new deployments. Move affected existing scale sets to Current or Extended series. Check them against the [retirement list](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions).

### Alternatives and variants

| Variant | IDs | Fit and trade-off |
| --- | --- | --- |
| Flexible or Uniform orchestration | SS-REQ-001, SS-DEC-001 | VMSS-STD-001 requires Flexible for new scale sets, and Microsoft recommends it. Uniform requires an approved exception. Mode is fixed at creation. See [mode limits](#orchestration-mode-limits). Other differences in supported features, instance management, upgrades and migration are unverified for the selected configuration, so do not promise them until checked. |
| Manual or automated capacity | SS-REQ-002, 005, SS-DEC-002 | Manual changes give direct control. Automation may respond faster but needs a validated signal, bounds, permissions and incident handling. Service support is unverified. |
| Separate VMs | SS-REQ-001, SS-DEC-001 | Useful where per-instance lifecycles matter more than group management, with a greater coordination burden. See [VM design](azure-virtual-machine-platform.md). |

## Security and threat model

Assets include group configuration, images, instance identities and credentials, disks, deployment state, health signals and telemetry. Trust boundaries and flows are described above. No threat model or security review was identified. The security owner must assess risks and acceptance authority.

| Threat ID | Requirement and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- | --- |
| SS-TH-001: privileged change or scale abuse | SS-REQ-001–003. GR-001, GR-002 | Scope grants, protect management and review capacity changes. Identity and compute owners. | Permission and abuse tests missing. Cost or availability impact remains unaccepted. |
| SS-TH-002: compromised image propagates to group | SS-REQ-003–004. Control gap | Verify image provenance and stage rollout. Compute and consumer owners. | Image and rollout tests missing. Group-wide compromise remains unaccepted. |
| SS-TH-003: unsafe scale-in or corrupt health signal | SS-REQ-002, 004. Control gap | Apply SS-DEC-006: agree health, drain, data, state and removal safeguards. Consumer and operations owners. | Scale and failure tests missing. Data loss or outage risk unaccepted. |
| SS-TH-004: lateral movement or data disclosure | SS-REQ-003. GR-001, GR-002 | Restrict flows, allow no internet administration, and protect disk and transport. Network and security owners. | Path, encryption and key recovery tests missing. Residual risk owner unknown. |

## Pattern selection

| Requirement IDs | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| SS-REQ-001–005 | The [Flexible scale set pattern](../../patterns/compute/compute-vmss-standard.md) is guidance. See the [compute index](../../patterns/compute/README.md). | Stateless Ubuntu workers with operator-controlled capacity and upgrades. Engineering must verify the health endpoint, drain procedure and recovery. |
| SS-REQ-003 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable, component exercised in the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Potential network dependency only, not a scale-set implementation. |

## Well-Architected Framework and evidence

This is a platform view of the Azure Well-Architected Framework (WAF), not a certification. Microsoft sources support only the claims that cite them. Other product capabilities and compatibility are unverified and need evidence-verifier review. The recommendations are design choices, not Microsoft mandates.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | SS-REQ-002, 004. SS-DEC-002, 004, 006, 007 | Group size, spread, health and rollout safeguards trade cost for resilience. Recovery support unverified. |
| Security | SS-REQ-003. SS-DEC-003 | Image and access controls add operations. Group-wide blast radius and control coverage unreviewed. |
| Cost Optimization | SS-REQ-005. SS-DEC-005 | Capacity headroom improves responsiveness but raises spend. Quota, scale and allocation evidence missing. |
| Operational Excellence | SS-REQ-004. SS-DEC-004 | Staged updates and image versions add coordination. Exercise the [runbook](../../runbooks/vm-scale-sets-operations.md) for patching, rollback and incidents. |
| Performance Efficiency | SS-REQ-002, 005. SS-DEC-002 | Scaling may help variable demand, but convergence, warm-up, quotas and workload benchmarks are unknown. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Follow [Start here](#start-here). Review mode, image, quota, policy, interfaces and capacity. | Supply health, state, traffic, licence, capacity, security and recovery inputs. | Supported-mode matrix and contract missing. |
| Operations | Monitor group and instances. Coordinate capacity, patching, incidents, cost and recovery. | Own health semantics, safe drain, workload state and recovery acceptance. Agree the guest patch split. | Confirm alerts and support hours. Exercise the operating procedure. |
| Change and transition | Assess mode, API, image, dependencies and controls. Stage rollout with agreed stop and rollback criteria and a recovery option. Orchestration mode cannot be changed after creation, so plan migration to a new scale set and verify the approach. | Test compatibility, state and traffic hand-off, and approve workload cutover. | Migration, rollback and recovery plans missing. Image rollback may not reverse data or guest changes. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review or expiry date and retirement notice. | The risk owner accepts exceptions and plans migration. | Authority, approvals, support period and schedule unknown. |
| Offboarding | Remove access, retire the group and handle data retention and disposal as agreed. | Authorise export, retention and deletion. Confirm no required state remains. | Disposal and retention evidence missing. |

## Deployment and guardrails

The offline example covers Flexible workers only. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), a runnable base network with a separate policy-blocked inspection candidate. Modules must be flat and independent.

| Requirement IDs | Pattern and component | Root, inputs and version | Validation, state and owner |
| --- | --- | --- | --- |
| SS-REQ-001–005 | Flexible worker [module](../../../infra/terraform/modules/compute/vm-scale-sets/README.md) and [runbook](../../runbooks/vm-scale-sets-operations.md). | The [example](../../../infra/terraform/examples/vm-scale-sets/README.md) pins AzureRM 4.81.0. Supply image version, size, zones, capacity bounds, subnet, identity, access key and tags. | Engineering must agree state and backend ownership, secure access and the live test revision. No deployment evidence. |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| SS-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md), approved paths | No scale-set-specific check identified. | No scale-set-specific policy or test identified. | No scale-set-specific definition or assignment evidence identified. | Partial subnet dependency coverage only, described below. Group, guest and network path coverage unverified. Policy and network owners. |
| SS-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), encryption and transport | No scale-set-specific check identified. | [VMSS-STD-006](../../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006.rego) and its [tests](../../../infra/policy-as-code/opa/vm-scale-sets/VMSS_STD_006_test.rego) check only the planned host encryption setting. | No scale-set-specific definition or assignment evidence identified. | Disk, guest transport and key lifecycle coverage unverified. Security and policy owners. |
| SS-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), cost tags | No scale-set-specific check identified. | No scale-set-specific policy or test identified. | No scale-set-specific definition or assignment evidence identified. | Confirm effective `cost_centre`, `owner`, `environment`, `data_classification` and approved values for each taggable resource. Policy and finance owners. |

The virtual network [GR-001 control](../../standards/all-resources/coverage.yaml) partly covers the subnet that a scale set uses. It checks network security group (NSG) association and disabled default outbound access, for `azapi` subnets and inline virtual network subnets. It does not cover NSG rules, routes, flows, reachability, `azurerm` subnets or `azapi_resource_action`. Checkov can pass a plan with one unknown inline subnet, while OPA fails it.

Other [existing controls](../../../infra/policy-as-code/README.md) target other services and are not evidence of scale-set coverage. The [offline checks](../../../docs/architecture/compute-recovery/validation.md) leave live assignment and enforcement unverified. Engineering and policy owners must establish lifecycle coverage and record commands, dates, results and tested revisions.

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace SS-REQ-001–005 through the [vm-scale-sets standard](../../standards/vm-scale-sets.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify user-assigned workload identity and guest access. SS-REQ-001–005. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate group capacity, instance administration and data authority. SS-REQ-001–005. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect bootstrap keys and image supply-chain secrets. SS-REQ-001–005. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify application health, scale events and guest alerts. SS-REQ-001–005. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Test draining, instance replacement and independent durable-state recovery. SS-REQ-001–005. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Verify image, extension and orchestration compatibility before rollout. SS-REQ-001–005. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve image, disk, log and recovery locations. SS-REQ-001–005. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review exact image revision and staged manual rollout. SS-REQ-001–005. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect capacity, health, identity and instance-model drift. SS-REQ-001–005. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

The repository owner must agree these recommended gates. None is passed.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and risks reviewed. | Compute architect and repository owner. Review missing. |
| Architecture approval | Mode decisions, threat model, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations. All acceptance missing. |
| Deployable | Versioned root, supported variants, dependencies, tests, control coverage, state and runbooks reviewed. | Engineering, security and operations. Evidence missing. |
| Environment verification | Separately authorised environment-specific validation, assignment and operational handover. | Environment owner and operators. No authorisation or Azure evidence. |

Architecture approval does not prove deployability or deployment. Deployability does not prove live enforcement.

## Validation checklist

Readiness:

- [ ] Agree sourced needs, criteria, contract, owners and canonical records.
- [ ] Verify modes, support, limits, primary sources, threat model and residual risk.

In an authorised non-production environment, confirm each result:

- [ ] Every new instance reports healthy through the Application Health extension.
- [ ] Scale-out and scale-in stay within the agreed bounds, with no lost requests or state.
- [ ] A deliberately failed instance is replaced or repaired as agreed, and an alert arrives.
- [ ] A bad image rollout stops, and the previous image version can be restored.
- [ ] Required outbound destinations work, and unapproved inbound and outbound paths fail.
- [ ] Instances have no public IP address, and administration works through the approved path.
- [ ] Encryption at host shows as enabled on new instances.
- [ ] The required tags are present on each taggable resource.
- [ ] The agreed restore or rebuild meets the consumer's RPO and RTO.

Then:

- [ ] Review all WAF trade-offs and verify controls.
- [ ] Record tested revisions, commands, results and separate gate acceptances.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| SS-OPEN-001 | SS-REQ-001–005 | Agree requirements, baseline, service targets, mode variants and ownership. Record authority and criteria. | Compute service owner, unassigned | Open |
| SS-OPEN-002 | SS-DEC-001–007 | Verify mode differences, transitions, scaling, upgrades, region and SKU limits, OS, image and recovery support against current Microsoft sources. Request evidence-verifier review. | Compute architect and evidence verifier | Open |
| SS-OPEN-003 | SS-REQ-002–004 | Provide the threat model, scale-in safeguards, control lifecycle, assignment, recovery and risk acceptance evidence. | Security, policy, operations and consumer owners | Open |
| SS-OPEN-004 | SS-REQ-001–005 | Review the Flexible profile with the repository owner. Agree state, dependency interfaces, runbook ownership and the live test revision. | Engineering and operations owners | Open |
| SS-OPEN-005 | SS-REQ-004 | Agree promotion gates, exception authority and canonical traceability model. | Repository owner and reviewers | Open |
| SS-OPEN-006 | SS-DEC-003, 004, 007 | Resolve the Flexible upgrade policy and automatic OS upgrade conflicts. Verify whether the fault domain count can change, and the scale-set method for leaving Azure Disk Encryption. | Compute architect and evidence verifier | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
- [Azure VM and VM Scale Sets Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines): applies to both services and excludes disk guidance. See the [Managed Disks design](../data/azure-managed-disks-platform.md) for disk decisions (SS-SRC-023).
- [Compute pattern index](../../patterns/compute/README.md). No deployable scale-set pattern.
- [VM platform design](azure-virtual-machine-platform.md): complementary individual-instance capability, not a deployed dependency.
- [Scale sets overview](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview), checked 2026-12-15 as described in SS-SRC-003.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars): reference only, opened and checked 2026-12-08.
- [Scale set orchestration modes](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes), checked 2026-12-15 as described in SS-SRC-005.
- SS-SRC-006: [Automatic OS image upgrades](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-upgrade)
- SS-SRC-007: [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- SS-SRC-008: [Default outbound access in Azure](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
- SS-SRC-009: [Migrate from Azure Disk Encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate)
- SS-SRC-010: [Enable encryption at host](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal)
- SS-SRC-011: [VM size retirements and capacity restrictions](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions)
- SS-SRC-012: [Upgrade policy modes](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-upgrade-policy)
- SS-SRC-013: [Application Health extension](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-health-extension)
- SS-SRC-014: [Automatic instance repairs](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-instance-repairs)
- SS-SRC-015: [Scale-in policies](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-scale-in-policy)
- SS-SRC-016: [Terminate notification](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-terminate-notification)
- SS-SRC-017: [Instance protection](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-instance-protection)
- SS-SRC-018: [Automatic VM guest patching](https://learn.microsoft.com/en-us/azure/virtual-machines/automatic-vm-guest-patching)
- SS-SRC-019: [Custom data](https://learn.microsoft.com/en-us/azure/virtual-machines/custom-data)
- SS-SRC-020: [Manage fault domains](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-manage-fault-domains)
- SS-SRC-021: [Configure availability zones](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-configure-customer-selected-zones)
- SS-SRC-022: [Rolling upgrades with MaxSurge](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-maxsurge)
- SS-SRC-023: [Architecture best practices for Azure Virtual Machines and Scale Sets](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines)
