---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Site Recovery platform

This is a design for a shared service that replicates machines and fails them
over during a disruption, using Azure Site Recovery. It is for platform teams
that will run the service and workload teams that will ask for protection.

**You cannot use this design to protect a machine yet.** No variant is offered,
a candidate zonal Terraform implementation exists, and no adopter owner, objective or approval is recorded.

Act before 1 March 2027 if you have older Windows machines. From that date
Site Recovery blocks new replications for several end-of-support Windows
versions. See [Dated change: older Windows versions](#dated-change-older-windows-versions).

## Start here

**Commit deletes recovery points. Reprotect can delete original source disks and lose later source writes.**
Read [commit and reprotect](#4-commit-irreversible) before authorising recovery changes.
A failed-over VM remains unprotected until reprotection succeeds.

Take these actions in order. Each role is recommended, not assigned.

1. Platform and consumer owners: list protected and candidate machines with
   their operating system versions. Plan upgrades for the versions listed in
   the dated change. Done when every machine has a version and an upgrade or
   removal decision.
2. Consumer owner: supply inventory, dependencies, change rates, recovery
   authority, recovery point objective (RPO) and recovery time objective (RTO).
   Done when the platform owner has agreed them.
3. Architecture owner: choose a candidate variant and check it against the
   current Microsoft support matrix. Done when the choice and its evidence are
   recorded.
4. Platform, network and security owners: agree the decisions ASR-DEC-001 to
   ASR-DEC-007. Done when each has a named owner and acceptance evidence.
5. Engineering and operations: build and test the deployment, controls and
   runbooks. Done when the [promotion gates](#promotion-gates-and-acceptance)
   have recorded outcomes.

To learn how the service works, Microsoft publishes tutorials to
[enable replication](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-enable-replication),
[run a drill](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-dr-drill) and
[fail over](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-failover-failback)
between Azure regions. They use simple default settings and are unverified for
this platform. Do not treat them as its runbooks.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Management, with compute, networking, identity, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08. Microsoft sources opened during authoring on 2026-12-08, not independently verified |

## Business need and platform outcome

The agreed 30-topic programme and task request (ASR-SRC-001) call for a
reusable platform recovery service interface. The recommended outcome is a
governed way to request, configure, observe and exercise replication and
failover, with clear consumer responsibilities.

Azure Site Recovery provides replication and failover capabilities and requires
dependency and recovery planning (ASR-SRC-003). Actual business outcomes,
estate, baseline, target state and sponsor are unverified.

## Applicability and boundaries

Site Recovery replicates virtual machines (VMs) and physical servers
(ASR-SRC-003). This design does not cover platform as a service (PaaS)
resources or data stores that do not run on those machines. Zone-to-zone and
region-to-region replication apply to Azure VMs (ASR-SRC-005).

Consider this platform interface when a consumer can identify its assets,
dependencies, recovery authority and objectives. The intended source,
destination and configurations must also be verified as supported.

This is not a complete workload disaster recovery solution. The consumer owns
application consistency, orchestration across dependencies, business
continuity, data validation, recovery order and acceptance.

Replication and failover are not backup or long-term retention. The separate
[Azure Backup platform design](azure-backup-platform.md) covers protection and
restore interfaces. Consumers must assess both capabilities against their
risks, including corruption or destructive changes. Neither proves coverage or
substitutes for a tested workload recovery plan.

The design assumes enterprise landing zone, identity, network, monitoring,
incident and cost services are supplied separately. Consumers supply inventory,
owners, classification, dependencies, change rates, recovery needs and
authorisations.

Before onboarding, platform and dependency owners must verify:

- these assumptions
- the source and destination environments
- service limits, availability and recovery paths.

No region, licensing entitlement, deployed resources or existing protection is
assumed.

### Terms

| Term | Meaning here |
| --- | --- |
| Replication | Ongoing copying of a source machine's data to a recovery location. |
| Recovery point | A saved point in time from which a machine can be recovered. |
| RPO | Recovery point objective: how much recent data, measured in time, you can afford to lose. |
| RTO | Recovery time objective: how long the workload can be unavailable. |
| Test failover | A drill that creates a test VM from a recovery point. |
| Failover | Starting the machine at the recovery location. |
| Commit | Finishing a failover. It deletes all available recovery points for the VM in Site Recovery. |
| Reprotect | Starting replication from the failed-over machine back the other way. |
| Failback | Returning the workload to the primary location. |
| Recovery Services vault | The Azure resource that holds Site Recovery configuration. It does not hold the replicated data. |
| Replication policy | Vault settings for snapshot frequency and recovery point retention. |
| Recovery plan | A vault object that orders the failover of machines and can include scripts and manual actions. |

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload and platform teams request onboarding, review health, request an exercise or authorised failover and coordinate return. Operators administer protection and recovery configuration. Request channels, Azure management interfaces, API versions and eligible assets TBD. | Platform and consumer owners. Agreement missing. |
| Variants and prerequisites | Site Recovery supports Azure-to-Azure and external-to-Azure replication in general (ASR-SRC-003). This platform does not yet offer either. The [candidate variants](#alternatives-and-variants) need verification of source types, operating system versions, regions, dependencies and restrictions. Consumers supply inventory, authority and recovery requirements. Enterprise owners supply destination capacity and connectivity. | Platform, consumer and dependency owners. Support unverified for this platform. |
| Service expectations | Protection coverage, replication health, support hours, response, RPO, RTO, exercise frequency and recovery capacity are TBD. No service or workload service level objective (SLO) is agreed. | Service and workload owners. Agreement missing. |
| Ownership | The platform is recommended to own shared configuration, monitoring and coordination. Consumers own assets, workload sequence, data and acceptance. Identity, network, destination, provider and incident escalation boundaries require agreement. | Roles recommended, not assigned. |

### Dated change: older Windows versions

Starting 1 March 2027, Site Recovery blocks new replications for these
end-of-support Windows versions
([support matrix](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-support-matrix),
ASR-SRC-006):

- Windows 7 SP1 (the Microsoft note says "and later")
- Windows 8 and 8.1
- Windows 10
- Windows Server 2008 and 2008 R2
- Windows Server 2012 and 2012 R2.

Existing protected machines are not forcibly disabled or shut down. After that
date Microsoft gives no support or investigation for their replication or
failover problems. Their failover health shows `Warning` until the operating
system is upgraded.

Microsoft publishes the same note for
[VMware and physical servers](https://learn.microsoft.com/en-us/azure/site-recovery/vmware-physical-azure-support-matrix)
and [Hyper-V](https://learn.microsoft.com/en-us/azure/site-recovery/hyper-v-azure-support-matrix).
Inventory protected and candidate machines and plan the upgrades.

## Requirements and traceability

The programme specifies a topic, not approved enterprise service requirements.
The needs below are derived from the request and repository guardrails.
Acceptance criteria and accountable authority remain unverified.

| Source ID | Source | Verification |
| --- | --- | --- |
| ASR-SRC-001 | [Programme](../../../COVERAGE.md), agreed for delivery 2026-12-08, and task request | The request is not a versioned requirements record. No workload requirements or approval implied. |
| ASR-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guidance. Applicability depends on paths and resource scope. Not evidence of enforcement. |
| ASR-SRC-003 | [Azure Site Recovery overview](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview) | Opened 2026-12-08 for what can be replicated, failover, failback, dependencies and recovery planning. |
| ASR-SRC-004 | [Management patterns](../../patterns/management/README.md) | The [zonal profile](#pattern-selection) has a candidate module and example root. Runtime recovery evidence remains open. |
| ASR-SRC-005 | [Reliability in Azure Site Recovery](https://learn.microsoft.com/en-us/azure/reliability/reliability-site-recovery) | Opened 2026-12-08 for vault and cache placement, outage behaviour, agent updates, capacity and drills. |
| ASR-SRC-006 | [Azure-to-Azure support matrix](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-support-matrix) | Opened 2026-12-08 for the Windows change and region support only. |
| ASR-SRC-007 | [Enable replication](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-enable-replication), [drill](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-dr-drill), [failover](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-failover-failback) and [reprotect](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-reprotect) | Opened 2026-12-08 for Azure-to-Azure region behaviour. |
| ASR-SRC-008 | [Azure-to-Azure costs](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-cost) | Opened 2026-12-08 for cost components. No prices checked. |
| ASR-SRC-009 | [Zone-to-zone disaster recovery](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-zone-to-zone-disaster-recovery) | Opened 2026-12-08 for zone-to-zone limits. |

| Requirement ID | Platform need and source | Acceptance criteria | Design, decision and pattern | Validation and evidence |
| --- | --- | --- | --- | --- |
| ASR-REQ-001 | Define consumers, eligible variants, interfaces and dependencies (ASR-SRC-001/003/004). | Support matrix, interface versions and onboarding criteria TBD. | Contract, ASR-DEC-001, [zonal recovery](#pattern-selection). | Compatibility and onboarding review missing. Platform and consumer owners. |
| ASR-REQ-002 | Coordinate replication, recovery planning and authorised failover with consumers (ASR-SRC-001/003). | Scope, RPO, RTO, recovery point, exercise and acceptance criteria TBD. | Flows, ASR-DEC-002/006, [zonal recovery](#pattern-selection). | Replication health, isolated exercise, failover and return evidence missing. Recovery and consumer owners. |
| ASR-REQ-003 | Protect management, replicated data and recovery paths, including recovered and test environments (ASR-SRC-001/002). | Access, encryption and network criteria TBD. GR-001/002 apply by scope. | ASR-DEC-003/006, [zonal recovery](#pattern-selection). | Access, path and encryption tests missing. Security and network owners. |
| ASR-REQ-004 | Plan capacity, performance and cost (ASR-SRC-001/002). | Change rate, capacity, budget, attribution and GR-003 values TBD. | ASR-DEC-004/007, [zonal recovery](#pattern-selection). | Capacity, throughput and cost review missing. Platform and finance owners. |
| ASR-REQ-005 | Monitor, operate and govern the service lifecycle (ASR-SRC-001/002). | Ownership, alerting, gates, control and evidence criteria TBD. | ASR-DEC-005, [zonal recovery](#pattern-selection). | Alert, lifecycle control and review evidence missing. Operations and engineering owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and ASR-DEC-001–007 | This design v0.1 and ASR-SRC-001–009. Enterprise source of truth unverified. | ASR-REQ-001–005. Platform owner to agree criteria and decision authority. |
| Pattern and component | ASR-SRC-004. The [zonal profile](#pattern-selection) has a candidate module and example root. | ASR-REQ-001–005. Engineering to validate the existing zonal implementation and its inputs. |
| Guardrails and controls | ASR-SRC-002, working-tree revision unverified. [Control inventory](../../../infra/policy-as-code/README.md). | ASR-REQ-003–005. Policy owner to verify scope and lifecycle coverage. |
| Deployment, tests and evidence | A [Site Recovery example](../../../infra/terraform/examples/site-recovery/README.md) exists. Live failover and failback results remain unverified. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. | ASR-REQ-001–005. Engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. The repository owner is to confirm
provenance, revision and source of truth. Links and IDs do not prove
implementation.

## Platform architecture

### Topology and flows

**Azure-to-Azure Site Recovery logical view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-site-recovery-platform-logical.mmd). Rendered visual inspection pending.

```mermaid
flowchart LR
  subgraph source["Primary workload boundary"]
    vm["Source VM and disks"]
    cache["Source-region cache storage"]
  end
  subgraph recovery["Recovery boundary"]
    disks["Replica disks and recovery points"]
    drill["Isolated test VM"]
    failed["Recovered VM"]
  end
  vault["Recovery Services vault: control plane"]
  operator["Authorised recovery operator"]
  owner["Workload and network owners"]
  monitor["External: monitoring and response"]
  vm -->|"replicate disk writes"| cache
  cache -->|"transfer replication data"| disks
  operator -->|"configure and initiate approved recovery"| vault
  vault -->|"manage replication and recovery"| disks
  disks -.->|"test failover to isolated network"| drill
  disks -.->|"approved actual failover"| failed
  owner -->|"validate data, access and write fencing"| failed
  owner -->|"validate without production writes"| drill
  failed -.->|"after commit and reprotect: reverse replication"| vm
  vault -->|"replication and recovery health"| monitor
```

Replication prepares recovery points. The operator chooses a test or actual failover. The test network must not reach production dependencies. Reprotection is a separate step after commit, not an automatic return path. Dashed paths are conditional.

**Azure-to-Azure regional recovery view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-site-recovery-platform-deployment.mmd). Rendered visual inspection pending.

```mermaid
flowchart LR
  subgraph primary["Primary region (adopter input)"]
    subgraph srcnet["Source virtual network"]
      vm["Source VM and Mobility service"]
    end
    cache["Source-region cache storage"]
  end
  subgraph secondary["Recovery region (adopter input)"]
    vault["Recovery Services vault"]
    replica["Replica managed disks"]
    subgraph test["Isolated test virtual network"]
      drill["Optional: test failover VM"]
    end
    subgraph dstnet["Recovery virtual network"]
      recovered["Optional: failed-over VM"]
    end
    recoveryCache["Optional: reverse replication cache"]
  end
  access["External: recovery operator and identity"]
  deps["External: DNS, dependencies and traffic routing"]
  vm -->|"replicate"| cache
  cache -->|"send data to replica disks"| replica
  access -->|"manage recovery plan"| vault
  vault -->|"control recovery"| replica
  replica -.->|"test failover"| drill
  replica -.->|"authorised failover"| recovered
  deps -->|"restore required access and routing"| recovered
  recovered -.->|"reprotect after commit"| recoveryCache
  recoveryCache -.->|"reverse replicate into primary"| vm
```

This is a candidate cross-region variant, not a universal Site Recovery topology. The source cache and target replica disks are distinct from the vault control plane. The test and recovery networks are separate. Reverse replication requires reprotection and must account for changes to the original VM and disks. For same-region zone recovery, use the variant-specific support rules.

**Do not run any of these operations until the platform has verified them for
your variant.** Commit and reprotect delete data. The behaviour below is
documented for Azure VMs replicating between regions (ASR-SRC-005, 007). It is
a recommended flow, not an implementation.

#### 1. Onboard and replicate

1. The consumer requests protection and supplies the source inventory,
   dependency map, recovery authority and objectives.
2. Platform and dependency owners verify compatibility, destination readiness
   and prerequisites. For Azure VMs this includes outbound connectivity from
   each VM.
3. The platform configures the vault, replication policy and target settings.
   Enabling replication installs the Mobility service (the Site Recovery agent)
   on an Azure VM.
4. Disk writes go to a cache storage account in the source region, then to the
   target region.
5. It worked when initial replication has finished, health is healthy and
   recovery points appear within the agreed RPO.

Data and control paths cross source, service and destination trust boundaries.
Exact paths and controls depend on the verified variant.

#### 2. Test failover (exercise)

- Preconditions: an authorised request, a healthy replicated item, a chosen
  recovery point and an isolated non-production virtual network.
- Do not use a production network, or the target network created when you
  enabled replication.
- The source can keep running during a test. Make sure the test VM cannot call
  production systems.
- The consumer validates dependencies, data, sequencing and business
  acceptance.
- Run **Cleanup test failover** afterwards. It deletes the test VMs. Test VMs
  and disks cost money until then.

#### 3. Failover

1. An authorised operator confirms the decision, recovery point and
   destination.
2. Stop or isolate the source. The **Shut down machine before beginning
   failover** option only tries to shut it down. Failover continues even if
   shutdown fails. Confirm the source cannot accept writes, or the two copies
   can diverge.
3. Run the failover. A recovery plan orders machines that depend on each other.
4. Redirect names and client traffic to the recovered machines. This design
   does not yet say how (ASR-DEC-006).
5. The consumer validates the data and workload. If the recovery point is
   wrong, change it now.

#### 4. Commit (irreversible)

Commit only after the consumer has validated the data and an authorised person
approves. Commit deletes all available recovery points for the VM in Site
Recovery. You cannot change the recovery point afterwards.

#### 5. Reprotect

A failed-over VM is **unprotected** until you reprotect it. The failover must be
committed first, and the primary region must be accessible.

**Reprotect can delete data on the original source.** If that VM still exists,
Site Recovery turns it off if it is running. For managed disks, it copies the
original disks, deletes the originals and uses the copies for replication.
Assume changes written to the original source after failover will be lost.
Recover anything you need from it first.

Normal reprotection is unsupported if the original VM data is deleted,
corrupted or inaccessible. Microsoft gives new protection from the current
region as an alternative (ASR-SRC-007). Do not repeatedly retry normal
reprotection in that condition. Preserve any recoverable data and approve a
new recovery baseline, destination and recovery objectives. Review target
network mapping before reprotect because it cannot be changed during the job.
The source machine receives a read-only lock until failback completes. Temporary
managed replica disks incur charges while present. Record the unprotected
interval and verify healthy replication before considering failback.

#### 6. Failback

After reprotection completes and the VM is replicating, fail over back to the
primary region. Reprotect again to restore the original direction. That later
reprotect deletes the VM and associated resources in the recovery region.

External-to-Azure return procedures differ and are not verified here. For every
variant, do not assume failback prerequisites or that a recovery point is
suitable without validation.

#### Monitoring

Operators route health and incident signals to the external monitoring and
response services. Identity, network, governance and destination capacity
remain separately owned dependencies.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Consumer request and inventory | Eligibility, authority and recovery inputs, ASR-REQ-001/002/005 | Intake and asset inventory. Interface and versions TBD. | Platform and consumer. Contract unagreed. |
| Recovery Services vault | Protection boundary and configuration, ASR-REQ-001–005 | Region is an adopter input, subject to the rules below. | Platform. ASR-SRC-005/007. |
| Replication policy | Snapshot frequency and recovery point retention, ASR-REQ-002/005 | Values are adopter inputs. | Platform and consumer. Values TBD. |
| Cache storage account (Azure-to-Azure) | Stages changed data in the source region, ASR-REQ-002/004 | Microsoft recommends zone-redundant storage (ZRS). Do not use geo-redundant storage (GRS). | Platform. ASR-SRC-005. |
| Mobility service or replication appliance | Sends source data, ASR-REQ-002/005 | Mobility service on Azure VMs. VMware also uses a replication appliance. Other source components unverified. | Platform and consumer. Update duty unassigned. |
| Source and recovery environments | Replicated assets, destination capacity and recovery paths, ASR-REQ-001–004 | Compute, storage, network, identity and dependency readiness. Compatibility TBD. | Consumer and dependency owners. No environment evidenced. |
| Recovery coordination | Authorised exercise, failover, return and validation, ASR-REQ-002/005 | Recovery plan and runbooks. Workload ordering and acceptance are external. | Recovery and consumer owners. The [runbook](../../runbooks/site-recovery-operations.md) still needs an authorised exercise. |
| Identity, network, telemetry and governance | Controlled access, connectivity, alerts and attribution, ASR-REQ-003–005 | Enterprise services and GR-001–003. Integration and support TBD. | Dependency owners. Configuration and tests missing. |

#### Vault region rules

- For region-to-region replication, do not put the vault in the source region
  (ASR-SRC-007).
- Microsoft recommends the target region (ASR-SRC-005).
- If a vault is in a third region (not the source or target) and that region
  fails, replication continues. You cannot run Site Recovery management
  operations, including failover and failback, until the vault is healthy
  (ASR-SRC-005).
- If the target region fails, including a vault placed there as recommended,
  replication stops. You cannot fail over until the region recovers
  (ASR-SRC-005).
- After failover and reprotection, a vault in the original target region sits
  in your new source region. If that region then has a problem, you might not
  be able to fail back until both regions are healthy.
- Azure-to-Azure recovery does not support vaults created in South Central
  India or North East US 5. Those regions can still be a source or target with
  a vault elsewhere.

Service APIs, encryption options, networking, interoperability and limits are
not verified for this platform. Privilege separation and monitored coverage are
recommended design practices, not Microsoft mandates.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | The enterprise owner provides source and destination placement, quotas and governance. The platform verifies service prerequisites. The consumer identifies dependencies. | The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. Placements and quotas TBD. |
| Identity | The identity owner provides lifecycle and emergency access. The platform scopes administration and recovery. The consumer authorises workload actions. Microsoft names the `Site Recovery Contributor` built-in role for vault operations. | Roles, privileges, separation and denied-access tests TBD. |
| Networking | The network owner supplies approved source, service, exercise and destination paths, addressing and DNS. Platform and consumer validate flows. | GR-001 applies by scope. [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended. Private connectivity support and DNS unverified. |
| Governance | The governance owner agrees scopes, tags, policies and exception process. The platform maintains configuration. | Assignments, exemptions and resource applicability unverified. |
| Monitoring | The platform monitors protection and recovery operations. The consumer validates workload health. The incident owner provides routing. | [Monitor design](azure-monitor-platform.md). Signals, recipients, retention and support hours TBD. |

## Technical design and decisions

All decisions below are recommended, with accountable decision-makers and
acceptance evidence unassigned. The
[ADR catalogue](../../standards/decisions/README.md) contains reliability,
identity, data protection and cost candidates, not an accepted Site Recovery
decision. Ask the repository owner whether consequential choices need an
architecture decision record (ADR).

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| ASR-DEC-001 | ASR-REQ-001/003 | Offer only individually verified variants. Group vaults by ownership, isolation and supported region, following the vault region rules. Shared vaults may simplify operations but concentrate access and impact. | Recommended. Platform owner TBD. |
| ASR-DEC-002 | ASR-REQ-002/005 | Agree recovery authority, dependencies, recovery points, exercises, failover, commit and return procedures per consumer. Microsoft recommends drills every quarter or twice a year. More thorough exercises need capacity and coordination. | Recommended. Recovery and consumer owners TBD. ASR-SRC-003/005. |
| ASR-DEC-003 | ASR-REQ-003 | Separate privileged configuration and recovery authority where feasible. Apply GR-001/002 to relevant paths and test access and encryption. Controls depend on service support. | Recommended. Security owner TBD. |
| ASR-DEC-004 | ASR-REQ-004 | Forecast source change rate, destination capacity, operational costs and the cost drivers below, and attribute shared costs. Estimates depend on variant, pricing and usage. | Recommended. Platform and finance owners TBD. |
| ASR-DEC-005 | ASR-REQ-001/005 | Reconcile inventory and replication health, set the replication policy and alerts, keep agents and appliances current, route incidents and version changes with recovery and rollback plans. This adds operating effort. | Recommended. Operations owner TBD. |
| ASR-DEC-006 | ASR-REQ-002/003 | Decide target and test networks, addressing, DNS and traffic redirection before onboarding. Without them a recovered machine may be unreachable or reach production from a test. | Required decision. Network and consumer owners TBD. |
| ASR-DEC-007 | ASR-REQ-002/004 | Reserve target capacity or accept the risk. Site Recovery does not reserve it. Microsoft recommends [on-demand capacity reservations](https://learn.microsoft.com/en-us/azure/virtual-machines/capacity-reservation-overview), which cost extra. | Required decision. Platform, finance and consumer owners TBD. ASR-SRC-005/008. |

Cost drivers to verify and price for Azure-to-Azure (ASR-SRC-007/008):

- protected instance charge, per VM or server
- replica disks in the target region
- cache storage account and storage transactions
- source and recovery point snapshots
- temporary disks during initial replication and reprotect
- data transfer out of the source region
- compute and storage during test failovers and failovers
- capacity reservations, if chosen.

Microsoft also recommends the
[High Churn](https://learn.microsoft.com/en-us/azure/site-recovery/concepts-azure-to-azure-high-churn-support)
option for Azure VMs with a high rate of data change. It uses a different cache
storage type, which changes cost. Check its limits before selecting it.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Azure region-to-region candidate | ASR-REQ-001/002/004, ASR-DEC-001/002 | Assess when you must recover from the loss of a region. Verify source and target regions, including restricted regions and data residency, asset restrictions and destination readiness. Microsoft states any two Azure regions work. Restricted regions are for in-country recovery and need access approval (ASR-SRC-006). |
| Azure zone-to-zone candidate | ASR-REQ-001/002/004, ASR-DEC-001/002 | Assess to recover Azure VMs from a zone failure within one region. It might not meet needs during a region-wide disaster. Limited to listed regions. The VM must already be in a zone. VMs with ZRS managed disks are not supported (ASR-SRC-009). Whole-VM Azure Backup is unsupported for this variant. Use compatible independent protection. Reject it if whole-VM backup is mandatory. |
| External-to-Azure candidate | ASR-REQ-001–004, ASR-DEC-001/002 | Assess when the source is outside Azure. Verify source platform, connectivity, prerequisites and return procedures. May add source-side operational dependencies. |
| Alternative replication or workload-native recovery | ASR-REQ-001/002, ASR-DEC-001/002 | Assess where compatibility, consistency or recovery needs differ. Separately design and verify its contract and operations. |
| Backup and restore | ASR-REQ-002, ASR-DEC-002 | Complementary protection and restore interface, not equivalent to replication or failover. Retention and workload recovery choices remain consumer decisions. |

Site Recovery for Azure Extended Zones is in preview and is not a candidate
here.

No exception is approved. Before relying on one, record scope, rationale,
compensating controls, residual risk, accountable approver, review or expiry
date and acceptance evidence.

## Security and threat model

Assets include replicated data, recovery points, configuration, identities,
management state and destination resources. Source-to-service,
operator-to-management and service-to-destination flows cross trust boundaries.
This preliminary assessment is not a security review. A security owner must
produce a threat model and obtain risk acceptance. All roles are unassigned.

| Risk ID and requirements/controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| ASR-RISK-001: unauthorised failover, configuration change or data access. ASR-REQ-003/005, GR-001/002 | Scope privileges, separate authorisation and monitor changes. Security and platform owners. | Denied access and audit tests missing. Privileged compromise remains. Acceptance unverified. |
| ASR-RISK-002: exposed replication or recovery data. ASR-REQ-003, GR-001/002 | Document flows and validate network boundaries, encryption and key dependencies. For Azure-to-Azure region replication of customer-managed key disks, [create target disk encryption sets](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-replication-cmk-disks) and key access before enabling replication. Network and security owners. | Transport, at-rest, DNS and key recovery evidence missing. Disclosure risk remains. Acceptance unverified. |
| ASR-RISK-003: tampering, corruption or unusable recovery point. ASR-REQ-002/003/005 | Monitor health, restrict changes and exercise recovery with consumers. Assess independent backup. | Consistency, recovery point and exercise evidence missing. Replication may carry corruption. Acceptance unverified. |
| ASR-RISK-004: failed or conflicting recovery, source and recovered copies both writing, capacity or dependency outage. ASR-REQ-001/002/004/005 | Map dependencies, stop or isolate the source, verify destination capacity, authorisation and return plan. Recovery and consumer owners. | End-to-end sequence and capacity tests missing. Residual business impact and acceptance unverified. |
| ASR-RISK-005: recovered or test environment is weaker than the source, or test copies of production data remain. ASR-REQ-003, GR-001/002 | Require equivalent network rules, public IP restrictions, identities, key access, policy and logging. Protect test data and clean up after each drill. Security, platform and consumer owners. | Parity and clean-up tests missing. Acceptance unverified. |
| ASR-RISK-006: outdated agent stops replication. ASR-REQ-005 | Enable automatic agent updates, as Microsoft strongly recommends, and monitor versions. If an agent falls more than four versions behind, replication is turned off (ASR-SRC-005). Operations owner. | Version monitoring test missing. Loss of recoverability remains possible. Acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| ASR-REQ-001–005 | The [zone-to-zone recovery pattern](../../patterns/management/management-siterecovery-standard.md) is guidance. See the [management index](../../patterns/management/README.md). | Candidate module and example root exist. Verify source, zone pair, cache, isolated network and independent protection before deployment. ZRS disks and whole-VM Azure Backup are excluded. Reject this variant when whole-VM backup is mandatory. |
| ASR-REQ-003 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended. Not a service pattern. | Network dependency only. No verified Site Recovery endpoint, DNS or path design. |

## Well-Architected Framework and evidence

This is a platform-level assessment, not certification. The sources support
only the product statements attributed to them. The responses below are
recommendations. The
[Well-Architected Framework (WAF) pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. Request an evidence-verifier review of
all service-specific behaviour, limits, regional support and current sources
before reliance. No such review is evidenced.

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | ASR-REQ-001/002, ASR-DEC-001/002/007: place the vault outside the source region, map dependencies and exercise recovery. | Recovery objectives, consistency, return and destination availability unverified. | ASR-SRC-003/005. |
| Security | ASR-REQ-003, ASR-DEC-003/006: control recovery authority, data, paths and test environments. | Service controls and threat assessment unverified. | ASR-SRC-002. |
| Cost Optimization | ASR-REQ-004, ASR-DEC-004/007: forecast and allocate protection and recovery costs. | Pricing, licence, quantities, budget and attribution unverified. | ASR-SRC-002/008. |
| Operational Excellence | ASR-REQ-005, ASR-DEC-005: reconcile health, update agents and route incidents. | Runbook exercise, support agreement, alert and change tests missing. | ASR-SRC-003/005. |
| Performance Efficiency | ASR-REQ-002/004, ASR-DEC-002/004: assess change rate and destination capacity against agreed recovery needs. | Throughput, scale, concurrency and representative measurements missing. | ASR-SRC-003/005. |

## Operating model and consumer lifecycle

Responsibilities are recommended, not accepted. Provider support and escalation
boundaries remain unagreed.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Verify variant support, operating system version and prerequisites. Agree access, protection scope, replication policy, alerts and cost allocation. | Supply inventory, owners, objectives, dependencies, recovery authority and destination needs. Dependency owners confirm capacity and connectivity. | Contract, support check and onboarding acceptance missing. |
| Operations | Monitor coverage and health, failures, capacity, cost and changes. Update agents and appliances. Coordinate incidents and exercises. | Own workload runbook, dependency order, data validation and business acceptance. The incident owner supplies escalation. | Support hours, alert tests and exercise cadence TBD. |
| Change and transition | Assess compatibility and impact on protection, interfaces and controls. Version and communicate changes. Agree migration, rollback triggers and recovery procedures. | Test workload recovery and approve changes. Dependency owners validate source and destination. | Plan and approvals missing. Reversal and recovery point availability are not assumed. Verify before change. |
| Exceptions and deprecation | Record risk, approval and expiry. Agree notice, support period and replacement before retirement. | An authorised owner accepts risk and validates alternative recovery. | No exception, schedule or approval evidenced. |
| Offboarding | Remove protection, access and resources only after authorised handover and disposition decisions. | Confirm replacement coverage, recovery point and data obligations, and deletion authority. | Workload retirement procedure and disposition evidence missing. |

Minimum recommended alerts are replication health, recovery point age against
the agreed RPO, and a failed or overdue exercise. Microsoft publishes
[built-in Site Recovery alerts](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-monitor-and-troubleshoot).
Which signals they cover is not verified here.

Disabling replication ends protection for the machine
([remove protection](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-manage-registration-and-protection)).
Microsoft states that it stops Site Recovery billing for VMware VMs, physical
servers and Hyper-V VMs. For VMware VMs, physical servers and Hyper-V VMs
without System Center Virtual Machine Manager, it also does not remove a
failed-over VM. Both effects are unverified for Azure-to-Azure. The agent on
the source is not removed automatically. What happens to existing recovery
points is not verified here, so confirm it before you disable replication.

Plan recovery of platform configuration, identities, operational records and
dependencies separately from workload recovery. Owners must agree failover
authority, recovery point selection, exercise isolation, return, reprotection,
reconciliation of changes after recovery, failure escalation and evidence. No
numeric objectives, exercise schedule or retention period are assumed.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify replication identities, failover grants and disk-key custody. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify replication alerts, isolated recovery exercises and recovery-region data. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify agent support, authorised failover changes and replication drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

A candidate [Site Recovery module](../../../infra/terraform/modules/management/site-recovery/) and [example root](../../../infra/terraform/examples/site-recovery/) now implement the generic zonal profile.
The repository owner authorised engineering under #244. This does not approve an adopter topology, cache exception or deployment.
The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
provides base networking and leaves this service to the adopter. Engineering must agree versions, inputs, source and
destination, access, state and backend ownership and recovery, and transition.
Modules must remain flat and independent. Cross-domain composition belongs only
in the reference landing zone. A Terraform root must not bypass that boundary. The Site Recovery example calls one module and consumes existing dependencies.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| ASR-REQ-001–005 | Zonal design and exercise [runbook](../../runbooks/site-recovery-operations.md) only. | Candidate root has a partial Azure backend and pins AzureRM 4.81.0. Adopters supply existing dependencies and review references. Native tests and deployment evidence require verification. Engineering owner. |

The [control inventory](../../../infra/policy-as-code/README.md) has partial
controls for several services and none for Site Recovery. File existence does
not establish equivalent coverage or live enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| ASR-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): controlled paths | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Variant flows, endpoint support and DNS tests missing. Network and policy owners. |
| ASR-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption and transport | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Encryption, endpoint and key evidence missing. Security and policy owners. |
| ASR-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): taggable resources | Site Recovery-specific check missing. | Policy and tests missing. | Definition and assignment for this design unverified. | Tag support, values and attribution unverified. Finance and policy owners. |

No local control test command, result, revision or live assignment evidence is
available for this design. Coordinate control implementation with the
repository owner and engineering. Do not infer enforcement.

## Promotion gates and acceptance

Example gates only, subject to owner agreement:

| Gate | Evidence to obtain | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability, contract and open risks reviewed. | Platform architecture owner. No acceptance recorded. |
| Architecture approval | Trade-offs, threat model, exceptions and ownership accepted separately. | Architecture, security, engineering and operations reviewers. All unverified. |
| Deployable | Versioned pattern, root, inputs, tests, guardrails and operational arrangements reviewed. | Engineering, security and operations reviewers. All unverified. |

Architecture approval is not deployability. Deployability is not live
deployment, control assignment or operational acceptance. Environment-specific
verification and authorisation are separate, not prerequisites for general
architecture approval. No gate or reviewer acceptance has been agreed.

## Validation checklist

Design and governance:

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, supported variants, dependencies and ownership.
- [ ] Review threat model, control tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour against current sources.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, return, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

Each protected workload:

- [ ] Initial replication is complete and replication health is healthy.
- [ ] Recovery point age is within the agreed RPO.
- [ ] The workload owner accepts a test failover completed within the RTO.
- [ ] Test resources are cleaned up.
- [ ] After a real failover, replication in the reverse direction is healthy.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| ASR-OPEN-001 | ASR-REQ-001/002 | Inventory, contract, owners, recovery authority, RPO/RTO and acceptance missing. Protection cannot be assessed. | Platform and consumer owners: agree scope and criteria. Date TBD. | Open |
| ASR-OPEN-002 | ASR-DEC-001/002/003 | Service variants, support matrix, regions, limits, paths, encryption and failback prerequisites unverified for this platform. No variant can be offered yet. | Architecture owner to request evidence-verifier review of current Microsoft sources and document choices. Date TBD. | Open |
| ASR-OPEN-003 | ASR-REQ-003/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test. Date TBD. | Open |
| ASR-OPEN-004 | ASR-REQ-001–005 | Generic zonal engineering approved under #244. An adopter topology, configured state, live tests and operational evidence remain outstanding. | Repository owner to coordinate engineering and operations. Date TBD. | Open |
| ASR-OPEN-005 | ASR-REQ-004 | Change rate, destination capacity, pricing, licence, budget and attribution unknown. | Platform and finance owners: verify assumptions and estimate. Date TBD. | Open |
| ASR-OPEN-006 | ASR-REQ-005 | Shared traceability model, gate decisions and reviewer acceptance absent (logical and deployment diagrams exist in this document, pending visual review). | Repository owner: agree model and arrange visual review. Reviewers record evidence. Date TBD. | Open |
| ASR-OPEN-007 | ASR-REQ-001/002 | Machines on the listed Windows versions cannot be newly replicated from 1 March 2027. Existing ones lose support. | Platform and consumer owners: inventory and plan upgrades before 1 March 2027. | Open |

## Related artefacts and sources

- [Azure Backup platform](azure-backup-platform.md) and
  [Azure Monitor platform](azure-monitor-platform.md): separate designs.
- [Management pattern index](../../patterns/management/README.md) and
  [ADR catalogue](../../standards/decisions/README.md) and the
  [Site Recovery standard](../../standards/site-recovery.md). No service guide, selection guide or
  workload composition was identified here.
- [Microsoft Site Recovery overview](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview):
  checked during authoring on 2026-12-08, not independently verified.
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
- Other Microsoft sources are listed as ASR-SRC-005 to 009 above.
