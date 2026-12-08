---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure virtual machine platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Compute; networking, security, management and governance dependencies |
| Owner | Compute platform owner recommended; unassigned |
| Last reviewed | 2026-12-08, repository context and authoring source check; no independent evidence-verifier review |

## Business need and platform outcome

The [programme](../../../TODO.md) and task request (VM-SRC-001) call for a reusable virtual machine platform. Recommend a managed service contract for provisioning and operating individually managed virtual machines (VMs), not a workload solution. Microsoft describes VMs and the customer's responsibility for OS maintenance (VM-SRC-003). Business sponsor, current estate, service outcomes and target state are unverified.

## Applicability and boundaries

Use when consumers need OS-level control and accept OS management responsibilities; consider the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) for other hosting models. A coordinated group with scaling needs should also be assessed against the [scale sets platform design](azure-virtual-machine-scale-sets-platform.md). Neither establishes an approved hosting standard.

In scope: a recommended provisioning and lifecycle interface, supported image and size catalogue, access, disk protection, monitoring and recovery hand-offs. Excluded: application installation and design, workload topology, application availability, data classification and recovery acceptance. The platform and consumer must agree who patches each guest, protects data and responds to incidents; provider responsibilities follow applicable service terms, which have not been reviewed here.

Assume an authorised landing zone, identity, network, telemetry, image sources and recovery service. Owners must confirm placement, quotas, regional/SKU and OS support, licences, funding and dependencies before onboarding. Failure to confirm these blocks selection and estimates. Existing baseline, target deployment and operational owners are unknown.

### Platform service contract

| Element | Recommended interface, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload teams request, change and retire individual VMs; operators use a versioned management/deployment interface and consumers request authorised access. API versions, eligible clients and access methods TBD. | Compute and consumer owners; agreement missing. |
| Variants and prerequisites | Candidate Linux or Windows guest, approved image, size, disk and placement choices; support matrix TBD. Consumer supplies owner, classification, licence, capacity, flows and recovery needs. | Compute, security and consumer owners; compatibility unverified. |
| Service expectations | Availability, support hours, provisioning time, patch window, RPO/RTO and performance targets TBD; no SLO is agreed. | Service and consumer owners; acceptance missing. |
| Ownership | Platform recommends infrastructure lifecycle and agreed guest baseline; consumer owns application, data and workload recovery acceptance. Guest patching, backup, access and provider escalation split requires explicit agreement. | Roles recommended, not assigned. |

## Requirements and traceability

These are design needs derived from the programme and task, not approved enterprise requirements. Guardrails apply in their stated scopes; their presence does not prove enforcement.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| VM-SRC-001 | [Programme](../../../TODO.md) and task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| VM-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1; [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository files read 2026-12-08; GR-001 applies to workload and shared network paths even though not listed for compute in the register. |
| VM-SRC-003 | [Azure VMs overview](https://learn.microsoft.com/en-us/azure/virtual-machines/overview) | Checked during authoring on 2026-12-08 for VMs and customer OS maintenance; no independent verifier review. |
| VM-SRC-004 | [Compute patterns](../../patterns/compute/README.md), [ADR catalogue](../../adrs/README.md), [landing zone scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) | Repository context read 2026-12-08; revisions unrecorded. |
| VM-SRC-005 | [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview) | Evidence review 2026-12-08: Azure Disk Encryption retirement on 15 September 2028. |
| VM-SRC-006 | [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) | Evidence review 2026-12-08: private subnet default and explicit outbound. |

| Requirement ID | Need and source | Acceptance | Design and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| VM-REQ-001 | Define individual VM provisioning and consumer contract (VM-SRC-001, 003). | Supported images, versions, interfaces and eligibility TBD. | VM-DEC-001; no compute pattern. | Onboarding and compatibility tests missing; compute owner. |
| VM-REQ-002 | Limit access and protect data and paths (VM-SRC-002). | GR-001 flows; GR-002 encryption and transport baseline; approved scope and exceptions TBD. | VM-DEC-002; no compute pattern. | Allowed/denied access, path, encryption and guest tests missing; security and network owners. |
| VM-REQ-003 | Define availability and recovery hand-offs (VM-SRC-001). | Availability, RPO, RTO, retention and restore scope TBD. | VM-DEC-003; no compute pattern. | Restore and failure exercises missing; compute and consumer owners. |
| VM-REQ-004 | Plan size, capacity and cost attribution (VM-SRC-001, 002). | Performance, capacity and budget TBD; GR-003 tag keys apply to taggable resources. | VM-DEC-004; no compute pattern. | Capacity and cost reconciliation missing; compute and finance owners. |
| VM-REQ-005 | Operate, patch and change the service (VM-SRC-001, 003). | Guest patch ownership, support and evidence TBD. | VM-DEC-005; no compute pattern. | Runbook, patch, alert and change tests missing; operations owner. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| VM-REQ-001–005, VM-DEC-001–005 | This design v0.1; VM-SRC-001–006; enterprise source of truth and decision authority unverified. | Compute owner to agree criteria and review consequential choices. |
| Pattern, component and deployment | VM-SRC-004; register v1 lists a planned VM module, but no compute pattern, module or deployment root identified. Landing zone is a scaffold. | VM-REQ-001–005; engineering to identify version, root and test evidence. |
| Guardrails, controls and evidence | VM-SRC-002, working-tree revision unrecorded; [control inventory](../../../infra/policy-as-code/README.md). | VM-REQ-002, 004–005; policy owner to verify resource-specific coverage, tests and assignment. |

No shared machine-readable traceability model or canonical cross-artefact evidence record was identified. Repository owner to confirm provenance and tested revision; links are not deployment evidence.

## Platform architecture

### Topology and flows

**Diagram placeholder:** logical context and separate deployment view, showing recommended VM platform, guest, disks, consumer and operator boundaries, region and placement, identity, network, image, monitoring and recovery dependencies, directional flows and recommended versus external elements. Editable source and render are missing.

1. A consumer requests a VM with approved inputs; an authorised operator or deployment interface crosses the identity boundary to the Azure management plane. Management permissions and deployment state require protection.
2. The platform would provision a VM, network attachment and disk configuration in an agreed landing-zone scope. Image provenance, guest bootstrap and admin access cross a separate trust boundary and need validation.
3. Guest ingress and egress cross workload network boundaries; consumers provide required paths and the network owner validates both allowed and denied flows. Private endpoints are not assumed to be VM network interfaces.
4. Guest and platform telemetry flow to an external monitoring service; recovery data and restore requests cross to a separately operated protection service. The consumer validates restored workload data and function.

**Outbound access must be designed explicitly.** For API versions released after 31 March 2026, new virtual networks default to private subnets, and VMs in them need an explicit outbound method; without one, services such as Windows activation and Windows Update do not work. Older API versions leave the `defaultOutboundAccess` setting null, which still allows implicit outbound access (VM-SRC-006). Recommended: require private subnets and an explicit outbound path, such as a NAT gateway or firewall, as a network-owner input, whichever API version the tooling uses.

Baseline and implemented topology are unknown. All building blocks below are recommendations or externally supplied dependencies, not verified services.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| VM and guest | Individual compute and agreed OS baseline; VM-REQ-001, 005 | Image, OS, size, licence and management interface versions TBD; OS maintenance is a customer responsibility per VM-SRC-003. | Compute and consumer; operating split unagreed. |
| Disks and recovery | Data protection hand-off; VM-REQ-002–003 | Encryption, backup, retention and restore compatibility need service-specific verification. | Compute, recovery and data owners; no restore evidence. |
| Identity and network | Authorised control and traffic paths; VM-REQ-002 | Scoped identity, connectivity, DNS, access method and flow matrix provided externally. | Identity and network owners; compatibility unknown. |
| Telemetry and governance | Monitoring, allocation and change; VM-REQ-004–005 | Collection, routing, tag catalogue and deployment state are external dependencies. | Operations and governance; interfaces unagreed. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Placement, policy scope and shared services supplied by landing-zone owner; compute owner specifies requirements. | [Scaffold](../../../infra/terraform/environments/reference-landing-zone/README.md) only; baseline unknown. |
| Identity | Identity owner supplies grants and lifecycle; compute owner limits administration; consumer owns workload grants. | [Identity platform design](../security/platform-identity-access.md); unimplemented dependency for this design. |
| Networking | Network owner supplies segmentation, DNS, ingress and egress; consumer supplies flows. | [Hub-spoke platform design](../networking/hub-spoke-platform.md), [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) Recommended; actual topology and enforcement unknown. |
| Governance | Governance owner agrees policy, tag values and exceptions; engineering implements controls. | GR-001–003; assignment and exceptions unknown. |
| Monitoring and recovery | Operations routes alerts and coordinates recovery; consumers validate workload recovery. | [Monitor](../management/azure-monitor-platform.md) and [Backup](../management/azure-backup-platform.md) are designs, not evidenced dependencies. |
| Secrets and keys | Security owner provides key/secret lifecycle if needed; consumer identifies sensitive paths. | [Secrets platform design](../security/secrets-key-management-platform.md); support and integration unknown. |

## Technical design and decisions

Choices below are recommendations, not accepted ADRs. Placement, OS support, disk and network capabilities, regional availability and limits require primary-source verification for each selected configuration. The [ADR catalogue](../../adrs/README.md) includes relevant candidates; ADR-0001 is Recommended, not a VM decision.

| Decision ID | Requirements | Choice, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| VM-DEC-001 | VM-REQ-001 | Offer individually managed VMs through a constrained catalogue; enables distinct lifecycles but increases per-instance management. Alternatives: scale sets for group lifecycle or another hosting model. | Recommended; compute architect, authority unverified. |
| VM-DEC-002 | VM-REQ-002 | Use explicit identity and network boundaries, protected images and disks; controlled access adds integration and operating effort. Avoid assuming a private endpoint provides VM isolation. | Recommended; security and network owners. |
| VM-DEC-003 | VM-REQ-003 | Agree protection and restoration per consumer; placement or redundant VMs may improve resilience but cost more and do not establish workload recovery. | Recommended; recovery and consumer owners. |
| VM-DEC-004 | VM-REQ-004 | Select catalogue sizes and disks against measured demand and cost; broad choice increases support and quota complexity. | Recommended; compute and finance owners. |
| VM-DEC-005 | VM-REQ-005 | Version image, configuration and change interface with an explicit OS patch owner; image freshness reduces drift but requires testing and rollout planning. | Recommended; compute and operations owners. |

**Do not use Azure Disk Encryption.** It retires on 15 September 2028. After that date, workloads that use it keep running, but their encrypted disks fail to unlock after a VM reboot (VM-SRC-005). Recommended for VM-DEC-002: use encryption at host, after checking size and region support, and plan the migration of any existing encrypted VMs and their backups well before that date.

### Alternatives and variants

| Variant | IDs | Fit and trade-off |
| --- | --- | --- |
| Linux or Windows image | VM-REQ-001, 005; VM-DEC-001, 005 | Candidate variants; image provenance, guest operations, licences and support must be verified before offering either. |
| Single VM or multiple independently managed VMs | VM-REQ-003; VM-DEC-003 | Single instance is simpler but is a failure concentration; multiple instances need workload-level coordination, placement and recovery validation. No availability guarantee is implied. |
| Scale set or another hosting model | VM-REQ-001, 004; VM-DEC-001 | Consider group lifecycle or lower operational overhead where suitable; compatibility and workload fit remain consumer decisions. |

## Security and threat model

Assets include images, guest credentials and configuration, disks, deployment state, telemetry and management privileges. Boundaries and directional flows are described above. No threat model or security review was identified; security owner to conduct assessment and identify risk acceptance authority.

| Threat ID | Requirement and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- | --- |
| VM-TH-001: compromised operator or guest administration | VM-REQ-002; GR-001, GR-002 | Restrict grants and administration paths; identity and compute owners. | Allowed/denied access and credential tests missing; privilege misuse remains, risk owner and acceptance unknown. |
| VM-TH-002: exposed guest or lateral movement | VM-REQ-002; GR-001 | Document and restrict ingress, egress and inter-segment paths; network and consumer owners. | Path and bypass tests missing; guest compromise remains, acceptance unknown. |
| VM-TH-003: compromised image or unpatched guest | VM-REQ-001, 005; control gap | Verify provenance and assign patching, monitor drift; compute and consumer owners. | Image and patch tests missing; malicious or unsupported image risk unaccepted. |
| VM-TH-004: data disclosure or destructive change | VM-REQ-002–003; GR-002 | Protect disks, transport, keys and restore authority; security and recovery owners. | Encryption and restore tests missing; key loss or destructive access remains unaccepted. |

## Pattern selection

| Requirement IDs | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| VM-REQ-001–005 | [Compute patterns](../../patterns/compute/README.md): none documented or deployable. | No golden VM component, parameters or supported variants; engineering owner to recommend. |
| VM-REQ-002 | [VNet pattern](../../patterns/networking/virtual-network.md): buildable, not verified in Azure. | Potential network dependency only, not a VM implementation. |

## Well-Architected Framework and evidence

Platform lens only; not a certification. VM-SRC-003 supports only the stated VM and OS maintenance claims; VM-SRC-005 and 006 support only the disk encryption and outbound access statements. All other product capabilities and compatibility below are unverified and require evidence-verifier review; recommendations are not Microsoft mandates.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | VM-REQ-003, VM-DEC-003 | Additional placement and recovery options cost more; availability, restore and region support unverified. |
| Security | VM-REQ-002, VM-DEC-002 | Restricted access and key dependencies add operational work; threat review and controls missing. |
| Cost Optimization | VM-REQ-004, VM-DEC-004 | Headroom and resilience increase cost; sizing, licensing and tag attribution unverified. |
| Operational Excellence | VM-REQ-005, VM-DEC-005 | Image standardisation reduces variation but requires change and patch ownership; runbooks missing. |
| Performance Efficiency | VM-REQ-004, VM-DEC-004 | Larger sizes may improve headroom at cost; workload measurements, quotas and SKU support missing. |

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check catalogue, access, policy and capacity; agree guest support. | Supply owner, image, licence, flows, classification and recovery needs. | Contract, service versions and onboarding test missing. |
| Operations | Monitor infrastructure and agreed guest baseline; coordinate patching, incidents, capacity, costs and restore. | Own application health, data and recovery acceptance; agree patch split and escalation. | Runbooks, support hours and restore exercise missing. |
| Change and transition | Assess image, API, interface, dependency and control compatibility; communicate, stage and verify changes; preserve recovery option before rollout. | Test workload and dependencies; agree rollback triggers. | Migration, rollback and data recovery plans missing; rollback may not undo guest/data changes. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review/expiry and retirement notice. | Risk owner accepts exceptions and plans migration. | Authority, approvals, support period and schedule unknown. |
| Offboarding | Remove access, retire resources and verify agreed retention/disposal. | Authorise export, retention, recovery and deletion. | Disposal evidence and ownership missing. |

## Deployment and guardrails

The [register](../../capabilities/azure-domain-register.yaml) lists a planned VM module, not an existing component. No VM root or Terragrunt unit was identified. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), currently scaffold only; modules must be flat and independent.

| Requirement IDs | Pattern and component | Root, inputs and version | Validation, state and owner |
| --- | --- | --- | --- |
| VM-REQ-001–005 | No VM pattern or component identified. | No VM root; image, size, placement, identity, network, disk, tags and versions TBD. | Engineering to define state/backend ownership and secure access, tests and tested revision; no deployment evidence. |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| VM-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md), approved paths | No VM-specific check identified. | No VM-specific policy or test identified. | No VM-specific definition or assignment evidence identified. | Network paths and private service dependencies need separate verification; policy and network owners. |
| VM-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md), encryption and transport | No VM-specific check identified. | No VM-specific policy or test identified. | No VM-specific definition or assignment evidence identified. | Disk, guest transport and key lifecycle coverage unverified; security and policy owners. |
| VM-REQ-004; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), cost tags | No VM-specific check identified. | No VM-specific policy or test identified. | No VM-specific definition or assignment evidence identified. | Confirm effective `cost_centre`, `owner`, `environment`, `data_classification` and approved values on taggable resources; policy and finance owners. |

[Existing controls](../../../infra/policy-as-code/README.md) target other services and are not evidence of VM coverage. No control tests, live assignments or enforcement have been verified for this design. Engineering and policy owners must establish lifecycle coverage and record commands, dates, results and tested revisions.

## Promotion gates and acceptance

Recommended gates require repository-owner agreement; none is passed.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, traceability and open risks reviewed. | Compute architect and repository owner; review missing. |
| Architecture approval | Decisions, threat model, exceptions and operating responsibilities accepted separately. | Architecture, security, engineering and operations; all acceptance missing. |
| Deployable | Versioned root, dependencies, tests, control coverage, state and runbooks reviewed. | Engineering, security and operations; evidence missing. |
| Environment verification | Separately authorised environment-specific validation, assignment and operational handover. | Environment owner and operators; no authorisation or Azure evidence. |

Architecture approval does not prove deployability or deployment; deployability does not prove live enforcement.

## Validation checklist

- [ ] Agree sourced needs, criteria, contract, owners and canonical records.
- [ ] Verify sources, supported variants, limits, threat model and residual risk.
- [ ] Validate WAF trade-offs, recovery, lifecycle, dependencies and controls.
- [ ] Record tested revisions, commands, results and separate gate acceptances.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| VM-OPEN-001 | VM-REQ-001–005 | Agree requirements, baseline, service targets, supported variants and ownership; record authority and criteria. | Compute service owner; unassigned | Open |
| VM-OPEN-002 | VM-DEC-001–005 | Verify Azure support, OS/image, placement, disk, backup and region/SKU limits against current Microsoft sources; request evidence-verifier review. | Compute architect and evidence verifier | Open |
| VM-OPEN-003 | VM-REQ-002–003 | Threat model, control lifecycle, assignment, restore and risk acceptance evidence absent. | Security, policy, network and recovery owners | Open |
| VM-OPEN-004 | VM-REQ-001–005 | Implement pattern and root through repository owner; agree state, operational dependencies, runbooks and test revision. | Engineering and operations owners | Open |
| VM-OPEN-005 | VM-REQ-005 | Agree promotion gates, exception authority and canonical traceability model. | Repository owner and reviewers | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md); no VM service guide identified.
- [Compute pattern index](../../patterns/compute/README.md); no deployable VM pattern.
- [Scale sets platform design](azure-virtual-machine-scale-sets-platform.md); complementary group capability, not a deployed dependency.
- [Azure VMs overview](https://learn.microsoft.com/en-us/azure/virtual-machines/overview), checked during authoring 2026-12-08 as described in VM-SRC-003.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars): reference only; opened and checked 2026-12-08.
- [VM-SRC-005] — [Azure Disk Encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview)
- [VM-SRC-006] — [Default outbound access in Azure](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
