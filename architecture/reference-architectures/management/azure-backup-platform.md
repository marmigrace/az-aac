---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Backup platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Management; data, identity, networking, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08. Sources checked by the author on 2026-12-08. No independent design review recorded |

Azure Backup is the Azure service that protects data and restores it later. A
vault manages the copies, called recovery points, and the policies that set when
backups run and how long copies are kept. Some copies stay outside the vault,
for example Azure Disk and Azure Files snapshot backups. This design is for a
platform team that offers backup to workload teams. It is guidance only:
nothing here is deployed or deployable.

Decide these before the first protected item, because several cannot be undone:
vault type, region, storage redundancy, network path and encryption key. Then
follow [Start here](#start-here).

Statements marked **Recommended** are this repository's design choices, not
Microsoft requirements. Statements with an SRC key describe what that source
says. That behaviour has not been tested in Azure.

## Start here

1. Collect the consumer inputs: asset list, owners, data residency, recovery
   point objective (RPO, how much data loss is acceptable), recovery time
   objective (RTO, how long recovery may take) and retention. It worked when a
   named data owner has confirmed each value.
2. Choose the [vault type and region](#vault-types-and-region). It worked when
   every asset type is matched to a vault, and each Azure resource has a vault in
   its region.
3. Create the vault:
   [Recovery Services vault](https://learn.microsoft.com/en-us/azure/backup/backup-create-rs-vault) or
   [Backup vault](https://learn.microsoft.com/en-us/azure/backup/create-manage-backup-vault).
4. Before you try to protect anything, set
   [storage redundancy](#storage-redundancy),
   [private endpoints](#network-path-and-encryption-key) and the
   [encryption key](#network-path-and-encryption-key). It worked when the vault
   properties show the recorded choices.
5. Assign [roles](https://learn.microsoft.com/en-us/azure/backup/backup-rbac-rs-vault) and decide the
   [deletion safeguards](#deletion-safeguards). It worked when a user without
   the role is refused.
6. Create the backup policy and enable protection. For virtual machines (VMs),
   follow [back up Azure VMs](https://learn.microsoft.com/en-us/azure/backup/backup-azure-arm-vms-prepare). For disks,
   follow [back up managed disks](https://learn.microsoft.com/en-us/azure/backup/backup-managed-disks). For blobs, follow
   [configure blob backup](https://learn.microsoft.com/en-us/azure/backup/blob-backup-configure-manage). For other asset
   types, start from the [Azure Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/backup-support-matrix).
7. Run the first backup. It worked when the job shows completed and a recovery
   point is listed.
8. Restore to a separate destination, for example with
   [restore Azure VMs](https://learn.microsoft.com/en-us/azure/backup/backup-azure-arm-restore-vms). It worked when the
   consumer confirms the data and application are correct.
9. Set up [alerts](#monitoring-and-alerts). It worked when a test alert reaches
   the responder.

## Business need and platform outcome

Workload data can be lost through mistakes, faults or attack. Teams need a
consistent way to keep copies and restore them. **Recommended:** offer a
governed protection and restore service to platform consumers. It is not a
workload recovery design.

The Microsoft guidance (SRC-003) identifies RPO, RTO, scope, retention and
vault ownership as backup strategy considerations. The actual estate, sponsor,
baseline and service outcomes are unverified.

## Applicability and boundaries

Use this design where consumers can identify protectable assets, owners,
recovery needs and retention obligations. First verify that Azure Backup and
the chosen vault support their asset types and regions. Unsupported or
incompatible assets may need another protection approach.

Backup is not a substitute for an independently designed and tested workload
recovery plan, replication or disaster recovery. For replication, see the
[Azure Site Recovery platform](azure-site-recovery-platform.md). Consumers own
application consistency, restore sequencing, legal requirements and workload
acceptance.

Assume the landing zone, identity, network, incident service and cost
governance are externally provided. Consumers must supply asset inventory,
classification, change rate, recovery dependencies and authority to restore or
dispose. Platform and dependency owners must verify these inputs, service
support and operational capacity before selection. No existing protection
coverage or target state is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload owners request protection, review status and request authorised restores; operators manage vaults and policies. Interfaces, API versions and eligible assets TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Vault type, supported asset types, placement, isolation and policy variants require verification. Inventory, access, region, retention and recovery needs are consumer inputs. | Platform and workload owners; service support unverified. |
| Service expectations | Coverage, success rate, support hours, RPO, RTO, restore performance and retention are TBD; no service level objective (SLO) or support commitment. | Service and workload owners; agreement missing. |
| Ownership | Platform recommends vault and policy operations; consumers own protected assets and restore acceptance. Identity, network, governance and provider support boundaries remain external and unagreed. | All roles recommended, not assigned. |

## Requirements and traceability

SRC-001 supplies requested architecture scope, not approved enterprise
protection requirements. The design needs below come from the request and
SRC-003. Owners must agree the criteria and authority. SRC-002 is repository
guidance, not evidence of enforcement. GR means guardrail.

| Source ID | Source | Verification |
| --- | --- | --- |
| SRC-001 | [Programme](../../../COVERAGE.md) and public-safe task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository source; scope and resource applicability need verification. |
| SRC-003 | [Azure Backup best practices](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) | Checked by the author on 2026-12-08; no independent design review recorded. Covers RPO, RTO, scope, retention, vault ownership, storage replication default and lock-in, retention reduction and stopping protection. |
| SRC-004 | [Management patterns](../../patterns/management/README.md) | Checked 2026-12-08. The current [VM profile](#pattern-selection) covers one standalone guest. |
| SRC-005 | [Secure by default in Azure Backup](https://learn.microsoft.com/en-us/azure/backup/secure-by-default) | Checked 2026-12-08. Covers enforced soft delete, its retention period and charges, in Azure public regions. |
| SRC-006 | [Backup FAQ](https://learn.microsoft.com/en-us/azure/backup/backup-azure-backup-faq) and [support matrix](https://learn.microsoft.com/en-us/azure/backup/backup-support-matrix) | FAQ checked 2026-12-08, support matrix read as search extracts only. Data sources per vault type, and redundancy and secondary region access. |
| SRC-007 | [Create a Recovery Services vault](https://learn.microsoft.com/en-us/azure/backup/backup-create-rs-vault) and [create a Backup vault](https://learn.microsoft.com/en-us/azure/backup/create-manage-backup-vault) | Checked 2026-12-08. Region, storage redundancy and Cross Region Restore. |
| SRC-008 | [Private endpoints, version 2](https://learn.microsoft.com/en-us/azure/backup/backup-azure-private-endpoints-concept), [version 1](https://learn.microsoft.com/en-us/azure/backup/private-endpoints-overview) and [setup](https://learn.microsoft.com/en-us/azure/backup/backup-azure-private-endpoints-configure-manage) | Checked 2026-12-08. Version 2 and setup read as search extracts only. |
| SRC-009 | [Customer-managed keys, Recovery Services vault](https://learn.microsoft.com/en-us/azure/backup/encryption-at-rest-with-cmk) and [Backup vault](https://learn.microsoft.com/en-us/azure/backup/encryption-at-rest-with-cmk-for-backup-vault), and [encryption in Azure Backup](https://learn.microsoft.com/en-us/azure/backup/backup-encryption#data-readability-depends-on-key-access) | Checked 2026-12-08. |
| SRC-010 | [Immutable vault](https://learn.microsoft.com/en-us/azure/backup/backup-azure-immutable-vault-concept) and [multi-user authorisation](https://learn.microsoft.com/en-us/azure/backup/multi-user-authorization-concept) | Checked 2026-12-08. |
| SRC-011 | [Monitoring and alerts](https://learn.microsoft.com/en-us/azure/backup/monitoring-and-alerts-overview) and [built-in monitoring](https://learn.microsoft.com/en-us/azure/backup/backup-azure-monitoring-built-in-monitor) | Checked 2026-12-08 as search extracts only. |
| SRC-012 | [AKS backup overview](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-backup-overview) and [support matrix](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix) | Opened 2026-12-12 for tier, extension, driver and regional support. No configuration tested. |

| Requirement ID | Need and source | Acceptance criterion | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| BAK-REQ-001 | Define eligible assets, vault ownership and protection interfaces (SRC-001, SRC-003) | Inventory, interface versions and coverage TBD | Contract, BAK-DEC-001, [daily VM backup](#pattern-selection) | Onboarding and coverage tests missing; platform and consumer owners. |
| BAK-REQ-002 | Define and test recovery and retention (SRC-001, SRC-003) | RPO, RTO, restore scope and retention TBD | BAK-DEC-002, [daily VM backup](#pattern-selection) | Restore exercise and consumer acceptance missing; recovery owner. |
| BAK-REQ-003 | Protect backup data, management and restore paths (SRC-001, SRC-002) | Access, encryption and network criteria TBD; GR-001/002 apply by scope | BAK-DEC-003, [daily VM backup](#pattern-selection) | Access, path and encryption tests missing; security and network owners. |
| BAK-REQ-004 | Manage performance, capacity and cost (SRC-001, SRC-002) | Asset volume, change rate, restore throughput, budget and GR-003 values TBD | BAK-DEC-004, [daily VM backup](#pattern-selection) | Forecast, restore performance and cost reconciliation missing; finance and platform owners. |
| BAK-REQ-005 | Operate, monitor and trace protection and changes (SRC-001) | Alert routing, support, gates and evidence TBD | BAK-DEC-005, [daily VM backup](#pattern-selection) | Coverage, alert and change tests missing; operations and engineering owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and BAK-DEC-001–005 | This design v0.1; request and sources above; enterprise source of truth unverified | BAK-REQ-001–005; platform owner to agree criteria and decision authority. |
| Pattern and component | SRC-004. The [deployment profile](#deployment-and-guardrails) covers one standalone VM. | BAK-REQ-001–005. Engineering must confirm scope and the live revision. |
| Guardrails and controls | SRC-002 files, working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md) | BAK-REQ-003–005; policy owner to establish applicable coverage. |
| Deployment, tests and evidence | See the [offline checks](../../../docs/architecture/compute-recovery/validation.md). The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter | BAK-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance,
revision and source of truth; links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Azure Backup logical view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-backup-platform-logical.mmd). Rendered visual inspection pending.

```mermaid
flowchart LR
  subgraph source["Workload boundary"]
    owner["Workload owner"]
    asset["Protected workload"]
    target["Approved restore destination"]
  end
  subgraph platform["Azure Backup service boundary"]
    policy["Backup policy"]
    vault["Selected vault: Recovery Services or Backup vault"]
    points["Supported vaulted recovery points"]
    local["Optional: operational recovery points"]
  end
  subgraph security["Separate security administration boundary"]
    guard["Optional: Resource Guard"]
    sec["Security administrator"]
  end
  operator["Backup operator"]
  incident["External: monitoring and responder"]
  owner -->|"agree protection and restore objectives"| operator
  operator -->|"configure approved policy"| policy
  policy -->|"govern protected item"| vault
  asset -->|"supported vaulted backup path"| points
  vault -->|"manage recovery points"| points
  asset -.->|"supported snapshot path"| local
  operator -->|"authorised restore request"| vault
  points -->|"restore selected data"| target
  local -.->|"operational restore"| target
  sec -.->|"control critical-operation access"| guard
  guard -.->|"authorise covered operations"| vault
  vault -->|"backup and restore alerts"| incident
  owner -->|"validate recovered workload"| target
```

The workload owner agrees recovery objectives with the backup operator. Vaulted copies and operational snapshots are different protection paths. Resource Guard, if used, protects selected management operations and is separately administered. The workload owner validates restored data. Dashed paths are optional.

**Azure Backup deployment view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-backup-platform-deployment.mmd). Rendered visual inspection pending.

```mermaid
flowchart TB
  subgraph region["Source region (adopter input)"]
    subgraph workload["Workload subscription and network"]
      asset["Azure workload"]
      snap["Optional: operational backup or snapshot"]
      restore["Approved restore target"]
    end
    subgraph platform["Protection subscription"]
      vault["Selected regional vault"]
      points["Supported vaulted backup storage"]
      subgraph net["Connected virtual network (where required)"]
        endpoint["Optional: supported private endpoint"]
      end
    end
  end
  subgraph security["Separately administered security scope"]
    guard["Optional: Resource Guard"]
  end
  subgraph paired["Paired region (optional)"]
    copy["Supported GRS or cross-region restore recovery point"]
    target["Approved regional restore target"]
  end
  monitor["External: incident routing"]
  asset -->|"service-specific vaulted protection"| points
  asset -.->|"operational protection"| snap
  vault -->|"manage vaulted recovery points"| points
  endpoint -.->|"supported Private Link path"| vault
  guard -.->|"authorise protected operations"| vault
  points -->|"restore"| restore
  snap -.->|"local restore"| restore
  points -.->|"replicate when supported and configured"| copy
  copy -.->|"Cross Region Restore where supported"| target
  vault -->|"send protection signals"| monitor
```

Select one vault type for each supported workload. The vault and vaulted backup storage are managed service resources outside the workload network. The private endpoint, where supported, is in a connected network. Operational snapshots and optional paired-region restore paths have different prerequisites and protection properties. No placement or deployed resources are claimed.

Recommended logical flow, not an implementation:

1. A consumer supplies an asset inventory and approved objectives; the
   platform owner checks compatibility and configures the selected protection
   scope, vault and policy.
2. Protection transfers or captures data through a service-specific path into
   the protection boundary. Network, identity, region and consistency
   behaviour must be checked for each asset and vault type.
3. An authorised operator initiates a restore to an agreed destination;
   the consumer validates data, application consistency and recovery
   sequence. Source, destination and recovery authority are trust boundaries.
4. Operators manage protection and review status; alerts cross to an external
   incident service and responsible responders. Identity, governance,
   networking and cost management remain external dependencies.

No vault type, region, replication choice, immutable protection or restore
destination is assumed. Except where stated below, the selected service's
capabilities, limits and recovery behaviour remain unverified.

### Vault types and region

Azure Backup has two vault types. The data source decides which one you need
(SRC-006).

| Asset to protect | Vault type |
| --- | --- |
| Azure VMs, SQL Server in Azure VMs, SAP HANA in Azure VMs, Azure Files | Recovery Services vault |
| Azure Backup agent, Azure Backup Server, System Center Data Protection Manager | Recovery Services vault |
| Azure Disks, Azure Blobs, Azure Database for PostgreSQL | Backup vault |
| Azure Kubernetes Service (AKS). Check supported cluster versions, CSI volumes, backup extension and regional tier availability (SRC-012). | Backup vault |
| Any other asset type | Unverified here. Check the support matrix. |

A vault must be in the same region as the Azure resource it protects (SRC-003,
SRC-007).
One shared vault therefore cannot cover resources in several regions. For
on-premises sources, the vault region is an input the adopting organisation
supplies. Region rules for these sources are not verified here.

**AKS is not a single protection capability.** The [AKS backup overview](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-backup-overview) and
[support matrix](https://learn.microsoft.com/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix)
(SRC-012) distinguish operational and vaulted tiers. The backup extension is
mandatory. Inventory every persistent volume and verify its storage driver and
tier eligibility. A successful backup of Kubernetes objects does not prove
that all application data is recoverable. Restore to an approved cluster and
validate data, identity, network and application dependencies.

### Storage redundancy

**Choose vault storage redundancy before protecting anything.** The default is
geo-redundant storage (GRS). You cannot change the option after you start
protecting items, in either vault type (SRC-003, SRC-007). Accepting the
default therefore fixes both the cost and the redundancy of that vault.

GRS copies backup data to a second, paired region. The data owner must confirm
that this meets data residency rules before first protection.

| Option | Pick it when (Microsoft advice, SRC-003, SRC-007) | Trade-off |
| --- | --- | --- |
| Locally redundant storage (LRS) | Non-critical, non-production or development data, or Azure is not the primary backup store | Lowest cost. No copy in another zone or region. |
| Zone-redundant storage (ZRS) | You need higher durability and data residency in one region | Confirm support for the vault type and region. No copy in another region. |
| GRS | Mission-critical data that must survive loss of the primary region | Costs more. Copies data to the paired region. |

GRS alone does not let you restore in the second region whenever you choose.
Without Cross Region Restore (CRR), that data is accessible only after Microsoft
declares a disaster in the primary region (SRC-006). CRR has these conditions
(SRC-003, SRC-007):

- It is opt-in, needs GRS and adds charges.
- It covers only supported workloads and regions.
- For a Recovery Services vault, you cannot revert it after protection starts.
- Items can take up to 48 hours to appear in the second region.
- For Azure VMs, the second region RPO can be up to 36 hours.
- It may conflict with private-only access. The FAQ says CRR is not supported
  when public network access is set to Deny (SRC-006). The version 2 private
  endpoint page describes CRR with a second private endpoint (SRC-008). That
  route is for version 2 only. Resolve this before you rely on both.
- With version 1 private endpoints, CRR is not supported for SQL Server and SAP
  HANA database backups (SRC-008).

The vault redundancy setting does not apply to Azure Disk operational backups,
which are snapshots in your subscription
([disk backup overview](https://learn.microsoft.com/en-us/azure/backup/disk-backup-overview)).
It also does not apply to Azure Files snapshot backups, which stay in the source
storage account (SRC-007).

### Network path and encryption key

**Private endpoints** (private IP addresses in your virtual network) have these
limits (SRC-008):

- Only Recovery Services vaults support them. Backup vaults do not.
- Create them before you register or try to protect any item. Otherwise you
  need a new vault.
- They carry SQL Server and SAP HANA backups in Azure VMs, agent and backup
  server backups, and VM file recovery. VM disk backup does not need them.
- For backup servers, they are supported only with System Center Data Protection
  Manager 2022, Microsoft Azure Backup Server v4 and later.
- They do not cover Microsoft Entra ID. Allow that outbound path separately.
- Plan and test private DNS resolution.
- Version 1 private endpoints do not support a customer-managed key in a
  network-restricted key vault. Version 2 does.
- You cannot upgrade a vault with version 1 private endpoints to version 2 in
  place.
- If you deny public access without a private endpoint, backups succeed but
  restores fail for all workloads except VMs. VM file-level restore also fails.

[GR-001](../../standards/all-resources/GR-001-network-isolation.md) makes
private endpoints the default. Record an approved exception where a vault
cannot have one.

**Encryption.** Microsoft-managed keys encrypt backup data by default. You can
use a customer-managed key (CMK) in Azure Key Vault instead (SRC-009).

| Condition | Recovery Services vault | Backup vault |
| --- | --- | --- |
| When you can enable CMK | Only before you protect, or try to protect, any item | Before or after protecting items |
| Reverting to Microsoft-managed keys | Not possible | Not possible |
| Data not covered | Snapshot tier | Operational tier |

- The key vault needs soft delete and purge protection.
- A Recovery Services vault needs the key in the same region.
- A Recovery Services vault with CMK might not work with the Azure Backup agent.
  Microsoft says the feature does not support it.
- A user-assigned identity for CMK on a Recovery Services vault is in preview.
  Vaults that use a user-assigned identity for CMK do not support private
  endpoints.
- For both vault types, a user-assigned identity for CMK does not work with a
  network-restricted key vault. Use the system-assigned identity there. On a
  Backup vault, set CMK with that identity after you create the vault.
- **Without access to the key, neither Azure Backup nor Microsoft can decrypt
  the vault's backup data.** Protect the key, the vault identity and its
  permissions for as long as any recovery point exists.

See the [Key Vault standard](../../standards/key-vault.md) and
[private Key Vault pattern](../../patterns/security/private-key-vault.md).

### Soft delete

**Soft delete is enforced in Azure public regions** (SRC-005). You cannot
disable it for either vault type. Its retention period is 14 days by default and
can be extended to 180 days. You are charged for any period beyond 14 days. The
period in force at the time of deletion applies. Allow for this in offboarding,
disposal dates and cost estimates. Behaviour in other clouds is unverified.

**Soft delete does not protect everything** (SRC-005):

- Operational backups of blobs and Azure Files shares have no soft delete.
- Log recovery points for SQL Server and SAP HANA have no recovery point soft
  delete.
- Operational disk backups and VM instant restore snapshots have soft delete,
  but they can be accessed and deleted directly before the period ends.

**Recommended:** treat deletion or retention reduction as immediately
destructive for these operational backups and log recovery points. Do not count
on soft delete to protect snapshots from direct deletion.

**Two changes can destroy recovery points** (SRC-003, SRC-005). In Azure public
regions, soft delete delays the loss:

- If retention is reduced, the affected recovery points are marked for pruning
  in the next clean-up job. Soft delete then holds them for the vault's period.
  To get them back, increase the retention in the policy before the period ends.
- "Stop protection and delete backup data" removes the ability to restore the
  VM or to resume backup. Soft delete holds the data for the vault's period.
  Undelete the item to return it to "stop protection with retain data".

When the soft-delete period ends, the loss is permanent. The exceptions above
still apply. The best practices page (SRC-003) describes both changes without
mentioning soft delete. This design follows the soft delete page (SRC-005).

**Recommended:** keep backup data when stopping protection. Require explicit
authorisation from the data owner before reducing retention or deleting backup
data. Treat soft delete as a limited recovery window for deleted backup data,
not as a reason to relax that authorisation.

### Deletion safeguards

Written authorisation does not stop a mistaken or compromised administrator.
**Recommended:** assess both controls below before onboarding.

| Control | What it does (SRC-010) | Limits |
| --- | --- | --- |
| Immutable vault | Blocks operations that lose recovery points. With the default, policy-based option, it blocks deleting data before expiry. On Recovery Services vaults it also blocks retention reduction. A specific duration protects for less, as below. | Does not apply to operational backups of blobs, files or disks. Applies to all data in the vault. |
| Multi-user authorisation (MUA) | A Resource Guard, owned by a different person, must authorise critical vault operations. Supports both vault types. | Covers vaulted backups only, so it does not protect operational or snapshot backups. Does not cover actions taken directly on the data source. |

- Choose how long recovery points stay immutable. **Enable based on backup
  policy** (default) covers the whole policy retention. **Enable for specific
  duration** covers only the number of days you set. After that, recovery points
  can be deleted manually or by normal retention, even before policy retention
  ends. Policy retention can be reduced, but not below that duration.
- Immutability can be turned off while it is only enabled. **Locking it is
  irreversible.** Test the effect and agree retention and cost before you lock.
  Locked immutability does not prove WORM-backed storage. Microsoft distinguishes
  supported WORM region and workload combinations from those where the backup
  service enforces locked immutability (SRC-010). If physical WORM backing is
  a requirement, confirm the exact vault type, region and workload rather than
  accepting the locked setting alone. A protected recovery point can survive
  while protection of new data has stopped. Monitor backup freshness separately.
- For MUA, the vault administrator must not hold Contributor, Backup MUA Admin
  or Backup MUA Operator on the Resource Guard.
- Check which operations the Resource Guard covers. On Backup vaults, changing
  a policy is not protected by default. Restore is not protected by default on
  either vault type.
- A Resource Guard in another subscription or tenant gives more separation.
  Review inherited permissions and role-assignment authority at both scopes.
  Excluded critical operations apply to every vault associated with that guard.
  Decide explicitly whether restore needs additional authorisation, and test
  the recovery operator with and without the required access. Keep an approved
  recovery path available if normal administrators or the primary identity
  dependency are unavailable. Do not assume the presence of MUA proves all
  destructive operations or data disclosure paths are covered (SRC-010).

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Protection scope and policies | Define eligible protection, BAK-REQ-001/002/005 | Inventory, policy inputs and management interface; supported combinations TBD | Platform and consumer; SRC-003, configuration unverified. |
| Vault and protected copies | Retention and recovery boundary, BAK-REQ-001–004 | Vault type, region, access, retention and restore interface require selection | Platform and recovery owners; SRC-003, capabilities unverified. |
| Restore destination and validation | Exercise recovery, BAK-REQ-002/003 | Authorised destination, workload dependencies and acceptance | Consumer and recovery owners; no restore evidence. |
| Identity, network, alerts and governance | Access, controls, incident routing and allocation, BAK-REQ-003–005 | External enterprise services and GR-001–003 | Dependency owners; configuration and tests missing. |

GR-001/002/003 are repository requirements where in scope. Separation of
privileged duties, tested restores and bounded policies are community design
recommendations, not Microsoft mandates. Service APIs, supported encryption,
access, endpoints and interoperability are unverified.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and governance scopes; platform owner selects vault placement; consumers identify assets and regions. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides base networking and leaves this service to the adopter. |
| Identity | Identity owner provides lifecycle and access process; platform scopes administration and restore; consumer authorises asset recovery. | Roles, separation and denied-access tests TBD. |
| Networking | Network owner supplies approved paths and DNS; platform and consumers validate service-specific connectivity. | GR-001 applies to relevant networks; [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. |
| Governance | Governance owner agrees scopes, tag values, policy and exceptions; platform maintains protection configuration. | Assignments, exception approval and coverage unverified. |
| Monitoring | Platform monitors protection and restore status; consumers own workload validation; incident service owner provides routing. | Alert integration, recipients, service hours and a live runbook exercise remain outstanding. See [monitoring and alerts](#monitoring-and-alerts). |

### Monitoring and alerts

- Azure Backup raises built-in Azure Monitor alerts for events such as backup
  failure, restore failure and deletion of backup data (SRC-011).
- Built-in alerts have gaps (SRC-011). For a Backup vault with soft delete, the
  Delete Backup Data alert arrives only at purge, after the soft-delete
  retention period. That is too late to undelete. Soft delete is enforced in
  Azure public regions (SRC-005). The alert table also lists no Backup Failure
  alert for Azure Blobs, Data Protection Manager or Azure Backup Server.
- **Recommended:** confirm alert coverage for each workload and vault type.
  Where there is no built-in alert, use another signal, such as job review or a
  custom alert.
- To send notifications, create an alert processing rule with an action group.
  Do not rely on the older classic alerts, which are being deprecated.
- Review jobs per vault, or across vaults in Resiliency, the Azure portal's
  backup management view. Use Backup Reports with a Log Analytics workspace for
  history.
- A failure alert cannot find an asset that has no backup job. Compare the
  inventory with the protectable resources view in Resiliency. For VMs, Azure
  Backup also offers an audit-only Azure Policy (SRC-003).

The [central monitoring pattern](../../patterns/management/central-monitoring.md)
is guidance only. It is not a verified Backup monitoring design.

## Technical design and decisions

All decisions are recommendations with no accountable decision-maker or
acceptance evidence. An architecture decision record (ADR) records why a choice
was made. The [ADR catalogue](../../standards/decisions/README.md) has relevant
reliability, data protection and cost candidates, not an accepted Backup ADR.
Ask the repository owner whether consequential choices need new ADRs.

A protection class is a group of assets that share the same objectives, schedule
and retention.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| BAK-DEC-001 | BAK-REQ-001/004 | Pick the [vault type](#vault-types-and-region) from the data source and keep the vault in the region of each Azure resource it protects. Within a region, group protection by agreed ownership and isolation. Choose [redundancy](#storage-redundancy) and Cross Region Restore per vault. Shared vaults can simplify operations but concentrate access and impact. | Recommended; platform owner TBD; support per asset and region unverified; SRC-003, SRC-006, SRC-007. |
| BAK-DEC-002 | BAK-REQ-002/005 | Agree scope, RPO, RTO and retention per protection class and exercise restoration with consumers. More frequent protection or longer retention may increase cost. | Recommended; recovery owner TBD; SRC-003. |
| BAK-DEC-003 | BAK-REQ-003 | Separate privileged protection and restore duties and apply GR-001/002 to relevant paths. Per vault, decide immutability (its option, any specific duration and whether to lock it, all before locking), multi-user authorisation, soft-delete period and encryption key. See [deletion safeguards](#deletion-safeguards). Soft delete is already enforced in Azure public regions (SRC-005), with exceptions. Compatibility per workload requires verification. | Recommended; security owner TBD; SRC-005, SRC-009, SRC-010. |
| BAK-DEC-004 | BAK-REQ-004 | Forecast protected size, change rate, retention and recovery demand; attribute charges and review capacity. Estimates depend on service pricing and actual usage. | Recommended; finance and platform owners TBD. |
| BAK-DEC-005 | BAK-REQ-005 | Inventory coverage, monitor failures and route incidents; version changes and test recovery before handover. Operating effort increases. | Recommended; operations owner TBD. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared vault boundary | BAK-REQ-001–004, BAK-DEC-001 | May simplify shared ownership; assess access, blast radius, cost and supported asset combinations. |
| Separate vault boundaries | BAK-REQ-001–004, BAK-DEC-001 | Required across regions. May also fit isolation or ownership differences. Adds configuration and operational overhead. |
| Other protection or replication service | BAK-REQ-001/002, BAK-DEC-001/002 | Assess for unsupported or different recovery needs; separate contract and design required. Replication alone is not assumed to meet retention needs. |

No exception is approved. Record scope, reason, residual risk, compensating
controls, accountable approver, review or expiry and evidence before reliance.

## Security and threat model

Assets include protected copies, policies, vault configuration, identities,
restore destinations and state. Flows cross workload, service, network,
operator and destination boundaries. This preliminary table is not a security
review; security owner must produce a threat model and risk acceptance. All
owners are unassigned.

| Risk ID and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| BAK-RISK-001: unauthorised restore or disclosure, BAK-REQ-003, GR-001/002 | Scope access, encrypt approved paths and review destination authority; security and platform owners. | Denied restore, network and encryption tests missing; privileged misuse remains; acceptance unverified. |
| BAK-RISK-002: deletion or tampering of copies or policies, BAK-REQ-002/003/005 | Separate privileges, monitor changes and assess immutable vault, multi-user authorisation and soft-delete period; security and operations owners. | Capability and recovery tests missing; compromise may defeat controls; acceptance unverified. |
| BAK-RISK-003: incomplete, stale or unusable recovery, BAK-REQ-001/002/005 | Reconcile inventory, inspect failures and exercise restore with consumers; recovery owner. | Coverage, consistency and RPO/RTO evidence missing; undetected gaps remain; acceptance unverified. |
| BAK-RISK-004: retention or cost drift, BAK-REQ-002/004, GR-003 | Review retention, usage, effective tags and authorised disposal; finance and data owners. | Reconciliation and legal hold evidence missing; excess spend or data loss remains; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| BAK-REQ-001–005 | The [daily VM backup pattern](../../patterns/management/management-backup-standard.md) is guidance. See the [management index](../../patterns/management/README.md). | An Enhanced policy protects one VM in an existing Recovery Services vault. Confirm eligibility, ownership and restore results. |
| BAK-REQ-003 | [Network guidance](../../reference-architectures/networking/hub-spoke-landing-zone.md), design; ADR-0001 Recommended | Dependency only, not a selected or verified Backup endpoint pattern; service support and DNS need validation. |

Apply the [Backup standard](../../standards/backup.md) to the chosen vault and workload.

## Well-Architected Framework and evidence

This is a platform-level assessment against the Well-Architected Framework
(WAF), not certification. SRC-003 gives strategy context. It is not evidence for
all the recommendations below. Request an evidence-verifier review of service
behaviour, limits and regional support before reliance. No independent design
review is recorded.

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | BAK-REQ-001/002, BAK-DEC-001/002: agree scope and exercise restore | RPO, RTO, regional recovery and consistency unverified | SRC-003 |
| Security | BAK-REQ-003, BAK-DEC-003: protect copies, access and restore paths | Control support and privileged recovery unverified | SRC-002, SRC-003 |
| Cost Optimization | BAK-REQ-004, BAK-DEC-004: estimate retention and usage | Rates, quantities and budget unverified | SRC-003 |
| Operational Excellence | BAK-REQ-005, BAK-DEC-005: monitor coverage and route failures | Runbook exercise, support agreement and alert tests missing | SRC-003 |
| Performance Efficiency | BAK-REQ-002/004, BAK-DEC-002/004: measure backup and restore performance | Scale, throughput, concurrency and representative tests missing | SRC-003 |

## Operating model and consumer lifecycle

Roles and activities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check service compatibility. Before first protection, set storage redundancy (default GRS, then fixed), private endpoints with DNS and the encryption key, where the vault type requires that order. Agree vault, policy, access, safeguards, alerting and allocation. Follow [Start here](#start-here). | Supply asset inventory, classification, objectives, retention and restore authority. | Contract, coverage acceptance and runbook exercise outstanding. |
| Operations | Review failed and missing protection, capacity, cost, changes and recovery exercises; coordinate incidents. | Validate recovered data and workload sequence; dependency owners maintain access and connectivity. | Support hours, escalation and exercise cadence TBD. |
| Change and transition | Assess impact on coverage, copies, interfaces and retention; version, communicate and test migration with rollback triggers. | Test recovery and approve workload change; dependency owners confirm compatibility. | Plan and approvals missing; reducing retention prunes recovery points at the next clean-up (SRC-003). Soft delete holds them only for its period, with [exceptions](#soft-delete) (SRC-005). Require data owner authorisation first. |
| Exceptions and deprecation | Record risk, approval and expiry; agree notice, support period and migration before retirement. | Authorised owner accepts risk and validates replacement recovery. | No exception, schedule or approval evidenced. |
| Offboarding | Remove access and protection only after authorised retention, hold, handover and disposal decisions. Stop protection with data retained unless deletion is authorised; deleted backup data can be restored only by undeleting it within the soft-delete period, where soft delete applies (SRC-003, SRC-005). Disposal is not immediate while soft delete retains the data. A locked immutable vault blocks deletion while recovery points are immutable (SRC-010). | Confirm legal obligations, including any legal hold (an order to keep data), restore or transfer needs and deletion authority. | Offboarding evidence and owner approval outstanding. |

Recovery and retention assumptions: no numeric objective, schedule or period
is assumed. Owners must decide eligible assets, recovery point selection,
retention and disposal, restore destination and order, dependencies, exercise
frequency and success criteria. Confirm vault and policy configuration
recovery separately from restoring consumer data. Estimate costs from
protected size, change rate, retention, soft delete beyond 14 days, storage,
restore, network and operations as applicable. Pricing, quantities, allocation
and budget are unverified. Validate the selected service's actual charging and recovery model.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify backup identities, restore grants and encryption-key custody. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify backup audit events, restore evidence and retained recovery copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify policy changes, supported agents and recovery drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

The VM example uses a separately managed vault in the same region as the source. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
provides base networking and leaves this service to the adopter. Engineering must agree versions, inputs, region, identity,
backend and state ownership, access, recovery and transition. Modules must
remain flat and independent, with cross-domain composition only in the reference
landing zone. A Terraform root must not bypass that boundary.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| BAK-REQ-001–005 | VM protection [module](../../../infra/terraform/modules/management/backup/README.md) and [runbook](../../runbooks/backup-operations.md). | The [example](../../../infra/terraform/examples/backup/README.md) pins AzureRM 4.81.0. Supply source ID, vault, daily schedule and retention. Engineering must verify access, restore results and cost. |

The [GR-008 daily VM profile](../../standards/all-resources/GR-008-backup-and-recoverability.md#pilot-and-limits) has partial Checkov, OPA and Azure audit controls.
They check a V2 daily policy with 7 to 365 whole days of daily retention.
They do not establish protected-asset coverage, successful jobs, restore results or live assignment.
The separate Open Policy Agent (OPA) rule [BAK-STD-017](../../../infra/policy-as-code/opa/backup/BAK_STD_017.rego) and its [tests](../../../infra/policy-as-code/opa/backup/BAK_STD_017_test.rego) check for reductions in retention and destructive changes.
This check does not establish live enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| BAK-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): controlled network paths | Backup-specific check missing | Policy and tests missing | No definition or assignment | Flow, private support and DNS tests missing; network and policy owners. |
| BAK-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encryption and transport | Backup-specific check missing | Policy and tests missing | No definition or assignment | Service encryption, endpoint and key evidence missing; security and policy owners. |
| BAK-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): taggable resources | Backup-specific check missing | Policy and tests missing | No definition or assignment | Tag support, values and attribution unverified; finance and policy owners. |

No live assignment evidence is available for this design. Coordinate control implementation with the repository owner and engineering.

## Promotion gates and acceptance

Example gates only, subject to owner agreement:

| Gate | Evidence to obtain | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability, contract and open risks reviewed. | Platform architecture owner; no acceptance recorded. |
| Architecture approval | Trade-offs, threat model, exceptions and ownership accepted separately. | Architecture, security, engineering and operations reviewers; all unverified. |
| Deployable | Versioned pattern, root, inputs, tests, guardrails and operational arrangements reviewed. | Engineering, security and operations reviewers; all unverified. |

Architecture approval is not deployability; deployability is not a live
deployment or control assignment. Environment-specific verification and
authorisation are separate, not prerequisites for general architecture
approval. No gate or reviewer acceptance has been agreed.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, integrations, ownership and service expectations.
- [ ] Confirm each vault's type matches its data sources, and its region matches
  its Azure resources.
- [ ] Confirm each vault's storage redundancy before its first protected item.
- [ ] Confirm data residency for any geo-redundant vault.
- [ ] Confirm private endpoints, DNS and encryption key before first protection,
      or record the exception.
- [ ] Confirm who can authorise retention reduction and backup data deletion.
- [ ] Record the immutability, multi-user authorisation and soft-delete period
      decisions.
- [ ] See the first backup job completed and a recovery point listed.
- [ ] Restore to a separate destination and have the consumer validate it.
- [ ] Receive a failed-job alert and confirm unprotected assets are detected.
- [ ] Review threat model, controls, tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| BAK-OPEN-001 | BAK-REQ-001/002 | Inventory, contract, owners, RPO/RTO and retention missing; protection cannot be assessed. | Platform and consumer owners: agree scope and criteria; date TBD. | Open |
| BAK-OPEN-002 | BAK-DEC-001/002/003 | Support for each asset and region, deletion safeguards and restore capabilities not tested. Cross Region Restore with private-only access needs resolving. | Architecture and evidence-verifier: check current Microsoft sources and document choices; date TBD. | Open |
| BAK-OPEN-003 | BAK-REQ-003/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test; date TBD. | Open |
| BAK-OPEN-004 | BAK-REQ-001–005 | Review the VM profile and example. Confirm state ownership and exercise the restore procedure in Azure. | Repository owner coordinate engineering and operations; date TBD. | Open |
| BAK-OPEN-005 | BAK-REQ-004 | Protected volume, pricing, budget and attribution unknown. | Platform and finance owners: estimate and reconcile; date TBD. | Open |
| BAK-OPEN-006 | BAK-REQ-005 | Shared traceability model, gate decisions and reviewer acceptance absent (logical and deployment diagrams exist in this document, pending visual review). | Repository owner: agree model and arrange visual review; reviewers record evidence; date TBD. | Open |

## Related artefacts and sources

- [Management pattern index](../../patterns/management/README.md);
  Backup service guide, selection guide and workload composition not identified.
- [Azure Site Recovery platform](azure-site-recovery-platform.md) for replication
  and disaster recovery.
- [ADR catalogue](../../standards/decisions/README.md); no Backup-specific accepted ADR.
- [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
- [Azure Backup best practices](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices):
  checked by the author on 2026-12-08; no independent design review recorded.
  The check covers the limited claims in SRC-003.
- SRC-005: [Secure by default in Azure Backup](https://learn.microsoft.com/en-us/azure/backup/secure-by-default):
  checked 2026-12-08.
- SRC-006 to SRC-012 are listed under
  [requirements and traceability](#requirements-and-traceability).
