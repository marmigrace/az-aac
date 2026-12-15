---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-15
review_by: 2027-06-08
---

# Azure Arc-enabled servers platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Compute, with dependencies on identity, networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | 2026-12-15, source claims checked. No independent evidence-verifier review |

Quoted evidence for product statements is in the
[claims file](../../../sources/claims/azure-arc-enabled-servers-platform.yaml).

## Business need and platform outcome

This design shows how to manage servers that run outside Azure through Azure
Arc-enabled servers. It is for platform, security, network and server teams.

Arc-enabled servers manages Windows and Linux physical servers and virtual
machines hosted outside Azure, on a corporate network or with another cloud
provider
([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)). Each
server runs the Azure Connected Machine agent (the agent), which represents it as
a resource in Azure. Extensions are optional add-ons that the agent installs, for
example for monitoring or running scripts.

Decide these before onboarding any server:

1. Which subscription and resource group holds each server (ARC-D1).
2. What Azure may do on each server (ARC-D2).
3. How servers reach Azure, and which region holds them (ARC-D3, ARC-D4).
4. Which Azure roles the server's identity gets, if any (ARC-D9).
5. Which paid services you enable (ARC-D10).

Then read
[Data loss, irreversible choices and retirement](#data-loss-irreversible-choices-and-retirement)
and follow [Onboard a server](#onboard-a-server).

No business case, baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use this design for long-lived servers that stay outside Azure and need
Azure-based inventory, governance or management. It is not a migration design and
does not host the servers.

Do not use it for these:

- Virtual machines running in Azure. Arc-enabled servers is not designed or
  supported to manage them
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)).
- Short-lived servers or virtual desktop infrastructure virtual machines.
  Microsoft does not recommend it for them
  ([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)).

Check these limits
([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)):

- Windows 10 and 11 are supported only when the computer is used like a server.
- The x86-64 architecture is fully supported. Only some features may be supported
  on Arm64. The agent does not run on 32-bit architectures.

The
[SQL Server enabled by Azure Arc design](../data/sql-server-enabled-by-azure-arc-platform.md)
builds on this one and uses ARC-D1 to ARC-D5.

Your organisation supplies region, naming, tag values, targets, approvals and
risk acceptance. This design assumes it can provide enterprise identity, outbound
connectivity, governance and monitoring. Their readiness is unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Server owners consume onboarding and Azure management of their machines. | Platform and server owner roles recommended. |
| Variants and prerequisites | The local ARCS-STD-003 requires a Private Link scope for supported Arc management traffic. Direct, proxy and gateway public routes need an approved GR-001 exception. Verify each extension's separate endpoints. Server inventory, operating systems, region and network path are inputs. | Platform, security and server owners. Agreement unverified. |
| Expectations | Availability, support hours, patching targets, retention and cost allocation are unverified. | Service and business owners to agree. |
| Responsibilities | The recommendation is that the platform team owns onboarding, scopes, extensions and policy. Server owners keep the operating system, workload, hardware, network and recovery. | Responsibility agreement unverified. |

You remain responsible for securing the server, including the compute, storage
and networking infrastructure that runs it
([security overview](https://learn.microsoft.com/azure/azure-arc/servers/security-overview)).

## Requirements and traceability

For provisioning requirements and verification steps, see the [Arc-enabled servers standard](../../standards/arc-enabled-servers.md).

ARC-REQ-001 to ARC-REQ-006 are recommended design needs, not signed
requirements. Their source is the repository's resource coverage and guardrails.
No workload acceptance criteria are supplied. Decisions ARC-D1 to ARC-D10 are
local recommendations, not architecture decision records (ADRs).

| ID | Requirement | Response | Acceptance and validation |
| --- | --- | --- | --- |
| ARC-REQ-001 | Onboard only eligible servers into agreed scopes and regions. | ARC-D1, ARC-D4, ARC-D6. | Eligibility and placement checks not run. Platform and server owners. |
| ARC-REQ-002 | Limit what Azure and the network can do to a server. | ARC-D1, ARC-D2, ARC-D3, ARC-D5, ARC-D9, GR-001, GR-002. | Denied action, blocked extension and network tests not run. Security and network. |
| ARC-REQ-003 | Keep servers recoverable and manageable when Arc is unavailable. | ARC-D7. | Disconnection and local access tests absent. Server owners. |
| ARC-REQ-004 | Keep agents and extensions supported and current. | ARC-D5, ARC-D8. | Version report and update test absent. Operations. |
| ARC-REQ-005 | Monitor connection, actions and cost. | ARC-D7, ARC-D10, GR-003. | Alerts, audit review and budget absent. Operations and finance. |
| ARC-REQ-006 | Trace implementation and controls before promotion. | Deployment and guardrails. | No implementation or control evidence. Engineering and security. |

## Data loss, irreversible choices and retirement

Read this before the design detail.

- **`azcmagent disconnect` deletes the Azure resource.** It also resets the local
  agent
  ([disconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-disconnect)).
  On a copy of a connected server, this can delete the original server's
  resource. Use `azcmagent disconnect --force-local-only` on a copy
  ([Restore, replica and rebuild](#restore-replica-and-rebuild)). On Azure Local
  virtual machines enabled by Azure Arc, use only that form. Without it, the
  machine can be deleted from Azure and on-premises
  ([disconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-disconnect)).
- **Every extension is allowed by default.** With no allow or block list on the
  agent, all extensions are allowed. An extension installed before a list is set
  is not removed by it
  ([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
  Set the list before connecting ([Onboard a server](#onboard-a-server)), and
  check existing machines.
- **Azure roles can reach into the server.** Run Command and the Custom Script
  Extension run scripts on the machine from Azure. By default, they run as Local
  System or root, with unrestricted access
  ([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
- **A private link scope allows public access by default**
  ([private link security](https://learn.microsoft.com/azure/azure-arc/servers/private-link-security)).
  For private-only access, turn public network access off on the scope.
- **Private link affects every Arc resource that shares the DNS.** The same
  virtual network or DNS zone cannot serve both Arc resources that use private
  link and those that do not
  ([private link security](https://learn.microsoft.com/azure/azure-arc/servers/private-link-security)).
  With central shared DNS, check all Arc resources that resolve through the zone
  first.
- **Disconnection breaks anything that uses the machine identity.** A
  disconnected server cannot receive Microsoft Entra tokens or instance metadata,
  so services that depend on them are disrupted
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- **Guest configuration assignments are lost after 14 days.** A disconnected
  machine keeps them for 14 days. After that they are deleted and not reassigned
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- **Long disconnection needs manual repair.** A machine disconnected for 45 days
  might change to Expired. It then cannot be managed until a server
  administrator disconnects and reconnects it
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)).
  Follow [Repair an Expired server](#repair-an-expired-server).
- **Monitoring data can be lost.** The Azure Monitor agent keeps running when
  disconnected but caches logs for only five minutes. Queued extension operations
  are held for up to six hours
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- **Do not clone a connected image.** Each clone uses the same Azure resource ID,
  which leads to a disconnected state
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
- **There is no customer-enabled disaster recovery**
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
- **Agents age out.** Only agent versions released within the last year are
  supported
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
  The agent does not update itself
  ([onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding)).
  Automatic agent upgrade is an opt-in preview
  ([connect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-connect)).
  Plan your own updates unless you accept the preview.

### Operating system cut-offs

After an operating system's cut-off date, Microsoft stops releasing new agent
versions for it. Microsoft services the final compatible version for 12 months
after that version's release
([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)).
The table shows only passed cut-offs and those up to August 2027, as listed on
2026-12-08. The source lists later ones, such as Ubuntu 24.04 (May 2029), RHEL 8
(August 2029) and Windows Server 2016 (February 2030).

| Cut-off | Operating systems |
| --- | --- |
| Passed, October 2026, final agent 1.69 | Amazon Linux 2. Debian 11 and 12. Oracle Linux 7. Red Hat Enterprise Linux (RHEL) 7. SUSE Linux Enterprise Server 12 SP5 and 15 SP3 to SP6. Ubuntu 18.04 and 20.04. Windows Server 2012. AlmaLinux 8 and Oracle Linux 8 on Arm64 only. |
| February 2027 | Azure Linux 3.0 |
| May 2027 | Ubuntu 22.04 |
| August 2027 | Amazon Linux 2023 |

Extended Security Updates for Windows Server 2012 and 2012 R2 ended on October
13, 2026. Dates can change, so check the source for each operating system in the
estate.

The effects of moving a machine to another resource group, subscription or region
are unverified. So are the effects of deleting the Azure resource while the agent
is still connected (ARC-OPEN-006). Check them before either action.

## Platform architecture

### Topology and flows

Logical view, version 0.4, 2026-12-15, guidance maturity, owner unverified. It
shows what runs on the server, what leaves it and what Azure can send back.
Editable source:
[azure-arc-enabled-servers-platform-logical.mmd](../../diagrams/azure-arc-enabled-servers-platform-logical.mmd).
Solid arrows show required flows, including the private path and separate
dependencies. Dotted arrows show optional extension flows or public exception
routes. Labels identify them.

```mermaid
flowchart LR
  accTitle: Azure Arc-enabled servers logical network architecture
  accDescr: Supported Arc traffic uses Private Link. Entra ID and Azure Resource Manager use separate routes. Public Arc paths are approved exceptions.
  operators["Platform operators"]
  subgraph server["Customer-operated server outside Azure"]
    agent["Connected Machine agent"]
    ext["Approved extensions"]
    workload["Operating system and workload"]
  end
  egress["Controlled outbound network"]
  subgraph azure["Azure"]
    subgraph vnet["Customer Azure virtual network"]
      pe["Private endpoint for the Arc private link scope"]
    end
    arc["Azure Arc service endpoints in scope"]
    gateway["Optional Azure Arc gateway (public)"]
    entra["Microsoft Entra ID"]
    arm["Azure Resource Manager"]
    deps["Notification and other required endpoints"]
  end
  services["Extension services"]

  operators -->|"Manage server resource"| arm
  agent -->|"Open HTTPS connection"| egress
  egress -->|"VPN or ExpressRoute"| pe
  pe -->|"Private Link: supported Arc traffic"| arc
  egress -->|"Default route"| entra
  egress -->|"Default route or separate ARM private link"| arm
  egress -->|"Endpoint-specific route"| deps
  egress -.->|"GR-001 exception: direct or proxy"| arc
  egress -.->|"GR-001 exception: public gateway"| gateway
  gateway -.->|"Public path for supported traffic"| arc
  agent -.->|"Apply extension configuration"| ext
  ext -.->|"Act on host"| workload
  ext -->|"Use extension egress"| egress
  egress -->|"Approved service route"| services
```

Text view: the agent on each server communicates outbound over TCP 443
([network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements)).
Data seen and actions taken in Azure are relayed through that agent
([security overview](https://learn.microsoft.com/azure/azure-arc/servers/security-overview)).
The server's workload continues to run on its own infrastructure. Extension
traffic needs its own egress rules and proxy settings. Verify each extension's
endpoints and proxy support before approving it.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Server and workload | Runs the application, ARC-REQ-003. | Hardware, operating system, patching and recovery stay with the owner. | Server owner. |
| Connected Machine agent | Connects the server and provides a managed identity for the agent and other applications ([security overview](https://learn.microsoft.com/azure/azure-arc/servers/security-overview)), ARC-REQ-001/002. | Outbound TCP 443. Microsoft says to use TLS 1.2 and 1.3 ([network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements)). | Platform and server owner. |
| Extensions | Add chosen functions, ARC-REQ-002/004. | Resource type `Microsoft.HybridCompute/machines/extensions` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.hybridcompute/machines/extensions)). | Platform. |
| Private link scope | Required by local ARCS-STD-003 for supported Arc management traffic (ARC-REQ-002). | Resource type `Microsoft.HybridCompute/privateLinkScopes` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.hybridcompute/privatelinkscopes)), with a private endpoint and private DNS (ARC-D3). Entra ID and Resource Manager use separate routes. | Network and platform. |
| Monitoring and audit | Health and actions, ARC-REQ-005. | Resource Health alerts and Activity log (ARC-D7). | Monitoring and platform. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | The enterprise team supplies subscription, resource groups and policy scope. The platform team places machines. | Placement and region unverified. |
| Identity | Identity team provides onboarding and operator identities. Security reviews roles. | Role design and emergency access unverified. |
| Networking | Network team provides outbound rules, proxy, private connectivity and DNS. | Endpoint list and end-to-end tests absent. |
| Governance | Governance sets tags, assignments and exceptions. | Policy scope unverified. |
| Monitoring | Monitoring team provides workspace and alert routing. | Signals, retention and support hours unverified. |

## Technical design and decisions

These decisions are local guidance, not accepted architecture decision records
(ADRs). ARCS-STD-003 is a repository requirement for supported Arc management
traffic. Microsoft documents Private Link as an option, not a universal mandate.
Record and approve any GR-001 exception for a public Arc route.

| ID | Requirements | Recommended choice and trade-off | Owner |
| --- | --- | --- | --- |
| ARC-D1 | ARC-REQ-001/002 | Choose subscription and resource group scopes deliberately, and consider a separate subscription for Tier 0 servers. More scopes add administration. | Security and platform. |
| ARC-D2 | ARC-REQ-002 | Set a deny-by-default local extension allowlist and disable unused remote features. Changes then need work on the server. | Security and server owner. |
| ARC-D3 | ARC-REQ-002 | Use a Private Link scope for supported Arc management traffic as required by local ARCS-STD-003. Configure separate routes for Entra ID, Azure Resource Manager and other dependencies. Direct, proxy or gateway public Arc routes require an approved GR-001 exception. Private Link adds connectivity, DNS, region and scope limits. | Repository requirement. Network and security. |
| ARC-D4 | ARC-REQ-001 | Choose the region to meet data residency and recovery needs. With private link, the choice applies to a whole DNS resolution domain. | Platform and data owner. |
| ARC-D5 | ARC-REQ-002/004 | Protect, scope and expire onboarding credentials, and keep agents current. Adds rotation and update work. | Security and operations. |
| ARC-D6 | ARC-REQ-001 | Check eligibility before onboarding and roll out in waves, starting with a pilot. Slower than bulk onboarding. | Platform and server owner. |
| ARC-D7 | ARC-REQ-003/005 | Keep local management independent of Arc, and alert on disconnection. Keeps a second set of tools. | Operations and server owner. |
| ARC-D8 | ARC-REQ-004 | Decide for each extension whether it upgrades automatically. Automatic upgrade keeps versions current. Manual upgrade gives change control. | Operations. |
| ARC-D9 | ARC-REQ-002 | Give the machine identity no Azure roles by default. Scope, own and review each grant, and restrict who on the host can request tokens. Adds access administration. | Security and server owner. |
| ARC-D10 | ARC-REQ-005 | Approve each paid service for each server group, and set budgets and alerts for each cost owner. Slows enablement. | Platform and finance. |

### Scopes and roles (ARC-D1)

Tier 0 servers are your most sensitive servers. Microsoft's examples are an
Active Directory domain controller, a certificate authority server and a highly
sensitive business application server
([security overview](https://learn.microsoft.com/azure/azure-arc/servers/security-overview)).
Your organisation decides which servers are Tier 0.

- Microsoft says to treat any subscription or management group administrator as
  equivalent to a local administrator on Tier 0 servers
  ([security overview](https://learn.microsoft.com/azure/azure-arc/servers/security-overview)).
- Onboarding needs the Azure Connected Machine Onboarding or Contributor role on
  the resource group
  ([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)).
  Prefer the onboarding role.
- Tags on Arc-enabled servers are stored as plain text, so do not put sensitive
  information in them
  ([onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding)).
- There is no limit on the number of Arc-enabled servers and extensions in a
  resource group or subscription. The standard 800-instance limit per resource
  group applies to the Azure Arc Private Link Scope resource type
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)).

### Host controls (ARC-D2)

Local controls are settings on the agent, set by running a command on the server.
Azure cannot modify them. Local allow and block lists cannot be overridden from
Azure, even by an Owner or Global Administrator
([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).

**These controls are not absolute.** Anyone who can run commands as administrator
or root can change them. Extensions and guest configuration policies run in
privileged contexts and might be able to change them too. To lock a server down,
Microsoft recommends these
([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)):

- Use an allowlist rather than a block list whenever possible.
- Do not allow the Custom Script Extension unless you need it for a specific
  purpose.
- Disable guest configuration.

Guest configuration, also called machine configuration, checks settings inside
the server and can change them. Its policies run as Local System or root
([machine configuration security](https://learn.microsoft.com/azure/azure-arc/servers/security-machine-configuration)).
Where you leave it on, record the risk and limit who can assign policies and
guest assignments.

| Control and setting | Tier 0 starting point | Other servers | Test |
| --- | --- | --- | --- |
| `extensions.allowlist` | Only named, approved extensions, none for scripts. `Allow/None` if you need no extensions. | Only approved extensions | A blocked extension and a script request are refused. |
| `guestconfiguration.enabled` | `false` unless a named need exists | `true` only where policy needs it | An assignment does not apply when `false`. |
| `incomingconnections.enabled` (remote access, such as SSH) | `false` | `false` unless approved | A connection attempt is refused. |

Set and read back the settings with these commands. Add `sudo` on Linux. The
allowlist example is for a Windows server that needs only the Azure Monitor
agent
([config command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-config),
[extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).

```bash
azcmagent config set extensions.allowlist "Microsoft.Azure.Monitor/AzureMonitorWindowsAgent"
azcmagent config set guestconfiguration.enabled false
azcmagent config set incomingconnections.enabled false
azcmagent config list
```

A command worked when `azcmagent config list` shows the value you set.

**Monitor mode is an alternative to your own list, not an addition.** In monitor
mode, only monitoring and security extensions can be deployed, from a list
Microsoft maintains and updates. The mode also disables guest configuration. You
cannot change the allow or block list while in it
([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
It also disables remote connectivity
([machine configuration security](https://learn.microsoft.com/azure/azure-arc/servers/security-machine-configuration)).
Use your own allowlist for Tier 0. Consider monitor mode for other servers used
only for monitoring and security, with `azcmagent config set config.mode monitor`.

**If you must use a block list,** block every script-capable extension. Run
Command is blocked through its `RunCommandHandler` extension types. Microsoft's
example also blocks Hybrid Runbook Worker and the legacy monitoring agents
([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)):

```bash
azcmagent config set extensions.blocklist "Microsoft.Cplat.Core/RunCommandHandlerWindows, Microsoft.Cplat.Core/RunCommandHandlerLinux,Microsoft.Compute/CustomScriptExtension,Microsoft.Azure.Extensions/CustomScript,Microsoft.Azure.Automation.HybridWorker/HybridWorkerForWindows,Microsoft.Azure.Automation/HybridWorkerForLinux,Microsoft.EnterpriseCloud.Monitoring/MicrosoftMonitoringAgent, Microsoft.EnterpriseCloud.Monitoring/OMSAgentForLinux"
```

Also protect what the server holds:

- Protected extension settings are not kept in Azure and are encrypted at rest on
  the machine
  ([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
- The agent stores a private key on disk. Microsoft strongly recommends full disk
  encryption to prevent offline attacks
  ([onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding)).

### Machine identity (ARC-D9)

The agent provides a managed identity for itself and other applications. A
compromised host or local process might use any Azure role that identity holds.

- Grant no roles by default.
- Scope each grant to a named resource, give it an owner and review it.
- Restrict who can request tokens. On Windows, requesting a token needs
  membership of the local Administrators or Hybrid Agent Extension Applications
  group. On Linux, it needs membership of the `himds` group
  ([managed identity](https://learn.microsoft.com/azure/azure-arc/servers/managed-identity-authentication)).
- Test that an unapproved local account cannot get a token, and that the identity
  is denied outside its grants.
- Remove grants at offboarding and when a server is lost.

### Network path (ARC-D3)

The local ARCS-STD-003 requires an Arc private link scope for supported
management traffic. This is a repository control, not a Microsoft mandate.
Connect the private endpoint to the Azure virtual network over ExpressRoute or
site-to-site VPN. For private-only access, turn public network access off on the
scope. Use direct, proxy or Arc gateway public routes only under an approved
GR-001 exception.

For an approved public exception, the agent uses the default route directly or
through a proxy. Build firewall rules from the full endpoint and service tag
lists in the
[network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements).
In Azure public cloud, [Azure Arc gateway](https://learn.microsoft.com/azure/azure-arc/servers/arc-gateway)
is another public egress option for supported agent and extension traffic. It
does not replace the required private path. Some extensions still need extra
endpoints, and a gateway does not support the agent's proxy bypass setting.

Private link limits
([private link security](https://learn.microsoft.com/azure/azure-arc/servers/private-link-security)):

- It needs an ExpressRoute circuit or site-to-site VPN between the on-premises
  network and an Azure virtual network.
- A virtual network can have at most one Arc private link scope, and a machine
  can connect to only one scope.
- A server and its scope must be in the same Azure region.
- The same virtual network or DNS zone cannot serve both Arc resources that use
  private link and those that do not.
- Microsoft Entra ID and Azure Resource Manager traffic does not use the Arc
  scope and continues over the default route to the internet. A separately
  configured Resource Manager private link is an option for Azure Resource
  Manager. This route is not part of the Arc scope.
- Other Azure services, such as Azure Monitor, need their own private endpoints.
- Remote access with Windows Admin Center or SSH is not supported over private
  link.

Together, these limits mean one region for each DNS resolution domain. This is an
inference from the limits above. For more than one region, plan separate virtual
networks and separate DNS resolution for each.

A scope does not make the whole path private. The **Private link capable** column
in the
[network requirements](https://learn.microsoft.com/azure/azure-arc/servers/network-requirements)
is the authoritative list of what stays public. It includes these endpoints,
which are always required:

- `login.microsoftonline.com`, `*.login.microsoft.com` and `pas.windows.net`
- `guestnotificationservice.azure.com` and `*.guestnotificationservice.azure.com`
- `azgn*.servicebus.windows.net` or `*.servicebus.windows.net`

To build the private path
([private link security](https://learn.microsoft.com/azure/azure-arc/servers/private-link-security)):

1. Create the private link scope. Create a private endpoint for it in the virtual
   network, with group ID `hybridcompute`.
2. Create and link the private DNS zones `privatelink.his.arc.azure.com` and
   `privatelink.guestconfiguration.azure.com`.
3. Make on-premises DNS resolve those records to the private endpoint. Forward
   queries to a forwarder in Azure, or create the records on your DNS server.
4. Allow Microsoft Entra ID through its approved default route. Allow Azure
   Resource Manager through its default route or a separately configured
   Resource Manager private link. Configure endpoint-specific routes for other
   dependencies.
5. If you use a proxy that cannot reach the private endpoint, configure a proxy
   bypass for the Arc services.
6. Test from a server. Both lookups must return private IP addresses.

```bash
nslookup gbl.his.arc.azure.com
nslookup agentserviceapi.guestconfiguration.azure.com
```

### Region and data (ARC-D4)

- Data at rest is stored within the Azure geography containing the chosen region
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)). It
  is replicated to another region in that geography
  ([data and privacy](https://learn.microsoft.com/azure/azure-arc/servers/security-data-privacy)).
- Customers have no disaster recovery options to enable. In a regional outage,
  the service fails over to another region in the same geography, if one exists
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
- Where only one region in a geography supports the service, data is replicated
  for backup but there is no failover
  ([data and privacy](https://learn.microsoft.com/azure/azure-arc/servers/security-data-privacy)).
- During a regional failover, agents are disconnected and show Disconnected until
  it completes
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).

**Microsoft's pages conflict on residency (ARC-OPEN-004).** Do not rely on these
statements until they are reconciled with the replication above:

- The [overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)
  says the service stores customer data. For regions with data residency
  requirements, it says the data is always kept in the same region.
- The
  [agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)
  says the service does not store any customer data. It also says customer
  metadata is not stored or processed outside the deployment region.

### Onboarding credentials and agent currency (ARC-D5)

From
[onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding):

- A server stays connected if its onboarding credential later expires or is
  deleted, so remove credentials after each wave.
- A stolen credential could be used to onboard servers from outside the
  organisation into your subscription or resource group. Private endpoints can
  restrict this.
- Where a service principal is used, Microsoft advises certificates rather than
  secrets.
- The onboarding script can contain the credential. Keep it out of logs, and
  remove any copied configuration file after use.
- The agent does not update itself. Assign it to an update management tool and
  alert on version age well before the one-year support limit.

As a design recommendation, hold the credential in a managed secret store. Never
put it in scripts, images or source control. Restrict and monitor access to it.

Automatic agent upgrade is a preview. It is off unless you set
`--enable-automatic-upgrade` at connection or configure it later
([connect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-connect)).

### Disconnection, health and audit (ARC-D7)

- An Arc outage does not affect the workload itself. Only management through Arc
  is impaired
  ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
  An application that uses the machine identity is different: it is disrupted
  while the server is disconnected
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- Local tools such as Windows Admin Center and Configuration Manager can still be
  used without connectivity. Resource Health alerts can report a disconnection
  ([troubleshoot connectivity](https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity)).
- The agent sends a heartbeat every five minutes
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview)).
- The Azure Activity log records actions taken on an Arc-enabled server
  ([data and privacy](https://learn.microsoft.com/azure/azure-arc/servers/security-data-privacy)).
  Export it and alert on extension, script and role changes.

Escalate a continuing disconnection well before day 45. Where you rely on guest
configuration, escalate before day 14. Your organisation supplies the number of
days.

### Extension upgrades and host load (ARC-D8)

Automatic upgrade is enabled by default for every extension deployed to an
Arc-enabled server
([onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding)).

CPU limits
([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)):

| Component | Windows | Linux |
| --- | --- | --- |
| Extension service | 5% | 30% |
| Machine configuration service | 5% | 5% |
| Azure Monitor agent | 100% | 60% |
| `MicrosoftDnsAgent` | 100% | Not listed |
| `MDE.Linux` | Not applicable | 60% |
| `MicrosoftMonitoringAgent` | 60% | Not applicable |
| `LinuxOsUpdateExtension`, `OmsAgentForLinux` | Not applicable | 60% |

Do not size from these figures alone. Measure agent and extension load on
constrained hosts.

### Cost (ARC-D10)

Estimate these drivers for each server group. Prices are unverified
(ARC-OPEN-009):

- paid Azure services enabled on the servers, such as per-server Defender for
  Cloud plans
- Azure Update Manager, charged per Arc-enabled server unless an exemption applies
- machine configuration, covered by the Azure Policy pricing guide
  ([overview](https://learn.microsoft.com/azure/azure-arc/servers/overview))
- log ingestion and retention from the Azure Monitor agent
- Activity log export and its retention
- ExpressRoute or VPN where private link is chosen

Update Manager has no charge for a server in these cases
([Update Manager FAQ](https://learn.microsoft.com/azure/update-manager/update-manager-faq)):

- It is enabled for Extended Security Updates through Arc.
- Defender for Servers Plan 2 is enabled on its subscription, not through a
  security connector.
- Its Windows Server licence has active Software Assurance, is a subscription
  licence, or is pay-as-you-go through Arc.

Windows Server Management enabled by Azure Arc includes Update Manager and
machine configuration at no extra cost, apart from networking, storage and log
ingestion. You must attest eligibility for each server or use pay-as-you-go
([Windows Server Management](https://learn.microsoft.com/azure/azure-arc/servers/windows-server-management-overview)).

Review enabled services, log volume and retention at an interval your
organisation sets.

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Manage servers without Arc | ARC-D6 | Keeps existing tools and removes the Azure control path. Forgoes Azure-based management. |
| Public endpoints, directly or through an enterprise proxy | ARC-D3 | Approved GR-001 exception only. Maintain the destination list and expiry. |
| Azure Arc gateway | ARC-D3 | Approved GR-001 exception only. Consolidates public egress for supported scenarios. Check extensions and proxy-bypass needs. |
| Private link scope | ARC-D3 | Required by local ARCS-STD-003 for supported Arc traffic. Entra ID and Resource Manager still need separate routes. |
| Move the server to Azure | ARC-D6 | A migration, outside this design. Arc is not for virtual machines in Azure. |

## Security and threat model

Assets include:

- server administrator access
- the agent's private key and managed identity
- onboarding credentials and role assignments
- extension settings, machine metadata and logs

Trust boundaries are operator-to-Azure, Azure-to-server,
server-to-outbound-network and administrator-to-host. A formal threat model and
risk acceptance are missing. The security owner leads that work.

| Risk | Requirements and controls | Recommended mitigation | Test and residual risk |
| --- | --- | --- | --- |
| ARC-T1: a cloud role holder runs code on or changes a server through an extension or other remote feature | ARC-REQ-002, no guardrail | Limit and review roles, use time-bound access, set the local controls (ARC-D1, ARC-D2). | Denied action tests absent. A compromised privileged identity can still use allowed extensions and any remote feature left on. An allowed extension or guest configuration policy might change the local controls. The extension list alone is not assumed to cover every path. |
| ARC-T2: a leaked onboarding credential registers unwanted machines | ARC-REQ-002, GR-002 for secret storage | Narrow, short-lived credential, held in a secret store and removed after each wave (ARC-D5). | Revocation test absent. Misuse within the credential lifetime remains. |
| ARC-T3: loss of connectivity leaves servers unmanaged | ARC-REQ-003/005, no guardrail | Alerts, local management path and reconnection procedure (ARC-D7). | Disconnection test absent. Monitoring gaps remain. |
| ARC-T4: interception or uncontrolled egress | ARC-REQ-002, GR-001, GR-002 | Restrict destinations, require TLS 1.2 or later, record public paths as exceptions (ARC-D3). | Path and TLS tests absent. Entra ID, Resource Manager and notification service traffic stays public with private link. |
| ARC-T5: theft of the agent key from disk | ARC-REQ-002, GR-002 | Full disk encryption and restricted local access (ARC-D2). | Encryption check absent. A compromised running host remains. |
| ARC-T6: unsupported agent or extension left in place | ARC-REQ-004, no guardrail | Version reporting and an update owner (ARC-D5, ARC-D8). | No report evidenced. Unsupported operating systems remain. |
| ARC-T7: a compromised host or local process uses the machine identity to reach Azure | ARC-REQ-002, no guardrail | No default grants, scoped and reviewed roles, restricted local token access (ARC-D9). | Denied access tests absent. A local administrator on a compromised host can still be expected to use granted roles. |

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| ARC-REQ-001 to ARC-REQ-006 | [Existing-server operating pattern](../../patterns/compute/arcservers-standard.md) (guidance, design only, no Terraform module). See the [compute index](../../patterns/compute/README.md). | Covers onboarding and independent agent-health verification alongside the [runbook](../../runbooks/arc-enabled-servers-operations.md). No deployable Terraform component is supplied. |

## Well-Architected Framework and evidence

This is a platform assessment only, not certification, against the
[Well-Architected Framework (WAF) pillars](https://learn.microsoft.com/azure/well-architected/pillars).

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | ARC-REQ-003, ARC-D4, ARC-D7 | Arc does not protect the workload. Server recovery stays with the owner. Service level agreement (SLA) terms are unverified. |
| Security | ARC-REQ-002, ARC-D1 to ARC-D3, ARC-D5 | Central management widens the reach of Azure roles. Threat model and tests missing. |
| Cost Optimization | ARC-REQ-005, ARC-D10 | Some control plane functions have no extra cost: resource organisation with management groups and tags, Resource Graph search and indexing, Azure role-based access control, and environments and automation through templates and extensions. Azure services used on the servers are charged at their own prices ([Azure Arc overview](https://learn.microsoft.com/azure/azure-arc/overview)). Current prices are unverified. |
| Operational Excellence | ARC-REQ-004/005, ARC-D5, ARC-D7, ARC-D8 | Agent and extension currency add work. Tested runbooks missing. |
| Performance Efficiency | ARC-REQ-004, ARC-D8 | Extension load on constrained hosts is not measured. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The procedures below have not been
exercised.

| Activity | Platform | Server owner or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Follow [Onboard a server](#onboard-a-server). | Supply inventory and constraints, install on the server and test the workload. | Intake and acceptance unverified. |
| Operations | Watch connection, versions, extensions, actions and charges. | Own operating system, patching, backup and recovery. | Tested runbooks, alerts and support hours missing. |
| Change and transition | Review agent and extension updates, scope and network changes, rebuilds and long outages. | Test and approve. Plan rollback. | No change plan. |
| Exceptions and deprecation | Record scope, risk, compensating controls, approver and review date. | Risk owner accepts explicitly. | No exceptions or approvals recorded. |
| Offboarding | Follow [Offboard a server](#offboard-a-server). | Confirm that patching, monitoring and identity no longer depend on Arc. | Procedure not exercised. |

### Onboard a server

Start with a pilot, then roll out in waves (ARC-D6). Plan a configuration
management process, because installing and connecting happen on the server.

1. Check eligibility: long-lived, outside Azure, supported operating system and
   architecture, and not past a
   [cut-off](#operating-system-cut-offs). Pass: all four are recorded.
2. Register the resource providers `Microsoft.HybridCompute`,
   `Microsoft.GuestConfiguration` and `Microsoft.HybridConnectivity`. Add
   `Microsoft.Compute` for Azure Update Manager and automatic extension upgrades
   ([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)).
   Pass: each shows as registered.
3. Review policy assignments and automatic enablement at the target scope that
   could add extensions on connection. Pass: each is approved or removed.
   If the server has SQL Server, Azure installs the SQL extension automatically
   on connection. If you do not want that, set
   `ArcSQLServerExtensionDeployment` = `Disabled` before you connect
   ([opt out](../data/sql-server-enabled-by-azure-arc-platform.md#opt-out-of-automatic-installation)).
4. Give the onboarding identity the Azure Connected Machine Onboarding role on
   the target resource group (ARC-D5). Pass: it holds no wider role.
5. Configure the private Arc path and DNS (ARC-D3). Pass: supported Arc
   lookups return private addresses. Entra ID, Resource Manager and other
   dependencies use their separately approved routes.
6. Install the agent. Windows uses an installer package from the Microsoft
   Download Center. Linux uses a package from Microsoft's repository
   ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
   Do not connect an image you will clone. Pass: `azcmagent config list` runs.
7. Set the local controls before connecting (ARC-D2). The lists can be set after
   installation and before connection
   ([extension security](https://learn.microsoft.com/azure/azure-arc/servers/security-extensions)).
   Pass: `azcmagent config list` shows the approved values.
8. If a proxy is needed, set it with
   `azcmagent config set proxy.url "<proxy-url>"`.
9. Connect the server with your approved authentication method
   ([connect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-connect)).
   Include `--private-link-scope "<scope-resource-id>"` as required by
   ARCS-STD-003. Stop if the public-path exception has not been approved.

   ```bash
   azcmagent connect --subscription-id "<subscription>" --resource-group "<resource-group>" --location "<region>" --private-link-scope "<scope-resource-id>"
   ```

10. Verify the result. Pass: the portal shows Connected under **Azure Arc** >
    **Machines**, only approved extensions are installed, and a disconnection
    alert covers the server.
11. Remove the onboarding credential and any file that holds it. For a wave, do
    this after the last server.

### Offboard a server

The order below is a design recommendation. Remove extensions before
disconnecting. Uninstalling the agent does not remove
them, and a later connection does not recognise them
([uninstall the agent](https://learn.microsoft.com/azure/azure-arc/servers/uninstall-agent)).

1. Move anything that uses the machine's managed identity or an extension to
   another method.
2. Record the machine identity's role assignments.
3. Remove extensions. Confirm the data they sent is retained or disposed of as
   agreed.
4. On the server, run `azcmagent disconnect`. This deletes the Azure resource.
   On Azure Local virtual machines enabled by Azure Arc, run
   `azcmagent disconnect --force-local-only` instead. This does not delete the
   Azure resource
   ([disconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-disconnect)).
5. Uninstall the agent.
6. Confirm the Azure resource, role assignments (including those of the machine
   identity) and credentials are removed. On Azure Local virtual machines, the
   Azure resource remains after step 4. Do not delete it until you have confirmed
   that deletion will not remove the virtual machine (ARC-OPEN-006).
7. Check the next bill for continuing service charges.

### Remove a lost server

Use this for a server that is destroyed, Expired or unreachable and will not
return. The steps are a design recommendation.

1. Confirm with the server owner that the server and every copy of it are gone or
   isolated.
2. Remove the machine identity's role assignments.
3. Revoke any onboarding or other credentials held on the server.
4. Delete the Azure resource, after checking the effects (ARC-OPEN-006).
5. Check the next bill for continuing service charges.

### Repair an Expired server

1. Record the extensions, machine identity role assignments, tags, alerts and
   the `azcmagent config list` output.
2. Choose a method:
   - **Disconnect and connect.** Use this unless you accept a preview. Expect to
     restore everything recorded in step 1 (ARC-OPEN-006).
     1. Remove extensions on the server, because an Expired server cannot be
        managed from Azure. Stop the extension manager, run
        `azcmagent extension remove --all`, then start it again
        ([extension command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-extension)).
     2. Run `azcmagent disconnect`. This deletes the Azure resource and resets the
        local agent configuration
        ([disconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-disconnect)).
        On Azure Local virtual machines enabled by Azure Arc, run only
        `azcmagent disconnect --force-local-only`. The Azure resource then
        remains, and how to connect again is unverified (ARC-OPEN-006).
     3. Reapply the local controls recorded in step 1. Pass:
        `azcmagent config list` shows the approved values.
     4. Connect again.
   - **`azcmagent reconnect` (preview, agent 1.70 or later).** It keeps the
     existing resource
     ([reconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-reconnect)).
     Whether it works for an Expired server is unverified.
3. If you use `reconnect`, check how the server stores its credential. With a
   Trusted Platform Module (TPM), the identity and its roles are kept. With
   file-based credentials, `--reset-identity` replaces the identity, and the new
   one has none of the old roles. A failed reset can still have changed the
   identity
   ([reconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-reconnect)).
4. Restore extensions, roles, tags and alerts. After `reconnect`, also check the
   local controls against step 1.
5. Check that `azcmagent show` reports Connected.

### Restore, replica and rebuild

A server restored from backup as a second instance carries the same identity as
the original. Two agents with the same source ID behave inconsistently, because
both act as one Azure resource
([prerequisites](https://learn.microsoft.com/azure/azure-arc/servers/prerequisites)).
Treat a replica the same way.

**Copy of a server that still exists, such as a test restore or replica.** Never
run plain `azcmagent disconnect` on it: that deletes the original's resource.

1. Keep the copy isolated from Azure.
2. On the copy, run `azcmagent disconnect --force-local-only`. This clears the
   local agent without deleting the Azure resource
   ([disconnect command](https://learn.microsoft.com/azure/azure-arc/servers/azcmagent-disconnect)).
3. If the copy needs Arc, set local controls and connect it with a unique
   `--resource-name`
   ([agent overview](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview)).
4. Check that the original still shows Connected and that each has its own
   resource.

**Replacement for a server that is gone, such as a failover or rebuild.** As a
design recommendation:

1. Confirm the original is gone or isolated, and cannot come back connected.
2. Record the old resource's extensions, identity roles, tags and alerts.
3. On a restored copy, run `azcmagent disconnect --force-local-only`.
4. Remove the old resource using [Remove a lost server](#remove-a-lost-server).
5. Onboard the replacement and restore what step 2 recorded.

A reinstalled operating system removes the agent but leaves the Azure resource.
Disconnect before reinstalling, or delete the resource. Then install and connect
again
([onboarding security](https://learn.microsoft.com/azure/azure-arc/servers/security-onboarding)).
Include restore and replica cases in the disconnection test.

## Deployment and guardrails

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| ARC-REQ-001 to ARC-REQ-006 | [Existing-server operating pattern](../../patterns/compute/arcservers-standard.md) and [procedure](../../runbooks/arc-enabled-servers-operations.md) exist. No Arc server Terraform component exists. | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is the composition location, not a verified root for this service. | No deployment or test evidence. Engineering owner. |

Private link scopes and machine extensions can be defined with the AzAPI
Terraform provider
([scope reference](https://learn.microsoft.com/azure/templates/microsoft.hybridcompute/privatelinkscopes),
[extension reference](https://learn.microsoft.com/azure/templates/microsoft.hybridcompute/machines/extensions)).
A search of `infra/` found no module or repository control for these resource
types.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| ARC-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Not found for this service. | Not found. | Not evidenced. | Review egress, scope public access and DNS manually. Network and security. |
| ARC-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Not found. | Not found. | Not evidenced. | Check TLS, disk encryption and credential storage on hosts. Security. |
| ARC-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Not found. | Not found. | Not evidenced. | Verify tags and cost allocation. Governance and engineering. |

Manual review is not an implemented control.

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace ARC-REQ-001–006 through the [arc-enabled-servers standard](../../standards/arc-enabled-servers.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify onboarding identity and host-local managed-identity callers. ARC-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Review Azure grants alongside host root, extension and guest-configuration privilege. ARC-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect onboarding credentials and host agent identity material. ARC-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify connection, extension, action and host security events. ARC-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Recover host data and identity independently of Azure inventory. ARC-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review agent support, extension allowlists and host patching. ARC-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve host, agent metadata, monitoring and backup locations. ARC-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review onboarding waves, local settings and extension changes. ARC-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect disconnected hosts, outdated agents and altered local controls. ARC-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Suggested gates require agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted. | Architecture, security, network and operations: no acceptance evidence. |
| Deployable | Pattern, onboarding method, control tests and runbooks verified. | Engineering, security and operations: no acceptance evidence. |
| Environment verification | Actual host settings, roles, network paths and alerts checked on the intended servers. | Environment owner and operators: unverified. |

## Validation checklist

- [ ] Open the cited sources and set `sources_checked`.
- [ ] Test that supported Arc traffic uses the Private Link path. Verify Entra ID, Resource Manager and other dependencies on their separate approved routes. Public Arc paths need an approved GR-001 exception.
- [ ] Agree requirements, measurable criteria, contract and owners.
- [ ] Confirm operating system and architecture support for each server.
- [ ] Test denied actions, blocked extensions, network paths and DNS.
- [ ] Test denied token requests and machine identity access.
- [ ] Test disconnection, local management, restore and reconnection.
- [ ] Exercise onboarding and offboarding on a non-production server.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| ARC-OPEN-001 | Server and network owners agree scope and connectivity. | Server and network owners |
| ARC-OPEN-002 | Security agrees allowlists, roles and incident handling. | Security owner |
| ARC-OPEN-003 | Unverified: SLA terms, availability zone behaviour, supported regions and which geographies have only one supporting region. | Evidence verifier and operations |
| ARC-OPEN-004 | Microsoft pages differ on customer data: the overview says Arc-enabled servers stores customer data, and the agent overview says it does not. Confirm too whether machine metadata leaves the chosen region, given the replication and same-region statements. Resolve before a residency or classification approval. | Evidence verifier and data owner |
| ARC-OPEN-005 | Unverified: encryption at rest of machine metadata, including customer-managed key support. | Evidence verifier and security |
| ARC-OPEN-006 | Unverified: effects of moving a machine, effects of deleting a connected server's resource, and what must be restored after disconnect and connect. Also unverified: how to remove or reconnect the resource of an Azure Local virtual machine after `--force-local-only`. Test restore and replica handling on a pilot. | Evidence verifier and platform |
| ARC-OPEN-007 | Closed: the 800-instance limit applies to the private link scope type. | Evidence verifier |
| ARC-OPEN-008 | Unverified: provider resource names, Azure Verified Module status and built-in Azure Policy definitions. | Engineering and policy owners |
| ARC-OPEN-009 | Unverified: current per-service prices. | Finance |
| ARC-OPEN-010 | Closed for setting names and Run Command blocking (ARC-D2). Control tests remain in the validation checklist. | Evidence verifier and security |
| ARC-OPEN-011 | Groups that can request tokens are documented (ARC-D9). Test the restriction on each operating system. | Security owner |
| ARC-OPEN-012 | Closed for CPU limits and the automatic agent upgrade default. Confirm upgrade behaviour on a pilot if you use the preview. | Operations |

## Related artefacts and sources

Sources are linked where used and quoted in the
[claims file](../../../sources/claims/azure-arc-enabled-servers-platform.yaml).
See also the
[SQL Server enabled by Azure Arc design](../data/sql-server-enabled-by-azure-arc-platform.md),
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md),
[ADR catalogue](../../standards/decisions/README.md) and
[compute patterns](../../patterns/compute/README.md). No service guide or
consuming workload design has been identified.
