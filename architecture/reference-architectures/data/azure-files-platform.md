---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Files platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.1 |
| Domain | Data. Depends on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | 2026-12-12. Checked protocol access, backup limits, transport settings and account controls. |

## Business need and platform outcome

Choose Azure Files for applications that need a managed file share. Use
Server Message Block (SMB) for identity-based file permissions. Consider
Network File System (NFS) for Linux clients in a trusted network.

**Protect the data before onboarding.** Soft delete protects a classic share
from deletion. It cannot recover an individual overwritten file. For NFS,
test a copy outside the account before accepting data. For SMB, confirm that
the chosen backup method works with your account key restrictions.

This design covers classic shares. The [Azure Files pattern](../../patterns/data/files-standard.md)
covers one encrypted SMB 3.1.1 share for domain-joined Windows clients. Azure tests have not run.
Apply the [Azure Files standard](../../standards/azure-files.md). The adopting team chooses the identity
source, media tier, billing model, redundancy and recovery targets.

### Start here

1. Collect the consumer's operating system, protocol, identity, data
   classification, capacity, performance and recovery needs. Done when each has a
   named person who supplied it.
2. Ask your organisation for the platform, network, identity, security and data
   protection owners. Done when each role has a name.
3. Choose the protocol and other options in
   [Choices to make](#choices-to-make). Done when every unsupported client or
   feature is recorded.
4. In an approved test environment, set up the network and identity as in
   [Security and threat model](#security-and-threat-model). Done when the share
   host name resolves to the private endpoint address from a client network.
5. Mount the share from an intended client. Done when an authorised user can read
   and write over an encrypted connection.
6. Try to connect as a denied client and from a denied network, and for SMB with
   the account key. Done when each attempt that should be denied fails.
7. Delete a test file and a test share, then restore them. Done when the data
   matches and the restore time meets the agreed target. A Microsoft.FileShares
   share has no soft delete, so do not delete one expecting to undelete it.

## Applicability and boundaries

Consider this platform for managed file shares with compatible SMB or NFS clients.
Check each protocol, client, identity and feature combination for your intended
configuration. Do not assume SMB and NFS are interchangeable. One share cannot be
accessed over both SMB and NFS
([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)).
NFS shares do not support Windows clients.

For object or block storage needs, use the
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md).
Consumer teams keep application permissions, file structure and workload
migration.

This design assumes your organisation can provide identity, DNS, connectivity,
protection and monitoring. Their ownership and readiness are unverified. No
baseline or target deployment is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams with compatible SMB or NFS clients. Protocol versions, operating system support, eligible consumers and service management interfaces are TBD. | Platform and consumer roles recommended. F-SRC-002. |
| Variants and prerequisites | SMB and NFS share variants are candidates, subject to separate compatibility checks. Platform support is not yet agreed. Consumers provide client, authentication, performance, data protection and network needs. | Platform and security roles. Agreement unverified. |
| Expectations | Availability, support hours, throughput, capacity, recovery point objective (RPO), recovery time objective (RTO), retention and allocation targets are unverified. | Service and business owners to agree. No service level objective (SLO) evidence. |
| Responsibilities | The platform team is recommended to own share provisioning, boundaries and operations. Consumers own data and client permissions. Enterprise teams provide external services. | Responsibility agreement unverified. |

## Requirements and traceability

The programme request identifies the capability. It is not a signed requirements
baseline. F-REQ-001–006 are **design requirements**, derived from the request and
repository guidance, subject to owner agreement. Acceptance criteria and consumer
workloads have not been supplied.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| F-SRC-001 | Programme request, 2026-12-08. | Request received. Programme approval evidence not supplied. |
| F-SRC-002 | [Microsoft Learn: Azure Files introduction](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-introduction). | Checked during authoring 2026-12-08: managed shares and SMB/NFS with conditional compatibility only. Does not verify a specific client, identity, backup or region. |
| F-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository files inspected, revision unrecorded. GR-001 applies to connecting networks, not merely the data service. |
| F-SRC-004 | [Template](../../../template/reference-architecture-template.md) and [pattern index](../../patterns/README.md). | Repository files inspected, revision unrecorded. |
| F-SRC-005 | [Azure Well-Architected Framework service guide for Azure Files](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-files). | Read 2026-12-08. General service guidance, not evidence about any environment. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| F-REQ-001 | Provide managed file-share interfaces to compatible consumers (F-SRC-001/002). | F-DEC-001. The example covers SMB only. NFS needs a separate implementation. | Client, protocol version and mount tests unverified. Platform and consumer. |
| F-REQ-002 | Define network, authentication and share-access boundaries (F-SRC-003). | F-DEC-002/006. GR-001/002. F-RISK-001/002/005. | Client access, DNS, transport and negative tests not run. Security and network. |
| F-REQ-003 | Define share protection and recovery (F-SRC-001/003). | F-DEC-003. GR-002. F-RISK-003. Resolve the backup gap in [pattern selection](#pattern-selection). | RPO/RTO, backup, protocol compatibility and restore tests unverified. Service and data owners. |
| F-REQ-004 | Address capacity, performance and cost allocation (F-SRC-001/003). | F-DEC-004. GR-003. | Usage profile, quotas, budgets and tag validation unverified. Platform and finance. |
| F-REQ-005 | Define operations and consumer lifecycle (F-SRC-001/004). | F-DEC-005. Operating model. | Support, runbooks, alerts and handover unverified. Operations. |
| F-REQ-006 | Trace implementation and controls before promotion (F-SRC-003/004). | F-DEC-005. Deployment and guardrail table. | Implementation, tests and enforcement unverified. Engineering and security. |

This document holds the requirement and decision records until owners agree them.
No shared machine-readable traceability model or tested revision is evidenced.
The F-DEC records are local recommendations, not architecture decision records
(ADRs). The guardrails and the register are canonical for their own IDs. The
[ADR catalogue](../../standards/decisions/README.md) records ADR-0001 as
Recommended.

The [mock plan tests](../../../infra/terraform/modules/data/azure-files/tests/baseline.tftest.hcl) check selected account and share settings.
Engineering and security owners still need evidence of client access, recovery and enforcement in Azure.

## Platform architecture

### Topology and flows

These examples use separate classic shares. The chosen protocol determines which client and permissions to test.

![Two separate Azure Files shares use different client protocols and permission checks. Each example uses a private endpoint for the file service.](../../diagrams/files-protocol.drawio.svg)

Check that an authorised user can open the required file and a restricted user cannot. Confirm log delivery and restore a test file separately.

[Edit this design example in draw.io](../../diagrams/files-protocol.drawio). Updated 12 December 2026.

SMB and NFS designs can have different identity dependencies, so validate each.
Design account, share and permission boundaries explicitly. Do not assume they
isolate consumers. No element is asserted deployed.

#### Resource model

**This design uses classic file shares only.** A classic file share sits inside an
Azure storage account (resource provider `Microsoft.Storage`).

A second model, `Microsoft.FileShares`, creates a share without a storage account
and currently supports only NFS. Microsoft recommends it for new NFS deployments
([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)).
This design recommends not offering it yet. It has no soft delete, and this design
has not assessed its tooling or repository controls. The trade-off is that you
lose its per-share networking. Review the choice when those gaps are assessed.

**Warning: a deleted `Microsoft.FileShares` share has no soft delete to recover
it.** NFS also has no generally available Azure Backup. Deleting a share deletes
its snapshots. If your organisation chooses this model anyway, make and test a
separate copy before you put data on it.

#### NFS access and data-loss warnings

([NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol))

- NFS shares have no user-based authentication. Network access rules
  authenticate clients, so treat any client on an allowed network path as
  admitted.
- For classic shares, you set networking on the storage account, not on each
  share. Use a separate storage account for each NFS trust boundary. Only
  `Microsoft.FileShares` sets networking on each share.
- Turn on root squash, which maps a client's root user to an anonymous user.
  It is **not** on by default, does not cover other user IDs and does not replace
  network isolation
  ([root squash](https://learn.microsoft.com/en-us/azure/storage/files/nfs-root-squash)).
- Generally available Azure file share backup does not support NFS. NFS snapshot
  backup is in private preview, for evaluation with non-production subscriptions
  ([backup support](https://learn.microsoft.com/en-us/azure/backup/azure-file-share-support-matrix)).
  Use a separate, tested copy or backup method (F-OPEN-006).
- NFS shares do not support geo-redundant (GRS) or geo-zone-redundant (GZRS)
  storage.
- Soft delete applies to classic file shares only.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Managed file shares and account | Shared file capability, F-REQ-001–004. | SMB or NFS as conditional candidates per F-SRC-002. Account, client, version and feature compatibility unverified. | Platform. Configuration evidence absent. |
| Identity and share access | Consumer and operator authorisation, F-REQ-002. | SMB uses an identity source, share-level permissions and file permissions. NFS has no identity-based authentication. Verify each client. The GR-002 managed identity preference applies only where supported. | Identity, security and consumer. Unverified. |
| Network and DNS | Controlled client reachability, F-REQ-002. | Private endpoint with subresource `file` and public network access disabled by default (GR-001). Recommended [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md). | Network owner. Client paths and name resolution unverified. |
| Protection and telemetry | Recovery and operations, F-REQ-003/005. | Backup, diagnostic logs, monitoring and key dependencies as selected. Compatibility with your protocol and configuration is unverified. | Data protection, monitoring and platform. No configuration evidence. |

Check each share against the [Azure Files standard](../../standards/azure-files.md) for its protocol.
The all-resource guardrails still apply.

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | The enterprise provides placement and governance scope. The platform team defines accounts and shares. Consumers supply requirements. | Region, placement and isolation unverified. |
| Identity | The identity team provides supporting identity services. Platform and consumer agree share and file permissions. | Identity source, identity mapping and access review unverified. |
| Networking | The network team provides connectivity and DNS. The platform team configures the service boundary. Consumers test actual clients. | Protocol paths, private support and resolution unverified. |
| Governance | Governance owns policy and exceptions. The platform team maintains applicable tags. Consumers supply classification and allocation. | Scope, tag catalogue and approvals unverified. |
| Monitoring | The monitoring team provides collection and routing. The platform team handles service incidents. Consumers handle client and application failures. | Signals, retention, routing and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| F-DEC-001 | F-REQ-001 | Offer only individually validated SMB or NFS variants, on classic file shares. Keep SMB and NFS in separate storage accounts, as the service guide advises (F-SRC-005). Protocol choice depends on client, identity and feature needs. Other file services or object storage may fit better. | Recommended. Platform architect, authority unverified. |
| F-DEC-002 | F-REQ-002 | Apply GR-001/002 with encrypted transport and authorisation for each protocol. Use a private path where supported, with controlled exceptions. For SMB, a restricted network alone does not authorise a client. For NFS, the network rules are the access control (see NFS warnings above). | Recommended. Security and network owners unverified. ADR-0001 is Recommended. |
| F-DEC-003 | F-REQ-003 | Turn on soft delete and take share snapshots. Add Azure Backup for SMB. NFS has no generally available Azure Backup or geo-redundant storage, so it needs a separate tested copy. Redundancy alone is not a tested restore, and neither snapshots nor soft delete is an independent backup. More protection can add cost and constraints. Confirm this protection set against agreed recovery scenarios for each protocol. | Recommended. Service and data protection owners unverified. |
| F-DEC-004 | F-REQ-004 | Select account, share performance and billing variants after profiling clients and validating compatibility. More capacity and performance may increase cost. | Recommended. Platform and finance owners unverified. |
| F-DEC-005 | F-REQ-005/006 | Establish ownership, lifecycle and evidence before promotion. Defer implementation to engineering. | Recommended. Operations and engineering owners unverified. |
| F-DEC-006 | F-REQ-002 | Use identity-based SMB access, not the storage account key. Block key use where no client, tool or backup needs it. See [Storage account keys](#storage-account-keys). | Recommended. Security and identity owners unverified. |

### Choices to make

#### Protocol

| Choose | When | Limits |
| --- | --- | --- |
| SMB | Windows, Linux or macOS clients that need identity-based access and Windows access control lists (ACLs). | Uses TCP port 445, which many organisations and internet providers block outbound. |
| NFS 4.1 | Linux clients that need POSIX behaviour (Unix-style file system rules). | No Windows clients, no Kerberos, no ACLs and no identity-based authentication. At most 16 group IDs for each user per connection. |

Source:
[planning](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-planning)
and
[NFS file shares](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol).

#### SMB identity source

You can use only one identity source for each storage account, and it applies to
every share in it. Changing it later temporarily interrupts identity-based access
([identity options](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-active-directory-overview)).

| Identity source | When it fits |
| --- | --- |
| On-premises Active Directory Domain Services (AD DS) | You already run AD DS and clients can reach its domain controllers. Sync identities to Microsoft Entra ID for user and group share permissions. |
| Microsoft Entra Domain Services | You already use or need a managed domain in Azure. Join clients to it. |
| Microsoft Entra Kerberos | Cloud-first or hybrid clients without domain controller access. Linux user authentication is not supported, and macOS is in preview. Check whether a scoped multifactor authentication exclusion is required. If the identity owner cannot approve it, choose another supported identity source. |

For applications and Azure compute, consider a
[managed identity](https://learn.microsoft.com/en-us/azure/storage/files/files-managed-identities)
for access without keys. Each user identity needs both share-level permission and
file or directory permission.

A managed identity works differently. It needs the **Storage File Data SMB MI
Admin** role, which gives admin-level access to files and directories. It does not
support file-level ACL permissions for each identity, so you cannot set least
privilege at file level. To use one:

- Enable the `SMBOAuth` property on the storage account.
- Allow Kerberos in the SMB security settings.
- Do not join clients that use the managed identity to any domain. On Windows,
  authentication fails if the client is domain joined.

#### Media tier, billing and redundancy

| Choice | Options and when to pick them |
| --- | --- |
| Media tier | Solid-state disk (SSD, premium) for low latency or high input/output operations per second (IOPS). Hard disk (HDD, standard) for lower cost general shares. NFS is on SSD. NFS on HDD is in preview. |
| Billing model | Microsoft recommends provisioned v2 for new deployments: you pay for provisioned capacity, IOPS and throughput. Provisioned v1 is SSD only. Pay-as-you-go is HDD SMB only and charges for stored data and transactions. |
| Redundancy for SSD, SMB or NFS | Locally redundant storage (LRS) or zone-redundant storage (ZRS). No GRS or GZRS. Choose ZRS where the region supports it. |
| Redundancy for HDD SMB | LRS, ZRS, GRS or GZRS. Choose a geo option only when you need a copy in a second region. Read access to that copy is not supported. |
| Redundancy for HDD NFS (preview) | LRS only, and you cannot change it. |

You cannot move a share directly between SSD and HDD. Create a new share and copy
the data. Check region support and the
[scale targets](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-scale-targets)
before you choose. Sources:
[planning](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-planning)
and F-SRC-005.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| SMB share candidate | F-REQ-001/002, F-DEC-001/002 | For a compatible SMB client and identity arrangement. Validate protocol, permissions, encryption and supported features before offering. |
| NFS share candidate | F-REQ-001/002, F-DEC-001/002 | For a compatible Linux NFS 4.1 client. Network rules authenticate clients. Validate identity mapping, network, encrypted transport and feature support separately. Do not assume SMB controls transfer unchanged. |
| Other file or object platform | F-REQ-001, F-DEC-001 | Evaluate where required semantics, dual-protocol behaviour or client support cannot be established. See the storage selection guide. |
| Private or controlled public path | F-REQ-002, F-DEC-002 | Private is the GR-001 default where supported. A public path requires an approved exception, compensating controls, owner and review date. Validate each protocol and client path. |
| Protection and performance variants | F-REQ-003/004, F-DEC-003/004 | Candidates only. Validate region, protocol, account, backup and feature combinations independently before offering support. |

## Security and threat model

Assets include files, share permissions, client credentials, configuration, keys
and telemetry. Trust boundaries include client-to-share, operator-to-management
and platform-to-external dependencies. A formal threat model and risk acceptance
are missing. The security owner should lead the review.

### Network path

- Create a private endpoint for the storage account with subresource `file`.
- Disable public network access. A private endpoint alone does not block the
  public endpoint. Disabling public access also stops service endpoint access.
  Existing trusted service and resource instance exceptions stay in effect.
- Select the backup tier before granting a network exception. The
  [support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-file-share-support-matrix)
  lists trusted Microsoft services for snapshot backup with firewall rules.
  For vaulted backup it supports storage accounts with private endpoints.
  A vault private endpoint does not provide the storage path. Test backup
  and restore with public access disabled. Record any required exception.
- Link the private DNS zone `privatelink.file.core.windows.net` (Azure public
  cloud). On-premises clients also need DNS forwarding and a VPN or ExpressRoute
  connection.
- Allow only the client port you need: TCP 445 for SMB, TCP 2049 for NFS.
- Network rules do not apply to private endpoint traffic. Limit who can route to
  the endpoint.

Sources:
[networking](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-networking-overview),
[private DNS zones](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
and F-SRC-005.

### Encryption in transit

Set these explicitly. Accounts created by Azure PowerShell, Azure CLI or the
resource provider API start with the SMB and NFS settings **Not selected**.
**Secure transfer required** then governs them
([encryption in transit](https://learn.microsoft.com/en-us/azure/storage/files/files-encryption-in-transit)).

Once set, a protocol setting overrides the account setting for that protocol.
It can be enabled or disabled but cannot return to **Not selected**. Check each
protocol after a change.

- SMB: enable **Require Encryption in Transit for SMB**. This allows only SMB 3.x
  with encryption. Disable SMB 1 on clients.
- SMB: prefer SMB 3.1.1, AES-256-GCM channel encryption and AES-256 Kerberos
  tickets. Test first, because older clients cannot use AES-256-GCM.
- NFS: enable **Require Encryption in Transit for NFS** and mount with the AzNFS
  mount helper, which uses TLS. A mount without it is not encrypted by this
  method. Do not disable the setting to make a mount work without an approved
  GR-002 exception.
- FileREST (HTTPS) access: keep **Secure transfer required** enabled, with
  minimum TLS 1.2.

### Storage account keys

**Mounting SMB with the storage account key gives full access to the share, even
where file permissions deny it**
([planning](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-planning)).
Owner, Contributor and Storage Account Contributor can list the keys
([Shared Key](https://learn.microsoft.com/en-us/azure/storage/common/shared-key-authorization-prevent)).
Restrict these roles.

Block key use where nothing needs it:

- Remove NTLMv2 from the SMB security settings to stop key mounts.
- Disallow storage account key access to stop Shared Key requests over REST. Test SMB separately.

Check these conflicts first:

- Azure Backup's support matrix says backup and restore need key access allowed.
  It says this under the vaulted tier.
- The Azure portal uses Shared Key by default to browse file shares.
- Full administrative control of an NFS share requires the key. Mounting does not.
- The service guide generally advises keeping NTLMv2, because administrators may
  need the key for some tasks.

Where the key must stay usable, record a GR-002 fallback. Store it in Key Vault,
name who can read it, rotate it and monitor its use.

### Risks

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| F-RISK-001: unauthorised share or file access | F-REQ-002. GR-001/002 | Design authorisation for each protocol, least privilege and network restrictions. For NFS, use a separate storage account for each trust boundary, restrict network paths and turn on root squash. Security, platform and consumer. | Test authorised and denied clients and permissions. Evidence absent. Identity mapping or configuration errors remain. Acceptance unverified. |
| F-RISK-002: interception or credential exposure | F-REQ-002. GR-002 | Verify approved encrypted transport and supported credential handling for each client and protocol. Security and identity. | End-to-end protocol tests absent. Incompatible clients and credential theft remain. Risk owner and acceptance unverified. |
| F-RISK-003: deletion, corruption or unavailable key | F-REQ-003. GR-002 | Agree share protection, key ownership and recovery. Lock the storage account and restrict delete rights. Do not hold data on `Microsoft.FileShares` without a tested separate copy. If you use customer-managed keys, revoking access makes the share unreachable over SMB and REST. Platform and data owner. | Restore and key recovery tests absent. Data loss remains. Risk owner and acceptance unverified. |
| F-RISK-004: cross-consumer impact or capacity exhaustion | F-REQ-004/005. GR-003 | Agree isolation, capacity monitoring and allocation. HDD throttling applies to the whole account, so separate consumers that must not affect each other. Platform and finance. | Load and incident tests absent. Shared contention remains. Acceptance unverified. |
| F-RISK-005: storage account key bypasses file permissions | F-REQ-002. GR-002 | Follow [Storage account keys](#storage-account-keys). Security and platform. | Test that a key mount fails where blocked. Evidence absent. Anyone who can change the settings or list keys remains a risk. Acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| F-REQ-001–006 | [Azure Files pattern](../../patterns/data/files-standard.md) in the [pattern catalogue](../../pattern-catalogue.md). Guidance. | One transaction-optimised SMB share in a dedicated Standard StorageV2 account. Supply Microsoft Entra Domain Services, private connectivity, client permissions and recovery arrangements. |

F-DEC-003 recommends Azure Backup for SMB. This example disables account key access and omits Azure Backup.
Prove an independent copy and an isolated restore before onboarding. If Azure Backup is required, choose another design.

## Well-Architected Framework and evidence

This is a platform assessment only, not certification. The
[WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
link was opened and checked 2026-12-08. F-SRC-002 supports managed shares and
conditional protocols, not the operational recommendations below. The service
guide items come from F-SRC-005.

| Pillar | Requirements and decisions | Service guide advice and this design | Trade-off and evidence gap |
| --- | --- | --- | --- |
| Reliability | F-REQ-003, F-DEC-003 | Adopted: zone or geo redundancy where supported, soft delete, snapshots and a recovery plan. | Failure scenarios, region, backup compatibility and restore evidence missing. Protection can increase cost. |
| Security | F-REQ-002, F-DEC-002/006 | Adopted: separate SMB and NFS accounts, identity-based SMB, network restrictions, account lock, TLS 1.2. Deviation: remove NTLMv2 where nothing needs the key. Not assessed: Microsoft Defender for Storage, which covers SMB and REST and can be costly for busy shares. | Access and encrypted paths need verification for each protocol. Added dependencies complicate operations. |
| Cost Optimization | F-REQ-004, F-DEC-004 | Adopted: choose billing model by use, set budgets and monitor. Consider one HDD share per account for billing visibility. Reservations not assessed. | Capacity, billing model, client usage and allocation unverified. Lower cost may limit performance. |
| Operational Excellence | F-REQ-005/006, F-DEC-005 | Adopted: infrastructure as code, diagnostic logs, metrics and alerts. The example configures file service logs. Operators still need to verify signals and alerts. | Mount diagnostics, alerts, escalation and tested changes missing. Shared operations add coordination. |
| Performance Efficiency | F-REQ-004, F-DEC-004 | Consider SMB Multichannel and metadata caching for SSD SMB, and `nconnect` for NFS. Place storage in the clients' region. | File sizes, concurrency, latency, throughput and load tests unknown. Performance choices can increase cost. |

Cost drivers include capacity, IOPS, throughput or transactions (by billing
model), snapshots, soft-deleted shares, backup, redundancy, private endpoints and
Defender for Storage. Estimate them with the
[billing guidance](https://learn.microsoft.com/en-us/azure/storage/files/understanding-billing).

### Protection and recovery

| Failure | SMB | NFS (classic) |
| --- | --- | --- |
| Deleted or corrupted file | Restore from a share snapshot or the Azure Backup snapshot tier. | Restore from a share snapshot or your separate copy. |
| Deleted share | Soft delete restores the share and its snapshots within the retention period. | Soft delete, as for SMB. |
| Deleted storage account | Lock the account. Recovery within 14 days has conditions, so do not rely on it. Keep a vaulted backup outside the account, within the vaulted tier limits below. | Lock the account. Keep your separate copy outside it. |
| Zone failure | ZRS keeps copies in three zones. LRS does not. | ZRS on SSD. LRS does not. |
| Region failure | HDD GRS or GZRS with failover. Writes not yet copied are lost. SSD needs a copy in another region. | A separate copy in another region. |

- Soft delete is set for the whole account and protects whole shares, not single
  files. Your organisation supplies the retention period (1 to 365 days).
- Deleting a share without soft delete also deletes its snapshots.
- A share keeps up to 200 snapshots. Monitor the count before it reaches the
  limit. If snapshot cleanup requires lifting a lock, obtain approval, limit
  the change window and verify the restored lock afterwards.
- The vaulted tier (vault-standard) restores a full share only, not single files.
  It supports shares up to 10 TB with up to 10 million files and folders. It is
  not available in some regions. Where it does not fit, keep a separate, tested
  copy.
- After a customer-managed unplanned failover, new backups are unsupported.
  Only cross-region restore from the vault is supported. Check eligibility
  before relying on it. The support matrix also excludes reprotection of the
  failed-over account in the secondary region after either type of customer-managed
  failover. Plan how to protect subsequent writes before cutover.
- If Azure File Sync is in use, include the Storage Sync Service in the
  failover plan. Failing over only the account can interrupt sync and cloud
  tiering. Verify both after the move.
- Your organisation supplies RPO and RTO.

Sources:
[data protection](https://learn.microsoft.com/en-us/azure/storage/files/files-data-protection-overview),
[snapshots](https://learn.microsoft.com/en-us/azure/storage/files/storage-snapshots-files),
[soft delete](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-prevent-file-share-deletion),
[disaster recovery](https://learn.microsoft.com/en-us/azure/storage/files/files-disaster-recovery)
and
[backup support](https://learn.microsoft.com/en-us/azure/backup/azure-file-share-support-matrix).

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Review client protocol, identity, access, network and protection inputs. Agree the contract. | Supply classification, client compatibility, usage and recovery needs. Test mount and permissions. | Intake and acceptance unverified. |
| Operations | Monitor share capacity, access, performance, cost and health. Coordinate incidents and restoration. | Own client configuration, application alerts and data validation. Enterprise teams support dependencies. | Confirm targets and rehearse escalation and restore using the [SMB runbook](../../runbooks/azure-files.md). |
| Change and transition | Assess protocol, client, permission, dependency and control compatibility. Plan migration, communication and rollback triggers. | Test mounts, file permissions and transfer. Approve cutover. | Migration plan absent. Destructive changes may not be reversible without verified recovery. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review or expiry. Recommend a notice and retirement process. | The risk owner accepts explicitly. The consumer plans migration. | No exception approval or schedule evidenced. |
| Offboarding | Revoke access and retire shares only after authorised retention or disposal and dependency review. | The data owner confirms export, retention, deletion and recovery obligations. | Procedure and evidence unverified. |

Logs are not collected until you create a diagnostic setting on the file service
([monitoring](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-monitoring)).
Send them to a monitored workspace. Include failed authentication and key-based
requests. Alert on key listing or regeneration, network rule changes, share
deletion, throttling and capacity. Log collection is best effort.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify share identities, share and file permissions and key custody. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify file access logs, restore evidence and retained file copies. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify SMB support, authorised changes and share drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| F-REQ-001–006 | [Azure Files module](../../../infra/terraform/modules/data/azure-files/README.md) for one classic share and a file private endpoint. | The [example root](../../../infra/terraform/examples/azure-files/README.md) pins AzureRM 4.81.0. Supply the endpoint subnet, private DNS zone, workspace, quota, retention and tags. | Engineering must verify protected state, access and recovery. Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md). |

The [Blob guardrails](../../../infra/policy-as-code/BlobStorage.md) match
`azurerm_storage_account` resources. They can check account settings on a
classic Files plan if included in the policy run. They cannot demonstrate
file share behaviour. The [Azure Policy definitions](../../../infra/policy-as-code/azure-policy/blob-storage/)
default to Audit. No assignment or Files deployment test is recorded.

| Requirement | Account check in Checkov and Open Policy Agent | Files checks still needed |
| --- | --- | --- |
| F-REQ-002, GR-001 | Public network access disabled | Confirm the `file` endpoint, DNS, ports, trusted service exceptions and denied network path. |
| F-REQ-002/003, GR-002 | HTTPS and minimum TLS version | Test SMB and NFS encryption independently, key restrictions, permission boundaries and backup. |
| F-REQ-004, GR-003 | Four account tags | Check the file endpoint separately. Confirm approved values and cost allocation per share. |

The Blob module disables Shared Key and creates a Blob endpoint. It does
not create a file share or a `file` endpoint. Confirm the backup tier's
key requirements before selecting an account.

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Architecture, threat model, security, protocol trade-offs, exceptions and operations accepted separately. | Architecture, security, engineering and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, tests for each protocol, guardrails, dependencies and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Separately authorise and verify actual configuration, assignments, mounts, access and recovery in the intended environment. | Environment owner and operators: unverified. Not a prerequisite for general architectural approval. |

## Validation checklist

- [ ] Agree sourced requirements, measurable criteria, contract and owners.
- [ ] Review architecture, boundaries, threat model and residual risk.
- [ ] Verify region, protocol, client, authentication, backup and feature compatibility with current primary sources.
- [ ] Verify patterns, implementation and all guardrail lifecycle evidence.
- [ ] Test a permitted and a denied SMB user on the same network. Verify both share and file permissions.
- [ ] For NFS, check the approved mount, root squash and denial from another network. Confirm the mount uses encryption.
- [ ] Restore a test file and a deleted classic share separately. Compare content, permissions and recovery time with agreed targets.
- [ ] Exercise onboarding, operations, change and offboarding.
- [ ] Record separate gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| F-OPEN-001 | F-REQ-001–006 | Confirm programme source, baseline, targets, service contract and accountable owners. | Programme and platform owners | Open. Evidence and review date unverified. |
| F-OPEN-002 | F-DEC-001–004, F-DEC-006 | Independently verify region, protocol and client, authentication, encrypted transport, backup and feature compatibility against current Microsoft Learn. Request evidence-verifier review. | Evidence verifier and platform | Open. No independent verification result. |
| F-OPEN-003 | F-RISK-001–005 | Complete threat model, share isolation, protocol and recovery tests, and residual-risk acceptance. | Security and data owners | Open. Evidence absent. |
| F-OPEN-004 | F-REQ-006 | Verify the SMB example against the standard and guardrails. Assess NFS separately. | Engineering and policy owners | Open. No Azure evidence. |
| F-OPEN-005 | F-REQ-005 | Agree runbooks, service expectations and operating responsibilities. | Operations and platform | Open. Operational acceptance pending. |
| F-OPEN-006 | F-REQ-003, F-DEC-003 | Choose and test a separate copy method for NFS. A file copy from a Linux client to separate storage is a candidate, not checked here. The [NFS migration guidance](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-migration-nfs) is a place to start, also not checked. | Data protection owner, unverified | Open. No method chosen. |

## Related artefacts and sources

See F-SRC-001–005, the
[storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md),
[ADR catalogue](../../standards/decisions/README.md) and
[data patterns](../../patterns/data/README.md). No consuming workload composition
has been identified.
