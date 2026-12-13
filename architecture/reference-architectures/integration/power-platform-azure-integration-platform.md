---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Power Platform integration with Azure reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Guidance, not deployable, 0.1 |
| Domain | Integration. Depends on identity, networking, data, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This is a design for letting Power Platform apps and flows call Azure and private
resources. Use it if several teams need a shared, reusable way to do that. It is
a starting point, not an approved or deployed design.

You need to decide:

- how to separate environments (PP-D1)
- which connectors to allow (PP-D2)
- whether private network paths are needed (PP-D3)
- what recovery you need (PP-D7)
- what licences and request capacity you need (PP-D8).

Next:

1. Act on the dates in [Read before designing](#read-before-designing).
2. Agree the inputs in the [platform service contract](#platform-service-contract).
3. Work through the [decisions](#technical-design-and-decisions).

The business case, baseline, target estate, funding and approval evidence have
not been supplied.

## Applicability and boundaries

Use this design where Power Platform solutions need Azure services or private
resources. It covers mainly outbound calls. For inbound calls from Azure or
external systems into flows or Dataverse, it gives only the minimum rules in
PP-D13 and PP-T8. It does not cover their detailed design.

It does not cover app or flow design, Dataverse data models, licence selection
or migration. Use the
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
to assess other integration options. It assumes shared enterprise identity,
connectivity, DNS, governance and monitoring services can be provided. Their
owners and readiness are unverified.

An environment
[belongs to a Microsoft Entra tenant](https://learn.microsoft.com/power-platform/admin/environments-overview).
Only that tenant's users can reach its resources, and it is bound to a
geographic location. This is not a complete identity boundary. Guests, and
connections that sign in to other tenants, need their own controls (PP-D14).

As a design assumption to verify, treat Azure role-based access control (RBAC),
Azure Policy and Azure tags as not governing apps, flows or environments. Plan
Azure controls only for the Azure-side resources: virtual networks, delegated
subnets, the enterprise policy and the services being called.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Makers (people who build apps and flows) and solution teams use environments, connectors and Dataverse plug-ins. Eligible connectors are TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Inputs: tenant, geography, Azure regions, licensing, data classification, connector list and recovery needs. | Adopting organisation. Agreement unverified. |
| Expectations | Availability, support hours, capacity, recovery point objective (RPO, tolerable data loss), recovery time objective (RTO, tolerable downtime), retention and cost targets are inputs. | Service and business owners to agree. No service level objective (SLO) evidence. |
| Responsibilities | Platform administrator: environments and connector policies. Azure platform team: networks and DNS. Service owners: target APIs and data. Makers: apps and connections. | Responsibility agreement unverified. |

### Terms

| Term | Meaning here |
| --- | --- |
| Environment | The container for apps, flows, connections and data. |
| Default environment | The shared environment where every new Power Apps user becomes a maker. |
| Managed environment | An environment with the [Managed Environments premium capabilities](https://learn.microsoft.com/power-platform/admin/managed-environment-overview) turned on. It changes licensing. |
| Dataverse | The Power Platform data store. |
| Dataverse solution | The package that holds apps and flows in Dataverse and moves them between environments. |
| Connector, connection | A connector is the interface to a service. A connection is the saved credential it uses. |
| Connection reference | The item in a solution that points to a connection. |
| Data policy | A rule that groups connectors as Business, Non-Business or Blocked. |
| Subnet delegation | Reserving a subnet for one Azure service, here Power Platform. |
| Enterprise policy | An Azure resource that connects environments to delegated subnets, or to a customer-managed key. |
| Linked environment | An environment joined to a network enterprise policy. |
| Administration mode | A setting that [lets only System Administrators and System Customizers sign in](https://learn.microsoft.com/power-platform/admin/admin-mode). |
| Seeded licence | Power Platform use rights that come with another product licence. |

## Read before designing

**Dated changes.** This document was written on 2026-12-08. Check existing
estates now.

| Date | What happens | Action |
| --- | --- | --- |
| 15 November 2026 (passed) | New unmanaged developer environments [cannot be created](https://learn.microsoft.com/power-platform/admin/environments-overview). | Plan on managed developer environments only. |
| 15 December 2026 | Existing unmanaged developer environments [are suspended](https://learn.microsoft.com/power-platform/admin/environments-overview). | Find them now. For each, [enable Managed Environments or export its solutions and import them elsewhere](https://learn.microsoft.com/power-platform/developer/plan). The Developer Plan does not include Managed Environments use rights. |
| 15 January 2027 | Those environments [are deleted](https://learn.microsoft.com/power-platform/admin/automatic-environment-cleanup). | Confirm every solution you need has been moved. |
| February 2027 | Users without a suitable licence [are blocked from opening apps in a managed environment](https://learn.microsoft.com/power-platform/admin/managed-environment-licensing), after the final notification. | Review licence assignment before enabling managed environments, and for those already enabled. |
| 15 September 2027 | Dataverse for Teams environments not upgraded to Dataverse [are suspended](https://learn.microsoft.com/power-platform/admin/environments-overview). | Upgrade or move them. |
| 30 October 2027 | Those environments [are decommissioned](https://learn.microsoft.com/power-platform/admin/environments-overview). | Confirm nothing is left in them. |

**Risks that are hard to undo:**

- **Delegation causes an outage window.** Enabling or disabling subnet
  delegation can cause
  [up to 30 minutes of unavailability or instability](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure).
- **Fix addressing and DNS first.** While delegation is in use,
  [changing the subnet range breaks the configuration and the environment stops working](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).
  A changed virtual network DNS address is not picked up, and the environment
  might stop working. Microsoft's pages differ on how to change the range
  (disable delegation, or contact Microsoft Support). Confirm first.
- **Backups are short and conditional.** Backups are kept
  [seven days by default](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
  They cover only apps and flows that are in a Dataverse solution. They cannot be
  restored straight to a production environment. A restore overwrites the target
  environment, and a failed restore disables it. See [Recovery](#recovery).
- **No second-region copy by default.** In the public cloud,
  [no copy is kept in a second region unless self-service disaster recovery is turned on](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
- **Environment deletion has a short recovery window.** A deleted environment
  can be recovered
  [within seven days of deletion](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
  Production environments that have Dynamics 365 applications are available for
  up to 28 days. Escalate an unwanted deletion at once, and treat it as permanent
  after the window. Expect to check and re-enable solution cloud flows after
  recovery (unverified).

## Requirements and traceability

PP-REQ-001 to PP-REQ-006 are **design requirements**. They come from the
capability listed in the
[resource coverage register](../../resource-coverage.yaml) and repository
guidance, and the owner has not agreed them. No workload acceptance criteria are
supplied.

| ID | Requirement | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| PP-REQ-001 | Separate environments by lifecycle and purpose. | PP-D1, PP-D12. PP-RISK-004. | Environment strategy unverified. Platform administrator. |
| PP-REQ-002 | Control which connectors can move data, and who uses stored connections. | PP-D2, PP-D10, PP-D11, PP-D13, PP-D14. PP-T1, PP-T2, PP-T8, PP-T9. | Permitted and blocked connector tests not run. Platform administrator and security. |
| PP-REQ-003 | Reach private resources through controlled network paths. | PP-D3, PP-D4, PP-D5, PP-D12. GR-001/002. PP-T3. | Positive and negative path and DNS tests not run. Network and security. |
| PP-REQ-004 | Recover environments and dependent services to agreed objectives. | PP-D7. PP-RISK-005. | RPO, RTO and restore test unverified. Service and data owners. |
| PP-REQ-005 | Plan limits, licensing and cost ownership. | PP-D8. GR-003. | Load profile, entitlement and budgets unverified. Platform and finance. |
| PP-REQ-006 | Define monitoring, ownership, lifecycle and control evidence. | PP-D9. Operating model. | A [connector procedure](../../runbooks/power-platform-operations.md) exists. Alerts, control enforcement and operational tests remain unverified. Operations and engineering. |

## Platform architecture

### Topology and flows

This view shows one regional network. Repeat the checks in each required
region. The DNS resolver supplies an address. The application connects to
the private endpoint or, where permitted, uses the dotted outbound path.

```mermaid
flowchart LR
  subgraph env["Power Platform environment"]
    runtime["Supported connectors and Dataverse plug-ins"]
    other["Connectors outside the supported list"]
  end
  policy["Azure enterprise policy"]
  subgraph vnet["Azure virtual network in each required region"]
    first["Delegated subnet"]
    dns["DNS resolver"]
    endpoint["Private endpoint"]
    outbound["Approved outbound route"]
  end
  backend["Azure service"]
  public["Allowed public destination"]
  review["Separate connector and access review"]
  policy -->|"Link environment"| runtime
  runtime -->|"Outbound call"| first
  first -->|"Resolve name"| dns
  first -->|"Connect privately"| endpoint
  endpoint -->|"Private Link"| backend
  first -.->|"If permitted"| outbound
  outbound -.->|"Public request"| public
  other -->|"Verify actual route"| review
```

The enterprise policy links the environment to its delegated network.
Supported runtime calls use that network. For each other connector, check
which route it actually uses and apply the appropriate connector and
destination controls. [Editable source](../../diagrams/power-platform-azure-integration-logical.mmd).

Virtual network support
[manages outbound runtime traffic](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).
This design does not show an inbound private path. [Network](#network) says when
a second region is needed.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Environment | Boundary for apps, flows, connections and data. PP-REQ-001. | A connection is [a saved credential stored in the environment](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) that hosts the app or flow. | Platform administrator. Configuration evidence missing. |
| Connector policies | Connector control. PP-REQ-002. | Connector inventory and classification. | Platform administrator and security. Unverified. |
| Delegated subnets and enterprise policy | Outbound private path. PP-REQ-003. | [Managed environments](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure) and an [Azure subscription associated with the tenant](https://learn.microsoft.com/power-platform/admin/vnet-support-overview). [Virtual Network standard](../../standards/virtual-network.md). | Network and platform. Unverified. |
| DNS and egress | Name resolution and destination control. PP-REQ-003. | Adopter DNS and firewall services. | Network owner. Tests missing. |
| Protection and telemetry | Recovery and operations. PP-REQ-004/006. | Environment backup, backend recovery, audit and Application Insights. | Operations and data owners. Unverified. |

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies the subscription and placement for networks and the enterprise policy. | Placement and regions unverified. |
| Identity | Identity team provides users and workload identities. Platform team grants environment roles. | Roles, reviews and emergency access unverified. |
| Networking | Network team provides virtual networks, DNS and egress. Service owners provide private endpoints. | End-to-end resolution unverified. |
| Governance | Governance team sets connector policy intent and exceptions. Platform team applies it. | Policy catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides workspaces and routing. Platform team and makers handle their incidents. | Retention, alert routing and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements,
except where a linked page states product behaviour.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| PP-D1 | PP-REQ-001 | Separate development, test and production environments. Keep production out of the default environment. More environments add administration and capacity needs. | Recommended. Platform administrator. |
| PP-D2 | PP-REQ-002 | Block by default and allow approved connectors only, using [both policy types](#environments-and-data-policies). Limit who can create environments (how is unverified). The allow list is an adopter input. Test changes on affected apps and flows before wide rollout. Slower onboarding. | Recommended. Platform administrator and security. |
| PP-D3 | PP-REQ-003 | Use virtual network support for private targets. It needs managed environments, which changes licensing. Disable public network access on each Azure target that supports it. Record any GR-001 exception with approver and expiry. Test that the public path is denied. | Recommended. Network, platform and service owners. |
| PP-D4 | PP-REQ-003 | Size and dedicate delegated subnets before use, with spare addresses. Include restore and drill targets. Build in the regions that [Network](#network) requires. A larger range uses more address space but avoids a breaking change. | Recommended. Network owner. |
| PP-D5 | PP-REQ-003 | Give each delegated subnet a network security group (NSG) and set `defaultOutboundAccess` to `false`. Provide explicit, filtered egress, and resolve private names through virtual network DNS. Test that `defaultOutboundAccess` `false` works with delegation (unverified). Filtering adds rules to maintain. | Recommended. Network and security. |
| PP-D6 | PP-REQ-003 | Where many consumers need one backend, consider [API Management](azure-api-management-platform.md) and a custom connector. Apply the [API Management standard](../../standards/api-management.md). This adds a component to run. | Recommended. Integration architect. |
| PP-D7 | PP-REQ-004 | Keep apps and flows in Dataverse solutions and in source control. Decide on extended retention and self-service disaster recovery against agreed objectives. Before enabling disaster recovery, check [region support and load test flows](#cross-region-failover-and-failback). | Recommended. Service and data owners. |
| PP-D8 | PP-REQ-005 | Model request volumes per [limit owner](#limits-and-licensing) and connector before production. For flows owned by a service principal, choose a Process licence (on the flow or its flow group) or a designated licensed user, or accept the shared tenant pool. Decide flow ownership together with PP-D10. | Recommended. Platform and finance. |
| PP-D9 | PP-REQ-006 | Monitor the signals in [Operating model](#operating-model-and-consumer-lifecycle). Review audit logs, with named alert owners. Export telemetry to Application Insights if you accept the [preview status and local authentication](#operating-model-and-consumer-lifecycle). | Recommended. Operations. |
| PP-D10 | PP-REQ-002 | Run production connections as an approved non-personal identity where the connector supports it, set through deployment, with an owner, rotation and a leaver step. Where unsupported, record the personal or shared credential as an exception with a replacement owner. A maker's own connection keeps that person's access and can break when they leave. | Recommended. Platform, identity and service owners. |
| PP-D11 | PP-REQ-002 | Prefer Microsoft Entra authentication for each connection and custom connector. Keep secrets out of app and flow definitions. Keep any fallback secret in Key Vault with owner, rotation and monitoring (GR-002). Protect sensitive action inputs and outputs in run history. Feature support for each is unverified. | Recommended. Security and makers. |
| PP-D12 | PP-REQ-001, 003 | Use separate enterprise policies, subnets and virtual networks for production and non-production. Sharing saves addresses but joins their network paths. One exception: [restore targets](#recovery) for production must use the production enterprise policy. A drill copy linked to that policy falls under the same exception. See [Network](#network). | Recommended. Network and platform. |
| PP-D13 | PP-REQ-002 | For inbound calls, require an authenticated application identity with least privilege for each caller. Treat flow trigger addresses as secrets, restrict who may call them and rotate them after exposure. Trigger authentication options are unverified. | Recommended. Integration architect and security. |
| PP-D14 | PP-REQ-002 | Restrict environment access by security group, assess tenant isolation, and keep guest access off unless approved. Require multifactor authentication and just-in-time elevation for platform administrators (these two are unverified for these roles). | Recommended. Identity and security. |

### Environments and data policies

Every new Power Apps user is
[added to the Maker role of the default environment](https://learn.microsoft.com/power-platform/admin/environments-overview).
That environment has no backup guarantees and should not be used for production
workloads.

Data policies alone cannot block by default:

- Data policies
  [cannot block some connectors](https://learn.microsoft.com/power-platform/admin/dlp-connector-classification),
  including SharePoint, Microsoft 365 Outlook, Microsoft Teams, OneDrive for
  Business and Dataverse.
- Microsoft says [not to change the default data group](https://learn.microsoft.com/power-platform/admin/dlp-connector-classification)
  from Non-Business to Blocked. This design follows that advice.

Use two layers (PP-D2):

1. Assess [advanced connector policies](https://learn.microsoft.com/power-platform/admin/advanced-connector-policies) for
   certified connectors. They block every connector that is not allowed. On
   managed environments, they can also block those that data policies cannot.
2. Keep them in mixed mode, so data policies still apply. They do not cover
   custom or HTTP connectors. Advanced-only mode ignores data policies.
3. In data policies, block HTTP and unapproved custom connectors explicitly. To
   block new custom connectors by default, use a tenant-level policy. Set its
   custom connector `*` URL pattern to Blocked and allow approved patterns. The
   default is
   [Ignore](https://learn.microsoft.com/power-platform/admin/dlp-connector-classification).
   Environment-level policies alone do not do this here. A new, unclassified
   custom connector goes to the default group, Non-Business, so it is not blocked.
4. Remove unwanted entries that advanced connector policies
   [preload as allowed](https://learn.microsoft.com/power-platform/admin/advanced-connector-policies).

Test before enforcing. An advanced connector policy blocks as soon as it is saved
or published.

Design-time enforcement, which blocks makers while they author, is rolling out by
maker portal: Power Automate, then Copilot Studio, then Power Apps. Each portal's
release marks general availability of advanced connector policies for that
workload. Until then, they enforce only at runtime for that workload, so include
runtime tests.

Blocking HTTP connectors
[can stop child flows running](https://learn.microsoft.com/power-platform/admin/dlp-connector-classification). Without advanced
connector policies, new certified connectors are not blocked by default.

A data policy change can
[suspend or quarantine apps, flows and chatbots that violate it](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention).
Full enforcement is usually within an hour and can take up to 24 hours.

Access controls to assess for PP-D14:

- [Tenant isolation](https://learn.microsoft.com/power-platform/admin/security/identity-access-management)
  governs movement of data from Microsoft Entra-authorised data sources to and
  from the tenant.
- [Environment security groups](https://learn.microsoft.com/power-platform/admin/security/identity-access-management)
  control which licensed users can access an environment.
- New Dataverse-backed environments
  [prohibit guest access to Dataverse data by default](https://learn.microsoft.com/power-platform/admin/security/identity-access-management).
  Check older environments.

### Network

- **Not all traffic uses the delegated subnet.** Delegation is supported for
  [a listed set of services](https://learn.microsoft.com/power-platform/admin/vnet-support-overview):
  - Dataverse plug-ins
  - these connectors: SQL Server, Azure SQL Data Warehouse, Azure Queues, custom
    connectors, Azure Key Vault, Azure File Storage, Azure Blob Storage, HTTP
    with Microsoft Entra ID (preauthorized), Snowflake, Databricks and AI Search.

  Azure-aware plug-ins are not supported. Nor are low-code plug-ins that use
  connectors not yet updated. As a design inference, assume anything else
  bypasses the subnet. Egress rules and private DNS then do not control it, so
  connector policies must. Check every connector against the current list at
  onboarding, and test the path each approved connector takes.
- A delegated subnet is
  [dedicated to delegation](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)
  and cannot be used for anything else.
- **Sizing.**
  [Allow 25 to 30 addresses per production environment and 6 to 10 per non-production environment](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).
  Add them up for every environment on the same policy, including restore and
  drill targets. Add five reserved addresses per subnet.
- **Regions.** Look up the environment's region and its
  [supported Azure regions](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).
  If Microsoft lists several pairs, use the specific pair mapped to the
  environment. Where two regions are required,
  [create a virtual network in each](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure),
  for non-production environments too. Both subnets then need
  [the same number of available addresses](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure).
- **DNS changes.** A change to the virtual network's DNS server address affects
  every environment linked to the policy. Schedule the outage, unlink all
  affected environments, change the address and
  [wait 30 minutes for propagation](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)
  before re-enabling subnet injection. Verify name resolution and connectivity
  from a supported connector in each affected environment.
- **Mapping.** One enterprise policy
  [can serve several environments](https://learn.microsoft.com/power-platform/admin/vnet-support-overview),
  but a subnet cannot be reused across policies.
- Internet-bound access is
  [available by default from plug-ins and connectors](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)
  in a delegated environment. The same page says calls to public resources start
  to break because they are subject to your network policies. The setup page says
  to [create an Azure NAT gateway to allow public access](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure).
  Confirm actual egress in the target network.
- Connections through an on-premises data gateway to SQL Server are
  [not supported in linked environments](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).
- Endpoints called through the virtual network, including on-premises ones, must
  present a complete TLS certificate chain to a well-known certificate authority.
  [A custom root cannot be added](https://learn.microsoft.com/power-platform/admin/vnet-support-overview).

#### Set up virtual network support

Follow Microsoft's
[setup page](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure) for the commands. Setup needs
[an Azure network role such as Network Contributor, and the Power Platform administrator role](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure).
Whether more Azure permissions are needed to create the enterprise policy is
unverified. Rehearse in non-production first.

1. Platform administrator: make each environment a managed environment, after the
   licence review. Confirm it shows as managed.
2. Azure platform team: register the `Microsoft.Network` and
   `Microsoft.PowerPlatform` resource providers. Confirm both show as registered.
3. Network team: create the virtual networks in the required regions. Delegate a
   subnet in each to `Microsoft.PowerPlatform/enterprisePolicies`, and apply
   PP-D5. Confirm the subnet's **Delegated to** value.
4. Azure platform team: create the enterprise policy from those subnets. Grant
   the Power Platform administrator read access to it, if they are a different
   person. Confirm they can see it.
5. Platform administrator: schedule the outage window, then link the environment
   to the policy. Confirm the environment **History** shows **Succeeded**.
6. Network and service owners: test DNS resolution and each approved connector
   path. Confirm a private-only target refuses public access. Where public
   egress is required, test an allowed destination and a denied one. Record
   the results for each delegated network.

To remove the link, see [Network link removal](#operating-model-and-consumer-lifecycle).

### Recovery

- Environments are
  [replicated across at least two availability zones](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
  Within a region, the platform targets near-zero RPO and recovery in under five
  minutes. This is a stated target for production environments. No service level
  agreement (SLA) was verified.
- [Self-service disaster recovery](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery)
  is for production environments only and needs a managed environment. Microsoft
  publishes no cross-region RTO commitment.
- Recovery of external systems that solutions call
  [depends on those systems](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
- Production managed environments can
  [extend backup retention to 28 days](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
- System backups are made for
  [environments that have a database](https://learn.microsoft.com/power-platform/admin/backup-restore-environments),
  and restore works only between environments with Dataverse. Protection for an
  environment without Dataverse is unverified. Keep its definitions in source
  control.
- [Create a manual backup](https://learn.microsoft.com/power-platform/admin/backup-restore-environments)
  before significant changes. In this design that includes solution releases,
  delegation changes and policy changes.

**Prepare the restore target before you need it.** A restore target must:

- be in [the region where the backup was taken](https://learn.microsoft.com/power-platform/admin/backup-restore-environments)
- be a sandbox, because production cannot be restored to directly
- have Dataverse and at least 1 GB of available capacity
- be a managed environment, if the source is managed
- have [the same enterprise policies as the source](https://learn.microsoft.com/power-platform/admin/backup-restore-environments),
  including the network policy
- have the same customer-managed key, if the source uses one.

For production, this puts a sandbox holding production data on the production
enterprise policy and network path. Record it as an exception to PP-D12. Add its
addresses to subnet sizing. Restrict it by security group to named recovery
staff. Create only the connections the recovery needs. Test the target in advance.

#### Restore to production

A restore overwrites data. Require an authorised change, and back up or export
anything in the target that must be kept. Choose the backup and record the
expected data loss. Then follow A or B.

Plan for downtime: large restores
[can take up to 48 hours](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
A failed restore disables the target. Retry with the same target.

**A. Backup from the past seven days: restore over production:**

1. [Change the production environment to sandbox](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
   Changing the type affects backup retention. After this change, only backups
   from the past seven days can be chosen.
2. Confirm the target has the same enterprise policies, then restore. The
   [target is overwritten](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
3. Expect the restored environment to be in
   [administration mode, with solution flows turned off](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
   Existing solution flows in the target are deleted and non-solution flows
   remain.
4. Create new connections for connection references, and review custom
   connectors.
5. Check data, connections and network paths, then turn on flows.
6. [Change the environment back to production as soon as possible](https://learn.microsoft.com/power-platform/admin/backup-restore-environments),
   to avoid losing backups older than seven days.
7. [Turn off administration mode](https://learn.microsoft.com/power-platform/admin/admin-mode). Confirm an ordinary user can
   sign in and complete a test.

**B. Backup that may be older than seven days: restore to a separate sandbox:**

1. [Keep the environment as production](https://learn.microsoft.com/power-platform/admin/backup-restore-environments).
2. Restore to the prepared sandbox.
3. Recover the records or solution components you need from it.

No route that returns the whole older environment to production has been
verified. Only selective recovery of data or solutions is assumed possible, and
its method is unverified (PP-OPEN-009). Do not switch production to sandbox on
this path.

#### Cross-region failover and failback

Check these before turning disaster recovery on:

- **Region support.** It needs an Azure region pair. Brazil, South Africa and
  some single regions, such as Italy North, are
  [not supported](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
- **Flow performance.** High-volume, highly parallel or latency-sensitive flows
  [might start later or have lower throughput](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
  Load test critical flows first.

During operation:

- A drill is
  [designed not to lose data](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
  An emergency failover copies no more data than was replicated before the
  outage. Compare the loss shown with the agreed RPO before continuing.
- [Turning self-service disaster recovery off deletes the replicated data](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery)
  in the paired region.
- How a restore, or changing the type to sandbox, affects disaster recovery and
  the replica is unverified (PP-OPEN-010). Confirm before procedure A. After a
  restore, check that disaster recovery is on and replication is current.
- [Run drills on a copy of production](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery),
  because failover involves downtime. The copy must be a managed environment of
  production type. Budget for its licences, Dataverse capacity, secondary storage
  and 25 to 30 subnet addresses. It holds production data, so restrict it like a
  restore target. If it is linked to the production policy, record the same PP-D12
  exception.
- Drill failover and failback, and
  [confirm the environment can use the subnet in the other region](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).
- Before relying on the second region, check each of these:
  - routes or private endpoints to every backend
  - DNS records
  - egress rules
  - matching subnet capacity
  - a backend usable from that region.

  Backend regional recovery is a service owner input.

### Limits and licensing

- A Power Automate Premium user's cloud flows have a combined
  [40,000 Power Platform requests in 24 hours](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations)
  as the official limit.
- All organisations are currently in a transition period. Premium and seeded
  licence limits
  [apply per cloud flow, not per user](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations).
  Per-user limits replace them in a phased rollout starting April 2027. Design for
  the per-user limit, as Microsoft advises.
- Automated and scheduled flows use
  [the limits of the flow owner](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations), not of the
  connection account. Instant flows use the limits of whoever starts them.
- A service principal's flow uses a shared non-licensed tenant pool, unless it has
  a Process or per-flow licence, belongs to a flow group that has a Process
  licence, or has a designated licensed user. A flow group is a set of flows that
  [shares one Process licence's capacity](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations).
  With only Power
  Apps or Power Automate licences, that pool is
  [25,000 requests a day](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations) for the tenant.
- A Process licence gives one solution flow 250,000 requests a day, and up to 10
  can be stacked.
- In the Power Platform admin center, **Licensing > Power Automate > Usage**
  [has superseded the downloadable request reports](https://learn.microsoft.com/power-platform/admin/api-request-limits-allocations).
  Those reports are in preview and cover only Power Automate requests. The Usage
  area's coverage and release status are unverified.
- Connector, Dataverse and other service protection limits apply separately.
  Per-connector values are unverified.
- In a managed environment, all active usage
  [needs a qualifying standalone licence or pay-as-you-go meter](https://learn.microsoft.com/power-platform/admin/managed-environment-licensing).
  See the February 2027 date above. Current licence and capacity prices are
  unverified.
- Other cost drivers to estimate, with prices unverified:
  - virtual networks, peering, egress control, private endpoints and DNS in up to
    two regions, including non-production
  - Application Insights ingestion
  - Dataverse capacity as environments multiply
  - API Management where PP-D6 applies
  - extended retention.
- Self-service disaster recovery also
  [uses Dataverse storage entitlements for the secondary copy](https://learn.microsoft.com/power-platform/admin/business-continuity-disaster-recovery).

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Public connector endpoints without delegation | PP-REQ-003, PP-D3 | Simpler where targets may be public. Needs an agreed GR-001 exception for the Azure targets. |
| On-premises data gateway | PP-REQ-003, PP-D3 | Consider for unlinked environments. Check the SQL Server limitation above before linking an environment. |
| API Management and custom connector | PP-REQ-003, PP-D6 | Shared contract and policy point. Extra cost and operations. |
| Microsoft-managed or customer-managed keys | PP-REQ-004 | Microsoft-managed is the default. Choose a customer-managed key only if you need to control it. It adds an availability risk and the conditions below. See PP-RISK-006. |

Conditions for a [customer-managed key](https://learn.microsoft.com/power-platform/admin/customer-managed-key):

- Environments must be managed environments.
- Users in them need a qualifying subscription, such as Microsoft 365 or Office
  365 A5, E5 or G5, or a listed Microsoft 365 compliance subscription.
- It does not cover everything. For example, connector connection settings stay
  under a Microsoft-managed key.
- The key vault needs soft delete and purge protection.
- The environment is disabled while it is added to or removed from the key's
  enterprise policy. Test the downtime on a copy.

Before enabling it, the security team should:

1. Name the key owners and give least-privileged key access.
2. Write and test rotation and recovery procedures.
3. Verify the vault network setting. Microsoft's private link route disables
   public access and allows trusted Microsoft services.
4. Apply the [Key Vault standard](../../standards/key-vault.md) and GR-002.

## Security and threat model

Assets include business data, connections, solutions, configuration, keys and
telemetry. Trust boundaries are user-to-environment, environment-to-network and
administrator-to-management. A formal threat model and risk acceptance are
missing.

Security behaviour to design around:

- Data at rest is
  [encrypted with Microsoft-managed keys by default](https://learn.microsoft.com/power-platform/admin/customer-managed-key).
  With a customer-managed key, environments are disabled when the key is not
  accessible.
- Dataverse integrations use
  [TLS 1.2 or 1.3 cipher suites](https://learn.microsoft.com/power-platform/admin/server-cipher-tls-requirements).
- Dataverse plug-ins can use a
  [managed identity](https://learn.microsoft.com/power-platform/admin/managed-identity-overview)
  to reach Azure resources that support it. This statement does not extend to
  connectors.
- The [IP firewall](https://learn.microsoft.com/power-platform/admin/security/identity-access-management)
  applies only to managed environments with Dataverse and can restrict inbound
  access by address.
- A service principal registered as an admin management application
  [cannot be limited with granular roles](https://learn.microsoft.com/power-platform/admin/powerplatform-api-create-service-principal).
  Treat its credentials as highly privileged.
- Power Platform RBAC can give a service principal
  [one of four built-in roles](https://learn.microsoft.com/power-platform/admin/programmability-tutorial-rbac-role-assignment),
  such as reader or contributor. It is in **preview**, which Microsoft says is not
  meant for production use.

| Risk | Requirements | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| PP-T1: connector moves organisational data to an unapproved service, including outside the delegated subnet | PP-REQ-002 | Data policies and advanced connector policies (PP-D2). Connector check against the delegation list. Platform administrator. | Test permitted and blocked connectors, allowing for enforcement delay, and prove each approved connector's path. Evidence absent. |
| PP-T2: stored connection exposes backend access to the wrong people | PP-REQ-002 | PP-D10, PP-D11. Review connection identity and sharing. Makers and security. | Access review, leaver and denial tests absent. |
| PP-T3: delegation breaks public calls or name resolution | PP-REQ-003 | Test in non-production and schedule the outage window. Network. | Path and DNS tests not run. |
| PP-RISK-004: uncontrolled apps in the default environment | PP-REQ-001 | Restrict connector policies there and move production out. Platform administrator. | Inventory absent. All new users remain makers. |
| PP-RISK-005: deletion, failed restore or regional loss | PP-REQ-004 | PP-D7 and tested restores. Service and data owners. | No restore or failover evidence. Data loss remains possible. |
| PP-RISK-006: customer-managed key becomes inaccessible | PP-REQ-004 | Soft delete, purge protection, least-privileged access, monitoring, rotation and recovery procedures. Security. | Key loss and recovery tests absent. A locked environment (key access revoked) is disabled and data loss can occur. |
| PP-RISK-007: misused administrative service principal | PP-REQ-002 | Minimise number, protect and rotate credentials, review use. Identity and security. | Evidence absent. An admin management application cannot be narrowed by granular roles. |
| PP-T8: unauthorised caller starts a flow or reaches Dataverse | PP-REQ-002 | PP-D13. Integration architect and security. | Unauthenticated and wrong-identity denial tests absent. Trigger options unverified. |
| PP-T9: guest, cross-tenant connection or over-privileged administrator moves or reaches data | PP-REQ-002 | PP-D14. Identity and security. | Cross-tenant, guest and non-member denial tests absent. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| PP-REQ-001 to 006 | [Connector operating pattern](../../patterns/integration/powerplatform-standard.md), guidance. | The operating design uses reviewed connector groups, connection references and managed solutions. It creates no Terraform deployment or enterprise policy. Apply the [standard](../../standards/power-platform.md) and rehearse the [procedure](../../runbooks/power-platform-operations.md). |

## Well-Architected Framework

A platform assessment against the
[Well-Architected pillars](https://learn.microsoft.com/azure/well-architected/pillars),
not certification. The page was not opened during authoring.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | PP-REQ-004, PP-D7 | Backend recovery must be planned separately. No restore or failover evidence. |
| Security | PP-REQ-002/003, PP-D2 to D5 | Tighter policy and egress can break solutions. Threat tests missing. |
| Cost Optimization | PP-REQ-005, PP-D8 | Managed environments and extra environments change licensing. Prices unverified. |
| Operational Excellence | PP-REQ-006, PP-D9 | Central control adds coordination. Rehearse the connector procedure. Broader tenant procedures and pipelines remain open. |
| Performance Efficiency | PP-REQ-005, PP-D4/D8 | Request limits and subnet size need load testing. No load evidence. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Assign environment, connector policy and network path. | Supply owner, classification, connector list and recovery needs. Test allowed and denied paths. | Intake and acceptance unverified. |
| Operations | Monitor policy violations, capacity, limits and incidents. | Own apps, flows, connections and backend health. | The connector procedure exists. Tenant recovery procedures, escalation, targets and live checks remain open. |
| Change and transition | Promote solutions between environments through a pipeline. Assess policy and network changes. | Test affected solutions and agree cutover. | Pipeline and transition plan absent. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and expiry. Track retirement notices. | Risk owner accepts explicitly. | No exceptions or approvals evidenced. |
| Offboarding | Remove connections and access. Delete only after authorised export and retention. Then remove the network link in the order below. | Data owner confirms retention and deletion obligations. | Procedure unverified. |

Network link removal, in order:

1. Confirm no remaining solution depends on the private path, and schedule the
   disruption window.
2. Unlink each environment with `Disable-SubnetInjection`, which is
   [the only way to remove an enterprise policy from an environment](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure).
3. After no environment uses them, remove the enterprise policy and delegated
   subnets.
4. Remove private endpoints and DNS records only after each service owner confirms
   no other consumer uses them.

Monitoring behaviour to plan around:

- [Export to Application Insights](https://learn.microsoft.com/power-platform/admin/set-up-export-application-insights)
  is for managed environments only. Its telemetry delivery SLA is 24 hours, so do
  not rely on it alone for time-critical alerting.
- Export of Power Automate data is in
  [**public preview**](https://learn.microsoft.com/power-platform/admin/set-up-export-application-insights).
- The integration
  [requires local authentication](https://learn.microsoft.com/power-platform/admin/set-up-export-application-insights) on
  Application Insights. Record an exception if you normally disable it.
- Cloud flow telemetry is
  [not lossless](https://learn.microsoft.com/power-platform/admin/app-insights-cloud-flow). Do not use it as the only record.
- [Purview audit logs for Power Automate](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-power-automate)
  cover flow lifecycle and permission events, not flow runs.
- Purview captures user activity logs
  [only for production environments](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-overview).
  For each one, configure auditing and turn on **Enable SAS Logging in Purview**.
  Before you turn it on, add `https://*.api.powerplatformusercontent.com` to the
  allow list, or most SAS (shared access signature) functions will not work. Only
  Power Platform admin activity is collected by default.
- For runs and failures, Microsoft points to Application Insights,
  [cloud flow run records in Dataverse or Power Automate analytics](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-power-automate).
  Run records cover solution-aware flows. How quickly each source updates, other
  than the Application Insights figure above, is unverified.

Set audit log retention to the adopter's requirement. Limit who can read audit
logs and exported telemetry, which may hold business data.

| Signal | Detection source | Owner |
| --- | --- | --- |
| Flow failures | Run records or analytics. For time-critical flows also monitor at the backend. | Makers and operations. |
| Request limit and connector throttling | **Licensing > Power Automate > Usage** in the admin center (coverage and release status unverified). Other sources unverified (PP-OPEN-007). Monitor throttled responses at the backend. | Operations. |
| Dataverse capacity | Source unverified (PP-OPEN-007). | Platform administrator. |
| Subnet address exhaustion | Source unverified (PP-OPEN-007). | Network. |
| DNS or egress failure | Network and firewall logs, plus synthetic path tests. Coverage unverified. | Network. |
| Customer-managed key access | Key Vault monitoring and alerts. Configuration unverified. | Security. |
| Data policy violations | Source unverified (PP-OPEN-007). | Platform administrator. |
| Data policy, environment setting and other admin changes | [Purview admin activity logs](https://learn.microsoft.com/power-platform/admin/activity-logging-auditing/activity-logs-overview). Alert rules unverified. | Security. |
| Flow sharing and permission changes | Purview Power Automate logs. Production environments with auditing and SAS logging turned on only. | Security. |
| App and connection sharing, tenant isolation and enterprise policy changes | Source unverified (PP-OPEN-007). | Security. |
| Administrator role changes and administrative service principal use | Source unverified (PP-OPEN-007). | Identity and security. |

## Deployment and guardrails

This repository implements no Terraform for this integration. Options an adopter
can assess:

- Microsoft describes a
  [Power Platform Terraform provider](https://learn.microsoft.com/business-applications/playbook/enterprise-solutions/power-platform-terraform-provider/)
  for environments and other resources. Its support maturity and resource list are
  unverified.
- The enterprise policy is an
  [ARM resource type that AzAPI can deploy](https://learn.microsoft.com/azure/templates/microsoft.powerplatform/2020-10-30-preview/enterprisepolicies).
  The cited reference is for a preview API version. Azure Verified Module coverage
  was not checked.

Where Terraform manages these resources, review every plan. Block delete or
replace of environments, enterprise policies, delegated subnets and virtual
network address or DNS settings, using `prevent_destroy` or a policy check.
Protect the state and limit who can apply. No such check exists here.

Any composition with networking belongs in the
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
It is not a verified Power Platform root.

The repository's virtual network controls apply to the delegated subnets too.
Delegated subnets are not exempt. An `azapi` or inline subnet without an NSG, or
without `defaultOutboundAccess` set to `false`, fails Checkov and OPA. They do not
check `azurerm` subnets. See the
[coverage register](../../standards/all-resources/coverage.yaml).

| Requirement and guardrail | Checkov, OPA and Azure Policy | Coverage and owner |
| --- | --- | --- |
| PP-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No Power Platform or enterprise policy control found. Virtual network controls check subnet NSG and default outbound access. | Partial. Checkov and OPA cover `azapi` subnets and inline virtual network subnets, not `azurerm` subnets. DNS and path checks are manual. |
| PP-REQ-003/004, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | No control found for this integration. | SaaS tenant settings need separate mapping. |
| PP-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | No control found for this integration. Virtual network controls check required tags on the virtual network. | Partial. Approved values and other resources are not checked. Tag support on the enterprise policy unverified. |

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace PP-REQ-001–006 through the [power-platform standard](../../standards/power-platform.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify environment users, connection identities and inbound callers. PP-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate maker, administrator, enterprise-policy and backend privileges. PP-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect connection credentials, solution definitions and run history. PP-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify admin and flow signals with their delivery and coverage limitations. PP-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Restore to a prepared target and reconcile flows and backend recovery. PP-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review connector, environment lifecycle and licence eligibility. PP-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve environment, delegated-network, telemetry and recovery locations. PP-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review managed solution, connection bindings and staged connector-policy changes. PP-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect changed policies, unsupported paths, stale recovery and unlicensed usage. PP-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted. | Architecture, security and operations: no acceptance evidence. |
| Deployable | Pattern, root, versions, control tests and runbooks verified. | Engineering and security: no acceptance evidence. |
| Environment verification | Actual configuration, policies, network paths and restore verified. | Environment owner and operators: unverified. |

## Validation checklist

- [ ] Agree requirements, measurable criteria, contract and owners.
- [ ] Check developer and Teams environments against the retirement dates.
- [ ] Review licence consumption before enabling managed environments, and before
  February 2027.
- [ ] Verify regions, subnet size, DNS and egress before delegation.
- [ ] Test connector policies, connections and denied paths, including public
  access to backends, cross-tenant connections and inbound callers.
- [ ] Check each connector against the delegation list and prove its path.
- [ ] Prepare and test the restore target.
- [ ] Load test flows and check region support before enabling disaster recovery.
- [ ] Exercise backup, production restore, failover, failback and backend
  recovery.
- [ ] Record gate acceptances and environment-specific evidence.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| PP-OPEN-001 | PP-REQ-001/002 | Agree environment and connector policy strategy. | Platform administrators | Open |
| PP-OPEN-002 | PP-REQ-003 | Verify connectors, regions and egress, including the conflicting egress statements. | Network and service owners | Open |
| PP-OPEN-003 | PP-REQ-004/005 | Verify any published SLA percentage for Power Platform or Dataverse, current prices and per-connector throttling. | Evidence verifier and platform | Open, unverified |
| PP-OPEN-004 | PP-REQ-003 | Verify inbound private connectivity to environments. | Evidence verifier and network | Open, unverified |
| PP-OPEN-005 | PP-REQ-006 | Check Terraform provider maturity and Azure Verified Module coverage. Develop automation and controls (operating [pattern](../../patterns/integration/powerplatform-standard.md) exists). | Engineering | Open, unverified |
| PP-OPEN-006 | PP-REQ-004 | Verify recovery of deleted environments: windows documented above. | Evidence verifier and platform | Closed 2026-12-08 |
| PP-OPEN-007 | PP-REQ-006 | Find detection sources for throttling, capacity, subnet use, policy violations and the security signals marked unverified. | Operations | Open, unverified |
| PP-OPEN-008 | PP-REQ-002 | Verify how to limit environment creation, connection authentication, secret and run history protection, and trigger authentication. | Evidence verifier and security | Open, unverified |
| PP-OPEN-009 | PP-REQ-004 | Verify how to return data from a backup older than seven days to production. | Evidence verifier and platform | Open, unverified |
| PP-OPEN-010 | PP-REQ-004 | Verify the effect of a restore or type change on self-service disaster recovery. | Evidence verifier and platform | Open, unverified |

## Related artefacts and sources

Product statements link to Microsoft Learn pages with quoted evidence in
[the facts file](../../../sources/claims/power-platform-azure-integration-platform.yaml).
The pages were not opened during the first draft. Earlier review changes were
checked against page copies saved by the fact review, except the deletion date for
developer environments, which relies on the review's quotation. Statements added
or changed in this revision were read on the live pages on 2026-12-08. See also
the
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md),
[integration patterns](../../patterns/integration/README.md) and
[diagram standard](../../diagrams/README.md).
