---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Bastion administrative access platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.1 |
| Domain | Networking; identity, compute, security and management dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; Microsoft Learn sources checked on that date; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Other cited
statements describe documented product behaviour, which has not been tested in
Azure.

## Problem

Administrators need Remote Desktop Protocol (RDP) and Secure Shell (SSH)
access to virtual machines (VMs) without giving each VM a public IP address.
Without a shared service, each team builds and secures its own jump path.
Azure Bastion connects to VMs over their private IP addresses, and the VMs need
no public IP address, agent or special client software
([overview](https://learn.microsoft.com/en-us/azure/bastion/bastion-overview)).

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable administrative access with clear consumer boundaries | BAS-SRC-001 | Authoring request; not an approved requirements record |
| Controlled inbound and management paths | BAS-SRC-002, GR-001 | Repository guardrail |
| Protected sessions, credentials and recordings | BAS-SRC-002, GR-002 | Repository guardrail |
| Cost metadata and shared charges | BAS-SRC-002, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- VMs are administered without public IP addresses;
- one host can serve VMs in its virtual network and in peered networks;
- access to the path is granted through Azure roles, and connections can be
  audited.

## Scope

### Applicability

Use this design where people need interactive RDP or SSH access to VMs and the
organisation can operate a shared access path.

Do not use it, or assess another design first, where:

- the need is access to Azure Virtual Desktop or Remote Desktop Services,
  neither of which Bastion supports
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)); see the
  [Virtual Desktop platform](../compute/azure-virtual-desktop-platform.md);
- the virtual network receives a default route (`0.0.0.0/0`) advertised over
  ExpressRoute or VPN, which breaks the service
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq));
- the host would sit in a Virtual WAN hub, which is not supported. Use a spoke
  network with IP-based connection, which needs the Standard SKU or higher
  ([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison));
  Basic does not provide it. In a secured hub arrangement, the Bastion
  virtual network must have default route propagation disabled
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). Session
  recording needs the target VM in the Bastion virtual network or in a directly
  peered one
  ([session recording](https://learn.microsoft.com/en-us/azure/bastion/session-recording)).
  This design infers that targets reached only through a Virtual WAN hub cannot
  be recorded;
- the peered networks belong to subscriptions in different tenants
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq));
- Azure Private Link access to Bastion is required, which is not supported
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

Region, SKU, instance count, session demand, targets and owners are adopter
inputs. None is chosen or verified here.

### Inclusions

The Bastion host, its subnet, network security rules and public IP address,
peered access, the identity prerequisites for connecting, session recording,
monitoring and operating boundaries.

### Exclusions

VM build, guest operating system accounts and patching (see the
[VM platform](../compute/azure-virtual-machine-platform.md)), hybrid
connectivity (see [hybrid connectivity](hybrid-connectivity-platform.md)),
identity and privileged access design (see
[platform identity and access](../security/platform-identity-access.md)),
outbound internet access, and file or application publishing.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | BAS-OPEN-003 | Engineering role, TBD |
| Requirements register entry | BAS-OPEN-001 | Architecture role, TBD |
| Threat model and access review procedure | BAS-OPEN-004 | Security role, TBD |
| Runbook for session incidents, scaling and redeployment | BAS-REQ-005, BAS-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Administrators connect to eligible VMs through the Azure portal or, on Standard and higher, the native client. Eligible consumers TBD. | Platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Dedicated host or private-only host. Consumers supply VM-side rules, guest accounts and role requests. | Network, identity and consumer owners; inputs unverified. |
| Service expectations | Availability, support hours, concurrent sessions, RTO, maintenance notice and recording retention TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates the host, its subnet and rules; consumers own VMs and guest access; identity team owns role assignment. | Hand-offs and escalation unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for Bastion; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| BAS-SRC-001 | Request to author an Azure Bastion platform design | Not a versioned record; business requirements unverified |
| BAS-SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| BAS-SRC-003 | Microsoft Learn pages linked in this document | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| BAS-REQ-001 | Administer VMs without public IP addresses on them (BAS-SRC-001, 002) | In-scope VMs listed; none has a public IP for administration | BAS-DEC-001 | Inventory and connection tests missing |
| BAS-REQ-002 | Permit only documented network paths to and from the host (BAS-SRC-002) | GR-001 flow record, including the public inbound path or its absence | BAS-DEC-002 | Allowed and denied path tests missing |
| BAS-REQ-003 | Limit who can connect, and for how long (BAS-SRC-001, 002) | Roles, approval and review frequency TBD | BAS-DEC-003 | Allowed and denied access tests missing |
| BAS-REQ-004 | Keep an auditable record of connections (BAS-SRC-001) | Audit log retention TBD; whether sessions are recorded TBD | BAS-DEC-004 | Log query and recording playback missing |
| BAS-REQ-005 | Operate and recover the access path (BAS-SRC-001) | Availability, RTO and break-glass criteria TBD | BAS-DEC-005 | Failure and redeployment exercise missing |
| BAS-REQ-006 | Size capacity and attribute cost (BAS-SRC-001, 002) | Peak sessions, budget and GR-003 tag values TBD | BAS-DEC-001, 005 | Session and cost measurements missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.1,
2026-12-08; owner TBD. They have not been rendered or visually reviewed and use
generic shapes. Dotted arrows are management or record flows.

### Context and logical view

**Bastion platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/bastion-platform-logical.mmd).

```mermaid
flowchart LR
  admin["External: administrator"]
  identity["External: identity and role assignments"]
  subgraph hub["Trust boundary: hub virtual network (recommended)"]
    bastion["Recommended: Bastion host in AzureBastionSubnet"]
  end
  subgraph spoke["Trust boundary: peered consumer network (external)"]
    vm["External: virtual machine, private IP only"]
  end
  logs["Recommended: audit logs"]
  recording["Optional: recording storage"]

  admin -->|"authenticate"| identity
  admin -->|"HTTPS 443"| bastion
  bastion -->|"RDP 3389 or SSH 22"| vm
  bastion -.->|"BastionAuditLogs"| logs
  bastion -.->|"session recordings, Premium"| recording
```

Text description: an administrator signs in and connects to the Bastion host
over port 443. The host connects to a VM in its own or a peered network using
RDP or SSH over the private IP address. The host sends audit logs and, if
configured, recordings to separately provided destinations.

### Deployment view

**Bastion platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/bastion-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph region["Azure region (adopter input)"]
    subgraph hub["Hub virtual network (external)"]
      subgraph subnet["AzureBastionSubnet, /26 or larger"]
        host["Recommended: Bastion host"]
      end
    end
    subgraph spoke["Peered virtual network (external)"]
      vm["External: virtual machines"]
    end
    nsg["Recommended: network security group"]
    pip["Recommended: Standard static public IP, omitted for private-only"]
    workspace["External: Log Analytics workspace"]
    storage["Optional: recording storage account"]
  end

  nsg -.->|"associated with"| subnet
  pip -.->|"attached to"| host
  host -->|"connect over peering"| vm
  host -.->|"diagnostic setting"| workspace
  host -.->|"write recordings"| storage
```

Text description: in each region, a host sits in a dedicated subnet of the hub
network with an associated network security group. A public IP address is
attached unless the deployment is private-only. Deployment tooling and state
placement are not designed (BAS-OPEN-003).

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| BAS-DEC-001 | BAS-REQ-001, 006 | One dedicated host per region in a hub network, serving peered networks. Reduces hosts and cost; creates a shared dependency. | Recommended; [hub-spoke platform](hub-spoke-platform.md), [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended and does not decide Bastion. | TBD |
| BAS-DEC-002 | BAS-REQ-002 | Attach a network security group with the full documented rule set. A missed rule can break the service. | Recommended; repository VNet controls expect a group on this subnet. | TBD |
| BAS-DEC-003 | BAS-REQ-003 | Time-bound role assignment and no shareable links unless approved. Adds an activation step. | Recommended; assignments untested. | TBD |
| BAS-DEC-004 | BAS-REQ-004 | Always collect audit logs. Add session recording only where a stated requirement justifies Premium and its limits, including that targets must be in the Bastion virtual network or [directly peered](#session-recording) to it. | Recommended; requirement TBD. | TBD |
| BAS-DEC-005 | BAS-REQ-005–006 | Choose SKU, zones and instance count from stated needs, before deployment where the setting cannot change later. | Adopter decision; no SKU chosen. | TBD |

No ADR records a Bastion decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Developer SKU | BAS-DEC-005 | Development or test, one VM connection at a time | Shared resource with no peering; Microsoft states it is not suitable for production. |
| Private-only (Premium) | BAS-REQ-002, BAS-DEC-005 | No public entry point is allowed and administrators have private connectivity | Cannot be converted from a regular deployment. See [private-only](#private-only-deployment). |
| Host in each consumer network | BAS-REQ-001, BAS-DEC-001 | Isolation or no peering | More hosts to pay for and operate. |
| Public IP on each VM | BAS-REQ-001 | Not preferred | Exposes each VM and needs a GR-001 exception. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### SKUs and capacity

All rows are from the
[SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison).

| SKU | Instances and documented sessions | Notable features |
| --- | --- | --- |
| Developer | Shared; one VM connection at a time | Region-limited; no peering |
| Basic | Fixed 2; 40 RDP or 80 SSH | Dedicated host, peering |
| Standard | 2 to 50; up to 1,000 RDP or 2,000 SSH | Adds native client, custom port, IP-based connection, shareable link, file transfer, copy and paste restriction, Linux over RDP and Windows over SSH |
| Premium | As Standard | Adds session recording and private-only |

You can upgrade a SKU, which takes about 10 minutes, but not downgrade: that
needs deletion and redeployment
([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)).
The maximum supported display resolution is 1920 x 1080
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

Per-instance capacity depends on the workload: Microsoft quotes 20 concurrent
RDP or 40 concurrent SSH connections for medium workloads. Changing the
instance count is manual, needs Standard or higher, and **disrupts active
connections**, so plan it for a maintenance window. A small subnet limits the
instance count
([host scaling](https://learn.microsoft.com/en-us/azure/bastion/configure-host-scaling)).
No autoscale capability was found; do not assume one.

Microsoft's pages disagree on the starting SKU. The SKU comparison says Premium
is recommended for production, while
[cost optimisation](https://learn.microsoft.com/en-us/azure/bastion/cost-optimization)
advises starting production with Basic unless advanced features are needed.
Choose from the features your requirements need. The portal's default
deployment selects Standard
([quickstart](https://learn.microsoft.com/en-us/azure/bastion/quickstart-host-portal)),
so state the SKU explicitly.

### Topology and peering

A host is deployed per virtual network and can reach VMs in peered networks, in
hub-and-spoke or full-mesh layouts, over regional or global peering
([peering](https://learn.microsoft.com/en-us/azure/bastion/vnet-peering)).
Users may see more than one host where several are reachable through peering
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)), so publish
which host consumers should use.

Moving the virtual network to another resource group requires deleting Bastion
first ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

### Subnet, public IP and routing

| Requirement | Source |
| --- | --- |
| Subnet named `AzureBastionSubnet`, `/26` or larger, in the same virtual network and resource group as the host, with no other resources | [Configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings) |
| Public IP address, where used, is Standard SKU and static | [Configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings) |
| No user-defined route on the subnet | [FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq) |

Older hosts in `/27` subnets continue to work
([configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings)).

The repository [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
accepts a route table and a NAT gateway per subnet. Set neither on
`AzureBastionSubnet`: routes are unsupported and NAT gateway association was
not checked. The module also turns default outbound access off; whether Azure
accepts that on this subnet, or it affects the outbound rules below, is
unverified (BAS-OPEN-006).

**Private DNS.** Do not link private DNS zones with these exact names to the
Bastion virtual network: `management.azure.com`, `blob.core.windows.net`,
`core.windows.net`, `vaultcore.windows.net`, `vault.azure.net` and `azure.com`.
Zones with a `privatelink.` prefix are acceptable
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). Check this
against the
[private connectivity platform](private-service-connectivity-platform.md) when
the host shares a hub with central DNS links. Bastion is not supported with
Azure Private DNS zones in national clouds
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

### Network security group rules

A group on `AzureBastionSubnet` is optional to Azure, but if you apply one you
must create all of these rules
([NSG access](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg)).

| Direction | Ports | Source | Destination |
| --- | --- | --- | --- |
| Inbound | TCP 443 | `Internet`, or specific public IP addresses | Any |
| Inbound | TCP 443 | `GatewayManager` | Any |
| Inbound | TCP 443 | `AzureLoadBalancer` | Any |
| Inbound | 8080, 5701 (any protocol) | `VirtualNetwork` | `VirtualNetwork` |
| Outbound | 22, 3389 | Any | `VirtualNetwork` |
| Outbound | TCP 443 | Any | `AzureCloud` |
| Outbound | 8080, 5701 | `VirtualNetwork` | `VirtualNetwork` |
| Outbound | 80 | Any | `Internet` |

- Custom target ports need matching outbound rules to `VirtualNetwork`.
- On target subnets, allow RDP, SSH or the custom port from Bastion.
  **Microsoft recommends** scoping the source to the `AzureBastionSubnet`
  address range.
- **Recommended:** narrow the inbound `Internet` source to known administrator
  egress addresses where those are stable.
- Where Kerberos is used,
  [Microsoft lists](https://learn.microsoft.com/en-us/azure/bastion/secure-bastion)
  required ports 53, 88, 389, 464 and 636.

### Private-only deployment

Private-only needs Premium and is set at deployment; an existing regular
deployment cannot be changed to it
([private-only](https://learn.microsoft.com/en-us/azure/bastion/private-only-deployment)).
Access from on-premises needs ExpressRoute or VPN and IP-based connection, and
an end-to-end private path needs the native client rather than the portal. Do
not block inbound virtual network traffic on port 443 to the subnet. Whether
the other rules above differ for private-only was not checked.

Session recording
[is not available through the native client](https://learn.microsoft.com/en-us/azure/bastion/session-recording).
Do not assume one deployment can give both an end-to-end private path and
recorded sessions; verify this before choosing Premium for both reasons.

### Identity and access

To connect, a user needs the Reader role on the VM, its network interface, the
Bastion resource and, for a peered target, the target virtual network. Guest
operating system rights still apply, such as membership of Remote Desktop Users
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). Deploying
needs permissions including `Microsoft.Network/virtualNetworks/write`,
`Microsoft.Network/virtualNetworks/subnets/join/action` and public IP address
permissions.

Microsoft Entra ID sign-in
([Entra ID authentication](https://learn.microsoft.com/en-us/azure/bastion/bastion-entra-id-authentication)):

- SSH in the portal is generally available; RDP in the portal is in public
  preview;
- it needs the Virtual Machine Administrator Login or Virtual Machine User
  Login role and the `AADLoginForWindows` or `AADSSHLoginForLinux` VM extension;
- Entra ID RDP needs a target running Windows 10 version 20H2 or later,
  Windows 11 version 21H2 or later, or Windows Server 2022 or later;
- Entra ID RDP cannot be used together with graphical session recording;
- Entra ID authentication is not supported for IP-based RDP connections; for
  IP-based SSH connections it is supported through the native client;
- guest users cannot sign in to VMs with Entra ID
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

The
[SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)
shows Kerberos authentication for Developer as well as higher SKUs. An earlier
statement that portal Kerberos sign-in starts at Basic, citing the
[RDP connection](https://learn.microsoft.com/en-us/azure/bastion/bastion-connect-vm-rdp-windows)
page, has not been reconciled with it (unverified). Plan on Basic or higher and
test before relying on Developer.

**Microsoft recommends**
([secure Bastion](https://learn.microsoft.com/en-us/azure/bastion/secure-bastion)):
just-in-time access through Privileged Identity Management, regular access
reviews, privileged access workstations, SSH keys stored as Key Vault secrets,
and read-only access for shareable links. Control Key Vault access with
[Azure role-based access control](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-access-policy),
not legacy access policies; see
[secrets and key management](../security/secrets-key-management-platform.md).

A shareable link can be used by someone without Azure credentials
([configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings)).
**Recommended:** leave it disabled unless the adopting organisation approves a
named use.

### Session recording

Premium only. Behaviour from
[session recording](https://learn.microsoft.com/en-us/azure/bastion/session-recording):

- the target VM must be in the virtual network that contains the host, or in a
  virtual network directly peered to it. This design infers that targets reached
  only through a Virtual WAN hub cannot be recorded;
- every session through a recording-enabled host is recorded;
- recordings go to one container in one storage account at a time;
- the storage account must not have immutability policies, and blob versioning
  must not apply to the recordings;
- writing uses a shared access signature URL, or a managed identity with
  Storage Blob Data Contributor. Microsoft recommends the managed identity,
  which is in preview;
- viewing needs Storage Blob Data Reader, and the storage account needs a
  cross-origin (CORS) GET rule for the host's `bst-` DNS name.

**The shared access signature is a long-lived credential.** Microsoft's steps
grant it Read, Create, Write and List and set the expiry long into the future.
It can still expire. This design infers that recording stops
when it expires (unverified). **Recommended:** if this route is used, treat the
URL as a secret, record its owner and expiry date, alert before expiry and
rehearse replacement. Whether to use the preview managed identity instead is an
adopter decision.

The immutability restriction matters where recordings are compliance evidence:
this destination does not by itself give tamper-proof retention. The security
owner must decide how that requirement is met. Storage network restrictions
compatible with recording were not checked.

SSH command logging, RDP Vision and SSH Vision are previews in limited regions
([configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings))
and are not part of this design.

### Reliability and regional resilience

From [reliability in Bastion](https://learn.microsoft.com/en-us/azure/reliability/reliability-bastion):

- availability zone support is **in preview**, for Basic and higher, either
  zone-redundant or zonal, and fixed at deployment;
- a zone-redundant host typically sees a few seconds of downtime in a zone
  outage; sessions in the failed zone end, and replacement of instances is not
  guaranteed;
- zone redundancy needs a Standard zone-redundant public IP address;
- Bastion is a single-region service.

**Microsoft recommends** Basic or higher and zone redundancy in supported
regions. Where the overall solution spans multiple regions with separate virtual
networks in each, it recommends deploying Bastion into each region. Whether to
accept a preview feature is an adopter decision. Check region support at
deployment time.

Existing sessions disconnect during maintenance on the Bastion resource
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
**Recommended:** document a break-glass access method for when Bastion or its
region is unavailable; none is designed here, and it does not authorise public
IP addresses on VMs. Deployment takes about 10 minutes
([quickstart](https://learn.microsoft.com/en-us/azure/bastion/quickstart-host-portal)),
which is one part of any recovery time, not an RTO.

### Monitoring

| Signal | Detail |
| --- | --- |
| Metrics | `pingmesh` (communication status, 1 good, 0 bad), `sessions`, `total`, `usage_user`, `used` ([reference](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion-reference)). For session count Microsoft gives average aggregation at 5 or 15 minutes, split by instance. |
| Logs | `BastionAuditLogs` category, table `MicrosoftAzureBastionAuditLogs`; needs a diagnostic setting ([monitor](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion)). |
| Live sessions | Can be listed and force-disconnected ([session monitoring](https://learn.microsoft.com/en-us/azure/bastion/session-monitoring)). |
| Health | Set up Resource Health alerts ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-bastion)); add Service Health alerts. |

No Microsoft alert thresholds for Bastion were found. Thresholds, retention and
routing are adopter inputs. See the
[central monitoring pattern](../../patterns/management/central-monitoring.md)
and the [Azure Monitor platform](../management/azure-monitor-platform.md).
Where network flow logging is needed, use virtual network flow logs: network
security group flow logs
[retire on 30 September 2027](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview).

### Cost

- Dedicated SKUs are charged hourly by SKU and instance count from deployment,
  whether or not anyone connects
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- Outbound data is charged; the first 5 GB per month is free. The Developer SKU
  is free
  ([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)).
- Recording storage is charged separately. Zone support adds no cost.
- **Microsoft recommends** consolidating access through hosts in hub networks
  ([cost optimisation](https://learn.microsoft.com/en-us/azure/bastion/cost-optimization)).

No prices were checked.

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Starting SKU | SKU comparison and cost optimisation differ | Adopter decision |
| Zone regions | The reliability page lists 30 regions; configuration settings lists 12 | Prefer the reliability page and verify at deployment |
| Developer zones | The SKU comparison table indicates zone support for Developer; the reliability page requires Basic or higher | Do not rely on Developer zones |
| IPv6 | Configuration settings and [what's new](https://learn.microsoft.com/en-us/azure/bastion/whats-new) show dual stack in preview; the FAQ says it is not supported | Treat as preview, inbound leg only |
| Entra ID RDP | The FAQ says portal RDP is not supported; the Entra ID page says public preview | Treat as preview |
| Inbound 22 and 3389 on the Bastion subnet | The NSG page says they are not required; the security page says native client scenarios can be an exception | Do not add without a tested need |
| Ports 8080 and 5701 protocol | The NSG page table says any protocol; its script uses TCP | Follow the table and test |
| Private-only reach | [Architecture](https://learn.microsoft.com/en-us/azure/bastion/design-architecture) says same virtual network; the private-only page adds peered networks | Test peered access |
| Not checked | Subscription limits, SLA percentage, Developer SKU target rules, NAT gateway on the subnet | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Bastion host | Access path; BAS-REQ-001, 004–006 | Portal and native client over 443 | Owner TBD; no component |
| Subnet, group and public IP | Network boundary; BAS-REQ-002 | Rules above; [VNet pattern](../../patterns/networking/virtual-network.md) covers the network and subnets only | Network owner; unverified |
| Identity and roles | Authorisation; BAS-REQ-003 | Azure roles and guest accounts | Identity owner; unverified |
| Logs and recording storage | Audit; BAS-REQ-004 | Diagnostic setting; storage container | Operations and security owners; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement in a hub or management network, per region | Enterprise supplies scope; platform runs the host | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Role assignment, activation and review | Identity team supplies; consumers request and review | Untested |
| Networking | Peering, rules, DNS zone links, no injected default route | Network owner supplies; consumers allow Bastion on their subnets | Untested |
| Governance | Tags, policy scope, exceptions | Governance owner reviews | No assignment |
| Monitoring | Logs, alerts, incident routing | Operations supplies; consumers report impact | Targets TBD |

## Security and threat model

Assets are administrator credentials, sessions, recordings, role assignments
and the VMs reachable through the host. Trust boundaries are administrator to
host, host to consumer network and operator to management plane. No formal
threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| BAS-THR-001: stolen identity used to reach VMs | BAS-REQ-003 | Time-bound roles, strong sign-in, privileged workstations; identity owner | Denied access tests missing | Guest compromise remains; acceptance TBD |
| BAS-THR-002: unwanted network exposure or lateral movement | BAS-REQ-002, GR-001 | Full rule set, narrowed sources, target rules from the Bastion subnet only; network owner | Path tests missing | One host can reach every peered network its rules allow; acceptance TBD |
| BAS-THR-003: shareable link or file transfer leaks access or data | BAS-REQ-003, GR-002 | Disable unless approved; security owner | Configuration review missing | Acceptance TBD |
| BAS-THR-004: audit record missing or altered | BAS-REQ-004 | Diagnostic setting, restricted storage access, protected and tracked recording SAS where used; security owner | Query and playback tests missing | No immutability on the recording destination; acceptance TBD |
| BAS-THR-005: access path unavailable during an incident | BAS-REQ-005 | Zone and region choices, break-glass method; operations owner | Exercise missing | Recovery risk; acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [VNet pattern](../../patterns/networking/virtual-network.md) | [Subnet, public IP and routing](#subnet-public-ip-and-routing) | BAS-REQ-002 | Creates no security group, public IP or Bastion host |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring) | BAS-REQ-004–005 | Bastion signals and thresholds not mapped |
| No Bastion pattern exists | Host, recording and access | BAS-REQ-001, 003, 006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Azure Bastion
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | BAS-REQ-005, BAS-DEC-005 | Zones and a host per region | Zones are preview; recovery targets and exercises missing |
| Security | BAS-REQ-001–004, BAS-DEC-002–004 | No VM public IPs, full rules, time-bound roles, audit logs | The public path accepts inbound 443; private-only costs more and constrains clients |
| Cost Optimization | BAS-REQ-006, BAS-DEC-001, 005 | Hub consolidation, sized SKU and instances | Hourly charge when idle; budget TBD |
| Operational Excellence | BAS-REQ-004–005 | Diagnostic logs, change windows, infrastructure as code | No component or runbook |
| Performance Efficiency | BAS-REQ-006 | Instance count matched to concurrent sessions | Manual scaling disrupts sessions; load not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Confirm peering, rules and access request | Supply VM list, protocol, ports and approvers | No runbook |
| Operations | Watch health, sessions and capacity; review access and logs | Maintain guest accounts; report failures | Targets TBD |
| Change and transition | Schedule scaling and upgrades; announce session loss | Save work before the window | SKU downgrade, zone and private-only changes need redeployment |
| Exceptions and deprecation | Record approvals and review dates; track preview features | Accept risk through the accountable authority | None approved |
| Offboarding | Remove roles, rules and peering; keep or dispose of records | Confirm no remaining dependency | Retention TBD |

## Deployment and guardrails

No Bastion module, deployment root or Terragrunt unit exists in this
repository. The [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
can create `AzureBastionSubnet` and associate an existing security group; its
[single-service root](../../../infra/terraform/examples/virtual-network/README.md)
does not deploy Bastion.

**Warning:** that root also attaches one security group with only Azure's default
rules to every subnet that is not exempt, including `AzureBastionSubnet`. Those
rules are not enough. Microsoft says every
[Bastion rule](#network-security-group-rules) must exist, and that omitting any
blocks the host from receiving platform updates
([NSG access](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg)).
Before deploying Bastion, give the subnet a security group that carries the full
rule set, in place of the root's default group.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| BAS-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | [VNet controls](../../../infra/policy-as-code/VNet.md) check a security group is associated with the subnet and default outbound access is off | Rules, routes and flows unchecked; no host check; policy owner |
| BAS-REQ-004, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for Bastion | Transport, recording storage and access settings unverified; security owner |
| BAS-REQ-006, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for the host or public IP; VNet tag checks cover the network only | Tag values and controls missing; governance owner |

Built-in policy definitions seen for Bastion only enable diagnostic logging by
category group, to Log Analytics, Event Hubs or storage
([networking policy reference](https://learn.microsoft.com/en-us/azure/networking/policy-reference)).
None is assigned by this repository.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Threat model, SKU and exposure decisions, operating responsibilities | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised connection, denial, logging and recovery tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm region, SKU, instance count, sessions, targets and owners.
- [ ] Recheck Microsoft sources, preview status and region support.
- [ ] Test every security group rule, target rule and denied path.
- [ ] Test access with permitted and unpermitted identities.
- [ ] Verify audit logs and, if used, recording playback.
- [ ] Exercise break-glass access and redeployment.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| BAS-OPEN-001 | BAS-REQ-001–006 | Requirements, targets, owners and register entry missing | Architecture and repository owners | Open |
| BAS-OPEN-002 | BAS-SRC-003 | Source check done 2026-12-08 and its findings applied; nothing tested in Azure | Evidence verifier | Closed |
| BAS-OPEN-003 | BAS-DEC-001–005 | No component, deployment root, pattern or ADR | Engineering and architecture owners | Open |
| BAS-OPEN-004 | BAS-THR-001–005 | No threat model or risk acceptance | Security owner | Open |
| BAS-OPEN-005 | BAS-REQ-005 | No runbook, alert thresholds or break-glass method | Operations owner | Open |
| BAS-OPEN-006 | BAS-REQ-002, GR-001 | Effect of default outbound access off on `AzureBastionSubnet` unverified | Network and engineering owners | Open |

## Related artefacts and sources

- Reference architectures: [hub-and-spoke](hub-spoke-platform.md),
  [hybrid connectivity](hybrid-connectivity-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [NAT Gateway](nat-gateway-platform.md),
  [virtual machines](../compute/azure-virtual-machine-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Guardrails and ADR: GR-001, GR-002, GR-003 above;
  [ADR-0001, Recommended](../../adrs/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn sources are linked beside the claims they support.
