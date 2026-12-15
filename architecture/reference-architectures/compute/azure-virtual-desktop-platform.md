---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Virtual Desktop technology platform

This is a design guide for a shared virtual desktop platform on Azure Virtual
Desktop. Use it if your organisation needs to give users remote Windows desktops
or applications. The [pooled desktop pattern](../../patterns/compute/virtualdesktop-standard.md)
covers the control plane only. Hosts, user access and profile recovery still need live tests.
Begin at [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Pooled desktop control plane only. No live proof. |
| Version | 0.1 |
| Domain | Compute, with identity, networking, data, security and management dependencies |
| Owner | Compute platform owner recommended. Accountable owner unverified. |
| Last reviewed | 2026-12-08. The author checked repository context and Microsoft sources. This was not an independent evidence review. |

Source checks mean the same thing throughout this document. The author read the
cited Microsoft pages on 2026-12-08. AVD-SRC-005 was also recorded as an
evidence review for client end of support. Nothing here was tested in Azure.

## Start here

**Act on these first if you already run virtual desktops.**

- Azure Virtual Desktop (classic) was retired on 30 September 2026, and
  connections are documented as blocked (AVD-SRC-003). Treat any remaining
  classic estate as urgent remediation.
- Windows Server 2016 extended support ends in January 2027. The
  [lifecycle page](https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2016)
  shows 13 January 2027 06:59:59. Plan to finish before 12 January.
- Windows 10 support ended on 14 October 2025. Windows 10 session hosts in Azure
  Virtual Desktop are eligible for
  [Extended Security Updates (ESU)](https://learn.microsoft.com/en-us/azure/virtual-desktop/understanding-extended-security-updates)
  with no extra licence purchase. Entitlement is automatic for hosts that run
  supported Windows 10 version 22H2 images. A host does not receive updates until
  you enable the ESU policy with Intune or the registry.
- Old Remote Desktop clients are out of support. See
  [Applicability and boundaries](#applicability-and-boundaries).

Recommended: build no new Windows 10 or Windows Server 2016 session hosts. Give
every existing one a migration or ESU plan.

Then work through these steps in order. Each step needs the output of the steps
before it. The roles are generic, and your organisation names the people.

| Step | Do this | Role | Done when |
| --- | --- | --- | --- |
| 1 | Name owners for platform, identity, network, security, data, operations, cost and consumers. | Platform owner | Each role has a named person. |
| 2 | Confirm users, applications, licences, clients, region and demand. | Platform and licensing owners | Entitlement and a supported client are recorded for each user group. |
| 3 | Choose host pool type and delivery type (AVD-DEC-001). | Compute and consumer owners | The choice and its reason are recorded. |
| 4 | Choose how session hosts join a directory and where profiles live (AVD-DEC-006, AVD-DEC-007). | Identity and data owners | The combination is confirmed as supported for your users and cloud. |
| 5 | Design network paths, access and data controls (AVD-DEC-002). | Network and security owners | Each [network path](#network-paths) has a rule, or an approved exception. |
| 6 | Agree host updates, recovery, scaling and cost (AVD-DEC-003 to AVD-DEC-005). | Operations and FinOps owners | Targets, runbook owners and a scaling policy are recorded. |
| 7 | Build a pilot in an authorised non-production environment. | Engineering owner | The pilot's build method and inputs are recorded. |
| 8 | Run the [minimum acceptance tests](#minimum-acceptance-tests). | Operations, security and consumer owners | Each test has a dated result. |

Complete steps 1 to 6 before any pilot. For step 7, the engineering owner can review
the [pooled desktop example](../../../infra/terraform/examples/virtual-desktop/README.md)
against the [Virtual Desktop standard](../../standards/virtual-desktop.md).
Record how the team will supply session hosts, access and profile storage.
A pilot alone cannot satisfy a [promotion gate](#promotion-gates-and-acceptance).

## Business need and platform outcome

The [programme](../../../COVERAGE.md) and the authoring task request (AVD-SRC-001)
call for a reusable virtual desktop platform. It is not a design for one desktop
or application. The intended outcome is a governed service that delivers virtual
desktops and applications to eligible users. Business sponsor, existing estate,
agreed outcomes and target state are unverified.

[Azure Virtual Desktop](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview)
is a desktop and app virtualisation service that runs on Azure (AVD-SRC-003).
Responsibility is
[split](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience):

| Microsoft runs | You run |
| --- | --- |
| The web, broker and gateway services that list resources and connect users | Session hosts, images and applications |
| The databases that hold connection information | Virtual network connectivity |
| Resilience of those service components | Session host resilience, backup and recovery |
| | User identities and access to the service |

Terms used in this document:

- A **session host** is a virtual machine (VM) that runs users' desktops or apps.
- A [**host pool**](https://learn.microsoft.com/en-us/azure/virtual-desktop/terminology)
  is a collection of session hosts registered to the service.
- A **pooled** host pool shares its hosts. Several users can be on one host.
- A **personal** host pool assigns each host to one user.
- A **user profile** holds a user's settings and data in Windows.
- **FSLogix** keeps a user profile in a container file that attaches at sign-in.
- A **workspace** and an **application group** publish desktops and apps to users.

## Applicability and boundaries

Consider this platform where users need remote access to virtual desktops or
applications. You must also be able to meet its licensing, client, identity,
network, region and operations requirements. It is not a general replacement for
VM or container hosting.

Workload teams own application compatibility, desktop experience, data
classification and acceptance. Platform teams recommend the common access, host
and lifecycle contract. External identity, client devices, applications, profile
storage, networking and monitoring remain dependencies.

Assume enterprise owners can supply an authorised landing zone, identity, DNS,
approved connectivity and support. No baseline, migration scope or target
deployment is evidenced.

Before onboarding, validate eligibility, licensing, images, external access,
region, quota, host capacity, operating system support, dependencies and cost.
The [prerequisites](https://learn.microsoft.com/en-us/azure/virtual-desktop/prerequisites)
include these limits:

- Windows 10 and 11 Enterprise, including multi-session, need an eligible
  per-user licence. External commercial use needs per-user access pricing.
- Windows Server hosts need Remote Desktop Services licences. External
  commercial use is not supported on Windows Server.
- Session hosts cannot use Virtual Machine Scale Sets, Arm64 VMs, ephemeral OS
  disks or Ultra disks for the OS disk.
- 32-bit, N, KN and LTSC editions of Windows are not supported.
- Round-trip latency from the client network to the host pool's Azure region
  should be under 150 ms.

Check client software before onboarding (AVD-SRC-005). The
[Remote Desktop client for Windows (MSI)](https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows)
reached end of support on these dates:

- 27 March 2026 for public cloud environments.
- 28 September 2026 for Azure Government, Azure operated by 21Vianet and Azure
  Virtual Desktop (classic).

The Microsoft Store Remote Desktop app reached end of support in September 2025.
Recommended: require Windows App, exclude both old clients, and migrate any
remaining users.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Eligible teams request desktops or applications. End users connect with approved clients. Operators manage the platform through agreed Azure management interfaces. Client, interface and API versions, tenancy and eligibility are TBD. | Platform, identity and consumer owners. Agreement missing. |
| Variants and prerequisites | Assess pooled or personal hosts, and desktop or application delivery. Eligibility, supported images, licences, session limits, profiles and regional compatibility need verification. No variant is approved. | Compute, licence, identity and consumer owners. Support matrix missing. |
| Service expectations | Availability, support hours, onboarding time, session performance, recovery time and retention targets are TBD. No service level objective (SLO) is committed. | Service owner. Consumer agreement unverified. |
| Ownership | Platform recommends the host and access lifecycle. Consumers own applications, data and user acceptance. Enterprise owners supply identity, network and shared services. Agree guest patching, profile protection, client support and provider escalation explicitly. | Handoffs and provider responsibilities unverified. |

## Requirements and traceability

These are recommended design needs from the request and repository controls. They
are not approved enterprise targets. Guardrails apply by actual scope, not only
by register membership.

| Source ID | Source and what was checked |
| --- | --- |
| AVD-SRC-001 | [Programme](../../../COVERAGE.md), agreed 2026-12-08, and the authoring task request. The request is not a stored or versioned requirements record. |
| AVD-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), read 2026-12-08. |
| AVD-SRC-003 | [Azure Virtual Desktop overview](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview): virtual desktops and apps, classic retirement and blocked classic connections. |
| AVD-SRC-004 | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md), Recommended 2026-12-07. [Compute patterns](../../patterns/compute/README.md) and [landing zone network root](../../../infra/terraform/environments/reference-landing-zone/README.md), read 2026-12-08. |
| AVD-SRC-005 | [What's new in the Remote Desktop client for Windows](https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows): client end of support. |
| AVD-SRC-006 | Other Microsoft Learn pages, linked where each claim is made. Quotes are in the [facts file](../../../sources/claims/azure-virtual-desktop-platform.yaml). |

| Requirement | Need | Source | Acceptance (your input) | Response | Validation and owner |
| --- | --- | --- | --- | --- | --- |
| AVD-REQ-001 | A reusable access and onboarding contract | AVD-SRC-001, AVD-SRC-003 | Eligible users, clients and interfaces TBD | AVD-DEC-001, AVD-DEC-006. The [pooled pattern](../../patterns/compute/virtualdesktop-standard.md) leaves registration and access grants to separate owners. | Validate client, authorisation and onboarding. Compute and identity owners. |
| AVD-REQ-002 | Restricted access and paths, and protected data | AVD-SRC-002 | Approved flows, encryption and exceptions TBD | AVD-DEC-002, AVD-DEC-006, AVD-DEC-007. GR-001 and GR-002. Network pattern may contribute. | Test allowed and denied access, transport and data protection. Security and network owners. |
| AVD-REQ-003 | Recoverable operation | AVD-SRC-001 | Availability, recovery time objective (RTO), recovery point objective (RPO), profile and app recovery TBD | AVD-DEC-003, AVD-DEC-007. Test the [profile restore procedure](../../runbooks/virtual-desktop.md#restore-a-profile) with the storage owner. | Failure and restore exercises. Operations and consumer owners. |
| AVD-REQ-004 | Managed capacity, cost and allocation | AVD-SRC-001, AVD-SRC-002 | Performance, budget and approved tag values TBD | AVD-DEC-004. GR-003. Check the declared host inventory and session capacity after losing one host. | Load and capacity test, tag and cost reconciliation. Compute and FinOps owners. |
| AVD-REQ-005 | A defined image, host and consumer lifecycle | AVD-SRC-001 | Support and patch ownership TBD | AVD-DEC-005. [Host drain procedure](../../runbooks/virtual-desktop.md#drain-a-host). Image management remains external. | Patch, rollout, rollback and offboarding tests. Operations owner. |

| Record | Version, provenance and source of truth | Trace and action |
| --- | --- | --- |
| AVD-REQ-001–005 and AVD-DEC-001–007 | This design v0.1. Canonical requirements, decision authority and approval record unverified. | Platform owner to agree criteria and review consequential decisions. |
| ADR and patterns | AVD-SRC-004. Repository working-tree revision unrecorded. ADR-0001 is Recommended. | AVD-REQ-002 to AVD-REQ-005. Verify applicability, pattern version and dependencies. |
| Controls and evidence | AVD-SRC-002 and [control inventory](../../../infra/policy-as-code/README.md). Tested revision unrecorded. | AVD-REQ-002, AVD-REQ-004. Security and engineering to establish service-specific coverage and evidence. |

The [resource standard](../../standards/virtual-desktop.yaml) defines the service requirements.
Use the [requirement trace](../../../docs/architecture/connectivity-desktop-ai/requirements.md)
to find the candidate checks and procedures. Record the tested revision and Azure evidence separately.

## Platform architecture

### Topology and flows

This logical view shows who initiates each connection. It is a recommendation,
not a deployed system. Dashed lines are optional. Guidance, version 0.1, reviewed
2026-12-15, owner unassigned. Editable source:
[virtual-desktop-platform-logical.mmd](../../diagrams/virtual-desktop-platform-logical.mmd).
See the deployment view below. The logical source passed validation and was
rendered. Visual inspection remains open.

```mermaid
flowchart LR
  accTitle: Azure Virtual Desktop logical architecture
  accDescr: Azure Virtual Desktop uses host-initiated TCP 443 reverse connections. Optional UDP Shortpath is a separate client-to-host path.
  user["User with approved client"]
  entra["Microsoft Entra ID"]
  service["Azure Virtual Desktop service<br/>(web, broker and gateway)"]
  operator["Operator or deployment system"]
  subgraph yours["Your network and subscription"]
    hosts["Session hosts in a host pool"]
    egress["Explicit, filtered outbound path"]
    profiles["Profile storage"]
    apps["Application and data services"]
    dc["Domain controllers and DNS (if domain joined)"]
  end
  monitor["Monitoring"]
  user -->|signs in| entra
  user -->|"request feed / start session"| service
  service -->|"Return feed / gateway details"| user
  user -.->|"Optional UDP Shortpath"| hosts
  hosts -->|"Initiate TCP 443 reverse connection"| egress
  egress -->|"Maintain channel to AVD gateway"| service
  service -->|"Session flow over reverse channel"| hosts
  hosts -->|"read and write profiles"| profiles
  hosts -->|"access applications and data"| apps
  hosts -.->|"domain services if joined"| dc
  operator -->|configures| service
  operator -->|administers guest| hosts
  hosts -->|logs and metrics| monitor
  service -->|diagnostics| monitor
```

Recommended flows:

1. A user signs in with Microsoft Entra ID on an approved client and requests an
   assigned desktop or application. Confirm client and authentication paths,
   policy and any public service dependencies.
2. The broker assigns the user to an eligible session host. The client connects
   to an Azure Virtual Desktop gateway, and the session host initiates an
   outbound reverse connection to that gateway. No inbound port is needed on
   the session host for the baseline
   ([service architecture](https://learn.microsoft.com/azure/virtual-desktop/service-architecture-resilience)).
   Optional
   [DS Shortpath](https://learn.microsoft.com/azure/virtual-desktop/rdp-shortpath)
   can establish UDP after the TCP connection. TCP remains the fallback.
   Managed-network listener mode needs an explicitly allowed inbound UDP path,
   unlike the STUN-based mode. Select and test the transport and fallback without
   opening public RDP.
3. The host reaches profile storage, applications and data across separately
   controlled network and identity boundaries. Network reachability alone does
   not grant authorisation.
4. An operator or deployment system configures the service, hosts and
   assignments through the management plane. Guest administration is a separate
   access path. Validate supported methods and emergency access.
5. Hosts and the service send telemetry to monitoring. Profile and data
   protection uses separately owned services. Consumers validate application and
   user recovery.

Baseline and implemented topology are unknown.

### Deployment view

Show the Microsoft-managed service and customer-hosted session hosts separately. The baseline uses outbound reverse connectivity.

![Virtual Desktop reverse connectivity. Show the Microsoft-managed service and customer-hosted session hosts separately. The baseline uses outbound reverse connectivity.](../../diagrams/virtual-desktop-platform-deployment.drawio.svg)

Microsoft Entra sign-in and profile storage are shown in the logical view. Select and test optional UDP separately. TCP is the fallback. Do not open public RDP.

[Editable Draw.io source](../../diagrams/virtual-desktop-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Network paths

**Session hosts need an explicit outbound path.** For API versions released after
31 March 2026, new virtual networks
[default to private subnets](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access).
VMs in them need an explicit outbound method. Without one, services such as
Windows activation and Windows Update do not work. Tools that use older API
versions can still allow implicit outbound access.

Microsoft does not support deployments that block the
[required FQDNs and endpoints](https://learn.microsoft.com/en-us/azure/virtual-desktop/required-fqdn-endpoint).
An FQDN is a fully qualified domain name. Recommended, whichever tool you use:

- Make session host subnets private.
- Send outbound traffic through a firewall, or a NAT gateway with restrictive
  rules.
- Allow the required endpoints for your cloud. Do not intercept or proxy traffic
  to the Azure platform addresses listed on that page.
- Check each host with the Azure Virtual Desktop Agent URL Tool.

The network owner confirms each path below.

| Path | Recommended default | To confirm |
| --- | --- | --- |
| Client to service | Private Link where users reach your network, such as by VPN or ExpressRoute | Feed discovery, feed download and connection, below |
| Session host to service | Private endpoint for the host pool connection | Required endpoints stay allowed |
| Session host to internet and Microsoft services | Explicit, filtered outbound path | Required endpoints, plus Microsoft Entra ID and Microsoft 365 endpoints if used |
| Session host to domain controllers and DNS | Only if domain joined | Routes, ports and name resolution |
| Session host to profile storage | Private endpoint where the storage service supports it | Same region, DNS and identity-based access |
| Direct UDP transport (DS Shortpath) | Your input | Whether it is used, and over which route |
| Operator to session host | No public IP address and no inbound port 3389 from the internet | A controlled path, such as the [Bastion design](../networking/azure-bastion-platform.md) |
| Telemetry to monitoring | Your input | Destinations and routes |

[Private Link](https://learn.microsoft.com/en-us/azure/virtual-desktop/private-link-overview)
supports Azure Virtual Desktop. GR-001 makes private endpoints the default where
a service supports them. Recommended: use them, and test private DNS from the
intended clients and hosts. Where public access stays, record the reason,
compensating controls, approver and review date.

| Connection | Private endpoint sub-resource | How many |
| --- | --- | --- |
| Initial feed discovery (finds the user's workspaces) | `global`, on a workspace | One for the whole Azure Virtual Desktop deployment |
| Feed download (connection details) | `feed`, on a workspace | One per workspace |
| Remote session, client and host | `connection`, on a host pool | One per host pool |

Know these limits before you design:

- The workspace used for initial feed discovery is always reachable from public
  routes. A private-only setting on it is ignored.
- Create a separate, empty workspace for initial feed discovery. **Deleting it
  stops feed discovery for everyone.**
- If you restrict ports, allow the full TCP range 1 to 65535 to the host pool
  `connection` endpoint.
- UDP over Private Link is blocked unless you opt in on the host pool. Opting in
  requires turning off the public network Shortpath options.
- Enable Private Link on each subscription first. Restart each host, or its agent
  loader service, after changing a host pool's network configuration.

Private endpoints do not make the whole service private. Microsoft is also
renaming the Remote Desktop Protocol (RDP) streaming stack to Direct Stream (DS).

### Components, standards and interfaces

| Building block | Role and requirements | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Virtual Desktop service and host pools | Brokered desktop and app delivery. AVD-REQ-001, AVD-REQ-003. | The candidate uses a pooled host pool with breadth-first placement and a desktop application group. | Platform owner. Personal desktops and RemoteApp need separate designs. |
| Session hosts and images | Guest capacity and lifecycle. AVD-REQ-001, AVD-REQ-004, AVD-REQ-005. | VM, OS image, licence, patch and access choices. Validate compatibility. | Compute and consumer. Operating split unagreed. |
| Identity and client | Authentication, assignment and user access. AVD-REQ-001, AVD-REQ-002. | Microsoft Entra ID, directory join, Conditional Access and approved client. Policy TBD. | Identity and endpoint owners. Integration unverified. |
| Profiles, application and data | Consumer dependencies. AVD-REQ-002, AVD-REQ-003. | Storage, recovery, identity and network paths. Profile solution not selected (AVD-DEC-007). | Data and consumer owners. Compatibility and backup unverified. |
| Telemetry and governance | Operations and cost. AVD-REQ-003 to AVD-REQ-005. | Alerting, access audit, tags and policy scopes supplied externally. | Operations and governance. Evidence missing. |

### Enterprise integration

| Area | Interface and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise supplies scope and shared services. Platform checks region, host capacity and quota. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates networks and peerings. Desktop integration remains open. |
| Identity | Identity owner supplies the user and operator lifecycle. Consumer identifies eligible users and approvals. | [Identity design](../security/platform-identity-access.md). Assignments and client compatibility unverified. |
| Networking | Network owner supplies DNS, routes, outbound access and segmentation. Consumer identifies application paths. | [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended. Actual flows unverified. |
| Governance | Governance owner agrees tag catalogue, policy scopes and exceptions. Engineering implements controls. | GR-001 to GR-003. Live assignments unknown. |
| Monitoring and recovery | Operations routes host, session and service incidents. Storage and consumer owners define restore and validate user experience. | Rehearse the [desktop runbook](../../runbooks/virtual-desktop.md) and confirm ownership. |

## Technical design and decisions

All decisions are recommendations. Decision-maker authority and acceptance are
unverified. Product limits and supported variants can change, so check them again
before you build.

| Decision ID | Requirements | Recommendation, reason and trade-off | Status and owner |
| --- | --- | --- | --- |
| AVD-DEC-001 | AVD-REQ-001, AVD-REQ-005 | Offer a governed desktop and app service with a tested catalogue. A narrow catalogue simplifies support but limits choice. | Recommended. Compute owner. |
| AVD-DEC-002 | AVD-REQ-002 | Separate user, operator and guest privileges. Require multifactor authentication. Document every path and apply GR-001 and GR-002. Use private endpoints by default. | Recommended. Identity, security and network owners. |
| AVD-DEC-003 | AVD-REQ-003 | Agree host replacement, profile and data protection, and restore responsibilities. Spare capacity and resilient dependencies cost more and do not alone prove user recovery. | Recommended. Operations and consumer owners. |
| AVD-DEC-004 | AVD-REQ-004 | Size from measured concurrency and workload demand. State a scaling and deallocation policy. Tag supported resources under GR-003 and attribute other charges separately. | Recommended. Compute and FinOps owners. |
| AVD-DEC-005 | AVD-REQ-005 | Version images and changes. Define patch windows, validation, rollback and user communications. Maintenance can interrupt sessions. | Recommended. Compute and operations owners. |
| AVD-DEC-006 | AVD-REQ-001, AVD-REQ-002 | Choose the session host join type before building. Prefer Microsoft Entra join where applications and profiles allow it, to remove domain controller dependencies. | Recommended. Identity owner. |
| AVD-DEC-007 | AVD-REQ-002, AVD-REQ-003 | For pooled hosts, keep profiles in FSLogix containers on shared storage. Start the assessment with Azure Files. | Recommended. Data and identity owners. |

**Deployment scope cannot be changed after creation.** The
[deployment scope](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience)
sets where host pool metadata is stored, as Geographical or Regional. You cannot
mix the two across a host pool, workspace and application group. The portal is
[changing its default](https://learn.microsoft.com/en-us/azure/virtual-desktop/whats-new)
to Regional in regions that support both, expected for all customers by the end
of January 2027. The architecture page still calls Geographical the default.
Choose the scope explicitly, as your organisation's data location input.

The [pinned module](../../../infra/terraform/modules/compute/virtual-desktop/README.md) exposes no metadata deployment-scope selector.
Before creation, desktop and data owners must confirm the effective scope for the pool, workspace and application group.
Stop if the chosen scope cannot be established through a supported creation method. No deployed scope has been inspected.

### Alternatives and variants

| Host pool type | Pick it when | What you accept |
| --- | --- | --- |
| Pooled | Users can share hosts and do not need their own machine. Aimed at lower cost. | Users can land on a different host each time, so profiles need shared storage. Update by redeploying from images. |
| Personal | A user needs a dedicated desktop, for performance, data separation or state kept on the machine. | One user per host. Each desktop holds state that you must patch, back up and restore. |

| Delivery type | Pick it when | What you accept |
| --- | --- | --- |
| Full desktop | Users need a whole Windows environment. | A wider set of tools to support and control. |
| RemoteApp (individual apps) | Users need only specific applications. | Different client and application testing. Watermarking is not applied. |

Neither choice is approved. Do not assume equivalent experience or access
controls. Where a virtual desktop service is unnecessary, consider the
[VM platform](azure-virtual-machine-platform.md) or a physical endpoint
(AVD-REQ-001, AVD-REQ-004, AVD-REQ-005). Those have different access, user
experience and operating responsibilities.

### Session host join type

Microsoft Entra ID always authenticates users to the service. Users need accounts
in Microsoft Entra ID, and personal Microsoft accounts are not supported. See
[prerequisites](https://learn.microsoft.com/en-us/azure/virtual-desktop/prerequisites)
for the supported combinations.

| Join type | Identity and network | Profile storage and recovery |
| --- | --- | --- |
| [Microsoft Entra join](https://learn.microsoft.com/en-us/azure/virtual-desktop/azure-ad-joined-session-hosts) | No line of sight to a domain controller is needed. | FSLogix on Azure Files uses Microsoft Entra Kerberos. Recovery depends on Microsoft Entra ID. |
| Active Directory Domain Services (AD DS) | Hosts must reach domain controllers and DNS. Users must be synchronised to Microsoft Entra ID. | Profile storage is joined to the domain. Recovery also needs domain controllers. |
| Microsoft Entra Domain Services | Hosts must reach the managed domain. These hosts cannot be managed with Intune. | Recovery also needs the managed domain. |

Microsoft's pages differ on FSLogix with Microsoft Entra joined hosts. The
prerequisites page says user accounts must be hybrid identities, held in both AD
DS and Microsoft Entra ID. The
[FSLogix guidance](https://learn.microsoft.com/en-us/fslogix/how-to-configure-profile-container-entra-id-hybrid)
says cloud-only and external identities work with Azure Files, in the Azure cloud
only. Confirm your case before you commit (AVD-OPEN-006).

### Profile storage

Personal hosts can keep the profile on the OS disk, so the VM must be protected.
Pooled hosts should use FSLogix on shared storage, in the same region as the
hosts. Compare the
[storage options](https://learn.microsoft.com/en-us/azure/virtual-desktop/store-fslogix-profile).

| Option | Pick it when | Backup to plan |
| --- | --- | --- |
| Azure Files ([design](../data/azure-files-platform.md)) | General use. Microsoft recommends it for most customers. | Azure Backup snapshot integration |
| Azure NetApp Files ([design](../data/azure-netapp-files-platform.md)) | General purpose to enterprise scale. Check region availability and minimum capacity. | Snapshots and Azure NetApp Files backup |
| Storage Spaces Direct | You accept running the file servers yourself. | Azure Backup snapshot integration |

The data owner needs user count, profile size, sign-in peaks, region and identity
type to size and choose. The April 2026 Windows Server update changes the default
Kerberos encryption from RC4 to AES-SHA1. Profile shares not upgraded to
AES-SHA1 might have access problems.

### Host lifecycle and failure

[Drain mode](https://learn.microsoft.com/en-us/azure/virtual-desktop/drain-mode)
stops new sessions on a host. Use it before maintenance, then wait for sessions
to end or sign users out after notice.

| Topic | Pooled hosts | Personal hosts |
| --- | --- | --- |
| Update method to verify | Redeploy from a new image, by hand or with session host update | Windows Update, Configuration Manager or another distribution tool |
| If a host fails (verify by test) | Its sessions end. Users reconnect to another host if capacity exists. | That user has no desktop until the host is repaired or restored. |
| Protect | Image, profiles and application packages | The VM and its disks, plus any external profile or data |
| Recovery options to assess | Rebuild hosts from the image | Azure Backup. Azure Site Recovery for another region. |
| Who restores (your input) | Operations rebuilds hosts. Data owner restores profiles. | Operations restores the VM. User confirms the result. |

[Session host update](https://learn.microsoft.com/en-us/azure/virtual-desktop/session-host-update)
has conditions you must check first:

- It needs a host pool with a session host configuration. Confirm it supports
  your host pool type.
- It is available only in the global Azure cloud.
- It signs out remaining users after a notice period, and **deletes the original
  VMs**. Manual changes on those hosts are lost.
- Disable autoscale until the update finishes.
- It cannot change the directory the hosts are joined to.

For regional disaster recovery, see Microsoft's
[multiregion guidance](https://learn.microsoft.com/en-us/azure/architecture/example-scenario/azure-virtual-desktop/azure-virtual-desktop-multi-region-bcdr).

### Cost drivers and scaling

| Driver | Behaviour |
| --- | --- |
| Session host compute | Varies with running hours and size. A [deallocated VM](https://learn.microsoft.com/en-us/cloud-computing/finops/best-practices/compute) has no compute charge. A VM shut down only from inside Windows still does. |
| OS and data disks | Continue while hosts are deallocated. |
| Profile storage | Depends on service, tier and billing model. Premium Azure Files bills provisioned size. |
| Outbound path and private endpoints | Depends on the method chosen. Verify pricing. |
| Log ingestion and retention | Varies with log volume and retention. |
| Licences | Depends on user entitlement. External commercial use needs per-user access pricing. |

Powering hosts to match demand is the main compute cost control. State one of
these policies:

- [Autoscale](https://learn.microsoft.com/en-us/azure/virtual-desktop/autoscale-scenarios)
  turns hosts on and off by schedule and demand. Dynamic autoscaling, which can
  also create and delete hosts, is in preview. It works only with pooled host
  pools that have a session host configuration, and only in the global Azure
  cloud.
- [Start VM on Connect](https://learn.microsoft.com/en-us/azure/virtual-desktop/start-virtual-machine-connect)
  starts a host when a user connects. The user waits longer.

The FinOps owner approves the schedule, minimum capacity and deallocation rule.

## Security and threat model

Assets include user sessions, host images and credentials, profiles, data,
assignments and management state. Trust boundaries and flows are above. No threat
model or risk acceptance was identified. The security owner must do a review.

Recommended defaults, with policy values set by your organisation:

1. Require
   [multifactor authentication with Conditional Access](https://learn.microsoft.com/en-us/azure/virtual-desktop/set-up-mfa)
   for users and operators. It needs Microsoft Entra ID P1 or P2. With single
   sign-on, cover both the Azure Virtual Desktop and Windows Cloud Login apps.
   Disable legacy per-user multifactor authentication for Microsoft Entra joined
   hosts. A profile share that uses Microsoft Entra Kerberos needs multifactor
   authentication disabled for its storage account app.
2. Give session hosts no public IP address and open no inbound port 3389 from the
   internet.
3. Encrypt new session hosts with encryption at host.
4. Keep [device redirection](https://learn.microsoft.com/en-us/azure/virtual-desktop/security-recommendations)
   off unless a recorded need exists.
5. Send diagnostic and sign-in logs to monitoring, and assign someone to review
   them.

**Warning: do not use Azure Disk Encryption.** It
[retires on 15 September 2028](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview).
Encryption at host cannot be enabled on a VM that ever had Azure Disk
Encryption. Microsoft recommends
[replacing those session hosts](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-migrate)
with new ones.

New host pools have clipboard, drive, opaque low-level USB and printer
redirection
[disabled by default](https://learn.microsoft.com/en-us/azure/virtual-desktop/whats-new).
Check older host pools. Also assess
[screen capture protection](https://learn.microsoft.com/en-us/azure/virtual-desktop/screen-capture-protection)
and [watermarking](https://learn.microsoft.com/en-us/azure/virtual-desktop/watermarking).
Neither stops a photograph of a screen. With watermarking on, only clients that
support it can connect.

| Threat | Requirements and controls | Recommended mitigation and owner | Tests and residual risk |
| --- | --- | --- | --- |
| AVD-TH-001: unauthorised user or operator | AVD-REQ-001, AVD-REQ-002. GR-002. | Multifactor authentication and separate least-privilege assignments. Identity and security owners. | Negative access and session tests missing. Credential compromise remains, acceptance unverified. |
| AVD-TH-002: exposed host or lateral movement | AVD-REQ-002. GR-001. | No public IP address or inbound RDP. Restrict host, service, application and admin flows. Network owner. | DNS, reachability and denial tests missing. Compromised host risk not accepted. |
| AVD-TH-003: compromised image or unpatched guest | AVD-REQ-001, AVD-REQ-005. Control gap. | Verify image provenance and assign patching and host replacement. Compute owner. | Image and patch tests missing. Residual risk owner and acceptance unknown. |
| AVD-TH-004: profile loss or disclosure | AVD-REQ-002, AVD-REQ-003. GR-002. | Protect storage, transport and restore access. Encrypt host disks. Data and security owners. | Encryption and restore evidence missing. Key or storage failure risk not accepted. |
| AVD-TH-005: data leaves through the session | AVD-REQ-002. Control gap. | Restrict redirection, set client device policy and assess screen capture protection. Security owner. | Test each allowed and denied redirection from managed and unmanaged devices. Residual risk not accepted. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| AVD-REQ-001 to AVD-REQ-005 | [Pooled desktop control plane](../../patterns/compute/virtualdesktop-standard.md), offline guidance in [Compute patterns](../../patterns/compute/README.md). | The example creates the pool, workspace, desktop group and association. It leaves hosts, identity, private connectivity and profiles to their owners. |
| AVD-REQ-002 | The [VNet pattern](../../patterns/networking/virtual-network.md) has a [limited network test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md). | Possible network dependency only. It does not establish host isolation, routes or service connectivity. |
| AVD-REQ-003 | [Desktop operations and recovery](../../runbooks/virtual-desktop.md) covers drain and isolated profile restoration. | Confirm the host rebuild and application recovery design. Measure recovery against agreed targets. |

## Well-Architected Framework and evidence

This is a platform view, not a certification. It uses the
[Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | AVD-REQ-003. AVD-DEC-003. | Host capacity, profile storage and identity can fail independently. Recovery targets and exercises missing. |
| Security | AVD-REQ-002. AVD-DEC-002. | Tight access and segmentation add operational dependencies. Client, host and management controls need threat review. |
| Cost Optimization | AVD-REQ-004. AVD-DEC-004. | Spare capacity and licence choices affect cost. Utilisation, entitlement and allocation evidence missing. |
| Operational Excellence | AVD-REQ-005. AVD-DEC-005. | Image updates and host maintenance need agreed windows, monitoring and rollback. Rehearse host drain and rollback before maintenance. |
| Performance Efficiency | AVD-REQ-001, AVD-REQ-004. AVD-DEC-001, AVD-DEC-004. | Concurrency, region, client connectivity and app demand affect experience. Representative tests and capacity limits missing. |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Check identity, region, deployment scope, quotas, licence, image, client, outbound access and redirection settings. Assign access. | Supply users, application, profile, classification and demand. Verify entitlement. | Agreement, compatibility matrix and acceptance missing. |
| Operations | Monitor capacity, session and host health. Coordinate incidents and guest maintenance. Manage access and cost. | Application and profile owners validate their services. Identity and network owners handle dependencies. | Test alert delivery and escalation. Confirm the patch process and exercise the recovery steps. |
| Change and transition | Assess client, image, OS, profile, licence and interface compatibility. Stage, communicate and monitor rollout. Define rollback triggers. | Test application and user experience. Approve migration and recovery scope. | Classic estate unknown. Any remaining classic estate needs urgent remediation, and its migration plan is missing. Rollback after irreversible data changes may require restore, so verify first. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver, review or expiry date and notices. | Risk owner accepts any exception and plans migration. | No exception, schedule or approval evidenced. |
| Offboarding | Remove assignments and retire hosts after authorisation. Arrange retention and disposal. | Confirm data ownership, export, retention and closure. | Use the [lab cleanup steps](../../runbooks/virtual-desktop.md#rollback) only for test resources. Record the production retirement plan separately. |

For monitoring,
[enable diagnostics](https://learn.microsoft.com/en-us/azure/virtual-desktop/diagnostics-log-analytics)
on each host pool, application group and workspace. Connections that never reach
the service do not appear in those logs. Collect session host data separately
with Azure Monitor Agent.

## Deployment and guardrails

The [desktop module](../../../infra/terraform/modules/compute/virtual-desktop/README.md)
disables public access on its workspace and host pool. Confirm the separate shared discovery
workspace and its GR-001 exception before connecting users. The network owner supplies the
feed and connection endpoints. The [registry endpoint component](../../../infra/terraform/modules/networking/private-endpoint/README.md)
supports Container Registry only.

Keep cross-domain composition in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
The isolated example uses Terraform `>= 1.11, < 2.0` and AzureRM 4.81.0.
Agree ownership of the protected backend and verify the state key before an authorised test.
Confirm the immutable metadata-scope decision and provider limitation above before creating desktop control-plane objects.

| Requirements | Pattern, component and entrypoint | Inputs and evidence |
| --- | --- | --- |
| AVD-REQ-001 to AVD-REQ-005 | [Desktop example](../../../infra/terraform/examples/virtual-desktop/README.md) and [mock plans](../../../infra/terraform/modules/compute/virtual-desktop/tests/baseline.tftest.hcl) | Supply host subnet and VM IDs, session limit and required demand. The declared capacity needs a live load test. Check image, licence, assignment and registration separately. |
| AVD-REQ-002 | The VNet example covers network resources only. Desktop connectivity needs separate integration. | Network owner to validate service paths. A module does not establish connectivity or enforcement. |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy | Coverage and action |
| --- | --- | --- | --- | --- |
| AVD-REQ-002, GR-001 network boundaries | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_001_vnet_subnets.py) for VNet only. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_001.rego) and [test](../../../infra/policy-as-code/opa/vnet/GR_001_test.rego), VNet only. | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-001-vnet-subnets.json). Assignment unverified. | Partial. Checks subnet security group association and disabled default outbound access. Misses rules, routes, flows, reachability, `azurerm` subnets, `azapi_resource_action` and Virtual Desktop resources. Checkov can pass a plan with one unknown inline subnet, but OPA fails it ([coverage register](../../standards/all-resources/coverage.yaml)). |
| AVD-REQ-002, GR-002 encryption, TLS, identity | No Virtual Desktop-specific check identified. | No Virtual Desktop-specific policy or test identified. | No Virtual Desktop-specific definition or assignment identified. | Verify hosts, profiles and every transport path. Security and policy owners. |
| AVD-REQ-004, GR-003 tags | [VNet check](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) for VNet only. | [VNet policy](../../../infra/policy-as-code/opa/vnet/GR_003.rego) and [test](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego), VNet only. | [VNet definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json). Assignment unverified. | Partial dependency coverage. Not Virtual Desktop resources or tag value quality. Policy owner to verify. |

Use the [offline results](../../../docs/architecture/connectivity-desktop-ai/validation.md)
to check the scope of the module tests. Verify policy assignments, login, host failure
and profile recovery in an authorised pilot. Record commands, results, revisions and dates.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/virtual-desktop.md), [profile](../../patterns/compute/virtualdesktop-standard.md) and [runbook](../../runbooks/virtual-desktop.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | AVD-STD-003, AVD-STD-004 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | AVD-STD-003 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | AVD-STD-005 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | AVD-STD-008 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | AVD-STD-007 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | AVD-STD-009, AVD-STD-010 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | AVD-STD-005, AVD-STD-007 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | AVD-STD-010, AVD-STD-011 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | AVD-STD-001, AVD-STD-002, AVD-STD-008 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and acceptance

These gates are recommended only. The repository owner must agree decision rights
and evidence.

| Gate | Required evidence and accountable reviewers |
| --- | --- |
| Design review | Platform owner reviews scope, requirements, contract, sources and open items. Acceptance missing. |
| Architecture approval | Architecture, security, engineering and operations separately review design, threat model, exceptions and handoffs. All approvals missing. |
| Deployable | Engineering, security and operations verify implementation, prerequisites, controls, tests and runbooks. Evidence missing. |
| Environment verification | Separately authorised operators verify region, licence, client, paths, policy assignment and recovery in the intended environment. No Azure operation authorised or performed. |

Architecture approval is not deployability, deployment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, acceptance criteria, traceability and service contract.
- [ ] Verify sources, region, licences, service capabilities and limits.
- [ ] Remediate any remaining classic estate urgently.
- [ ] Review threat model, integration flows, guardrails and all pillar
      trade-offs.
- [ ] Verify patterns, entrypoints, controls, test revision and live assignments
      separately.
- [ ] Agree operations, recovery, consumer lifecycle and separate promotion
      approvals.
- [ ] Pass the minimum acceptance tests.

### Minimum acceptance tests

A deployment works only if all of these pass. Add your own targets for time and
performance.

1. Sign in as an authorised user from an approved client. The assigned desktop or
   app opens, after multifactor authentication where policy requires it.
2. Try an unassigned user and a blocked client. Both are refused.
3. Check each session host registers and passes the Agent URL Tool.
4. Resolve and connect from clients and hosts over the intended routes. Denied
   routes fail.
5. Sign out and sign in again, on another host if pooled. The profile persists as
   intended.
6. Try each redirection. Only approved ones work.
7. Find the test connection and an admin change in monitoring.
8. Drain and replace a host. Users keep working as agreed.
9. Restore a profile, or a personal desktop, and have the user confirm it.

## Open items

| Item | Related requirements | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| AVD-OPEN-001 | AVD-REQ-001, AVD-REQ-004 | Confirm consumers, region, licences, supported clients and demand. Obtain entitlement evidence. | Platform and licensing owner | Open |
| AVD-OPEN-002 | AVD-REQ-002 | Verify identity, connectivity, guest admin and service limitations. Complete threat model and exceptions. | Security and network owner | Open |
| AVD-OPEN-003 | AVD-REQ-003, AVD-REQ-005 | Agree profile protection, recovery targets, patching, rollback and urgent remediation of any classic estate. Exercise them. | Operations and consumer owner | Open |
| AVD-OPEN-004 | AVD-REQ-001 to AVD-REQ-005 | Review the pooled pattern. Verify controls, tested revision and policy scope and obtain separate approvals. | Engineering, policy and repository owner | Open |
| AVD-OPEN-005 | AVD-REQ-001 to AVD-REQ-005 | Get an independent evidence review of product claims and pillar evidence. | Evidence verifier and repository owner | Open |
| AVD-OPEN-006 | AVD-REQ-001, AVD-REQ-002 | Resolve the conflicting Microsoft guidance on FSLogix identity types with Microsoft Entra joined hosts. | Identity owner and evidence verifier | Open |

## Related artefacts and sources

- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
  and [VM platform design](azure-virtual-machine-platform.md).
- [Azure Monitor design](../management/azure-monitor-platform.md) and
  [Azure Backup design](../management/azure-backup-platform.md).
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) Recommended.
- Guardrails [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- [Microsoft Azure Virtual Desktop overview](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview).
- AVD-SRC-005: [What's new in the Remote Desktop client for Windows](https://learn.microsoft.com/en-us/previous-versions/remote-desktop-client/whats-new-windows).
- [Desktop runbook](../../runbooks/virtual-desktop.md) and
  [test handover](../../../docs/architecture/connectivity-desktop-ai/claude-handover.md#virtual-desktop).
  Service adoption guidance, deployment evidence and workload composition remain open.
