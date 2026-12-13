---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# SQL Server enabled by Azure Arc platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Data, with dependencies on compute, networking, identity, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

This design is for teams that run SQL Server outside Azure and want to manage it
from Azure through Azure Arc. It is guidance, not an approved or tested service.

**Act before you connect any server.** Azure installs the SQL extension
automatically on a connected server that has SQL Server. See
[Data loss, irreversible choices and retirement](#data-loss-irreversible-choices-and-retirement).

What to do next:

1. Check that your instances fit
   ([Applicability and boundaries](#applicability-and-boundaries)).
2. Decide the opt-out, licence type, network paths, privileges and optional
   features ([Technical design and decisions](#technical-design-and-decisions)).
3. Follow the [onboarding order](#onboarding-order) on a non-production host.

Terms used in this document:

- **Connected Machine agent** (the agent): the software that connects a server to
  Azure Arc.
- **SQL extension**: Azure extension for SQL Server, an add-on that the agent
  installs. It reports and manages the SQL Server instances.
- **Least privilege mode**: the SQL extension service runs under a limited
  Windows account instead of Local System.
- **Passive instance**: a standby SQL Server instance kept for high availability
  or disaster recovery.
- **ESU**: Extended Security Updates, paid security updates after SQL Server
  support ends.
- **Bill-back**: a charge for earlier time that you did not pay for as it
  happened.

IDs that start `AR-D` are decisions defined in
[Technical design and decisions](#technical-design-and-decisions). IDs that start
`ARC-D` are decisions in the
[Arc-enabled servers design](../compute/azure-arc-enabled-servers-platform.md).

Product statements cite Microsoft Learn pages, with extracts recorded in the
[claims file](../../../sources/claims/sql-server-enabled-by-azure-arc-platform.yaml).
A full source check is not recorded, so `sources_checked` is empty. Each design
records its own source check status independently of the shared baseline.

## Business need and platform outcome

Teams that operate SQL Server instances outside Azure need a repeatable way to
manage them. That is a design recommendation. The service extends Azure services
to those instances
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)). No
business case, baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use this design for SQL Server instances that stay on infrastructure outside
Azure and need Azure-based inventory, licensing or management. The design does
not move or host a database. It is not a migration, schema or high availability
design. For migration paths, start with Microsoft's
[migration overview](https://learn.microsoft.com/sql/sql-server/azure-arc/migration-overview).
The [databases selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
has no option for this service, so treat it as a candidate that needs
architecture review.

Supported versions and operating systems
([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)):

- SQL Server 2014 and later, 64-bit only.
- Windows 10 and 11.
- Windows Server 2016 and later.
- Ubuntu 20.04 (x64), Red Hat Enterprise Linux 8 (x64) and SUSE Linux Enterprise
  Server 15 (x64).

**Arc support is not product security support.** The ESU period for SQL Server
2014 started on 10 July 2024, and for SQL Server 2016 on 14 July 2026
([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
Upgrade these instances or subscribe to ESU. Subscribing now adds a bill-back
charge (AR-D5).

Arc does not currently support these
([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)):

- SQL Server in containers.
- SQL Server Business Intelligence edition.
- SQL Server in Azure virtual machines.
- Windows Server earlier than 2016.
- SQL Server 2012 and older.

The same page lists further limits, such as instance names. Check it for each
instance (AR-D1).

Linux hosts get much less. They lack best practices assessment, migration
assessment, detailed inventory, automated backups, point-in-time restore,
Defender for Cloud, monitoring, automatic updates and least privilege mode
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
With pay-as-you-go billing on Linux, all instances are billed as active,
including passive ones (AR-D5).

The [Arc-enabled servers design](../compute/azure-arc-enabled-servers-platform.md)
is a prerequisite, because both designs use the same Connected Machine agent.
None of its choices is accepted. The boundary is:

- That design owns:
  - Azure scopes and who is effectively a local administrator (ARC-D1).
  - The local extension allowlist and unused remote features (ARC-D2).
  - The agent network path, including any private link scope (ARC-D3).
  - The machine region (ARC-D4).
  - Onboarding credentials and agent currency (ARC-D5).
  - Azure roles for the machine identity, and who on the host can request its
    tokens (ARC-D9).
- This design owns the SQL extension, SQL Server privilege and sign-in, SQL
  backup, licensing, SQL features and the SQL upload path. It adds requirements
  to the ARC decisions where a SQL host needs them.

The [shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates. This design assumes that
enterprise identity, outbound connectivity, governance and monitoring can be
provided. Their readiness is unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Instance owners consume onboarding and Azure management. Applications keep their existing SQL connections. | Platform and instance owner roles recommended. |
| Variants and prerequisites | Authentication, backup, monitoring, assessment, security and licensing features are options, not an approved catalogue. The adopting organisation supplies the estate inventory, licence position, region and network path. | Platform, security and instance owners. Agreement unverified. |
| Expectations | Availability, support hours, recovery point objective (RPO), recovery time objective (RTO), retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | The platform team is recommended to own onboarding, extension, licence setting and policy management. Instance owners keep the host, SQL Server, data, availability and recovery. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. That baseline's selection source (S-SRC-001) names the analytics
and storage guides, not a database request. The source for this design is an
open item (AR-OPEN-003). Decisions AR-D1–D10 are local recommendations, not
architecture decision records (ADRs).

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | AR-D1, AR-D8: eligibility, region and placement. | Instance support check not run. Platform and instance owners. |
| S-REQ-002 | AR-D2, AR-D3, AR-D9, AR-D10: network, privilege, authentication, encryption and audit. AR-T1, AR-T3, AR-T4, AR-T6. | Outbound, permission, sign-in and audit tests not run. Security and network. |
| S-REQ-003 | AR-D4, AR-D7, AR-D9: backup, availability, encryption and disconnection. AR-T5. | Restore, failover and disconnection tests absent. Data and service owners. |
| S-REQ-004 | AR-D5, AR-D6: licensing, optional features and cost. AR-T2. | Licence reconciliation and overhead measurement absent. Platform and finance. |
| S-REQ-005 | AR-D7, AR-D8, AR-D10 and operating model. | Runbooks, alerts and support unverified. Operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence. Engineering and security. |

## Data loss, irreversible choices and retirement

Read this before the design detail.

- **Connecting a server to Arc installs the SQL extension automatically** when
  the server has SQL Server installed
  ([automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)).
  This starts the inventory and database metadata upload. Opt out before you
  connect, unless an approval under AR-D2 and AR-D5 is recorded. See
  [the opt-out tag](#opt-out-of-automatic-installation).
- **Dropping a database deletes its automated backups at once**, whatever the
  retention period
  ([local backups](https://learn.microsoft.com/sql/sql-server/azure-arc/backup-local)).
  Keep a protected copy that this does not delete (AR-D4).
- **A second backup tool can break recovery.** Treat two tools taking log or
  differential backups of one database as unsafe, because neither set alone may
  restore. This rests on general SQL Server behaviour that is unverified here
  (AR-OPEN-015).
- **A lost encryption certificate can make backups unrestorable.** Keep a
  protected copy off the host (AR-D9).
- **Point-in-time restore does not cover loss of the host.** It creates a new
  database on the same instance
  ([point-in-time restore](https://learn.microsoft.com/sql/sql-server/azure-arc/point-in-time-restore)).
- **Long disconnection breaks the machine identity.** After 45 to 90 days
  disconnected, it expires and the agent cannot reconnect
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- **Pay-as-you-go depends on connectivity, and two pages disagree.** Plan for
  both risks (AR-OPEN-004):
  - Loss of entitlement. The licensing page says that after more than 30 days
    disconnected the subscription expires. You are then no longer authorised to
    use the software
    ([licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing)).
  - Continuing charges. The transition page says that after more than 30 days
    the service switches to recurring billing from the last known configuration.
    It backfills the previous 30 days and charges hourly until reconnection
    ([pay-as-you-go transition](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-pay-as-you-go-transition)).
    A VM ID change during such a period can cause double billing. The VM ID is
    the Virtual Machine ID property that identifies the machine to Arc.

  The transition page advises disconnecting in two cases
  ([pay-as-you-go transition](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-pay-as-you-go-transition)):

  - Before an operation that might change the VM ID, disconnect the machine (the
    Arc-enabled server) from Azure Arc. Removing only the SQL extension does not
    do this.
  - For an instance that can be offline longer than 30 days, disconnect the SQL
    Server instance. That means removing the SQL extension and its Azure
    resources
    ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).

  **Do not disconnect in either case until the procedure, licence position, effects and
  reconnection steps are verified and approved.** The effects on ESU, Microsoft
  Entra sign-in and backups are unverified. Platform, finance and instance owners
  are recommended to decide.
- **Losing connectivity can suspend or end ESU.** If the SQL extension loses
  connectivity, ESU billing stops and the subscription is suspended. Permanent
  loss through certificate expiry terminates it. You then need a new
  subscription and pay bill-back charges
  ([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
  This is a security patching risk.
- **Moving a machine can end ESU.** Moving an Arc machine with an ESU
  subscription to another Azure location ends the subscription
  ([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
- **A physical core ESU licence is hard to change.** After activation, its
  version and scope cannot be changed and its core count cannot be increased. A
  terminated licence cannot be reactivated
  ([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
  Confirm version, scope and core count before activating one.
- **Purview access policies retire on 30 October 2027.** This covers policies
  for SQL, including on Arc-enabled SQL Server 2022. After that date SQL no
  longer enforces them and removes the access they granted
  ([retirement notice](https://learn.microsoft.com/sql/relational-databases/security/purview-access-policies-retirement)).
  Find any such grants and replace them before then.

### Opt out of automatic installation

Set this tag
([automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)):

| Tag | Value |
| --- | --- |
| `ArcSQLServerExtensionDeployment` | `Disabled` |

1. Add the tag to the target subscription or resource group before you connect
   the first server. The tag also works on an Arc server resource, but that
   resource does not exist before connection.
2. If the scope already has Arc-enabled servers, wait up to 8 hours. The tag
   value is cached.
3. After connection, open the machine's **Extensions** list. It worked when
   neither `WindowsAgent.SqlServer` nor `LinuxAgent.SqlServer` is there.

The same tag name also carries the licence type for automatic installation
(`Paid`, `PAYG`, `PAYG-Recurring` or `LicenseOnly`). A tag holds one value, so a
licence value on a scope is not an opt-out. If no tag is set and you have Software
Assurance or a SQL Server subscription with available licences, Microsoft sets
newly onboarded instances to `Paid`
([automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)).
For a Cloud Solution Provider (CSP) subscription, enabling a new SQL Server
pay-as-you-go subscription requires explicit consent to recurring billing.
For automatic deployment, Microsoft documents the `PAYG-Recurring` tag value.
Confirm the intended scope before applying it. Changing registered consent
requires reinstalling the extension. Check the licence type and, where
applicable, the consent record on each host.
[Recurring billing consent](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-pay-as-you-go-transition).

The workflow checks for the tag on the subscription first, then the resource
group, then the resource
([automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)).
So a licence value on a wider scope may override `Disabled` on a resource group
or a server. This effect is an inference and is not tested. If you rely on
`Disabled` on a resource group or a server, confirm that no wider scope has a
licence value for this tag.

## Platform architecture

### Topology and flows

Logical view, version 0.4, 2026-12-08, guidance maturity, owner unverified. It
shows the application connection and the separate outbound paths for Arc management and SQL reporting. Editable source:
[sql-server-enabled-by-azure-arc-platform-logical.mmd](../../diagrams/sql-server-enabled-by-azure-arc-platform-logical.mmd).
Solid arrows are primary flows. Dotted arrows are optional or conditional flows.
The diagram shows the proposed host and service connections.

```mermaid
flowchart LR
  clients["Application clients"]
  subgraph host["Customer-operated SQL Server host"]
    agent["Connected Machine agent"]
    ext["Azure extension for SQL Server"]
    sql["SQL Server instance"]
  end
  egress["Approved outbound route"]
  subgraph azure["Azure management services"]
    arm["Arc management"]
    dps["Arc data processing service"]
  end

  clients -->|"Connect to database"| sql
  agent -.->|"Install unless opted out"| ext
  ext -->|"Read inventory and usage"| sql
  agent -->|"Open HTTPS connection"| egress
  ext -->|"Send SQL reports"| egress
  egress -->|"Exchange management requests"| arm
  egress -->|"Upload inventory and usage"| dps
```

Text view: applications connect to SQL Server as before. The agent and extension
on the host need only outbound HTTPS on TCP 443
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
Inventory, including database metadata, is uploaded every hour. Usage data is
uploaded every 12 hours
([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)).
Operators manage the Azure resources, and some operations act on the host
(AR-T1). Azure also installs the extension without a separate request, unless you
opt out.

#### Network constraints

For direct or enterprise-proxy egress, allow the destinations below for the features in use. With [Azure Arc gateway](https://learn.microsoft.com/azure/azure-arc/servers/arc-gateway) in Azure public cloud, Microsoft lists the SQL extension among the scenarios covered by the gateway. The extension still needs to reach the data processing service. Confirm a recent usage upload over the chosen route. Check SQL sign-in and monitoring paths separately.

| Destination | When | Source |
| --- | --- | --- |
| `*.<region>.arcdataservices.com`, TCP 443. This is the data processing service for inventory and usage upload. Remove the spaces from the region name, for example `eastus2`. US Government Virginia uses `*.<region>.arcdataservices.azure.us`. | Always, for every instance | [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites) |
| `aka.ms` and `*.web.core.windows.net` | Always | [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites) |
| The Connected Machine agent endpoints | Always | [agent network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements) |
| `login.microsoftonline.com`, `login.microsoft.com`, `enterpriseregistration.windows.net`, `graph.microsoft.com`, and your vault URL if you use certificates | Microsoft Entra authentication | [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites) |
| `global.handler.control.monitor.azure.com`, `*.handler.control.monitor.azure.com`, `<log-analytics-workspace-id>.ods.opinsights.azure.com`, `*.ingest.monitor.azure.com` | Best practices assessment | [security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview) |

- The `*.<region>.arcdataservices.com` endpoints allow TLS 1.2 or 1.3 only
  ([agent network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements)).
- Do not treat the data processing endpoint as a monitoring option. If it is
  blocked, usage upload fails, with the pay-as-you-go risks described above.
  Monitoring (preview) uses the same domain
  ([monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring)).
- The `*.web.core.windows.net` wildcard is broad. Record it as a risk, and narrow
  it only where a Microsoft source supports the narrower names.
- Private Link cannot be used for the data processing service
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
  A design therefore cannot be private end to end. This limit is about that
  service. Decide the agent's own traffic under ARC-D3.
- Microsoft Entra authentication does not use the Arc agent proxy setting. If the
  host needs a proxy, set the machine-level WinHTTP proxy
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)):

  ```console
  netsh winhttp set proxy proxy-server="<http://proxyserver:port>"
  ```

- Check that usage reaches Azure. **Last Usage Upload Time** in the Azure portal
  shows a recent time
  ([licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| SQL Server instance and host | Database engine and data, S-REQ-001/003. | Existing SQL clients. Host, patching and recovery stay with the owner. | Instance owner. |
| Agent and SQL extension | Connect the host and instance to Azure, S-REQ-001/002. | Outbound HTTPS. Local rights listed under AR-D2. Agent controls from the Arc-enabled servers design. | Platform. |
| Azure resources | Inventory and management, S-REQ-005. | Instance resource type `Microsoft.AzureArcData/sqlServerInstances` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.azurearcdata/sqlserverinstances)). Register `Microsoft.HybridCompute` and `Microsoft.AzureArcData` ([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)). | Platform. |
| Identity and certificate | Sign-in, S-REQ-002. | Microsoft Entra ID. Azure Key Vault for SQL Server 2022 (AR-D3), under the [Key Vault standard](../../standards/key-vault.md). | Identity, security and platform. |
| Monitoring and security features | Operations, S-REQ-004/005. | Optional agents and workspace (AR-D6, AR-D10). | Monitoring and security. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | The enterprise team supplies subscription, resource groups and policy scope. The platform team places resources (AR-D8). | Placement and region unverified. |
| Identity | The identity team provides installation and administrator identities. Security reviews Azure roles. | Role design and emergency access unverified. |
| Networking | The network team provides outbound rules and proxy. The platform team tests each host. | Rules for the chosen region and end-to-end tests absent. |
| Governance | Governance sets tags and exceptions, including the public upload path. | Policy assignment and exception unverified. |
| Monitoring | The monitoring team provides workspace and alert routing. The platform team watches agent and extension health. | Signals, retention and support hours unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

| ID | Requirements | Recommended choice and trade-off | Owner |
| --- | --- | --- | --- |
| AR-D1 | S-REQ-001 | Check each instance against the current support pages before onboarding, and record the features it can use. Costs an inventory exercise. | Platform and instance owner. |
| AR-D2 | S-REQ-002 | Agree outbound rules, the public upload path, host privileges and host-side agent controls before onboarding. Prefer least privilege mode where available. | Security and network. |
| AR-D3 | S-REQ-002 | Use Microsoft Entra authentication where supported, and require encrypted connections for all sign-in methods. Older clients may need changes. | Identity and security. |
| AR-D4 | S-REQ-003 | Keep an established backup and high availability design as the source of recovery. Give each database exactly one owner of log and differential backups. Arc automated backups (preview) are an option only where no other tool takes those backups. | Data owner and instance owner. |
| AR-D5 | S-REQ-004 | Choose the licence type deliberately for each host, including hosts where the extension was installed automatically, and reconcile it with the bill. | Platform and finance. |
| AR-D6 | S-REQ-004/005 | Approve each monitoring, assessment and security feature separately, and turn off what is not approved. Less telemetry means less central insight. | Platform, security and finance. |
| AR-D7 | S-REQ-003/005 | Alert on disconnection and failed operations, restore connection promptly and keep extensions current. Adds an operational duty. | Operations. |
| AR-D8 | S-REQ-005 | Place each host and its SQL resources in an agreed region and resource group before onboarding. Later moves need review. | Platform. |
| AR-D9 | S-REQ-002/003 | Encrypt database files and backups, and hold certificate copies off the host. Keep at least one immutable or offline backup copy. Adds key custody and restore testing. | Security and data owner. |
| AR-D10 | S-REQ-002/005 | Audit Azure management actions and SQL Server sign-ins and privilege changes. Adds storage, review and alert work. | Security and operations. |

### Eligibility and placement (AR-D1, AR-D8)

- Give the Arc-enabled server and the SQL Server resource the same region. Both
  need it to onboard and work
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  Choose a region on that page's supported list.
- Keep all nodes of a failover cluster instance in one resource group
  ([failover cluster support](https://learn.microsoft.com/sql/sql-server/azure-arc/support-for-fci)).
- Do not plan to install the agent and extension during sysprep image creation.
  That is not possible
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
- Check host headroom. The recommended minimum is 2 cores and 512 MB of
  available RAM
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).

### Host privilege and onboarding identity (AR-D2)

- The installing user or service principal needs local administrator rights. The
  SQL Server service account must be `sysadmin` on each instance
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
- The extension fails to provision if hardening removes or restricts the
  `NT AUTHORITY\SYSTEM` login
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
  Least privilege mode needs that login too
  ([least privilege](https://learn.microsoft.com/sql/sql-server/azure-arc/configure-least-privilege)).
  Reconcile this with the host hardening baseline first.
- Least privilege mode is on by default in extension version 1.1.3453.436, and in
  1.1.3518.465 and later. It is not supported on Linux
  ([least privilege](https://learn.microsoft.com/sql/sql-server/azure-arc/configure-least-privilege)).
  The overview settings table shows the default as Disabled
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  This conflict is open (AR-OPEN-013). Check the mode on each host: the
  **Microsoft SQL Server Extension Service** runs as
  `NT SERVICE\SqlServerExtension` when it is on.

#### Local extension allowlist

On each production host, set a local extension allowlist (ARC-D2). An allowlist
blocks every extension that it does not name
([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
**The Arc-enabled servers design's example allows only the Azure Monitor agent,
so it blocks the SQL extension.** Put every approved type in one list:

| Host needs | Windows | Linux |
| --- | --- | --- |
| SQL extension (required) | `Microsoft.AzureData/WindowsAgent.SqlServer` | `Microsoft.AzureData/LinuxAgent.SqlServer` |
| Azure Monitor agent (only if approved) | `Microsoft.Azure.Monitor/AzureMonitorWindowsAgent` | `Microsoft.Azure.Monitor/AzureMonitorLinuxAgent` |

Names come from the
[automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)
and [removal](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)
pages and
[extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions).
Defender for Cloud deploys its own extensions. Confirm their current types before
you approve it (unverified, AR-OPEN-015).

For a Windows host that needs only the SQL extension:

```bash
azcmagent config set extensions.allowlist "Microsoft.AzureData/WindowsAgent.SqlServer"
azcmagent config list
```

- Do not list Run Command or script extensions unless approved. Run Command on
  Arc-enabled servers (preview) is blocked through the allowlist or block list
  ([Run Command](https://learn.microsoft.com/azure/azure-arc/servers/run-command)).
- It worked when the SQL extension provisions and can be updated, and a Run
  Command request is refused. This test has not been run (AR-OPEN-015).
- Keep the Azure role limits as well.

#### Onboarding identity

The onboarding role alone is not enough to install the SQL extension. The user or
service principal needs
([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)):

- Read permission on the subscription.
- On the resource group, the Azure Connected Machine Onboarding role.
- On the resource group, these actions:
  - `Microsoft.AzureArcData/register/action`
  - `Microsoft.HybridCompute/machines/extensions/read`
  - `Microsoft.HybridCompute/machines/extensions/write`
  - `Microsoft.Resources/deployments/validate/action`

Microsoft suggests built-in roles such as Contributor or Owner. This design
instead recommends a dedicated identity with a custom role for the extra actions,
which is narrower but needs upkeep. Issue a short-lived credential from a secret
store. Never put it in images or scripts, and revoke it after each wave (ARC-D5).

### Authentication and encryption (AR-D3)

- Microsoft Entra authentication needs SQL Server 2022 or later
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  Older instances keep their existing authentication controls.
- Setup differs by version:

| Version | Method and directory permissions |
| --- | --- |
| SQL Server 2022 | An application registration and a certificate in Azure Key Vault, which the agent downloads to the host. Microsoft Graph application permissions `Directory.Read.All`, or `Application.Read.All`, `Group.Read.All` and `User.Read.All`, with admin consent. The host's managed identity gets Key Vault Certificate User and Key Vault Secrets User ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)). |
| SQL Server 2025 on Windows | The server's managed identity, with `User.Read.All`, `GroupMember.Read.All` and `Application.Read.All`. A Privileged Role Administrator or higher grants them. The 2022 portal steps do not apply ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial), [managed identity setup](https://learn.microsoft.com/sql/sql-server/azure-arc/microsoft-entra-authentication-with-managed-identity)). |

- Changing the Microsoft Entra admin in the portal leaves the previous login as
  `sysadmin` until someone drops it
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
  Add that removal to the admin change procedure.

Before enabling Entra authentication, agree these controls:

- Confirm the permissions above for your version, and who grants consent. Setup
  for Linux hosts is not covered here (AR-OPEN-014).
- Treat the machine identity grant under ARC-D9: scope it, give it an owner and
  review it. Restrict who on the host can request tokens, because such a process
  could use the grant to read the certificate.
- Give the host identity read access to its certificate only. Use a separate
  certificate per host, or record why hosts share one. A role on a shared vault
  reaches every certificate in it, so plan vaults accordingly.
- Meet the [Key Vault standard](../../standards/key-vault.md) for that vault,
  including private access, role-based access control, purge protection and
  audit logs.
- Name a rotation owner and alert before expiry. Treat expiry as a likely loss of
  Entra sign-in until tested.
- Approve the vault network path under GR-001, and test it from the host.
- Restrict local administrator access, because the host holds a copy of the
  certificate.

#### Encrypted connections

Microsoft Entra connections are always encrypted. SQL and Windows authenticated
connections do not require encryption
([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
To meet GR-002 on each instance:

1. Install a server certificate from an authority that clients trust, and name a
   renewal owner. A self-signed certificate does not protect against server
   spoofing
   ([connection encryption](https://learn.microsoft.com/sql/database-engine/configure-windows/configure-sql-server-encryption)).
2. Set **Force Encryption** to **Yes** and restart the SQL Server service. Plan
   the outage. The linked page covers Windows. Linux uses `mssql-conf`.
3. Make clients validate the certificate. Do not set `TrustServerCertificate`,
   even where Microsoft's tutorial offers it for a self-signed certificate.
4. Use TLS 1.2 or higher on the host
   ([agent network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements)).
5. Check the result with this query. It passes when every row shows `TRUE`.

```sql
USE [master];
GO

SELECT DISTINCT (encrypt_option)
FROM sys.dm_exec_connections
WHERE net_transport <> 'Shared memory';
GO
```

### Backup and availability (AR-D4)

Automated backups are in preview
([local backups](https://learn.microsoft.com/sql/sql-server/azure-arc/backup-local)).
Point-in-time restore is also in preview, although some feature tables omit the
label
([point-in-time restore](https://learn.microsoft.com/sql/sql-server/azure-arc/point-in-time-restore)).
Do not depend on either for production recovery without explicit approval.

Automated backups have these limits
([local backups](https://learn.microsoft.com/sql/sql-server/azure-arc/backup-local)):

- They are off by default.
- They go to local storage or network shares. Automatic backup to URL is not
  available.
- Retention is between 1 and 35 days.
- Databases not in the full recovery model are skipped.
- They are not supported on any instance that hosts an availability group
  replica.
- They are not supported on failover cluster instances.
- The licence must be Software Assurance, a SQL Server subscription or
  pay-as-you-go, not licence only.

Automated backups and point-in-time restore are Windows only
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
Point-in-time restore is also not supported on failover cluster instances
([failover cluster support](https://learn.microsoft.com/sql/sql-server/azure-arc/support-for-fci)).
It needs backups taken by this automated backup feature
([point-in-time restore](https://learn.microsoft.com/sql/sql-server/azure-arc/point-in-time-restore)).

Rules for every database, whichever tool backs it up:

- Do not enable Arc automated backups where another tool takes log or
  differential backups.
- Make any extra full backup copy-only.
- Prove by restore test that the chosen tool's files alone recover the database
  to a point in time.
- Copy backup files off the host and its site, and protect them as AR-D9
  describes.

These rules rest on general SQL Server backup behaviour. The source is not yet
recorded (AR-OPEN-015).

Arc management of high availability is limited:

- From the Azure portal, only planned manual failover of an availability group
  is available. Arc features do not support availability groups on failover
  cluster instances
  ([availability groups](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-availability-group)).
- The portal view of a failover cluster instance can be stale until the next
  hourly upload
  ([failover cluster support](https://learn.microsoft.com/sql/sql-server/azure-arc/support-for-fci)).
  Confirm cluster state on the cluster itself during an incident.

### Data at rest and backup custody (AR-D9)

- Choose database encryption for each instance, such as transparent data
  encryption or host volume encryption, and confirm edition and version support.
- Encrypt backups. Back up each encryption certificate and private key, store
  the copy off the host, and test a restore on a different server.
- Keep at least one immutable or offline backup copy that host and instance
  accounts cannot delete.

### Licensing and cost (AR-D5)

| Licence type | Billing | Free passive instances | ESU | Automated backups and restore | Monitoring and best practices assessment |
| --- | --- | --- | --- | --- | --- |
| Pay-as-you-go | Software billed through Azure by usage | Can be free | Eligible | Licence eligible | Licence eligible |
| Software Assurance or SQL Server subscription | Licence already held. Usage is reported on a free hourly meter | Can be free | Eligible | Licence eligible | Licence eligible |
| Licence only | Azure charges unverified | Not eligible | Not eligible | Not available | Not available |

Eligibility by licence is not the whole test. Version, edition and operating
system limits also apply. From
[licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing):

- The licence type must be supplied when the extension is installed.
- Usage metered on virtual cores has a minimum of four cores for each operating
  system environment. Standard edition is billed for at most 24 virtual cores.
- A physical core licence with unlimited virtualisation has a minimum of 16
  physical cores. It is for Enterprise edition only. It is not available to
  virtual machines on listed providers' infrastructure, and attempting it there
  results in virtual core charges. It is a separate Azure resource, billed
  independently of the hosts.
- Passive availability group and failover cluster instances can be free with
  Software Assurance or pay-as-you-go. Passive instances for log shipping or
  mirroring are not detected automatically.
- On Linux with pay-as-you-go, passive instances are not detected, so all are
  billed as active.
- Pay-as-you-go tolerates up to 30 consecutive days of disconnection without
  affecting billing accuracy.

ESU needs active Software Assurance or pay-as-you-go billing. Subscribing after
ESU support starts adds a charge back to the start of the current ESU year. ESUs
install automatically only where automatic updates are enabled. Otherwise,
download and install them yourself
([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
Current prices are unverified.

### Monitoring, assessment and security features (AR-D6)

Check these after onboarding and turn off what is not approved:

- Monitoring is in preview, free during preview, with no price set for later. The
  portal turns it on by default once its prerequisites are met. It does not
  support failover cluster instances
  ([monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring)).
  To turn it off, open **Performance Dashboard (preview)** on the SQL resource,
  select **Configure** and turn collection off.
- Monitoring prerequisites include Windows newer than Windows Server 2012 R2,
  Standard or Enterprise edition, SQL Server 2016 SP1 or later, and Software
  Assurance or pay-as-you-go
  ([monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring)).
- Migration assessment runs automatically
  ([data collection](https://learn.microsoft.com/sql/sql-server/azure-arc/data-collection)).
  It is enabled by default and can be disabled for each instance
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  The procedure to disable it is not recorded here.
- Defender for Cloud and best practices assessment need the Azure Monitor agent
  and a Log Analytics workspace
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  Include their cost and data flows in the approval. Best practices assessment
  installs the agent if it is absent, and does not set its proxy
  ([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)).
  It is not available with a licence only type.
- Microsoft states the service does not collect personal or end-user identifiable
  information, or store customer data
  ([data collection](https://learn.microsoft.com/sql/sql-server/azure-arc/data-collection)).
  Database metadata is still uploaded, so review it against classification and
  residency needs.

### Currency, health and disconnection (AR-D7)

- Only extensions released within the last 12 months are supported
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
  Decide whether extensions upgrade automatically, and alert on version age.
- A disconnected server cannot get Microsoft Entra tokens, and services that
  depend on them are disrupted. Resource Health alerts can report the
  disconnection
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
  Test what applications and sign-ins do while disconnected, and agree a
  re-onboarding procedure for expired identities.
- Escalate a continuing disconnection well before day 30 and before identity
  expiry. The adopting organisation supplies the number of days.
- Alert on failed or missing backups, extension provisioning failure and backup
  disks filling. Signal sources are unverified.
- Treat ESU suspension as a security patching incident.

### Audit logging (AR-D10)

- Export the Azure Activity Log, and alert on Run Command use, extension changes
  and role changes. Test that each action produces a record.
- Use SQL Server Audit or an equivalent for failed sign-ins and changes to
  `sysadmin` membership.
- The adopting organisation supplies retention and destination. Keep records
  where host and instance administrators cannot delete them.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Manage SQL Server without Azure Arc | AR-D1 | Keeps existing tooling and avoids the Azure upload path. Forgoes Arc features and Azure-billed options. |
| Move the database to an Azure service | AR-D1 | A migration, outside this design. See the [Azure SQL platform](azure-sql-platform.md). |
| Arc automated backups (preview) or existing backup tooling | AR-D4 | Choose one per database. Automated backups add Arc point-in-time restore (preview), within the limits above. |
| SQL or Windows authentication | AR-D3 | Needed for older instances. Encryption must be enforced separately. |

## Security and threat model

Assets include database data and metadata, host administrator access, the
authentication and encryption certificates, onboarding credentials, Azure role
assignments, backup files, audit records and licence settings. Trust boundaries
are operator-to-Azure, Azure-to-host, host-to-outbound-network and
application-to-instance. A formal threat model and risk acceptance are missing.
The security owner leads that work.

Apply the current baseline below. Licensing-specific financial decisions remain owner responsibilities.

| Risk | Requirements and controls | Recommended mitigation | Test and residual risk |
| --- | --- | --- | --- |
| AR-T1: an Azure role gains full control of a host. Run Command (preview) runs scripts as Local System or root, with full access to the host and its instances ([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)). Other extensions may also run privileged code. | S-REQ-002. GR-004, GR-005 | Limit and review roles. Use time-bound access. Set the local extension allowlist and disable unused remote features (ARC-D2). Audit use (AR-D10). Security owner. | Test denied access and blocked extensions. Evidence absent. A compromised privileged identity remains. |
| AR-T2: unexpected charges or loss of entitlement | S-REQ-004. No guardrail | Review licence type, passive instances, ESU and disconnection. Platform and finance. | Reconciliation not run. Metering disputes remain. |
| AR-T3: stale or excessive SQL privilege | S-REQ-002. GR-004, GR-005 | Use least privilege mode, remove old admin logins, review logins periodically and audit `sysadmin` changes. Security and instance owner. | Login review absent. Linux hosts cannot use least privilege mode. |
| AR-T4: interception or exposure on outbound and client paths | S-REQ-002. GR-001, GR-002 | Restrict outbound destinations, enforce encryption with certificate validation, and record the public upload path as an exception. Network and security. | Path and TLS tests absent. The public upload path remains. |
| AR-T5: lost data or backups, including after a dropped database or a compromised host | S-REQ-003. GR-008 for recovery, GR-002 for encryption | One backup owner per database, an immutable or offline copy, certificate copies off the host, tested restores. Data owner. | Restore tests absent. Data loss between backups remains. |
| AR-T6: a leaked onboarding credential registers unwanted machines (ARC-T2) | S-REQ-002. GR-006 for secret custody | Dedicated, narrowly scoped, short-lived identity, revoked after each wave. Platform and security. | Revocation test absent. Misuse within the credential lifetime remains. |

Residual-risk acceptance and accountable risk owners are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| S-REQ-001–006 | The [Arc SQL operating pattern](../../patterns/data/sqlserver-arc.md) exists as guidance. | The profile supplies an operating design. Onboarding automation, feature configuration and runtime evidence remain open. |

## Well-Architected Framework and evidence

Platform assessment only, not certification, against the
[WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | S-REQ-003. AR-D4, AR-D7, AR-D9 | Arc does not replace backup or high availability. Restore and disconnection tests absent. |
| Security | S-REQ-002. AR-D2, AR-D3, AR-D9, AR-D10 | Central management widens the reach of Azure roles. Threat model and tests missing. |
| Cost Optimization | S-REQ-004. AR-D5, AR-D6 | Licence, ESU and telemetry charges need reconciliation. Prices unverified. |
| Operational Excellence | S-REQ-005. AR-D7, AR-D8, AR-D10 | Extension currency and connection health add work. Candidate [operating pattern](../../patterns/data/sqlserver-arc.md) and [operations runbook](../../runbooks/sql-server-enabled-by-arc-operations.md) exist, untested. |
| Performance Efficiency | S-REQ-004. AR-D1 | Agent and extension overhead on the host is not measured. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Instance owner or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Follow the [onboarding order](#onboarding-order). Onboard in waves with a short-lived credential. | Supply inventory, licence position and hardening constraints. Test applications. | Intake and acceptance unverified. |
| Operations | Watch agent and extension health, versions, backups, backup disks, features, audit alerts and charges. | Own database health, backups, patching and recovery. | Candidate runbooks exist (untested). Alerts and support hours missing. |
| Change and transition | Review extension updates, region or resource group moves, VM ID changes, long outages and licence changes. | Test and approve. Plan rollback. | No change plan. Check ESU and billing effects first. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review date. | Risk owner accepts explicitly. | No exceptions or approvals recorded. |
| Offboarding | Follow the [offboarding order](#offboarding-order). | Confirm recovery, sign-in, patching, licensing and access do not depend on Arc. | Procedure not exercised. |

### Onboarding order

This order is a design recommendation. It has not been exercised.

1. Get approval from the platform, security, finance and instance owners for
   eligibility, region, licence type, network paths and optional features. Pass:
   each is recorded.
2. On each instance, record logins, permissions and database objects. Check the
   `NT AUTHORITY\SYSTEM` login and database states with the queries in the
   [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites).
   Pass: the record is stored off the host.
3. [Opt out of automatic installation](#opt-out-of-automatic-installation). Pass:
   the tag shows on the scope.
4. Register `Microsoft.HybridCompute` and `Microsoft.AzureArcData`, and set up the
   [onboarding identity](#onboarding-identity). Pass: both providers show as
   registered and the identity has only the listed permissions.
5. Open the [network paths](#network-constraints). Pass: a test from the host
   reaches each destination.
6. Connect the server with the
   [Arc-enabled servers onboarding steps](../compute/azure-arc-enabled-servers-platform.md#onboard-a-server).
   Set the [local extension allowlist](#local-extension-allowlist) before the
   connect step. Pass: the machine shows Connected and has no SQL extension.
7. Install the SQL extension with the chosen licence type. For a server already
   connected, follow
   [Connect your SQL Server to Azure Arc on a server already enabled by Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/connect-already-enabled).
8. Verify the result. Pass: all of these are true:
   - The SQL extension is provisioned.
   - The **SQL Server - Azure Arc** resource is visible.
   - The licence type is the approved one. For CSP pay-as-you-go, the extension records consent to recurring billing.
   - Least privilege mode is on where supported.
   - Unapproved features are off (AR-D6).
   - **Last Usage Upload Time** is recent.
9. Revoke the onboarding credential after the wave.

### Offboarding order

The order is a design recommendation. The effect of each step on ESU and
pay-as-you-go charges is unverified (AR-OPEN-015), except where stated.

1. Confirm that another valid licence covers each instance that stays running, or
   shut the instance down. Move backups and sign-ins off Arc features. Arrange
   other security updates before cancelling ESU.
2. Unsubscribe ESU on every host in scope, physical or virtual. Only then
   terminate any physical core ESU licence, and only if no remaining host needs
   it. A terminated licence cannot be reactivated. Terminating it first leaves the
   virtual machines subscribed and billed individually
   ([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
3. Review any SQL Server physical core licence resource, and deactivate it if no
   remaining host needs it. Turn off monitoring, assessment and Defender for
   these hosts.
4. Add `ArcSQLServerExtensionDeployment` = `Disabled` to the Arc server resource
   or a wider scope, and keep it there. If you rely on `Disabled` on a resource
   group or a server, confirm that no wider scope has a licence value for this
   tag ([check order](#opt-out-of-automatic-installation)). The removal page also says to add it to
   the SQL Server resource before uninstalling
   ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
   That resource is deleted in step 6, so its tag alone is not enough.
   If the subscription or resource group already has Arc-enabled servers, the tag
   may take up to 8 hours to take effect. Wait before you uninstall
   ([automatic connection](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-autodeploy)).
5. Uninstall the extension.
6. Delete the **SQL Server - Azure Arc** resource and its dependent resources in
   Azure. This needs the Contributor role
   ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
7. Review what stays on the instance. Tables created by the agent remain. Without
   least privilege mode, the `SYSTEM` login must be removed manually, including
   from each user database
   ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
   **Warning:** removing this login may cause an outage. First check availability
   group, failover cluster and other software dependencies. Compare with the
   onboarding record and remove only what Arc added. If you cannot tell where a
   login or object came from, leave it. Rehearse on a non-production host.
8. After confirming that sign-ins have moved, remove Entra logins that are no
   longer needed, the application registration or its credential, directory
   permissions, the vault certificate, the host's certificate copy and the vault
   role grants. Remove a shared item, such as the application registration,
   credential, directory permissions or vault certificate, only if no remaining
   host uses it.
9. Remove the Azure Monitor agent if nothing else uses it, then leftover Arc
   resources and role assignments. Handle the server itself under the
   Arc-enabled servers design.
10. Check the next bill to confirm that charges stopped.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify Arc identities, host and SQL privileges and onboarding secrets. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify host and SQL audit events, independent backups and upload destinations. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify extension support, reviewed remote changes and privilege drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| S-REQ-001–006 | [Operating pattern](../../patterns/data/sqlserver-arc.md) and [runbook](../../runbooks/sql-server-enabled-by-arc-operations.md) exist. No Terraform component is supplied. | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is the composition location, not a verified root for this service. | No deployment or test evidence. Engineering owner. |

The instance resource is documented for Terraform with the AzAPI provider
([template reference](https://learn.microsoft.com/azure/templates/microsoft.azurearcdata/sqlserverinstances)).
That does not make Terraform the recommended way to onboard a host. The
onboarding method is undecided (AR-OPEN-002). No Azure Verified Module or
`azurerm` resource for the instance or extension has been verified. This
repository has no module for the service.

The [Arc SQL standard](../../standards/sql-server-enabled-by-arc.md) defines the service requirements. The [Key Vault standard](../../standards/key-vault.md) applies to the
certificate vault.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| S-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Not found for this service. | Not found. | Not evidenced. | Review outbound rules, vault path and the public upload exception manually. Network and security. |
| S-REQ-002/003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Check host, instance, connection and backup encryption. Azure resource checks cannot see these alone. Security. |
| S-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Verify tag support and values on the Arc resources. Governance and engineering. |

Manual review is not an implemented control.

## Promotion gates and acceptance

The [shared baseline](selection-platform-common.md) gates apply: design,
architecture approval, deployable and environment verification. All are open and
no reviewer acceptance is recorded.

## Validation checklist

- [ ] Check sources and set `sources_checked`.
- [ ] Agree requirements, measurable criteria, contract and owners.
- [ ] Confirm support for each instance, host and feature.
- [ ] Test outbound paths, permissions, blocked extensions, sign-in, encryption
  and audit records.
- [ ] Test restore, including on another server, failover and disconnection
  behaviour.
- [ ] Reconcile licence settings, ESU and feature charges.
- [ ] Exercise onboarding and offboarding on a non-production host.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| AR-OPEN-001 | Confirm eligibility, network paths and billing for each instance. | Instance, network and licence owners |
| AR-OPEN-002 | Choose the onboarding method and establish deployment and policy coverage. | Engineering and policy owners |
| AR-OPEN-003 | Record the requirement source, target estate, service targets and accountable owners. | Repository and platform owners |
| AR-OPEN-004 | Unresolved conflict on pay-as-you-go after more than 30 days disconnected: the licensing page says it expires, the transition page says recurring billing continues. The transition page also puts certificate expiry at day 30, unlike the 45 to 90 days above. | Evidence verifier and finance |
| AR-OPEN-005 | Automated backups and point-in-time restore are preview, and some tables omit the label for restore. Recheck status before use. | Evidence verifier |
| AR-OPEN-006 | Unverified: how to enforce TLS 1.2 on the instance. | Evidence verifier and network |
| AR-OPEN-007 | Unverified: encryption, customer-managed keys and data residency for inventory and telemetry held in Azure. | Evidence verifier and security |
| AR-OPEN-008 | Unverified: service level agreement, backup and regional failover of Arc resource configuration, and billing and Entra authentication during an Azure regional outage. | Evidence verifier and operations |
| AR-OPEN-009 | Unverified: recovery objectives and file encryption for automated backups. | Evidence verifier and data owner |
| AR-OPEN-010 | Unverified: retirement dates for extension versions and for SQL Server versions in Arc, and current prices for pay-as-you-go, ESU, Defender for SQL and Log Analytics. | Evidence verifier and finance |
| AR-OPEN-011 | Closed for extracts: no statement is marked unquoted. A full source check is still needed. | Evidence verifier |
| AR-OPEN-012 | Closed: automatic installation, the opt-out tag and the automatic licence type are documented above. Testing the opt-out is still needed. | Evidence verifier and platform |
| AR-OPEN-013 | Conflict: the least privilege page says the mode is on by default from listed versions. The overview settings table shows Disabled. | Evidence verifier and security |
| AR-OPEN-014 | Narrowed: Windows setup for SQL Server 2022 and 2025 is recorded. Linux setup and testing are open. | Evidence verifier and identity |
| AR-OPEN-015 | Unverified: SQL Server backup chain behaviour, dependencies on the `SYSTEM` login, Defender extension types, a test of local Run Command blocking, and billing effects of offboarding steps. | Evidence verifier and operations |

## Related artefacts and sources

Sources are linked where used. See also the
[Arc-enabled servers platform](../compute/azure-arc-enabled-servers-platform.md),
[shared baseline](selection-platform-common.md),
[Azure SQL platform](azure-sql-platform.md),
[Key Vault standard](../../standards/key-vault.md),
[ADR catalogue](../../standards/decisions/README.md),
[pattern catalogue](../../pattern-catalogue.md#data-sqlserver-arc) and
[data patterns](../../patterns/data/README.md). No service guide or consuming
workload design has been identified.
