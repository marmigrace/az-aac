---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Bastion administrative access platform

Azure Bastion is a managed Azure service that gives administrators Remote
Desktop Protocol (RDP) and Secure Shell (SSH) access to virtual machines (VMs)
over their private IP addresses. This page is for the team that would run one
shared Bastion for many teams.

1. Check that [Applicability](#applicability) allows it.
2. Decide the [SKU](#skus-and-capacity) (product tier), network exposure, who
   can connect and [whether to record sessions](#session-recording).
3. Follow the [build sequence](#build-sequence), then run the
   [validation checklist](#validation-checklist).

Know these before you deploy:

- You cannot downgrade a SKU, change availability zones later or convert a
  regular deployment to private-only. Each needs a new deployment.
- Scaling and maintenance disconnect active sessions.
- The regular deployment has a public endpoint, which needs a recorded
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md) exception.
- Session recording conflicts with the repository
  [Blob Storage standard](../../standards/blob-storage.md).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.1 |
| Domain | Networking, with identity, compute, security and management dependencies |
| Owner | Network platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Microsoft Learn sources checked on that date. No design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Other cited
statements describe documented product behaviour, which has not been tested in
Azure.

## Problem

Administrators need RDP and SSH access to VMs without giving each VM a public IP
address. Without a shared service, each team builds and secures its own jump
path. Azure Bastion connects to VMs over their private IP addresses. The VMs need
no public IP address, agent or special client software
([overview](https://learn.microsoft.com/en-us/azure/bastion/bastion-overview)).

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable administrative access with clear consumer boundaries | BAS-SRC-001 | Authoring request, not an approved requirements record |
| Controlled inbound and management paths | BAS-SRC-002, GR-001 | Repository guardrail |
| Protected sessions, credentials and recordings | BAS-SRC-002, GR-002 | Repository guardrail |
| Cost metadata and shared charges | BAS-SRC-002, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- you administer VMs without public IP addresses on them,
- one host can serve VMs in its virtual network and in peered networks,
- Azure roles grant access to the path, and connections can be audited.

## Scope

### Applicability

Use this design where people need interactive RDP or SSH access to VMs and the
organisation can operate a shared access path.

Do not use it, or assess another design first, where:

- you need access to Azure Virtual Desktop or Remote Desktop Services. Bastion
  supports neither ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). See the
  [Virtual Desktop platform](../compute/azure-virtual-desktop-platform.md).
- the virtual network receives a default route (`0.0.0.0/0`) advertised over
  ExpressRoute or VPN, which breaks the service
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- Azure Route Server advertises `0.0.0.0/0` to the Bastion virtual network,
  which also breaks the service ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- you want the host inside a Virtual WAN hub, which is not supported
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- the peered networks belong to subscriptions in different tenants
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- you need Azure Private Link access to Bastion, which is not supported
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

Region, SKU, instance count, session demand, targets and owners are adopter
inputs. None is chosen or verified here.

#### Using Bastion with Virtual WAN

You can use Bastion with Virtual WAN only on these conditions:

- Put the host in a spoke virtual network, not in the hub.
- Use IP-based connection to reach VMs through the hub
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). It needs the Standard SKU or higher
  ([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)). Basic does not provide
  it.
- With a secured hub (Azure Firewall in the hub), disable default route
  propagation on the Bastion virtual network connection
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

If you also need session recording, the target VM must be in the Bastion virtual
network or in a directly peered one
([session recording](https://learn.microsoft.com/en-us/azure/bastion/session-recording)). This design infers that
targets reached only through a Virtual WAN hub cannot be recorded.

### Inclusions

The Bastion host, its subnet, network security rules and public IP address,
peered access, the identity prerequisites for connecting, session recording,
monitoring and operating boundaries.

### Exclusions

- VM build, guest operating system accounts and patching. See the
  [VM platform](../compute/azure-virtual-machine-platform.md).
- Hybrid connectivity. See [hybrid connectivity](hybrid-connectivity-platform.md).
- Identity and privileged access design. See
  [platform identity and access](../security/platform-identity-access.md).
- Outbound internet access, and file or application publishing.

### Backlog

Not designed. Priority and dates are TBD, and none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Verify private-only component, root and controls | BAS-OPEN-003 | Engineering role, TBD |
| Agree targets, owners and acceptance for the Bastion standard | BAS-OPEN-001 | Architecture role, TBD |
| Threat model and access review procedure | BAS-OPEN-004 | Security role, TBD |
| Rehearse the candidate runbook for session incidents, scaling and redeployment | BAS-REQ-005, BAS-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Administrators connect to eligible VMs through the Azure portal or, on Standard and higher, the native client (a local tool run through the Azure CLI). Eligible consumers TBD. | Platform and consumer owners. Agreement unverified. |
| Variants and prerequisites | Dedicated host or private-only host. Consumers supply VM-side rules, guest accounts and role requests. | Network, identity and consumer owners. Inputs unverified. |
| Service expectations | Availability, support hours, concurrent sessions, recovery time objective (RTO), maintenance notice and recording retention TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | The platform team operates the host, its subnet and rules. Consumers own VMs and guest access. The identity team owns role assignment. | Hand-offs and escalation unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations.
Provisioning requirements are recorded in the
[Bastion resource standard](../../standards/bastion.md).

| Source ID | Source | Verification status |
| --- | --- | --- |
| BAS-SRC-001 | Request to author an Azure Bastion platform design | Not a versioned record. Business requirements unverified |
| BAS-SRC-002 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| BAS-SRC-003 | Microsoft Learn pages linked in this document | Checked 2026-12-08, not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| BAS-REQ-001 | Administer VMs without public IP addresses on them (BAS-SRC-001, 002) | In-scope VMs listed. None has a public IP for administration | BAS-DEC-001 | Inventory and connection tests missing |
| BAS-REQ-002 | Permit only documented network paths to and from the host (BAS-SRC-002) | GR-001 flow record, including the public inbound path and its exception, or the absence of that path | BAS-DEC-002 | Allowed and denied path tests missing |
| BAS-REQ-003 | Limit who can connect, and for how long (BAS-SRC-001, 002) | Roles, approval and review frequency TBD | BAS-DEC-003 | Allowed and denied access tests missing |
| BAS-REQ-004 | Keep an auditable record of connections (BAS-SRC-001) | Audit log retention TBD. Whether sessions are recorded TBD | BAS-DEC-004 | Log query and recording playback missing |
| BAS-REQ-005 | Operate and recover the access path (BAS-SRC-001) | Availability, RTO and break-glass (emergency access) criteria TBD | BAS-DEC-005 | Failure and redeployment exercise missing |
| BAS-REQ-006 | Size capacity and attribute cost (BAS-SRC-001, 002) | Peak sessions, budget and GR-003 tag values TBD | BAS-DEC-001, 005 | Session and cost measurements missing |

## Diagrams

Both views show proposed designs. Version 0.2, 2026-12-12. Owner to confirm.
The dashed arrow is optional. The deployment view shows regular Bastion.

### Context and logical view

**Bastion platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/bastion-platform-logical.mmd).

```mermaid
flowchart TB
  admin["Administrator"]
  identity["Microsoft Entra ID"]
  subgraph hub["Hub virtual network"]
    bastion["Azure Bastion"]
  end
  subgraph spoke["Peered virtual network"]
    vm["Virtual machine with private IP"]
  end
  logs["Log Analytics workspace"]
  recording["Recording storage account"]
  admin -->|"Sign in to Azure"| identity
  admin -->|"HTTPS 443"| bastion
  bastion -->|"RDP 3389 or SSH 22"| vm
  bastion -->|"Audit logs"| logs
  bastion -.->|"Eligible Premium sessions"| recording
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
  subgraph region["Azure region"]
    subgraph hub["Hub virtual network"]
      subgraph subnet["AzureBastionSubnet, /26 or larger"]
        host["Azure Bastion"]
      end
    end
    subgraph spoke["Peered virtual network"]
      vm["Virtual machine with private IP"]
    end
    nsg["Network security group"]
    pip["Standard static public IP"]
    workspace["Log Analytics workspace"]
    storage["Recording storage account"]
  end
  nsg -->|"Applies subnet rules"| subnet
  pip -->|"Regular deployment"| host
  host -->|"Connect over peering"| vm
  host -->|"Audit logs"| workspace
  host -.->|"Eligible Premium sessions"| storage
```

Text description: in each region, a host sits in a dedicated subnet of the hub
network with an associated network security group. A public IP address is
attached unless the deployment is private-only. State placement and Azure
validation remain open (BAS-OPEN-003).

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| BAS-DEC-001 | BAS-REQ-001, 006 | One dedicated host per region in a hub network, serving peered networks. Reduces hosts and cost, but creates a shared dependency. | Recommended. See [hub-spoke platform](hub-spoke-platform.md). [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) is Recommended and does not decide Bastion. | TBD |
| BAS-DEC-002 | BAS-REQ-002 | Attach a network security group (NSG) with the full documented rule set. A missed rule can break the service. Public access needs a GR-001 exception with an approver and review date. | Recommended. Repository VNet controls expect a group on this subnet. No exception approved. | TBD |
| BAS-DEC-003 | BAS-REQ-003 | Time-bound role assignment, including guest or VM sign-in rights, and no shareable links unless approved. Adds an activation step. Standing inherited roles [defeat the time limit](#identity-and-access). | Recommended. Assignments untested. | TBD |
| BAS-DEC-004 | BAS-REQ-004 | Always collect audit logs. Add session recording only where a stated requirement justifies Premium and its limits. Targets must be in the Bastion virtual network or [directly peered](#session-recording) to it. | Recommended. Requirement TBD. | TBD |
| BAS-DEC-005 | BAS-REQ-005–006 | Choose SKU, zones and instance count from stated needs, before deployment where the setting cannot change later. If you must block clipboard copy and paste, choose Standard or higher. | Adopter decision. No SKU chosen. | TBD |

No Architecture Decision Record (ADR) records a Bastion decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Developer SKU | BAS-DEC-005 | Development or test, one VM connection at a time | Shared resource with no peering. Microsoft states it is not suitable for production. |
| Private-only (Premium) | BAS-REQ-002, BAS-DEC-005 | No public entry point is allowed and administrators have private connectivity | Cannot be converted from a regular deployment. Use the private-only profile with its external prerequisites and open verification gates. See [private-only](#private-only-deployment). |
| Host in each consumer network | BAS-REQ-001, BAS-DEC-001 | Isolation or no peering | More hosts to pay for and operate. |
| Public IP on each VM | BAS-REQ-001 | Not preferred | Exposes each VM and needs a GR-001 exception. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### SKUs and capacity

All rows are from the [SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison).

| SKU | Instances and documented sessions | Notable features |
| --- | --- | --- |
| Developer | Shared. One VM connection at a time | Region-limited, no peering |
| Basic | Fixed 2 instances. 40 RDP or 80 SSH | Dedicated host, peering |
| Standard | 2 to 50 instances. Up to 1,000 RDP or 2,000 SSH | Adds native client, custom port, IP-based connection, shareable link, file transfer, copy and paste restriction, Linux over RDP and Windows over SSH |
| Premium | As Standard | Adds session recording and private-only |

- You can upgrade a SKU, which takes about 10 minutes. You cannot downgrade:
  that needs deletion and redeployment
  ([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)).
- The maximum supported display resolution is 1920 x 1080
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- Per-instance capacity depends on the workload. Microsoft quotes 20 concurrent
  RDP or 40 concurrent SSH connections for medium workloads.
- Changing the instance count is manual, needs Standard or higher, and
  **disrupts active connections**. Plan it for a maintenance window.
- A small subnet limits the instance count
  ([host scaling](https://learn.microsoft.com/en-us/azure/bastion/configure-host-scaling)).
- No autoscale capability was found. Do not assume one.

Microsoft's pages disagree on the starting SKU. The SKU comparison recommends
Premium for production.
[Cost optimisation](https://learn.microsoft.com/en-us/azure/bastion/cost-optimization) advises starting production
with Basic unless you need advanced features. Choose from the features your
requirements need. The portal's default deployment selects Standard
([quickstart](https://learn.microsoft.com/en-us/azure/bastion/quickstart-host-portal)), so state the SKU explicitly.

### Topology and peering

You deploy a host per virtual network. It can reach VMs in peered networks, in
hub-and-spoke or full-mesh layouts, over regional or global peering
([peering](https://learn.microsoft.com/en-us/azure/bastion/vnet-peering)). Users may see more than one host where
several are reachable through peering ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). Publish
which host consumers should use.

To move the virtual network to another resource group, you must delete Bastion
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
`AzureBastionSubnet`. Routes are unsupported, and NAT gateway association was
not checked.

The module also turns default outbound access off (a private subnet). Whether
Azure accepts that on this subnet, or it affects the outbound rules below, is
unverified (BAS-OPEN-006). Microsoft says private subnets do not apply to
delegated or managed subnets that host platform services
([default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)).
It does not say whether this subnet is one.

1. Test the setting in a non-production network before any shared use.
2. Treat any of these as failure: Azure refuses the subnet or host, the
   `pingmesh` metric is not 1, or a permitted connection fails.
3. If it fails, stop. Check the subnet rules, routes, DNS and service health.
   A failed connection does not establish that default outbound access is needed.
4. Keep default outbound access off unless the network owner confirms the
   [VNET-STD-003](../../standards/virtual-network.md) exception applies.
   Record the exception and obtain approval for any policy skip before retesting.
   The [virtual network test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
   proved drift detection on an ordinary subnet. It did not test Bastion.

**Private DNS.** Do not link private DNS zones with these exact names to the
Bastion virtual network: `management.azure.com`, `blob.core.windows.net`,
`core.windows.net`, `vaultcore.windows.net`, `vault.azure.net` and `azure.com`.
Zones with a `privatelink.` prefix are acceptable
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). If the host shares a hub with central DNS links,
check them against the
[private connectivity platform](private-service-connectivity-platform.md).
Bastion is not supported with Azure Private DNS zones in national clouds
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

### Network security group rules

Azure does not require a group on `AzureBastionSubnet`. If you apply one, you
must create all of these rules ([NSG access](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg)). This
design requires one (BAS-DEC-002). These rules are for the regular deployment,
not private-only.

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

The inbound `Internet` rule exposes a public endpoint. Record a GR-001
exception with the reason, compensating controls, approver and review or expiry
date. **Recommended:** narrow this source to known administrator egress
addresses where those are stable.

Custom target ports need matching outbound rules to `VirtualNetwork`.

On each target subnet:

1. Allow RDP, SSH or the custom port from Bastion. **Microsoft recommends**
   scoping the source to the `AzureBastionSubnet` address range.
2. **Recommended:** add a deny rule for RDP, SSH and custom management ports
   from all other sources, including `VirtualNetwork`. Give it a larger priority
   number than the allow rule, so the allow is evaluated first.
3. Check any required emergency access path before applying the deny rule.
4. Open a new session through Bastion. Confirm a fresh direct connection
   from an unauthorised peer fails on the same port. Existing sessions can
   survive a [rule change](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview).

The allow rule alone does not stop other sources. The default
`AllowVnetInBound` rule still permits traffic from the `VirtualNetwork`
service tag
([network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)).
That tag includes the virtual network, peered networks and connected
on-premises networks
([service tags](https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview)).

Where Kerberos is used,
[Microsoft lists](https://learn.microsoft.com/en-us/azure/bastion/secure-bastion) required ports 53, 88, 389, 464 and
636. That page does not give their direction, source, destination or protocol,
so this design cannot state those rules.

### Private-only deployment

**Do not build a private-only host from this page alone.** Its full NSG rule set
is not established (BAS-OPEN-007). The table above includes an `Internet`
inbound rule, and the sources checked do not say which rules change.

What is documented
([private-only](https://learn.microsoft.com/en-us/azure/bastion/private-only-deployment)):

- it needs Premium and is set at deployment. An existing regular deployment
  cannot be changed to it.
- access from on-premises needs ExpressRoute or VPN and IP-based connection.
- an end-to-end private path needs the native client rather than the portal.
- do not block inbound virtual network traffic on port 443 to the subnet.
- the host does not allow outbound access outside the virtual network.

Session recording
[is not available through the native client](https://learn.microsoft.com/en-us/azure/bastion/session-recording). Do
not assume one deployment can give both an end-to-end private path and recorded
sessions. Verify this before you choose Premium for both reasons.

### Identity and access

To connect, a user needs the Reader role on the VM, its network interface, the
Bastion resource and, for a peered target, the target virtual network. Guest
operating system rights still apply, such as membership of Remote Desktop Users
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). Deploying needs permissions including
`Microsoft.Network/virtualNetworks/write`,
`Microsoft.Network/virtualNetworks/subnets/join/action` and public IP address
permissions.

**Warning: a time-bound Reader assignment may limit nothing.** A user who
already holds Reader or a higher role at subscription or management group scope
retains access until that other assignment ends.

1. Review inherited role assignments on every target scope.
2. Make the guest or VM sign-in right time-bound too. With Microsoft Entra ID
   sign-in, that is the VM login role, at every scope. With local or domain
   accounts, the guest account owner controls it.
3. Test that a user without an active assignment cannot connect.

Microsoft Entra ID sign-in
([Entra ID authentication](https://learn.microsoft.com/en-us/azure/bastion/bastion-entra-id-authentication)):

- it needs Basic or higher in the portal, and Standard or higher with the native
  client.
- SSH in the portal is generally available. RDP in the portal is in public
  preview.
- it needs the Virtual Machine Administrator Login or Virtual Machine User
  Login role and the `AADLoginForWindows` or `AADSSHLoginForLinux` VM extension.
- Entra ID RDP needs a target running Windows 10 version 20H2 or later,
  Windows 11 version 21H2 or later, or Windows Server 2022 or later.
- For native-client Entra ID RDP, the client must run Windows 10 or later and
  be Microsoft Entra registered, joined or hybrid joined to the same directory
  as the VM. Verify the Azure CLI and extension prerequisites in the linked
  Entra ID authentication guidance.
- Entra ID RDP in the portal cannot be used together with graphical session
  recording.
- Entra ID authentication is not supported for IP-based RDP connections. For
  IP-based SSH connections it is supported through the native client.
- guest users cannot sign in to VMs with Entra ID
  ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).

For Kerberos, Microsoft's pages disagree. The
[SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison) shows it for Developer and
higher. The [RDP connection](https://learn.microsoft.com/en-us/azure/bastion/bastion-connect-vm-rdp-windows) page gives
Basic as the minimum. Plan on Basic or higher, and test before you rely on
Developer.

**Microsoft recommends** ([secure Bastion](https://learn.microsoft.com/en-us/azure/bastion/secure-bastion)):

- just-in-time access through Privileged Identity Management,
- regular access reviews,
- privileged access workstations,
- SSH keys stored as Key Vault secrets,
- read-only access for shareable links.

Control Key Vault access with
[Azure role-based access control](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-access-policy), not
legacy access policies. This differs from the Bastion security page (see
[source conflicts](#source-conflicts-and-unchecked-items)). See also
[secrets and key management](../security/secrets-key-management-platform.md) and
the [Key Vault standard](../../standards/key-vault.md).

Someone without Azure credentials can use a shareable link
([configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings)). **Recommended:**
leave it disabled unless the adopting organisation approves a named use.

Clipboard copy and paste of text is enabled by default. Disabling it needs
Standard or higher, and the setting applies to web-based clients
([copy and paste](https://learn.microsoft.com/en-us/azure/bastion/bastion-vm-copy-paste)).

### Session recording

**Before you enable recording, resolve these conflicts with the
[Blob Storage standard](../../standards/blob-storage.md):**

| Standard line | Conflict | What to do |
| --- | --- | --- |
| BLOB-STD-010: turn on blob versioning. No exception | Recordings must not have blob versioning | The standard owner must change the line. A dedicated account alone does not remove the conflict. Until then, do not enable recording where this standard applies |
| BLOB-STD-002: disallow Shared Key, except where a client cannot use Microsoft Entra ID, approved as a time-limited exception | A service or account shared access signature (SAS) is authorised by Shared Key ([SAS overview](https://learn.microsoft.com/en-us/azure/storage/common/storage-sas-overview)) | Use the managed identity (preview), which is the Microsoft Entra ID route. The SAS route needs an approved time-limited exception that records why Bastion cannot use Microsoft Entra ID |
| BLOB-STD-001: no public network access, private endpoint only | Whether recording and playback work with this was not checked | Test, or get a GR-001 exception approved |

**Recommended:** use a storage account dedicated to recordings.

Premium only. Behaviour from
[session recording](https://learn.microsoft.com/en-us/azure/bastion/session-recording):

- the target VM must be in the virtual network that contains the host, or in a
  virtual network directly peered to it. This design infers that targets reached
  only through a Virtual WAN hub cannot be recorded.
- recording covers supported graphical sessions. Native client sessions and
  portal RDP with Microsoft Entra ID cannot provide this evidence. If recording
  is mandatory, restrict access to compatible methods and verify playback.
- recordings go to one container in one storage account at a time.
- the storage account must not have immutability policies, and blob versioning
  must not apply to the recordings.
- writing uses a SAS URL, or a managed identity with Storage Blob Data
  Contributor. Microsoft recommends the managed identity, which is in preview.
- viewing needs Storage Blob Data Reader, and the storage account needs a
  cross-origin (CORS) GET rule for the host's `bst-` DNS name.

**The SAS URL is a long-lived credential.** Microsoft's steps grant it Read,
Create, Write and List and set the expiry long into the future. A leaked URL can
therefore expose every recording in the container. It can still expire. This
design infers that recording stops when it expires (unverified).

If you use the SAS route, meet the
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) fallback
controls. **Recommended:**

- record why the managed identity is not used,
- grant least privilege and store the URL in an approved managed secret store,
- restrict who can read it, and monitor its use,
- record its owner and expiry date, alert before expiry and rehearse
  replacement,
- define revocation before use. A stored access policy can revoke a service SAS
  without regenerating account keys
  ([SAS overview](https://learn.microsoft.com/en-us/azure/storage/common/storage-sas-overview)).

Whether to use the preview managed identity instead is an adopter decision.

Recordings can show credentials and sensitive data. The adopting organisation
supplies who may view them, how long to keep them, how to dispose of them, and
what notice or privacy approval recorded users need.

The immutability restriction matters where recordings are compliance evidence.
This destination does not by itself give tamper-proof retention. The security
owner must decide how that requirement is met. Storage network restrictions
compatible with recording were not checked.

SSH command logging, RDP Vision and SSH Vision are previews in limited regions
([configuration settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings)) and are not part of
this design.

### Reliability and regional resilience

From [reliability in Bastion](https://learn.microsoft.com/en-us/azure/reliability/reliability-bastion):

- availability zone support is **in preview**, for Basic and higher, either
  zone-redundant or zonal, and fixed at deployment.
- a zone-redundant host typically sees a few seconds of downtime in a zone
  outage. Sessions in the failed zone end, and replacement of instances is not
  guaranteed.
- where the host uses a public IP address, zone redundancy needs a Standard
  zone-redundant public IP address. Zone support for the private-only profile
  remains unverified.
- Bastion is a single-region service.

**Microsoft recommends** Basic or higher and zone redundancy in supported
regions. Where the overall solution spans multiple regions with separate virtual
networks in each, it recommends deploying Bastion into each region. Whether to
accept a preview feature is an adopter decision. Check region support at
deployment time.

Existing sessions disconnect during maintenance on the Bastion resource
([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)). **Recommended:** document a break-glass access
method for when Bastion or its region is unavailable. None is designed here, and
it does not authorise public IP addresses on VMs. Deployment takes about
10 minutes ([quickstart](https://learn.microsoft.com/en-us/azure/bastion/quickstart-host-portal)). That is one part of
any recovery time, not an RTO.

### Monitoring

Metrics ([reference](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion-reference)):

| Metric | Meaning | Use |
| --- | --- | --- |
| `pingmesh` | Communication status. 1 is available, 0 is unavailable. Applies to hosts deployed after November 2020 | Availability |
| `sessions` | Active session count. Microsoft recommends average aggregation at 5 or 15 minutes, split by instance | Capacity. Compare with the documented sessions for your instances |
| `usage_user` | CPU usage per instance | Capacity |
| `used` | Memory usage per instance | Capacity |
| `total` | Total memory per instance | Context for `used` |

| Signal | Detail |
| --- | --- |
| Logs | `BastionAuditLogs` category, table `MicrosoftAzureBastionAuditLogs` ([reference](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion-reference)). Needs a diagnostic setting ([monitor](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion)). |
| Live sessions | Can be listed and force-disconnected ([session monitoring](https://learn.microsoft.com/en-us/azure/bastion/session-monitoring)). |
| Health | Set up Resource Health alerts ([reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-bastion)). **Recommended:** add Service Health alerts. |

To see recent connections, run this in the Log Analytics workspace
([table columns](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/microsoftazurebastionauditlogs)):

```kusto
MicrosoftAzureBastionAuditLogs
| where TimeGenerated > ago(1h)
| project TimeGenerated, UserName, UserEmail, ClientIpAddress, Protocol,
    TargetResourceId, SessionStartTime, SessionEndTime, Message
```

No Microsoft alert thresholds for Bastion were found. Thresholds, retention and
routing are adopter inputs. See the
[central monitoring pattern](../../patterns/management/central-monitoring.md)
and the [Azure Monitor platform](../management/azure-monitor-platform.md).
Where you need network flow logging, use virtual network flow logs. Network
security group flow logs
[retire on 30 September 2027](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview).

### Cost

- Dedicated SKUs are charged hourly by SKU and instance count from deployment,
  whether or not anyone connects ([FAQ](https://learn.microsoft.com/en-us/azure/bastion/bastion-faq)).
- Outbound data is charged, and the first 5 GB per month is free. The Developer
  SKU is free ([SKU comparison](https://learn.microsoft.com/en-us/azure/bastion/bastion-sku-comparison)).
- Recording storage is charged separately. Zone support adds no cost.
- Also budget for the public IP address, audit log ingestion and retention, and
  peering data transfer. These charges are unverified and unpriced here.
- **Microsoft recommends** consolidating access through hosts in hub networks
  ([cost optimisation](https://learn.microsoft.com/en-us/azure/bastion/cost-optimization)).

No prices were checked.

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| Starting SKU | SKU comparison and cost optimisation differ | Adopter decision |
| Zone regions | The reliability page lists 30 regions. Configuration settings lists 12 | Prefer the reliability page and verify at deployment |
| Developer zones | The SKU comparison table indicates zone support for Developer. The reliability page requires Basic or higher | Do not rely on Developer zones |
| IPv6 | Configuration settings and [what's new](https://learn.microsoft.com/en-us/azure/bastion/whats-new) show dual stack in preview. The FAQ says it is not supported | Treat as preview, inbound leg only |
| Entra ID RDP | The FAQ says portal RDP is not supported. The Entra ID page says public preview | Treat as preview |
| Kerberos minimum SKU | The SKU comparison shows Developer. The RDP connection page says Basic | Plan on Basic or higher |
| Key Vault access for SSH keys | The [Bastion security page](https://learn.microsoft.com/en-us/azure/bastion/secure-bastion) says access policies. The [Key Vault page](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-access-policy) recommends role-based access control | Follow the Key Vault page |
| Inbound 22 and 3389 on the Bastion subnet | The NSG page says they are not required. The security page says native client scenarios can be an exception | Do not add without a tested need |
| Ports 8080 and 5701 protocol | The NSG page table says any protocol. Its script uses TCP | Follow the table and test |
| Private-only reach | [Architecture](https://learn.microsoft.com/en-us/azure/bastion/design-architecture) illustrates a same-network target. The private-only deployment page explicitly includes peered targets | Test the selected peered path |
| Not checked | Subscription limits, SLA percentage, Developer SKU target rules, NAT gateway on the subnet | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Bastion host | Access path. BAS-REQ-001, 004–006 | Portal and native client over 443 | Owner TBD. Private-only component exists |
| Subnet, group and public IP | Network boundary. BAS-REQ-002 | Rules above. The [VNet pattern](../../patterns/networking/virtual-network.md) covers the network and subnets only | Network owner. Unverified |
| Identity and roles | Authorisation. BAS-REQ-003 | Azure roles and guest accounts | Identity owner. Unverified |
| Logs and recording storage | Audit. BAS-REQ-004 | Diagnostic setting and storage container | Operations and security owners. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Placement in a hub or management network, per region | Enterprise supplies scope. Platform runs the host | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) creates peered networks. It supplies no Bastion host or dedicated subnet rules |
| Identity | Role assignment, activation and review | Identity team supplies. Consumers request and review | Untested |
| Networking | Peering, rules, DNS zone links, no default route injected by ExpressRoute, VPN or Azure Route Server | Network owner supplies. Consumers allow Bastion on their subnets | Untested |
| Governance | Tags, policy scope, exceptions | Governance owner reviews | No assignment |
| Monitoring | Logs, alerts, incident routing | Operations supplies. Consumers report impact | Targets TBD |

## Security and threat model

Assets are administrator credentials, sessions, recordings, role assignments
and the VMs reachable through the host. Trust boundaries are administrator to
host, host to consumer network and operator to management plane. No formal
threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| BAS-THR-001: stolen identity used to reach VMs | BAS-REQ-003 | Time-bound roles and guest or VM sign-in rights, review of inherited roles, strong sign-in, privileged workstations. Identity owner | Denied access tests missing | Guest compromise remains. Acceptance TBD |
| BAS-THR-002: unwanted network exposure or lateral movement | BAS-REQ-002, GR-001 | Full rule set, narrowed sources, target allow from the Bastion subnet plus deny from all other sources. Network owner | Path tests, including denial from a peer VM, missing | One host can reach every peered network its rules allow. Acceptance TBD |
| BAS-THR-003: shareable link, file transfer or clipboard leaks access or data | BAS-REQ-003, GR-002 | Disable unless approved. Blocking clipboard needs Standard or higher and covers web-based clients. Security owner | Configuration review missing | On Basic, clipboard stays enabled. Acceptance TBD |
| BAS-THR-004: audit record missing or altered | BAS-REQ-004 | Diagnostic setting, restricted storage access, protected and tracked recording SAS where used. Security owner | Query and playback tests missing | No immutability on the recording destination. Acceptance TBD |
| BAS-THR-005: access path unavailable during an incident | BAS-REQ-005 | Zone and region choices, break-glass method. Operations owner | Exercise missing | Recovery risk. Acceptance TBD |
| BAS-THR-006: recordings viewed without authority or kept too long | BAS-REQ-004, GR-002 | Storage Blob Data Reader scoped to the recording container, access review, retention and disposal rule, user notice. Security owner | Access and disposal tests missing | A leaked SAS URL exposes the container. Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [VNet pattern](../../patterns/networking/virtual-network.md) | [Subnet, public IP and routing](#subnet-public-ip-and-routing) | BAS-REQ-002 | Creates no security group, public IP or Bastion host |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring) | BAS-REQ-004–005 | Bastion signals and thresholds not mapped |
| [Private-only profile](../../patterns/networking/bastion-standard.md), guidance | Host, recording and access | BAS-REQ-001, 003, 006 | Candidate module and example exist. Recording, public-host variant and Azure tests remain open |

## Well-Architected Framework and evidence

Azure Bastion is not listed in the Azure Well-Architected service guide catalogue
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/), checked
2026-12-08). The grouping below is this repository's synthesis of product
documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | BAS-REQ-005, BAS-DEC-005 | Zones and a host per region | Zones are preview. Recovery targets and exercises missing |
| Security | BAS-REQ-001–004, BAS-DEC-002–004 | No VM public IPs, full rules, time-bound roles, audit logs | The public path accepts inbound 443. Private-only costs more and constrains clients |
| Cost Optimization | BAS-REQ-006, BAS-DEC-001, 005 | Hub consolidation, sized SKU and instances | Hourly charge when idle. Budget TBD |
| Operational Excellence | BAS-REQ-004–005 | Diagnostic logs, change windows, infrastructure as code | Private-only component and candidate runbook exist. Live recovery unverified |
| Performance Efficiency | BAS-REQ-006 | Instance count matched to concurrent sessions | Manual scaling disrupts sessions. Load not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Confirm peering, rules and access request | Supply VM list, protocol, ports and approvers | Candidate runbook exists. Rehearsal missing |
| Operations | Watch health, sessions and capacity. Review access and logs | Maintain guest accounts and report failures | Targets TBD |
| Change and transition | Schedule scaling and upgrades. Announce session loss | Save work before the window | SKU downgrade, zone and private-only changes need redeployment |
| Exceptions and deprecation | Record approvals and review dates. Track preview features | Accept risk through the accountable authority | None approved |
| Offboarding a consumer | Remove Bastion-specific roles and target-subnet rules. Keep or dispose of records. **Never remove a shared hub peering as part of Bastion offboarding** | Confirm no remaining dependency | Retention TBD |

A hub peering normally also carries the spoke's firewall, DNS and hybrid
traffic. Removing it can cause an outage.

To retire a host:

1. Confirm that no consumer still depends on it, and that another access method
   exists.
2. Delete the Bastion host.
3. Delete its public IP address if nothing else uses it.
4. Revoke the recording SAS, or remove the managed identity's storage role.
5. Remove roles and rules that only this host used.
6. Keep the recording storage and audit logs until their retention ends.
   Deleting them destroys the evidence.

## Deployment and guardrails

The private-only profile is separate from the regular public-host procedure.

[Profile](../../patterns/networking/bastion-standard.md), [standard](../../standards/bastion.md), [module](../../../infra/terraform/modules/networking/bastion/README.md), [example](../../../infra/terraform/examples/bastion/README.md) and [runbook](../../runbooks/bastion-operations.md) exist.

The delivered profile creates Premium private-only Bastion with native tunnelling and no public IP. Recording is disabled.
Network owners supply the dedicated subnet, complete applicable rules and private administrator connectivity.
Identity owners supply guest sign-in and scoped roles. Zones, recording and successful sessions remain unverified.

[Named mock assertions](../../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

The [VNet module](../../../infra/terraform/modules/networking/virtual-network/README.md)
can create `AzureBastionSubnet` and associate an existing security group. Its
[single-service root](../../../infra/terraform/examples/virtual-network/README.md)
does not deploy Bastion.

That root rejects `AzureBastionSubnet`, because its shared security group has
only Azure's default rules. Microsoft says every
[Bastion rule](#network-security-group-rules) must exist, and that omitting any
blocks the host from receiving platform updates
([NSG access](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg)). To create the subnet with the module, call
it with your own security group that carries the full rule set. First read the
default outbound access test under
[Subnet, public IP and routing](#subnet-public-ip-and-routing).

### Build sequence

This is a separate manual route for a regular public Basic or higher host. It has not been tested. Hourly charges start when the host
deploys. Roles for each step are an adopter input, except the deployment
permissions listed under [Identity and access](#identity-and-access).

| Step | Action and how-to | Check |
| --- | --- | --- |
| 1 | Record the region, SKU, owners, tag values and the GR-001 exception | The approver and review date are recorded |
| 2 | Create the NSG with every [rule](#network-security-group-rules) ([how-to](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg)) | All eight rules have the required direction, priority, ports and service tags |
| 3 | Create `AzureBastionSubnet` with the group attached, and no route table or delegation ([how-to](https://learn.microsoft.com/en-us/azure/bastion/create-host-cli)) | The subnet shows the group |
| 4 | Create a Standard static public IP address ([how-to](https://learn.microsoft.com/en-us/azure/bastion/create-host-cli)) | SKU is Standard and allocation is Static |
| 5 | Create the host and state the SKU. The CLI defaults to Standard ([how-to](https://learn.microsoft.com/en-us/azure/bastion/create-host-cli)) | Provisioning succeeds and the SKU is the one you chose |
| 6 | Add a diagnostic setting for `BastionAuditLogs` to the workspace ([how-to](https://learn.microsoft.com/en-us/azure/bastion/monitor-bastion)) | The setting is listed on the host |
| 7 | Assign time-bound [roles](#identity-and-access) | Inherited assignments are reviewed |
| 8 | Add the target-subnet allow and deny rules | A new direct connection from an unauthorised peer fails |
| 9 | Connect for the first time (below) | A session opens and the [audit query](#monitoring) shows it |

Commands for steps 3 to 5, adapted from the how-to. Replace each placeholder.
These commands omit zones. Stop if the design requires zones and configure
them at creation. You cannot add them later. Confirm the approved subscription
and align the subnet's default outbound access with VNET-STD-003 before use.

```azurecli
az network vnet subnet create --name AzureBastionSubnet \
  --resource-group "<ResourceGroupName>" --vnet-name "<VNetName>" \
  --address-prefix "<Prefix/26>" --network-security-group "<NsgName>"
az network public-ip create --resource-group "<ResourceGroupName>" \
  --name "<PublicIpName>" --sku Standard --location "<Region>"
az network bastion create --name "<BastionName>" \
  --public-ip-address "<PublicIpName>" --resource-group "<ResourceGroupName>" \
  --vnet-name "<VNetName>" --location "<Region>" --sku "<Sku>"
```

For step 9, in the Azure portal open the VM, select **Connect**, then
**Bastion**, enter the sign-in details and select **Connect**. The session opens
in the browser. Check that `pingmesh` shows 1. With the native client (Standard
or higher, with native client support enabled), use `az network bastion rdp` or
`az network bastion ssh`
([RDP how-to](https://learn.microsoft.com/en-us/azure/bastion/bastion-connect-vm-rdp-windows)).

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| BAS-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | [VNet controls](../../../infra/policy-as-code/VNet.md) check a security group is associated with the subnet and default outbound access is off | Rules, routes and flows unchecked. No host check. Policy owner |
| BAS-REQ-004, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for Bastion | Transport, recording storage and access settings unverified. Security owner |
| BAS-REQ-006, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for the host or public IP. VNet tag checks cover the network only | Tag values and controls missing. Governance owner |

Apply the [Bastion standard](../../standards/bastion.md). The private-only profile does not implement recording or public-host variants.

Built-in policy definitions seen for Bastion only enable diagnostic logging by
category group, to Log Analytics, Event Hubs or storage
([networking policy reference](https://learn.microsoft.com/en-us/azure/networking/policy-reference)). This repository
assigns none.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/bastion.md), [profile](../../patterns/networking/bastion-standard.md) and [runbook](../../runbooks/bastion-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | BAS-STD-007, BAS-STD-008 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | BAS-STD-007, BAS-STD-008 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | BAS-STD-009, BAS-STD-013 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | BAS-STD-012, BAS-STD-013 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | BAS-STD-011 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | BAS-STD-014 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | BAS-STD-013 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | BAS-STD-015 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | BAS-STD-003, BAS-STD-004, BAS-STD-012 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Threat model, SKU and exposure decisions, operating responsibilities | Architecture, security and operations. Open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised connection, denial, logging and recovery tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm region, SKU, instance count, sessions, targets and owners.
- [ ] Recheck Microsoft sources, preview status and region support.
- [ ] Confirm the GR-001 exception for any public endpoint.
- [ ] Make a [first connection](#build-sequence) and confirm `pingmesh` is 1.
- [ ] Test every security group rule, target rule and denied path, including a
      direct connection from a peer VM.
- [ ] Test access with permitted and unpermitted identities.
- [ ] Verify audit logs and, if used, recording playback.
- [ ] Exercise break-glass access and redeployment.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| BAS-OPEN-001 | BAS-REQ-001–006 | Agreed targets, owners and acceptance for the [Bastion standard](../../standards/bastion.md) missing | Architecture and repository owners | Open |
| BAS-OPEN-002 | BAS-SRC-003 | Source check done 2026-12-08 and its findings applied. Nothing tested in Azure | Evidence verifier | Closed |
| BAS-OPEN-003 | BAS-DEC-001–005 | Private-only component, root and pattern exist. ADR and integrated evidence remain missing | Engineering and architecture owners | Open |
| BAS-OPEN-004 | BAS-THR-001–006 | No threat model or risk acceptance | Security owner | Open |
| BAS-OPEN-005 | BAS-REQ-005 | Candidate runbook exists. Alert thresholds, break-glass decision and rehearsal remain missing | Operations owner | Open |
| BAS-OPEN-006 | BAS-REQ-002, GR-001 | Effect of default outbound access off on `AzureBastionSubnet` unverified | Network and engineering owners | Open |
| BAS-OPEN-007 | BAS-REQ-002, BAS-DEC-005 | NSG rule set for private-only not established | Network owner | Open |

## Related artefacts and sources

- Reference architectures: [hub-and-spoke](hub-spoke-platform.md),
  [hybrid connectivity](hybrid-connectivity-platform.md),
  [network security and inspection](network-security-inspection-platform.md),
  [NAT Gateway](nat-gateway-platform.md),
  [virtual machines](../compute/azure-virtual-machine-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Standards: [virtual network](../../standards/virtual-network.md),
  [Blob Storage](../../standards/blob-storage.md),
  [Key Vault](../../standards/key-vault.md).
- Guardrails and ADR: GR-001, GR-002, GR-003 above, and
  [ADR-0001, Recommended](../../standards/decisions/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn sources are linked beside the claims they support.

## Source verification boundary

The [RA claim record](../../../sources/claims/azure-bastion-platform.yaml) records the independent product-source review and unresolved conditions for this architecture.
The [standard claim record](../../../sources/claims/bastion.yaml) has a separate scope.
The review remains partial. The companion record identifies unsupported or conflicting evidence.
Native quotation retrieval was unavailable. A successful native quotation check is not claimed.
Source support, quotation matching, architecture approval and live verification are separate.
Keep the source-check date unset while the recorded verification gaps remain.
