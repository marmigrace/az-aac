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
| Status and version | Design, 0.3 |
| Domain | Data; dependencies on compute, networking, identity, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

Most product statements here rest on quoted extracts from the cited Microsoft
Learn pages. The pages were not opened while writing, so `sources_checked` is
empty. Statements marked **(unquoted)** come from a source review of the linked
page, but no extract is recorded in the
[claims file](../../../sources/claims/sql-server-enabled-by-azure-arc-platform.yaml).
Treat them as unverified (AR-OPEN-011). The shared baseline's statement that
sources were checked does not extend to this document.

## Business need and platform outcome

A repeatable way to manage SQL Server instances that run outside Azure is
recommended for teams that operate them. The service extends Azure services to
those instances
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)). No
business case, baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use this design for SQL Server instances that stay on infrastructure outside
Azure and need Azure-based inventory, licensing or management. SQL Server 2014
and later is supported
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
The design does not move or host a database, and it is not a migration, schema
or high availability design. For migration paths, start with Microsoft's
[migration overview](https://learn.microsoft.com/sql/sql-server/azure-arc/migration-overview).
The [databases selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
has no option for this service, so treat it as a candidate that needs
architecture review.

Arc does not currently support these configurations (unquoted;
[overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview),
[prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)):

- SQL Server in containers.
- SQL Server Business Intelligence edition.
- SQL Server in Azure virtual machines.

SQL Server must be 64-bit, and a Windows host needs Windows Server 2016 or later
(unquoted;
[prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).

Linux hosts get much less. They lack best practices assessment, automated
backups, point-in-time restore, Defender, monitoring and automatic updates
(unquoted;
[overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)). They
also lack least privilege mode (AR-D2), and passive instances are billed
differently (AR-D5).

The [Arc-enabled servers design](../compute/azure-arc-enabled-servers-platform.md)
is a prerequisite, because both designs use the same Connected Machine agent. It
is an outline, and none of its choices is accepted. The boundary is:

- That design owns Azure scopes and who is effectively a local administrator
  (ARC-D1), the local extension allowlist and unused remote features (ARC-D2),
  the agent network path including any private link scope (ARC-D3), the machine
  region (ARC-D4) and onboarding credentials and agent currency (ARC-D5).
- This design owns the SQL extension, SQL Server privilege and sign-in, SQL
  backup, licensing, SQL features and the SQL upload path. It adds requirements
  to the ARC decisions where a SQL host needs them.

The [shared baseline](selection-platform-common.md) provides S-REQ-001–006,
operating obligations, control gaps and gates. Assume enterprise identity,
outbound connectivity, governance and monitoring can be provided; their
readiness is unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Instance owners consume onboarding and Azure management. Applications keep their existing SQL connections. | Platform and instance owner roles recommended. |
| Variants and prerequisites | Authentication, backup, monitoring, assessment, security and licensing features are options, not an approved catalogue. Estate inventory, licence position, region and network path are inputs the adopting organisation supplies. | Platform, security and instance owners; agreement unverified. |
| Expectations | Availability, support hours, RPO, RTO, retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Platform recommends onboarding, extension, licence setting and policy management; instance owners keep the host, SQL Server, data, availability and recovery. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. That baseline's selection source (S-SRC-001) names the analytics
and storage guides, not a database request; the source for this design is an
open item (AR-OPEN-003). Decisions AR-D1–D10 are local recommendations, not
ADRs.

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | AR-D1, AR-D8: eligibility, region and placement. | Instance support check not run; platform and instance owners. |
| S-REQ-002 | AR-D2, AR-D3, AR-D9, AR-D10: network, privilege, authentication, encryption and audit; AR-T1, AR-T3, AR-T4, AR-T6. | Outbound, permission, sign-in and audit tests not run; security and network. |
| S-REQ-003 | AR-D4, AR-D7, AR-D9: backup, availability, encryption and disconnection; AR-T5. | Restore, failover and disconnection tests absent; data and service owners. |
| S-REQ-004 | AR-D5, AR-D6: licensing, optional features and cost; AR-T2. | Licence reconciliation and overhead measurement absent; platform and finance. |
| S-REQ-005 | AR-D7, AR-D8, AR-D10 and operating model. | Runbooks, alerts and support unverified; operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence; engineering and security. |

## Data loss, irreversible choices and retirement

Read this before the design detail.

- **Connecting a server to Arc may install the SQL extension automatically.**
  The removal page tells you to opt out of automatic installation with a tag
  ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
  An unplanned installation would start the inventory and database metadata
  upload and apply a licence setting before anyone approves them. Before any SQL
  host is connected, apply the opt-out tag or record an approval under AR-D2 and
  AR-D5. The conditions for automatic installation, and the licence type it
  sets, are unverified (AR-OPEN-012).
- **Dropping a database deletes its automated backups at once**, whatever the
  retention period
  ([local backups](https://learn.microsoft.com/sql/sql-server/azure-arc/backup-local)).
  Keep a protected copy that this does not delete (AR-D4).
- **A second backup tool can break recovery.** Treat two tools taking log or
  differential backups of one database as unsafe: neither set alone may restore.
  This rests on general SQL Server behaviour that is unverified here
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
  - Loss of entitlement. The licensing page says the subscription expires after
    more than 30 days disconnected and use of the software is no longer
    authorised
    ([licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing)).
  - Continuing charges. The transition page says the service switches to
    recurring billing from the last known configuration, backfills the previous
    30 days and charges hourly until reconnection (unquoted;
    [pay-as-you-go transition](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-pay-as-you-go-transition)).
    The same page warns of double billing if the VM ID changes.

  Disconnect an instance from Arc before a long planned outage or a change to
  the VM ID. First check what disconnection does to ESU, Microsoft Entra sign-in
  and backups.
- **Losing connectivity can suspend or end Extended Security Updates (ESU).**
  Loss of connectivity stops ESU billing and suspends the subscription.
  Permanent loss through certificate expiry terminates it, and you then need a
  new subscription and pay bill-back charges (unquoted;
  [ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
  This is a security patching risk.
- **Moving a machine can end ESU.** Moving an Arc machine with an ESU
  subscription to another Azure location ends the subscription
  ([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
- **A physical core ESU licence is hard to change.** After activation, its scope
  cannot be changed and its core count cannot be increased (unquoted;
  [ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
  Confirm both before activating one.
- **Purview access policies retire on 30 October 2027.** This covers policies
  for SQL, including on Arc-enabled SQL Server 2022. After that date SQL no
  longer enforces them and removes the access they granted
  ([retirement notice](https://learn.microsoft.com/sql/relational-databases/security/purview-access-policies-retirement)).
  Find any such grants and replace them before then.

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-08, guidance maturity, owner unverified. It
answers what runs on the host and what leaves it. Editable source:
[sql-server-enabled-by-azure-arc-platform-logical.mmd](../../diagrams/sql-server-enabled-by-azure-arc-platform-logical.mmd).
Solid arrows are primary flows; dotted arrows are optional or conditional flows.
The diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  clients["External: application clients"]
  operators["External: operators and deployment pipeline"]
  subgraph host["Customer-operated SQL Server host outside Azure"]
    sql["External: SQL Server instance"]
    agent["Recommended: Connected Machine agent"]
    ext["Recommended: Azure extension for SQL Server"]
    ama["Optional: Azure Monitor agent"]
  end
  backups["Optional, preview: automated backups on local storage or network share"]
  egress["Recommended: controlled outbound path, firewall or proxy"]
  arm["Azure: Arc resources and management"]
  dps["Azure: data processing service, no Private Link"]
  entra["External: Microsoft Entra ID"]
  kv["Optional, SQL Server 2022: certificate in Azure Key Vault"]
  law["Optional: Log Analytics workspace"]

  clients -->|"SQL connections"| sql
  operators -->|"manage resources, including Run Command"| arm
  arm -.->|"may install the extension automatically"| ext
  ext -->|"configure and inventory"| sql
  ext -.->|"automated backup"| backups
  agent -->|"outbound HTTPS 443"| egress
  ext -->|"outbound HTTPS 443"| egress
  egress -->|"agent and extension management"| arm
  egress -->|"inventory and usage upload"| dps
  sql -.->|"Entra authentication, not through the agent proxy setting"| entra
  agent -.->|"download certificate"| kv
  ama -.->|"assessment and security data"| law
```

Text view: applications connect to SQL Server as before. The agent and extension
on the host need only outbound HTTPS on TCP 443
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
Inventory, including database metadata, is uploaded every hour
([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)).
Operators manage the Azure resources, and some operations act on the host
(AR-T1). Azure may also install the extension without a separate request.

Network constraints:

- Private Link cannot be used for the data processing service that receives
  inventory and usage
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
  A design therefore cannot be private end to end. This limit is about that
  service; decide the agent's own traffic under ARC-D3.
- Hosts also need to reach `aka.ms` and a `web.core.windows.net` wildcard
  (unquoted;
  [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
- For monitoring, allow `*.<region>.arcdataservices.com`, which covers
  `telemetry.<region>.arcdataservices.com` (unquoted;
  [monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring),
  [security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)).
  Where wildcards are not permitted, allow at least the telemetry host and test.
- Microsoft Entra authentication does not use the Arc agent proxy setting
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
  Give the host its own tested route for that traffic.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| SQL Server instance and host | Database engine and data, S-REQ-001/003. | Existing SQL clients; host, patching and recovery stay with the owner. | Instance owner. |
| Agent and SQL extension | Connect the host and instance to Azure, S-REQ-001/002. | Outbound HTTPS; local rights listed under AR-D2; agent controls from the Arc-enabled servers design. | Platform. |
| Azure resources | Inventory and management, S-REQ-005. | Instance resource type `Microsoft.AzureArcData/sqlServerInstances` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.azurearcdata/sqlserverinstances)). Register `Microsoft.HybridCompute` and `Microsoft.AzureArcData` ([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)). | Platform. |
| Identity and certificate | Sign-in, S-REQ-002. | Microsoft Entra ID; Azure Key Vault for SQL Server 2022 (AR-D3). | Identity, security and platform. |
| Monitoring and security features | Operations, S-REQ-004/005. | Optional agents and workspace (AR-D6, AR-D10). | Monitoring and security. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription, resource groups and policy scope; platform places resources (AR-D8). | Placement and region unverified. |
| Identity | Identity team provides installation and administrator identities; security reviews Azure roles. | Role design and emergency access unverified. |
| Networking | Network team provides outbound rules and proxy; platform tests each host. | Endpoint list per region and end-to-end tests absent. |
| Governance | Governance sets tags and exceptions, including the public upload path. | Policy assignment and exception unverified. |
| Monitoring | Monitoring team provides workspace and alert routing; platform watches agent and extension health. | Signals, retention and support hours unverified. |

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

- Give the Arc-enabled server and the SQL Server resource the same region; both
  need it to onboard and work
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
- Keep all nodes of a failover cluster instance in one resource group
  ([failover cluster support](https://learn.microsoft.com/sql/sql-server/azure-arc/support-for-fci)).
- Do not plan to install the agent and extension during sysprep image creation;
  that is not possible
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
- Check host headroom. The recommended minimum available resources are 2 cores
  and 512 MB of RAM (unquoted;
  [overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).

### Host privilege and onboarding identity (AR-D2)

- The installing user or service principal needs local administrator rights, and
  the SQL Server service account must be `sysadmin` on each instance
  ([prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
- Provisioning fails if hardening removes or restricts the
  `NT AUTHORITY\SYSTEM` login (unquoted;
  [prerequisites](https://learn.microsoft.com/sql/sql-server/azure-arc/prerequisites)).
  Reconcile this with the host hardening baseline first.
- Least privilege mode is on by default from extension version 1.1.3518.465, and
  in 1.1.3453.436. It is not supported on Linux
  ([least privilege](https://learn.microsoft.com/sql/sql-server/azure-arc/configure-least-privilege)).
  The overview settings table shows the default as Disabled (unquoted;
  [overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  This conflict is open (AR-OPEN-013). Check the mode on each host.
- On each production host, set a local extension allowlist (ARC-D2). Block Run
  Command and script extensions unless approved. Test that the block works,
  because its effect on Run Command is unverified (AR-OPEN-015). Keep the Azure
  role limits as well.
- Use a dedicated onboarding identity with only the onboarding role on the
  target resource group. Issue a short-lived credential from a secret store,
  never put it in images or scripts, and revoke it after each wave (ARC-D5).

### Authentication and encryption (AR-D3)

- Microsoft Entra authentication needs SQL Server 2022 or later
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  Older instances keep their existing authentication controls.
- For SQL Server 2022, the certificate is held in Azure Key Vault and the agent
  downloads it to the host
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
- Changing the Microsoft Entra admin in the portal leaves the previous login as
  `sysadmin` until someone drops it
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
  Add that removal to the admin change procedure.
- Microsoft Entra connections are always encrypted; SQL and Windows
  authenticated connections do not require encryption
  ([Entra setup](https://learn.microsoft.com/sql/sql-server/azure-arc/entra-authentication-setup-tutorial)).
  Set and test encryption on the instance to meet GR-002.

Before enabling Entra authentication, agree these controls:

- Confirm the application registration, directory permissions and identity
  method that setup needs for each SQL Server version (unverified,
  AR-OPEN-014).
- Give the host identity read access to its certificate only. Use a separate
  certificate per host, or record why hosts share one.
- Name a rotation owner and alert before expiry. Treat expiry as a likely loss of
  Entra sign-in until tested.
- Approve the vault network path under GR-001, and test it from the host.
- Restrict local administrator access, because the host holds a copy of the
  certificate.

### Backup and availability (AR-D4)

Automated backups are in preview
([local backups](https://learn.microsoft.com/sql/sql-server/azure-arc/backup-local),
[licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing);
unquoted). Point-in-time restore is also in preview, although some feature tables
omit the label (unquoted;
[point-in-time restore](https://learn.microsoft.com/sql/sql-server/azure-arc/point-in-time-restore)).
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

Further limits apply to automated backups and point-in-time restore (unquoted):

- Failover cluster instances are not supported
  ([failover cluster support](https://learn.microsoft.com/sql/sql-server/azure-arc/support-for-fci)).
- The licence must be Software Assurance, a SQL Server subscription or
  pay-as-you-go, not licence only
  ([licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing)).
- They are Windows only
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).

Point-in-time restore needs backups taken by this automated backup feature
([point-in-time restore](https://learn.microsoft.com/sql/sql-server/azure-arc/point-in-time-restore)).

Rules for every database, whichever tool backs it up:

- Do not enable Arc automated backups where another tool takes log or
  differential backups.
- Make any extra full backup copy-only.
- Prove by restore test that the chosen tool's files alone recover the database
  to a point in time.
- Copy backup files off the host and its site, and protect them as AR-D9
  describes.

These rules rest on general SQL Server backup behaviour; the source is not yet
recorded (AR-OPEN-015).

Arc management of high availability is limited:

- From the Azure portal, only planned manual failover of an availability group
  is available, and Arc features do not support availability groups on failover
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
| Pay-as-you-go | Software billed through Azure by usage | Can be free | Eligible | Licence eligible (unquoted) | Licence eligible (unquoted) |
| Software Assurance or SQL Server subscription | Licence already held; Azure charges unverified | Can be free with Software Assurance; subscription unverified | Eligible with Software Assurance; subscription unverified | Licence eligible (unquoted) | Monitoring needs Software Assurance; subscription unverified. Assessment licence eligible (unquoted) |
| Licence only | Unverified | Not stated as eligible | Not eligible | Not available (unquoted) | Not available (unquoted) |

From
[licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing):

- The licence type must be supplied when the extension is installed.
- Usage metered on virtual cores has a minimum of four cores for each operating
  system environment. Standard edition is billed for at most 24 virtual cores.
- A physical core licence with unlimited virtualisation has a minimum of 16
  physical cores. It is for Enterprise edition only, and is not available to
  virtual machines on listed providers' infrastructure; attempting it there
  results in virtual core charges (unquoted).
- Passive availability group and failover cluster instances can be free with
  Software Assurance or pay-as-you-go. Passive instances for log shipping or
  mirroring are not detected automatically.
- On Linux with pay-as-you-go, passive instances are not detected, so all are
  billed as active (unquoted).
- Pay-as-you-go tolerates up to 30 consecutive days of disconnection without
  affecting billing accuracy.

ESU needs active Software Assurance or pay-as-you-go billing. Subscribing after
ESU support starts adds a charge back to the start of the current ESU year
([ESU](https://learn.microsoft.com/sql/sql-server/azure-arc/extended-security-updates)).
Current prices are unverified.

### Monitoring, assessment and security features (AR-D6)

- Monitoring is in preview, free during preview, with no price set for later. The
  portal turns it on by default once its prerequisites are met, and it does not
  support failover cluster instances
  ([monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring)).
  Check it after onboarding and disable it if not approved.
- Monitoring prerequisites are Windows newer than Windows Server 2012 R2,
  Standard or Enterprise edition, SQL Server 2016 SP1 or later, and Software
  Assurance or pay-as-you-go (unquoted;
  [monitoring](https://learn.microsoft.com/sql/sql-server/azure-arc/sql-monitoring)).
- Defender for Cloud and best practices assessment need the Azure Monitor agent
  and a Log Analytics workspace
  ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
  Include their cost and data flows in the approval. Best practices assessment
  is not available with a licence only type (unquoted;
  [licensing and billing](https://learn.microsoft.com/sql/sql-server/azure-arc/manage-license-billing)).
- Migration assessment runs automatically (unquoted;
  [data collection](https://learn.microsoft.com/sql/sql-server/azure-arc/data-collection)).
  Include it in the features to approve or turn off; how to turn it off is
  unverified.
- Microsoft states the service stores no customer data and collects no personal
  or end-user identifiable information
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
| Manage SQL Server without Azure Arc | AR-D1 | Keeps existing tooling and avoids the Azure upload path; forgoes Arc features and Azure-billed options. |
| Move the database to an Azure service | AR-D1 | A migration, outside this design. See the [Azure SQL platform](azure-sql-platform.md). |
| Arc automated backups (preview) or existing backup tooling | AR-D4 | Choose one per database. Automated backups add Arc point-in-time restore (preview), within the limits above. |
| SQL or Windows authentication | AR-D3 | Needed for older instances; encryption must be enforced separately. |

## Security and threat model

Assets include database data and metadata, host administrator access, the
authentication and encryption certificates, onboarding credentials, Azure role
assignments, backup files, audit records and licence settings. Trust boundaries
are operator-to-Azure, Azure-to-host, host-to-outbound-network and
application-to-instance. A formal threat model and risk acceptance are missing;
the security owner leads that work.

"No guardrail" means none of GR-001 to GR-003 covers the risk.

| Risk | Requirements and controls | Recommended mitigation | Test and residual risk |
| --- | --- | --- | --- |
| AR-T1: an Azure role gains full control of a host. Run Command runs scripts as Local System or root, with full access to the host and its instances ([security overview](https://learn.microsoft.com/sql/sql-server/azure-arc/security-overview)). Other extensions may also run privileged code. | S-REQ-002; no guardrail | Limit and review roles; use time-bound access; set the local extension allowlist and disable unused remote features (ARC-D2); audit use (AR-D10). Security owner. | Test denied access and blocked extensions; evidence absent. A compromised privileged identity remains. |
| AR-T2: unexpected charges or loss of entitlement | S-REQ-004; no guardrail | Review licence type, passive instances, ESU and disconnection. Platform and finance. | Reconciliation not run; metering disputes remain. |
| AR-T3: stale or excessive SQL privilege | S-REQ-002; no guardrail | Least privilege mode, removal of old admin logins, periodic login review, audit of `sysadmin` changes. Security and instance owner. | Login review absent; Linux hosts cannot use least privilege mode. |
| AR-T4: interception or exposure on outbound and client paths | S-REQ-002; GR-001, GR-002 | Restrict outbound destinations, enforce client encryption, record the public upload path as an exception. Network and security. | Path and TLS tests absent; the public upload path remains. |
| AR-T5: lost data or backups, including after a dropped database or a compromised host | S-REQ-003; no guardrail for loss, GR-002 for encryption | One backup owner per database, an immutable or offline copy, certificate copies off the host, tested restores. Data owner. | Restore tests absent; data loss between backups remains. |
| AR-T6: a leaked onboarding credential registers unwanted machines (ARC-T2) | S-REQ-002; GR-002 for secret storage | Dedicated, narrowly scoped, short-lived identity, revoked after each wave. Platform and security. | Revocation test absent; misuse within the credential lifetime remains. |

Residual-risk acceptance and accountable risk owners are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| S-REQ-001–006 | [Data patterns](../../patterns/data/README.md): no deployable pattern for this service. | No golden component or supported parameters are recorded. Engineering and architecture owners must define one. |

## Well-Architected Framework and evidence

Platform assessment only, not certification, against the
[WAF pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | S-REQ-003; AR-D4, AR-D7, AR-D9 | Arc does not replace backup or high availability; restore and disconnection tests absent. |
| Security | S-REQ-002; AR-D2, AR-D3, AR-D9, AR-D10 | Central management widens the reach of Azure roles; threat model and tests missing. |
| Cost Optimization | S-REQ-004; AR-D5, AR-D6 | Licence, ESU and telemetry charges need reconciliation; prices unverified. |
| Operational Excellence | S-REQ-005; AR-D7, AR-D8, AR-D10 | Extension currency and connection health add work; runbooks missing. |
| Performance Efficiency | S-REQ-004; AR-D1 | Agent and extension overhead on the host is not measured. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Instance owner or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Before connecting a server, apply the automatic installation opt-out tag or record approval. Check eligibility, placement, licence type, host controls and paths; onboard in waves with a short-lived credential. After connection, check which extensions and licence type are present. | Supply inventory, licence position and hardening constraints; test applications. | Intake and acceptance unverified. |
| Operations | Watch agent and extension health, versions, backups, backup disks, features, audit alerts and charges. | Own database health, backups, patching and recovery. | Runbooks, alerts and support hours missing. |
| Change and transition | Review extension updates, region or resource group moves, VM ID changes, long outages and licence changes. | Test and approve; plan rollback. | No change plan; check ESU and billing effects first. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review date. | Risk owner accepts explicitly. | No exceptions or approvals recorded. |
| Offboarding | Follow the order below. | Confirm recovery, sign-in, patching and access do not depend on Arc features. | Procedure not exercised. |

Offboarding order. The effect of each step on ESU and pay-as-you-go charges is
unverified (AR-OPEN-015).

1. Move backups and sign-ins off Arc features. Arrange other security updates
   before cancelling ESU.
2. Cancel ESU, and turn off monitoring, assessment and Defender for these hosts.
3. Add the opt-out tag for automatic installation. The removal page gives the
   tag name and value
   ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
4. Uninstall the extension.
5. Delete the **SQL Server - Azure Arc** resource and its dependent resources in
   Azure. This needs the Contributor role (unquoted;
   [remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
6. Remove what stays on the instance. Tables created by the agent remain.
   Without least privilege mode, the `SYSTEM` login must be removed manually,
   including from each user database
   ([remove from Azure Arc](https://learn.microsoft.com/sql/sql-server/azure-arc/delete-from-azure-arc)).
   **Warning:** removing this login may cause an outage. First check availability
   group, failover cluster and other software dependencies. Remove only what Arc
   added, and rehearse on a non-production host.
7. Remove the Azure Monitor agent if nothing else uses it, then leftover Arc
   resources and role assignments. Handle the server itself under the
   Arc-enabled servers design.
8. Check the next bill to confirm that charges stopped.

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| S-REQ-001–006 | Pattern and component missing. | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is the composition location, not a verified root for this service. | No deployment or test evidence; engineering owner. |

The instance resource is documented for Terraform with the AzAPI provider
([template reference](https://learn.microsoft.com/azure/templates/microsoft.azurearcdata/sqlserverinstances)).
That does not make Terraform the recommended way to onboard a host; the
onboarding method is undecided (AR-OPEN-002). No Azure Verified Module or
`azurerm` resource for the instance or extension has been verified. This
repository has no module for the service.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| S-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | Not found for this service. | Not found. | Not evidenced. | Review outbound rules, vault path and the public upload exception manually; network and security. |
| S-REQ-002/003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Check host, instance, connection and backup encryption; Azure resource checks cannot see these alone. Security. |
| S-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Verify tag support and values on the Arc resources; governance and engineering. |

Manual review is not an implemented control.

## Promotion gates and acceptance

The [shared baseline](selection-platform-common.md) gates apply: design,
architecture approval, deployable and environment verification. All are open and
no reviewer acceptance is recorded.

## Validation checklist

- [ ] Check sources, record missing extracts and set `sources_checked`.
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
| AR-OPEN-004 | Unresolved conflict on pay-as-you-go after more than 30 days disconnected: the licensing page says it expires; the transition page says recurring billing continues. | Evidence verifier and finance |
| AR-OPEN-005 | Automated backups and point-in-time restore are preview, and some tables omit the label for restore. Recheck status before use. | Evidence verifier |
| AR-OPEN-006 | Unverified: minimum TLS version. | Evidence verifier and network |
| AR-OPEN-007 | Unverified: encryption, customer-managed keys and data residency for inventory and telemetry held in Azure. | Evidence verifier and security |
| AR-OPEN-008 | Unverified: service level agreement, backup and regional failover of Arc resource configuration, and billing and Entra authentication during an Azure regional outage. | Evidence verifier and operations |
| AR-OPEN-009 | Unverified: recovery objectives and file encryption for automated backups. | Evidence verifier and data owner |
| AR-OPEN-010 | Unverified: retirement dates for extension or SQL Server versions; current prices for pay-as-you-go, ESU, Defender for SQL and Log Analytics. | Evidence verifier and finance |
| AR-OPEN-011 | Record quoted extracts for every statement marked unquoted, or remove the statement. | Evidence verifier |
| AR-OPEN-012 | Unverified: when the extension is installed automatically, and which licence type that sets. | Evidence verifier and platform |
| AR-OPEN-013 | Conflict: the least privilege page says the mode is on by default from listed versions; the overview settings table shows Disabled. | Evidence verifier and security |
| AR-OPEN-014 | Unverified: Entra authentication setup requirements for each supported SQL Server version. | Evidence verifier and identity |
| AR-OPEN-015 | Unverified: SQL Server backup chain behaviour, dependencies on the `SYSTEM` login, local agent blocking of Run Command, and billing effects of offboarding steps. | Evidence verifier and operations |

## Related artefacts and sources

Sources are linked where used. See also the
[Arc-enabled servers platform](../compute/azure-arc-enabled-servers-platform.md),
[shared baseline](selection-platform-common.md),
[Azure SQL platform](azure-sql-platform.md),
[ADR catalogue](../../adrs/README.md) and
[data patterns](../../patterns/data/README.md). No service guide or consuming
workload design has been identified.
