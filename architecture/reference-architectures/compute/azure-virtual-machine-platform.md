---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-15
review_by: 2027-06-08
---

# Azure virtual machine platform

This design describes a shared service for requesting, running and retiring
individually managed Azure virtual machines (VMs). It is for platform and
workload teams that need control of the operating system (OS). It is guidance
only. The [private Ubuntu VM pattern](../../patterns/compute/compute-vm-standard.md)
has an offline Terraform example. No Azure deployment has been verified.

To request or build a VM, follow [Start here](#start-here). Before you change an
existing VM, read [Data loss and irreversible choices](#data-loss-and-irreversible-choices).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; networking, security, management and governance dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-15, source claims checked. No independent evidence-verifier review |

## Start here

Work through these steps in order. The roles are recommendations, and the
adopting organisation names the people.

| Step | Who | Do this | Done when |
| --- | --- | --- | --- |
| 1 | Repository or service sponsor | Name the compute, security, identity, network, recovery, operations, finance and consumer owners. | Each role has a name. |
| 2 | Consumer | Supply the workload owner, data classification, OS, licence, capacity, network flows, and availability and recovery needs. | The compute owner has the written request. |
| 3 | Compute owner and consumer | Choose the image, [size](#sizes-and-images) and [placement](#placement-and-planned-maintenance). Check quota, region and support. | The choices are recorded before creation. |
| 4 | Identity and network owners | Design [administration access](#administration-access) and [outbound access](#outbound-access). | The flow list includes allowed and denied paths. |
| 5 | Security owner | Enable encryption at host on eligible new VMs as required by VM-STD-003. Confirm support and subscription registration. | Encryption is enabled, or an approved exception is recorded. |
| 6 | Recovery owner and consumer | Set up backup, or have the data owner record that none is needed. Decide how disks behave when the VM is deleted. | The decision is recorded. |
| 7 | Compute owner and finance | Set the `cost_centre`, `owner`, `environment` and `data_classification` tags with approved values. | The values are agreed. |
| 8 | Operations owner | Choose the patching and monitoring route. | Alerts and patch reporting have a named recipient. |
| 9 | Engineering | Deploy by a route the organisation agrees. An offline single-VM [example](../../../infra/terraform/examples/virtual-machines/README.md) exists (untested in Azure). | The [validation checklist](#validation-checklist) passes. |

Until step 9 has an agreed route, stop at a reviewed request. Do not treat this
document as approval to deploy.

## Business need and platform outcome

The [programme](../../../COVERAGE.md) and task request (VM-SRC-001) call for a
reusable virtual machine platform. We recommend a managed service contract for
provisioning and operating individual VMs, not a workload solution. You still
maintain each VM, including configuration, patching and installed software
(VM-SRC-003). The business sponsor, current estate, service outcomes and target
state are unverified.

## Applicability and boundaries

Use this platform when consumers need OS-level control and accept OS management.
For other hosting models, see the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
For a coordinated group that needs scaling, also assess the
[scale sets platform design](azure-virtual-machine-scale-sets-platform.md).
Neither is an approved hosting standard.

In scope:

- a recommended provisioning and lifecycle interface
- a supported image and size catalogue
- access, disk protection, monitoring and recovery hand-offs.

Out of scope:

- application installation and design
- workload topology and application availability
- data classification and recovery acceptance.

The platform and consumer must agree who patches each guest OS, protects data
and responds to incidents. Provider responsibilities follow the applicable
service terms, which have not been reviewed here.

This design assumes an authorised landing zone, identity, network, telemetry,
image sources and recovery service. Before onboarding, owners must confirm
placement, quotas, region and SKU (size or tier) support, OS support, licences,
funding and dependencies. Without these, you cannot select options or estimate.
The existing baseline, target deployment and operational owners are unknown.

### Platform service contract

| Element | Recommended interface, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload teams request, change and retire individual VMs. Operators use a versioned management or deployment interface. Consumers request authorised access. API versions and eligible clients TBD. [Access default](#administration-access) below. | Compute and consumer owners; agreement missing. |
| Variants and prerequisites | Candidate Linux or Windows guest, approved image, size, disk and placement choices. Support matrix TBD. Consumer supplies owner, classification, licence, capacity, flows and recovery needs. | Compute, security and consumer owners; compatibility unverified. |
| Service expectations | Availability, support hours, provisioning time, patch window and performance targets TBD. So are the recovery point objective (RPO, how much data loss is tolerable) and recovery time objective (RTO, how long restore may take). No service level objective (SLO) is agreed. | Service and consumer owners; acceptance missing. |
| Ownership | Platform owns infrastructure lifecycle and the agreed guest baseline (recommended). Consumer owns application, data and workload recovery acceptance. The split for guest patching, backup, access and provider escalation needs explicit agreement. | Roles recommended, not assigned. |

## Data loss and irreversible choices

- **Placement is hard to change.** You can add a VM to an availability set only
  when you create it (VM-SRC-011). The move method for putting a
  non-zonal VM into an availability zone creates a new VM and requires a stop.
  A migrate method, in preview, shuts down the VM, updates its zone properties
  and starts it again (VM-SRC-012).
- **Leaving Azure Disk Encryption (ADE) is a rebuild.** It needs new disks, new
  VMs and downtime. Back up first (VM-SRC-007). See
  [disk encryption](#disk-encryption).
- **Deleting a VM can delete its disks.** In the portal, a new OS disk defaults
  to deletion with the VM, whereas an existing OS disk defaults to detachment.
  These are portal defaults, not Terraform guarantees. Before deletion, record
  the actual delete option for the OS disk, every data disk, network interface
  and public IP. Confirm required data can be restored and account for charges
  on retained resources (VM-SRC-015).
- **Local temporary storage is not durable.** Its data is lost when the VM is
  deallocated (released from its host) or deleted (VM-SRC-003).
- **Retired sizes stop.** At the retirement date, remaining VMs in a retired
  series are deallocated and stop working (VM-SRC-009).
- **Do not put needed data on an unprotected VM.** Recommended: wait until backup
  is configured and a restore is tested. The alternative is a data owner's record
  that no backup is required.

## Requirements and traceability

For provisioning requirements and verification steps, see the [Virtual Machines standard](../../standards/virtual-machines.md).

These design needs come from the programme and task. They are not approved
enterprise requirements. Guardrails (GR) apply in their stated scopes, and their
presence does not prove enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| VM-SRC-001 | [Programme](../../../COVERAGE.md) and task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| VM-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08. GR-001 applies to workload and shared network paths. |
| VM-SRC-003 | [Azure VMs overview](https://learn.microsoft.com/en-us/azure/virtual-machines/overview) | Claims checked 2026-12-15: customer maintenance, temporary storage, Trusted Launch and licences. No independent verifier review. |
| VM-SRC-004 | [Compute patterns](../../patterns/compute/README.md), [ADR catalogue](../../standards/decisions/README.md), [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) | Repository context read 2026-12-08; revisions unrecorded. |
| VM-SRC-005 to 006 | Disk encryption and default outbound access ([sources](#related-artefacts-and-sources)) | Evidence review 2026-12-08. |
| VM-SRC-007 to 019 | Migration, sizes, placement, maintenance, billing, deletion, patching and access ([sources](#related-artefacts-and-sources)) | Read during authoring 2026-12-08. No independent verifier review. |
| VM-SRC-020–021 | Well-Architected VM service-guide scope and managed identity token flow ([sources](#related-artefacts-and-sources)) | Checked 2026-12-15. Claims verified, no independent verifier review. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| VM-REQ-001 | Define individual VM provisioning and consumer contract (VM-SRC-001, 003). | Supported images, versions, interfaces and eligibility TBD. | VM-DEC-001, [private VM](#pattern-selection). | Onboarding and compatibility tests missing; compute owner. |
| VM-REQ-002 | Limit access and protect data and paths (VM-SRC-002, 021). | GR-001 flows, GR-002 encryption and transport baseline, and approved scope and exceptions TBD. | VM-DEC-002, [private VM](#pattern-selection). | Live access, path, encryption and guest tests missing; security and network owners. |
| VM-REQ-003 | Define availability and recovery hand-offs (VM-SRC-001). | Availability, RPO, RTO, retention and restore scope TBD. | VM-DEC-003, [private VM](#pattern-selection). | Restore and failure exercises missing; compute and consumer owners. |
| VM-REQ-004 | Plan size, capacity and cost attribution (VM-SRC-001, 002). | Performance, capacity and budget TBD; GR-003 tag keys apply to taggable resources. | VM-DEC-004, [private VM](#pattern-selection). | Capacity and cost reconciliation missing; compute and finance owners. |
| VM-REQ-005 | Operate, patch and change the service (VM-SRC-001, 003). | Guest patch ownership, support and evidence TBD. | VM-DEC-005, [private VM](#pattern-selection). | Operations must exercise the [runbook](../../runbooks/virtual-machines-operations.md) and verify patching, alerts and changes. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| VM-REQ-001–005, VM-DEC-001–005 | This design v0.1. VM-SRC-001–021. Enterprise source of truth and decision authority unverified. | Compute owner to agree criteria and review consequential choices. |
| Pattern, component and deployment | VM-SRC-004. The [private VM profile](#deployment-and-guardrails) covers one Ubuntu guest. The landing zone provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification. | VM-REQ-001–005. Engineering must verify the deployed revision and record live tests. |
| Guardrails, controls and evidence | VM-SRC-002, working-tree revision unrecorded; [control inventory](../../../infra/policy-as-code/README.md). | VM-REQ-002, 004–005; policy owner to verify resource-specific coverage, tests and assignment. |

## Platform architecture

### Topology and flows

Logical view, guidance, version 0.1, reviewed 2026-12-15, owner unassigned.
This logical view shows management, guest access, data and recovery as separate paths for a VM.
Editable source: [virtual-machine-platform-logical.mmd](../../diagrams/virtual-machine-platform-logical.mmd).
Solid arrows are required in this view. Dashed arrows are optional.

```mermaid
flowchart LR
  accTitle: Azure virtual machine logical architecture
  accDescr: A private admin path reaches the VM. The VM requests identity tokens through local IMDS and uses them with a protected Azure service.
  consumer["External: workload team"]
  operator["External: authorised operator"]
  arm["Azure Resource Manager"]
  image["External: approved image"]
  subgraph net["Customer virtual network"]
    admin["Approved private admin path"]
    vm["Virtual machine and guest"]
  end
  disks["Managed disks"]
  imds["Host-local Azure Instance Metadata Service (IMDS)"]
  entra["External: Microsoft Entra ID"]
  target["External: token-protected Azure service"]
  backup["External: backup service"]
  monitor["External: Azure Monitor"]
  consumer -->|"Request VM"| arm
  operator -->|"Manage resources"| arm
  arm -->|"Provision"| vm
  image -->|"Supply base image"| vm
  operator -->|"Connect privately"| admin
  admin -->|"SSH or RDP"| vm
  vm -->|"Read and write"| disks
  vm -->|"Request token"| imds
  imds -->|"Obtain token"| entra
  entra -->|"Return token"| imds
  imds -->|"Return token"| vm
  vm -->|"Present token"| target
  backup -->|"Protect supported VM data"| vm
  vm -->|"Send telemetry"| monitor
```

The deployment interface creates the VM. Approved administrators reach its guest through a private path. Disks, images and backup are separate lifecycle dependencies. See the deployment view below. The source rendered in Mermaid preview on 2026-12-15. Visual review remains open.

1. A consumer requests a VM with approved inputs. An authorised operator or
   deployment interface crosses the identity boundary to the Azure management
   plane. Protect management permissions and deployment state.
2. The platform would provision a VM, network attachment and disk configuration
   in an agreed landing zone scope. Image provenance, guest bootstrap and admin
   access cross a separate trust boundary and need validation.
3. Guest ingress and egress cross workload network boundaries. Consumers provide
   required paths, and the network owner validates allowed and denied flows. Do
   not assume private endpoints are VM network interfaces.
4. Guest and platform telemetry flow to an external monitoring service. Recovery
   data and restore requests cross to a separately operated protection service.
   The consumer validates restored data and function.

Baseline and implemented topology are unknown. All building blocks below are
recommendations or external dependencies, not verified services.

### Deployment view

Show private guest administration, managed disk attachment and backup as distinct responsibilities.

![Virtual machine access and protection. Show private guest administration, managed disk attachment and backup as distinct responsibilities.](../../diagrams/virtual-machine-platform-deployment.drawio.svg)

Managed disks are not subnet resources. Check delete options and prove restore before offboarding.

[Editable Draw.io source](../../diagrams/virtual-machine-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Administration access

Recommended default for VM-DEC-002:

- Give VMs no public IP address.
- Open no RDP (Remote Desktop Protocol) or SSH (Secure Shell) port to the
  internet.
- Connect through Azure Bastion, which reaches VMs on private IP addresses
  (VM-SRC-017), or another approved private path. See the
  [Bastion platform design](../networking/azure-bastion-platform.md).
- Use Microsoft Entra ID sign-in where the OS supports it, for
  [Linux](https://learn.microsoft.com/en-us/entra/identity/devices/howto-vm-sign-in-azure-ad-linux) or [Windows](https://learn.microsoft.com/en-us/entra/identity/devices/howto-vm-sign-in-azure-ad-windows).
- Collect sign-in and activity logs.
- Give workloads a managed identity (an Azure-managed credential) for supported
  Azure services. The workload requests a token from the host-local Azure
  Instance Metadata Service (IMDS). IMDS obtains the token from Microsoft Entra
  ID and returns it to the workload (VM-SRC-021).

Any exception needs a recorded approval from the security owner.

### Outbound access

**Design outbound access explicitly.** For API versions released after 31 March
2026, new virtual networks default to private subnets. A private subnet has
`defaultOutboundAccess` set to `false`, so its VMs get no automatic outbound
internet path. Without an explicit method, services such as Windows activation
and Windows Update do not work. Older API versions leave the setting null, which
still allows implicit outbound access (VM-SRC-006).

Recommended, as a network owner input and whichever API version your tooling
uses: require private subnets with an explicit path, such as a NAT (network
address translation) gateway or firewall.

To [convert an existing subnet](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access):

1. Configure and test explicit outbound access first.
2. Check route tables for routes with next hop type `Internet`. They break in a
   private subnet.
3. Set the subnet to private.
4. In a planned window, stop and deallocate existing VMs, then start them. The
   change does not apply to their network interfaces until then.

It worked when the subnet shows `defaultOutboundAccess` as `false` and each VM
can still reach its required endpoints, including OS updates.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| VM and guest | Individual compute and agreed OS baseline; VM-REQ-001, 005 | Image, OS, size, licence and management interface versions TBD. OS maintenance is a customer responsibility (VM-SRC-003). | Compute and consumer; operating split unagreed. |
| Disks and recovery | Data protection hand-off; VM-REQ-002–003 | Encryption, backup, retention and restore compatibility need service-specific verification. | Compute, recovery and data owners; no restore evidence. |
| Identity and network | Authorised control and traffic paths; VM-REQ-002 | Scoped identity, connectivity, DNS (name resolution), access method and flow matrix provided externally. | Identity and network owners; compatibility unknown. |
| Telemetry and governance | Monitoring, allocation and change; VM-REQ-004–005 | Collection, routing, tag catalogue and deployment state are external dependencies. | Operations and governance; interfaces unagreed. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Landing zone owner supplies placement, policy scope and shared services. Compute owner specifies requirements. | [Network root](../../../infra/terraform/environments/reference-landing-zone/README.md) only; baseline unknown. |
| Identity | Identity owner supplies grants and lifecycle. Compute owner limits administration. Consumer owns workload grants. | [Identity platform design](../security/platform-identity-access.md); unimplemented dependency for this design. |
| Networking | Network owner supplies segmentation, DNS, ingress and egress. Consumer supplies flows. | [Hub-spoke platform design](../networking/hub-spoke-platform.md), [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended; actual topology and enforcement unknown. |
| Governance | Governance owner agrees policy, tag values and exceptions. Engineering implements controls. | GR-001–003; assignment and exceptions unknown. |
| Monitoring and recovery | Operations routes alerts and coordinates recovery. Consumers validate workload recovery. | [Monitor](../management/azure-monitor-platform.md) and [Backup](../management/azure-backup-platform.md) are designs, not evidenced dependencies. |
| Secrets and keys | Security owner provides key and secret lifecycle if needed. Consumer identifies sensitive paths. | [Secrets platform design](../security/secrets-key-management-platform.md); support and integration unknown. |

## Technical design and decisions

The choices below are recommendations, not accepted architecture decision records
(ADRs). The local Virtual Machines standard requires encryption at host on
eligible new VMs (VM-STD-003). This is a repository requirement, not a Microsoft
mandate. Verify placement, OS support, disk and network capabilities, region
availability and limits against Microsoft sources for each configuration. The
[ADR catalogue](../../standards/decisions/README.md) includes relevant candidates. ADR-0001 is
Recommended and is not a VM decision.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| VM-DEC-001 | VM-REQ-001 | Offer individual VMs through a constrained catalogue. This allows distinct lifecycles but adds per-VM management. Alternatives: scale sets for a group lifecycle, or another hosting model. | Recommended; compute architect, authority unverified. |
| VM-DEC-002 | VM-REQ-002 | Use explicit identity and network boundaries, and protected images and disks. Controlled access adds integration and operating effort. Do not assume a private endpoint isolates a VM. | Recommended; security and network owners. |
| VM-DEC-003 | VM-REQ-003 | Agree protection, restoration and placement per consumer. Redundant placement or extra VMs may improve resilience, cost more and do not prove workload recovery. | Recommended; recovery and consumer owners. |
| VM-DEC-004 | VM-REQ-004 | Select catalogue sizes and disks against measured demand and cost. A broad choice adds support and quota complexity. | Recommended; compute and finance owners. |
| VM-DEC-005 | VM-REQ-005 | Version the image, configuration and change interface, with a named OS patch owner. Fresh images reduce drift but need testing and rollout planning. | Recommended; compute and operations owners. |

### Disk encryption

**Do not use Azure Disk Encryption.** It retires on 15 September 2028. After that
date, workloads that use it keep running, but their encrypted disks fail to
unlock after a VM reboot (VM-SRC-005).

The local VM-STD-003 requires encryption at host for eligible new VMs. This
repository requirement is not a Microsoft mandate. Encryption at host also
encrypts temporary disks and disk caches, and encrypts data flowing to storage
(VM-SRC-005). To use it:

1. Register the `Microsoft.Compute/EncryptionAtHost` feature on the
   subscription. Wait until its state is `Registered` (VM-SRC-008).
2. Pick a VM size that supports it. Some older sizes do not. If yours does not,
   choose a supported size. See [how to enable it](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal).
3. Create the VM with encryption at host on.
4. Check that this returns `true`:
   `az vm show --resource-group <resource-group> --name <vm-name> --query "securityProfile.encryptionAtHost"`.

Confirm region support too. If no supported option exists, stop and record a
GR-002 exception with compensating controls, an approver and an expiry date. For
confidential computing workloads, Microsoft also names confidential VM sizes
with OS disk encryption (VM-SRC-005).

**Existing ADE VMs cannot be switched in place.** A VM or scale set that has, or
ever had, ADE cannot enable encryption at host (VM-SRC-008). All ADE VMs and
their backups must migrate before the retirement date (VM-SRC-005). Plan the
following (VM-SRC-007):

- Back up, and test on a non-production VM if possible.
- Allow downtime to create new disks and new VMs.
- Where ADE can be disabled, confirm in the guest that decryption has finished.
- Create new disks by the upload method. Copies and snapshots keep an ADE flag.
- A Linux OS disk cannot have ADE disabled. Create a new VM with a new OS disk
  and move the data.
- Domain-joined VMs need extra domain removal and rejoin steps.

Follow the [migration steps](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate). The
[Managed Disks design](../data/azure-managed-disks-platform.md#data-loss-and-deployment-risks)
lists other encryption options that ADE history blocks.

### Sizes and images

- Offer Current size series for new deployments. Move existing VMs on affected
  series to Current or Extended series (VM-SRC-009).
- Check the [retirement list](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions) at each catalogue review. It includes
  older D, E, B, F, L, G and A series.
- Since July 2026, some older series have growth restrictions. New subscriptions
  cannot deploy them, and existing subscriptions get no extra quota (VM-SRC-009).
- State each image's VM generation and Trusted Launch compatibility. New
  Generation 2 VMs can default to Trusted Launch, with secure boot and a virtual
  Trusted Platform Module (vTPM). This requires registering for that default
  (VM-SRC-003).

### Placement and planned maintenance

The consumer states the availability need, and the compute owner agrees the
placement before creation.

| Option | Consider it when | Know this |
| --- | --- | --- |
| Single VM with no zone (regional) | The workload tolerates an outage. | A failure in any zone of the region can bring it down (VM-SRC-010). |
| Single VM in one availability zone (zonal) | It must align with other resources in that zone. | It is still one instance. |
| Replicated VMs across zones | The workload must survive losing a datacentre. | The application must replicate data and route traffic (VM-SRC-003). |
| Availability set | Two or more VMs need redundancy and zones do not fit. | Set at creation only (VM-SRC-011). |
| Scale set | The VMs are managed as a group. | See the [scale sets design](azure-virtual-machine-scale-sets-platform.md). |

Azure platform maintenance can pause, move or reboot a VM (VM-SRC-013).
Recommended: the operations owner sets up Service Health alerts for planned
maintenance. The consumer decides whether the application handles Scheduled
Events, which give notice inside the VM.

### Patching and configuration

Assess [Azure Update Manager](https://learn.microsoft.com/en-us/azure/update-manager/overview) as the candidate for patching and
compliance reporting on Windows and Linux. Verify OS and image support first.
Recommended evidence for each VM:

- the latest update assessment and missing critical or security updates
- patch run results and reboot outcome
- approved exceptions with expiry dates.

The configuration management tool is an input from the adopting organisation.

### Alternatives and variants

| Variant | IDs | Fit and trade-off |
| --- | --- | --- |
| Linux or Windows image | VM-REQ-001, 005; VM-DEC-001, 005 | Candidate variants. Verify image provenance, guest operations, licences and support before offering either. |
| Single VM or multiple independently managed VMs | VM-REQ-003; VM-DEC-003 | One VM is simpler but concentrates failure. Several need workload coordination, [placement](#placement-and-planned-maintenance) and recovery validation. No availability guarantee is implied. |
| Scale set or another hosting model | VM-REQ-001, 004; VM-DEC-001 | Consider a group lifecycle or lower operating effort where suitable. The consumer decides compatibility and workload fit. |

## Security and threat model

Assets include images, guest credentials and configuration, disks, deployment
state, telemetry and management privileges. Boundaries and flows are described
above. No threat model or security review was identified. The security owner
needs to assess threats and identify who can accept risk.

| Threat ID | Requirement and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- | --- |
| VM-TH-001: compromised operator or guest administration | VM-REQ-002; GR-001, GR-002 | Restrict grants and use the [access default](#administration-access); identity and compute owners. | Allowed/denied access and credential tests missing; privilege misuse remains, risk owner and acceptance unknown. |
| VM-TH-002: exposed guest or lateral movement | VM-REQ-002; GR-001 | Document and restrict ingress, egress and inter-segment paths; network and consumer owners. | Path and bypass tests missing; guest compromise remains, acceptance unknown. |
| VM-TH-003: compromised image or unpatched guest | VM-REQ-001, 005; control gap | Verify provenance, assign patching and monitor drift; compute and consumer owners. | Image and patch tests missing; malicious or unsupported image risk unaccepted. |
| VM-TH-004: data disclosure or destructive change | VM-REQ-002–003; GR-002 | Protect disks, transport, keys and restore authority; security and recovery owners. | Encryption and restore tests missing; key loss or destructive access remains unaccepted. |

## Pattern selection

| Requirement IDs | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| VM-REQ-001–005 | The [private Ubuntu VM pattern](../../patterns/compute/compute-vm-standard.md) is guidance. See the [compute index](../../patterns/compute/README.md). | One zonal Ubuntu 22.04 Gen2 guest with an existing interface and identity. Engineering must verify suitability for the workload. |
| VM-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable, component exercised in the [virtual network component test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Potential network dependency only, not a VM implementation. |

## Well-Architected Framework and evidence

This uses the [Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/pillars) pillars and its service guide for VMs and scale sets to view the platform. The service guide excludes disk guidance. This is not a certification. Cited sources support only the statements that cite them. All other product capabilities and compatibility are unverified and need evidence-verifier review. Recommendations are not Microsoft mandates.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | VM-REQ-003, VM-DEC-003 | Extra placement and recovery options cost more. Availability, restore and region support unverified. |
| Security | VM-REQ-002, VM-DEC-002 | Restricted access and key dependencies add operational work. Threat review and controls missing. |
| Cost Optimization | VM-REQ-004, VM-DEC-004 | Headroom and resilience add cost. Sizing, licensing and tag attribution unverified. See cost drivers below. |
| Operational Excellence | VM-REQ-005, VM-DEC-005 | Standard images reduce variation but need change and patch ownership. The operating procedure needs a live exercise. |
| Performance Efficiency | VM-REQ-004, VM-DEC-004 | Larger sizes may add headroom at a cost. Workload measurements, quotas and SKU support missing. |

Cost drivers to estimate:

- **Compute.** A VM shut down from inside the guest is stopped but still billed.
  Deallocate it for a scheduled stop (VM-SRC-014).
- **Charges that continue.** Disks and networking, such as public IP addresses,
  can bill while a VM is deallocated (VM-SRC-014).
- **Supporting services.** Include backup storage, the outbound service and the
  access path. Bastion bills from deployment, whether used or not (VM-SRC-017).
- **Discounts and licences.** Reservations, savings plans (VM-SRC-009) and Azure
  Hybrid Benefit licence reuse (VM-SRC-003) are decisions for the adopting
  organisation.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check catalogue, access, policy and capacity. Agree guest support. | Supply owner, image, licence, flows, classification and recovery needs. | Contract, service versions and onboarding test missing. |
| Operations | Monitor infrastructure and the agreed guest baseline. Coordinate patching, maintenance, incidents, capacity, costs and restore. | Own application health, data and recovery acceptance. Agree patch split and escalation. | Confirm support hours and exercise the guest recovery procedure. |
| Change and transition | Assess image, API, interface, dependency and control compatibility. Communicate, stage and verify changes. Keep a recovery option before rollout. | Test workload and dependencies. Agree rollback triggers. | Migration, rollback and data recovery plans missing. Rollback may not undo guest or data changes. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review or expiry and retirement notice. | Risk owner accepts exceptions and plans migration. | Authority, approvals, support period and schedule unknown. |
| Offboarding | Remove access, retire resources and verify agreed retention and disposal. | Authorise export, retention, recovery and deletion. | Disposal evidence and ownership missing. |

To offboard a VM:

1. Get the consumer's authority for export, retention and deletion.
2. Check the delete options for disks, network interfaces and public IP
   addresses (VM-SRC-015).
3. Delete the VM.
4. Look for leftover disks, network interfaces and public IP addresses. Detached
   resources can still incur charges (VM-SRC-015).
5. Review backup items. Azure Backup keeps them, and charges for their storage,
   after the VM is deleted (VM-SRC-015). Keep or delete them as authorised.

## Deployment and guardrails

The offline example covers a single VM. Networking and identity remain external.
Cross-domain composition belongs in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md),
a runnable base network with a separate policy-blocked inspection candidate. Modules must be flat and independent.

| Requirement IDs | Pattern and component | Root, inputs and version | Validation, state and owner |
| --- | --- | --- | --- |
| VM-REQ-001–005 | Private VM [module](../../../infra/terraform/modules/compute/virtual-machines/README.md) and [runbook](../../runbooks/virtual-machines-operations.md). | The [example](../../../infra/terraform/examples/virtual-machines/README.md) pins AzureRM 4.81.0. Supply the image version, size, zone, interface, subnet, identity, access key and tags. | Engineering must agree state ownership, backend access and the live test revision. No deployment evidence. |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| VM-REQ-002; [GR-001](../../standards/all-resources/GR-001-network-isolation.md), approved paths | No VM-specific check identified. | No VM-specific policy or test identified. | No VM-specific definition or assignment evidence identified. | Network paths and private service dependencies need separate verification; policy and network owners. |
| VM-REQ-002; GR-001, the subnet a VM uses (partial) | [VNet subnet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py) | [Policy](../../../infra/policy-as-code/opa/vnet/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/vnet/GR_001_test.rego) | [Definition](../../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json); assignment unverified. | Checks NSG (network security group) association and default outbound access disabled, for `azapi` subnets and inline VNet subnets. Does not check `azurerm` subnets, NSG rules or routes. See the [coverage register](../../standards/all-resources/coverage.yaml). |
| VM-REQ-002; [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), encryption and transport | No VM-specific check identified. | [VM-STD-003](../../../infra/policy-as-code/opa/virtual-machines/VM_STD_003.rego) and its [tests](../../../infra/policy-as-code/opa/virtual-machines/VM_STD_003_test.rego) check only planned host encryption. | No VM-specific definition or assignment evidence identified. | Disk, guest transport and key lifecycle coverage unverified; security and policy owners. |
| VM-REQ-004; [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), cost tags | No VM-specific check identified. | No VM-specific policy or test identified. | No VM-specific definition or assignment evidence identified. | Confirm effective `cost_centre`, `owner`, `environment`, `data_classification` and approved values on taggable resources; policy and finance owners. |

The [offline checks](../../../docs/architecture/compute-recovery/validation.md) cover the VM profile. The VNet control checks only part of the network dependency.
The [control inventory](../../../infra/policy-as-code/README.md) provides no evidence of live assignment or enforcement for this design.
Engineering and policy owners must establish lifecycle coverage and record commands, dates, results and tested revisions.

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace VM-REQ-001–005 through the [virtual-machines standard](../../standards/virtual-machines.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify workload identity and guest-administrator sign-in separately. VM-REQ-001–005. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Scope VM, network and recovery grants to their own resources. VM-REQ-001–005. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect bootstrap keys and disk-key recovery dependencies. VM-REQ-001–005. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify guest, administrative and boot signals and alert receipt. VM-REQ-001–005. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Recover durable state outside the disposable OS disk and rehearse replacement. VM-REQ-001–005. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Verify image provenance, supported SKU and guest patching. VM-REQ-001–005. Partial `compute/virtual-machines` Checkov, OPA and Audit Azure Policy controls (`VM-STD-014`) check pinned images against an owner-supplied approved list. | Supported configuration, provenance, patching and live policy assignment review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve disk, diagnostic, replica and backup locations. VM-REQ-001–005. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review pinned image, replacement plan and exact change revision. VM-REQ-001–005. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Read back host encryption, NIC paths, identity and patch drift. VM-REQ-001–005. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates require repository-owner agreement. None is passed.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open risks reviewed. | Compute architect and repository owner; review missing. |
| Architecture approval | Decisions, threat model, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations; all acceptance missing. |
| Deployable | Versioned root, dependencies, tests, control coverage, state and runbooks reviewed. | Engineering, security and operations; evidence missing. |
| Environment verification | Separately authorised environment-specific validation, assignment and operational handover. | Environment owner and operators; no authorisation or Azure evidence. |

Architecture approval does not prove deployability or deployment. Deployability
does not prove live enforcement.

## Validation checklist

Check each deployed VM:

- [ ] Approved administration access works. Access from the internet is refused.
- [ ] The VM has no public IP address, or has an approved exception.
- [ ] Required outbound paths and OS updates work. Denied paths are refused.
- [ ] Encryption at host returns `true`, or the security owner's alternative is recorded.
- [ ] A restore from backup works, or the data owner's no-backup record exists.
- [ ] A test alert reaches its recipient, and patch assessment results appear.
- [ ] The four GR-003 tags are present with approved values.

Check the design before promotion:

- [ ] Agree sourced needs, criteria, contract, owners and canonical records.
- [ ] Verify sources, supported variants, limits, threat model and residual risk.
- [ ] Validate Well-Architected trade-offs, recovery, lifecycle, dependencies and controls.
- [ ] Record tested revisions, commands, results and separate gate acceptances.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| VM-OPEN-001 | VM-REQ-001–005 | Agree requirements, baseline, service targets, supported variants and ownership; record authority and criteria. | Compute service owner; unassigned | Open |
| VM-OPEN-002 | VM-DEC-001–005 | Verify Azure support, OS/image, placement, disk, backup and region/SKU limits against current Microsoft sources; request evidence-verifier review. | Compute architect and evidence verifier | Open |
| VM-OPEN-003 | VM-REQ-002–003 | Threat model, control lifecycle, assignment, restore and risk acceptance evidence absent. | Security, policy, network and recovery owners | Open |
| VM-OPEN-004 | VM-REQ-001–005 | Review the VM profile with the repository owner. Agree state, operational dependencies, runbook ownership and the live test revision. | Engineering and operations owners | Open |
| VM-OPEN-005 | VM-REQ-005 | Agree promotion gates and exception authority. Agree one shared, machine-readable traceability and evidence record; none was identified. Confirm provenance and tested revision. Links are not deployment evidence. | Repository owner and reviewers | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md).
- [Azure VM and VM Scale Sets Well-Architected service guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines): applies to both services and excludes disk guidance. See the [Managed Disks design](../data/azure-managed-disks-platform.md) for disk decisions (VM-SRC-020).
- [Compute pattern index](../../patterns/compute/README.md). No deployable VM pattern.
- [Scale sets platform design](azure-virtual-machine-scale-sets-platform.md). Complementary group capability, not a deployed dependency.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars): reference only. Opened and checked 2026-12-08.
- VM-SRC-003: [Azure VMs overview](https://learn.microsoft.com/en-us/azure/virtual-machines/overview)
- VM-SRC-005: [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- VM-SRC-006: [Default outbound access in Azure](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
- VM-SRC-007: [Migrate from Azure Disk Encryption](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate)
- VM-SRC-008: [Enable encryption at host](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-enable-host-based-encryption-portal)
- VM-SRC-009: [VM size retirements and restrictions](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions)
- VM-SRC-010: [VM availability options](https://learn.microsoft.com/en-us/azure/virtual-machines/availability)
- VM-SRC-011: [Change a VM's availability set](https://learn.microsoft.com/en-us/azure/virtual-machines/windows/change-availability-set)
- VM-SRC-012: [Reliability in Azure Virtual Machines](https://learn.microsoft.com/en-us/azure/reliability/reliability-virtual-machines)
- VM-SRC-013: [Maintenance for VMs](https://learn.microsoft.com/en-us/azure/virtual-machines/maintenance-and-updates)
- VM-SRC-014: [VM states and billing](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing)
- VM-SRC-015: [Delete a VM and attached resources](https://learn.microsoft.com/en-us/azure/virtual-machines/delete)
- VM-SRC-016: [Azure Update Manager](https://learn.microsoft.com/en-us/azure/update-manager/overview)
- VM-SRC-017: [What is Azure Bastion](https://learn.microsoft.com/en-us/azure/bastion/bastion-overview)
- VM-SRC-018: [Microsoft Entra sign-in to Linux VMs](https://learn.microsoft.com/en-us/entra/identity/devices/howto-vm-sign-in-azure-ad-linux)
- VM-SRC-019: [Microsoft Entra sign-in to Windows VMs](https://learn.microsoft.com/en-us/entra/identity/devices/howto-vm-sign-in-azure-ad-windows)
- VM-SRC-020: [Architecture best practices for Azure Virtual Machines and Scale Sets](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-machines)
- VM-SRC-021: [How managed identities work with Azure virtual machines](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/how-managed-identities-work-vm)
