---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Databricks platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Data and analytics, with dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified (written 2026-12-08) |

## Business need and platform outcome

This is a design for a shared Azure Databricks platform. Workload teams use it
for data engineering and analytics. It uses workspaces and classic compute
(virtual machines in your Azure subscription). It is guidance, not a tested or
approved deployment.

**Use it** if the analytics selection guide confirms Azure Databricks and you run
the platform for several teams.

**Decide first**, because some of these are hard or impossible to change:

1. Workspace, catalog and administrator boundaries (DB-D5).
2. Subnet size (DB-D2).
3. Region, recovery targets and workspace storage redundancy (DB-D3).

**Then** read the data loss warnings below and follow the setup order in
[Deployment and guardrails](#deployment-and-guardrails).

**Know this gap.** Serverless compute (compute that runs in the Databricks
account) is on by default in most workspaces. This design does not offer it, and
no verified setting blocks all of it (DB-D1, DB-T3).

The design was selected from the analytics guide (S-SRC-001). No business case,
baseline, target estate, funding or approval has been supplied.

## Applicability and boundaries

Use the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
to confirm fit. This is not a workload pipeline, a data model, a machine
learning design or a production deployment. Consumers own data meaning, code,
classification and recovery requirements. The design assumes enterprise
identity, connectivity, DNS, governance and monitoring can be provided. Their
readiness is unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
source provenance, lifecycle activities, control gaps and gates. The shared
baseline's statement that sources were checked does not extend to this document.

### Terms used

| Term | Meaning here |
| --- | --- |
| Account | The top level for managing Azure Databricks across your organisation. |
| Workspace | The environment where users work. The Azure resource you deploy. |
| Control plane | The Databricks-run services behind a workspace. |
| Classic compute | Clusters and warehouses that run in your Azure subscription. |
| Serverless compute | Compute that runs in the Databricks account. |
| Unity Catalog and metastore | Unity Catalog governs permissions on data. A metastore is its regional top-level store of that metadata. |
| Workspace storage account | The storage account Databricks creates for each workspace, in a managed resource group (one that Databricks controls). It holds system data, the DBFS root and in some cases a workspace catalog ([storage firewall](https://learn.microsoft.com/azure/databricks/security/network/storage/firewall-support)). |
| DBFS root | The legacy Databricks File System area. It is one part of the workspace storage account, not the whole account. |
| VNet injection | Running classic compute in a virtual network that you own. |
| Secure cluster connectivity | A setting that gives classic compute no public IP addresses. |
| Private Link | Private network connections. Inbound covers users to the workspace. Compute plane (also called classic or back-end) covers clusters to the control plane. |
| Access mode | A compute setting that controls how users share it and whether Unity Catalog is enforced. |
| Compute policy | Rules that limit what compute users can create. |
| Init script | A script that runs on each cluster node as it starts. |

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Data engineers and analysts use workspace and compute interfaces. API, client and compute variants TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Classic compute, network and encryption options are candidates. Serverless compute is not offered yet, but it is not fully blocked (DB-D1). Region, identity, network, classification, workload profile and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, job timeliness, RPO (recovery point objective), RTO (recovery time objective), retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | The platform team recommends workspace, network and governance configuration. Data owners control data and permissions. Enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. Decisions DB-D1–D5 are local recommendations, not ADRs
(architecture decision records).

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | DB-D1, DB-D5: compute variants and workspace boundaries. | Client and workload tests not run. Platform and consumer. |
| S-REQ-002 | DB-D2, DB-D5: identity, data access, network, encryption and administration. DB-T1, DB-T3, DB-T4. | Allowed and denied access, DNS and egress tests not run. Security and network. |
| S-REQ-003 | DB-D3: deletion, zone and region failure, recovery. DB-T2. | RPO, RTO and rebuild test unverified. Data and service owners. |
| S-REQ-004 | DB-D4: capacity, limits and cost. | Workload profile and benchmark absent. Platform and finance. |
| S-REQ-005 | DB-D4 and operating model. | Runbooks, alerts and support unverified. Operations. |
| S-REQ-006 | Deployment and guardrails. | Candidate pattern (`databricks-standard.md`), module, example and mock tests exist. No Azure proof or automated policy controls. Engineering and security. |

## Data loss, irreversible choices and replacement

Read this before the design detail.

- **Workspace storage.** If workspace storage is deleted, the workspace cannot
  be recovered
  ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)).
  Do not delete it or edit the managed storage account directly. Restrict and
  alert on changes, including during offboarding. Redundancy and firewall
  settings change only through supported workspace settings (DB-D2, DB-D3).
- **Workspace deletion** is irreversible, including during the soft-delete
  period
  ([delete a workspace](https://learn.microsoft.com/azure/databricks/admin/workspace/delete-workspace)).
- **Catalog data.** For workspaces with Unity Catalog enabled by default,
  ordinary deletion retains the default workspace catalog and its managed
  table files. Check which storage and access connector remain before closing
  the resource group. Force deletion permanently
  removes all data in the workspace catalog, including managed tables and
  volumes
  ([delete a workspace](https://learn.microsoft.com/azure/databricks/admin/workspace/delete-workspace)).
  Do not force delete without the data owner's written authorisation.
- **Web sign-in.** With inbound Private Link, deleting the workspace that hosts
  the `browser_authentication` endpoint breaks web sign-in for other workspaces
  that depend on it
  ([Private Link concepts](https://learn.microsoft.com/azure/databricks/security/network/concepts/private-link)).
  Check this before any workspace deletion.
- **Charges after deletion.** Serverless serving endpoints stay provisioned and
  keep accruing charges through the 7-day soft-delete period
  ([delete a workspace](https://learn.microsoft.com/azure/databricks/admin/workspace/delete-workspace)).
  Remove them before deleting the workspace.
- **No direct backup.** Workspace-level backup and restore are not directly
  available
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
- **Replication copies corruption.** Corrupted data replicated for disaster
  recovery is corrupted in both regions
  ([disaster recovery](https://learn.microsoft.com/azure/databricks/admin/disaster-recovery)).
- **Subnet ranges.** Subnet CIDR (address) ranges cannot be changed after
  deployment
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
  Do not edit a range, and do not delete the workspace to get more addresses.
  Microsoft documents how to replace the subnets, or move to a new virtual
  network, on the existing workspace
  ([update network configuration](https://learn.microsoft.com/azure/databricks/security/network/classic/update-workspaces)):
  - Check that the workspace is not configured with Azure Load Balancer. If it
    is, contact the account team before any change.
  - Stop all clusters and jobs first.
  - Terraform is not supported for this change. Plan how to reconcile your
    Terraform code and state, and review every plan for workspace replacement.
  - A virtual network move breaks compute plane Private Link. Delete the old
    private endpoint and its private DNS zone, then create new ones.

  You can also ask the account team for a subnet CIDR increase
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
  Do not plan on that request. Size for growth.
- **Tier.** New workspaces must be Premium from 1 April 2026, and remaining
  Standard workspaces are upgraded automatically in phases from 1 October 2026
  ([Standard tier](https://learn.microsoft.com/azure/databricks/admin/account-settings/standard-tier)).
  Use Premium and check the bills of upgraded workspaces. Also check their
  serverless exposure (DB-T3).
- **Runtime end of life.** New workloads cannot start on an end-of-life runtime,
  and existing workloads on it fail
  ([runtime releases](https://learn.microsoft.com/azure/databricks/release-notes/runtime/databricks-runtime-ver)).
  A version can be removed at any time after support ends, without notice. Upgrade
  before end of support.
- **Deprecated storage.** DBFS root and DBFS mounts are deprecated for storing
  and accessing data
  ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)).
  Do not use them for new data.

## Platform architecture

### Topology and flows

Logical view, version 0.4, 2026-12-08, guidance maturity, owner unverified. It
answers where management, compute and data cross trust boundaries. Editable
source:
[databricks-platform-logical.mmd](../../diagrams/databricks-platform-logical.mmd).
Solid arrows are primary flows. Dotted arrows are supporting or optional flows.
The diagram shows the proposed design. The adopting team still needs to test these paths.

```mermaid
flowchart LR
  users["engineers, analysts and applications"]
  operators["operators and deployment pipeline"]
  entra["Microsoft Entra ID"]
  inbound["inbound private endpoints and private DNS"]
  subgraph account["Trust boundary: Azure Databricks account"]
    control["Control plane"]
    serverless["Not offered: serverless compute plane, on by default"]
    metastore["Unity Catalog metastore"]
  end
  subgraph subscription["Trust boundary: customer Azure subscription"]
    classic["Classic compute in VNet with private link to control plane"]
    wsstorage["Workspace storage"]
  end
  data["data storage and sources"]
  egress["outbound path with firewall filtering"]
  destinations["approved destinations"]
  logs["Azure Monitor and alerts"]

  users -->|"workspace access"| inbound
  operators -->|"workspace administration"| inbound
  inbound -->|"private connection"| control
  operators -->|"Manage workspace"| subscription
  users -->|"Sign in"| entra
  classic --> control
  control -.->|"manage"| serverless
  metastore -.->|"data permissions"| classic
  metastore -.->|"data permissions"| serverless
  classic -->|"read and write, private endpoints"| data
  serverless -.->|"read and write"| data
  classic -.->|"other outbound traffic"| egress
  egress -.->|"allowed only"| destinations
  classic -.->|"private endpoints"| wsstorage
  control -.->|"workspace data"| wsstorage
  subscription -.->|"diagnostic logs"| logs
```

Text view: people and applications reach a workspace in the control plane,
by default over private connectivity. Classic compute in your subscription
reaches the control plane over compute plane Private Link. It reads and writes
data and workspace storage over private endpoints. Other outbound traffic passes
a filtering firewall. Serverless compute is not offered, but users may still
reach it. Operators use a separate privileged path. Treat workspace, compute,
catalog and storage permissions as separate trust decisions. Network
reachability alone does not authorise data access.

The account is the top-level construct for managing Azure Databricks across the
organisation. The control plane and serverless compute are in the Databricks
account, and classic compute runs in your Azure subscription
([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Account and workspace | S-REQ-001, 005. | Resource type `Microsoft.Databricks/workspaces` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.databricks/workspaces)). | Platform |
| Compute | Job and query execution, S-REQ-001, 004. | Classic. Serverless deferred. | Platform and consumers |
| Metastore | Data governance, S-REQ-002. | One metastore can serve several workspaces in the same region ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Platform and data owners |
| Data and workspace storage | S-REQ-002, 003. | External data storage is designed separately. See the [Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md). | Data owners and platform |
| Network and DNS | S-REQ-002. | VNet injection, secure cluster connectivity and private connectivity. GR-001 and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) (Recommended). See the [virtual network pattern](../../patterns/networking/virtual-network.md) and [standard](../../standards/virtual-network.md). | Network |
| Secret store | External credentials, S-REQ-002. | Managed secret store (DB-D2). See the [Key Vault pattern](../../patterns/security/private-key-vault.md) and [standard](../../standards/key-vault.md). | Security and platform |
| Monitoring | S-REQ-005. | System tables (Databricks-hosted operational data) and diagnostic logs. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and workspace boundaries are organisation inputs (DB-D5). |
| Identity | Identity team provides identities and groups. Platform assigns workspace and catalog access. | Role holders, access review and emergency access unverified. |
| Networking | Network team provides virtual network, outbound path, firewall and DNS. | Address plan, required destinations and end-to-end resolution unverified. |
| Governance | Governance sets policy and exceptions. Consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### DB-D1: compute (S-REQ-001)

Offer workspace-based data engineering. Assess SQL analytics and machine
learning needs separately. Standard compute configurations reduce variation but
constrain consumers.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Classic compute | Runs in your Azure subscription ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Offered. More network control. You design and operate the virtual network. |
| Serverless compute | Runs in the Databricks account ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Not offered until its egress and private data access controls are tested (DB-OPEN-003). Less infrastructure to run, but different trust, network and quota boundaries. |

For analysts who need SQL, a workspace admin creates a pro SQL warehouse. Its
compute is in your subscription
([warehouse types](https://learn.microsoft.com/azure/databricks/compute/sql-warehouse/warehouse-types)).
Select the type explicitly, because serverless is the default in the user
interface where it is supported. Creating a warehouse needs workspace admin or
unrestricted cluster creation permission
([create a warehouse](https://learn.microsoft.com/azure/databricks/compute/sql-warehouse/create)).

#### Serverless is on by default

Serverless compute is available by default in most workspaces and needs no
enablement. A workspace with Unity Catalog in a supported region has it
automatically
([serverless compute](https://learn.microsoft.com/azure/databricks/compute/serverless/)).
"Not offered" does not switch it off. Apply both controls:

1. A workspace admin removes all-user groups from **Default Interactive
   Compute** and **Default Automated Compute**
   ([manage serverless](https://learn.microsoft.com/azure/databricks/compute/serverless/manage-serverless-compute)).
   Test that a normal user cannot start a serverless notebook or job. Check
   existing jobs first, because they fail without access.
2. An account admin sets the default network policy to restricted access
   ([network policies](https://learn.microsoft.com/azure/databricks/security/network/serverless-network-security/network-policies),
   [manage policies](https://learn.microsoft.com/azure/databricks/security/network/serverless-network-security/manage-network-policies)).
   Check that no workspace has a more open policy assigned. Test that a denied
   destination fails and appears in `system.access.outbound_network`.

These controls leave gaps:

- The first control does not cover SQL warehouses, Model Serving, Databricks
  Apps and several other features. Background compute is exempt. Access checks
  might fail open during a service disruption
  ([manage serverless](https://learn.microsoft.com/azure/databricks/compute/serverless/manage-serverless-compute)).
- The second control limits where serverless can connect. It does not stop it
  starting. Unity Catalog external locations and the workspace storage account
  stay reachable. Support for Databricks Apps is limited.
- No verified setting turns off every serverless product (DB-OPEN-008).

#### Compute policies and runtimes

Control compute with compute policies. Access mode and policy behaviour is
unverified (DB-OPEN-006).

- Allow only access modes that enforce Unity Catalog.
- Remove unrestricted compute creation from users.
- Block storage keys and SAS (shared access signature) tokens in compute and
  notebook configuration.
- Disable legacy data access paths, including the legacy Hive metastore.
- Cap compute size, require auto termination and set tags.

Prefer a Databricks Runtime version that has reached long-term support (LTS) for
scheduled production jobs. From Runtime 19, a version gets new features under the
same number for about six months before it becomes LTS. Clusters receive those
updates when they restart. LTS support ends three years after general
availability
([runtime releases](https://learn.microsoft.com/azure/databricks/release-notes/runtime/databricks-runtime-ver)).

### DB-D2: identity, data access, network and encryption (S-REQ-002)

#### Identity and secrets

- Sync identities from Microsoft Entra ID with automatic identity management,
  which Databricks recommends
  ([authentication](https://learn.microsoft.com/azure/databricks/security/auth)).
- Use OAuth rather than personal access tokens, as Databricks recommends
  ([authentication](https://learn.microsoft.com/azure/databricks/security/auth)).
  Disable personal access tokens. Where an exception is approved, limit their
  lifetime and monitor creation. Test that an unapproved user cannot create one.
- Run production jobs and pipelines as service principals or managed
  identities, not as people.
- Keep external credentials in a managed secret store, with least-privilege
  access and rotation (GR-002). A Key Vault-backed secret scope is a candidate.
  It needs the vault access policy permission model and does not support Azure
  role-based access control
  ([secret scopes](https://learn.microsoft.com/azure/databricks/security/secrets/workspace-secret-scopes)).
  The documented setup also allows trusted Microsoft services through the vault
  firewall. Check both against your Key Vault standard before use. Behaviour with
  public access disabled is untested.
- Have Unity Catalog reach storage with an Azure managed identity
  ([managed identities](https://learn.microsoft.com/azure/databricks/connect/unity-catalog/cloud-storage/azure-managed-identities)).
  A managed identity needs no credentials to maintain or rotate
  ([managed identities](https://learn.microsoft.com/azure/databricks/connect/unity-catalog/cloud-storage/azure-managed-identities)).
- Restrict direct storage permissions so they do not bypass catalog permissions.

#### User and API access

Assume a workspace is reachable from the internet unless configured otherwise
(unverified).

| Option | Fit and trade-off |
| --- | --- |
| Public network access disabled, with inbound and compute plane Private Link | Default under GR-001. Needs private DNS and a network path for every user and pipeline. |
| Public access limited by IP access lists or an equivalent ingress control | Exception only, with reason, approver and review date. Support and behaviour unverified. |

The default needs **both** Private Link connections. With public access disabled,
clusters must reach the control plane privately. Inbound Private Link on its own
needs public access enabled
([Private Link concepts](https://learn.microsoft.com/azure/databricks/security/network/concepts/private-link)).

Both need the Premium plan, VNet injection and secure cluster connectivity. Set
the workspace's required network security group rules to
`NoAzureDatabricksRules`. Create these endpoints:

| Endpoint sub-resource | Where | Purpose |
| --- | --- | --- |
| `databricks_ui_api` | Transit virtual network (where user traffic enters) | Users and API clients. |
| `browser_authentication` | Transit virtual network | Web single sign-on. |
| `databricks_ui_api` | A separate subnet in the workspace virtual network (`/27` is the guide) | Clusters to the control plane. |

- Only one `browser_authentication` endpoint can exist per region and private
  DNS zone
  ([Private Link concepts](https://learn.microsoft.com/azure/databricks/security/network/concepts/private-link)).
- Host it on a dedicated workspace in each production region. Add a delete lock,
  disable its public access and run no workloads in it
  ([inbound Private Link](https://learn.microsoft.com/azure/databricks/security/network/front-end/front-end-private-connect)).
- The private DNS zone is `privatelink.azuredatabricks.net`
  ([Private Link](https://learn.microsoft.com/azure/databricks/security/network/classic/private-link-standard)).
- Stop all compute before adding Private Link to an existing workspace.
- The web interface still loads static files from public content delivery
  network domains. Allow them
  ([Private Link concepts](https://learn.microsoft.com/azure/databricks/security/network/concepts/private-link)).
- Test: from the connected network, `nslookup` of the workspace URL returns the
  private address, and sign-in works. Test that public access fails.

This design has not been tested (DB-OPEN-003).

#### Network for classic compute

- Use VNet injection. The virtual network must be in the workspace's region and
  subscription. Subnets cannot be shared between workspaces or hold other
  resources, and each cluster node uses one address in each of the two subnets
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- Do not modify or delete the network security group rules that Databricks
  requires
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- Delegate both subnets to `Microsoft.Databricks/workspaces`. The workspace
  creator needs Network Contributor on the virtual network, or the subnet join
  and write actions
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- Enable secure cluster connectivity, which leaves no open inbound ports and no
  public IP addresses on classic compute
  ([secure cluster connectivity](https://learn.microsoft.com/azure/databricks/security/network/classic/secure-cluster-connectivity)).
  Databricks plans to require it for all classic workspaces. No date is
  verified
  ([secure cluster connectivity](https://learn.microsoft.com/azure/databricks/security/network/classic/secure-cluster-connectivity)).

**Subnet size.** The virtual network is `/16` to `/24`. Use `/26` or larger for
each of the two subnets. `/28` is possible but not recommended. Azure reserves
five addresses in each subnet
([subnet sizing](https://learn.microsoft.com/azure/databricks/security/network/classic/network-sizing)).
The figures below are the subnet's address count minus five:

| Size of each of the two subnets | Most nodes running at once, all clusters together |
| --- | --- |
| `/26` | 59 |
| `/25` | 123 |
| `/24` | 251 |
| `/23` | 507 |

For example, a peak of 100 nodes, counting drivers, needs two `/25` subnets. Add
your growth allowance. Leave room for private endpoint subnets. Two `/25` subnets
fill a `/24` virtual network and leave none.

**Outbound traffic.**

- Provide explicit outbound connectivity, such as a NAT (network address
  translation) gateway. New virtual networks after 31 March 2026 need it
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- A NAT gateway gives connectivity only. It does not meet DB-T3. Route outbound
  traffic through a firewall that allows only approved destinations, or record an
  approved GR-001 exception
  ([isolated environment](https://learn.microsoft.com/azure/databricks/security/network/deployment-architecture/isolated-environment)).
- Use user-defined routes to send traffic to the firewall
  ([isolated environment](https://learn.microsoft.com/azure/databricks/security/network/deployment-architecture/isolated-environment)).
  Required Databricks destinations must stay reachable
  ([routes](https://learn.microsoft.com/azure/databricks/security/network/classic/udr),
  [regional addresses and domains](https://learn.microsoft.com/azure/databricks/resources/ip-domain-region)).
  The list for your region and workload is not yet written (DB-OPEN-007). Test
  firewall rules outside production first.
- Budget for the NAT gateway and firewall on this path.
- Do not apply TLS inspection to traffic between clusters and the control plane.
  It causes cluster failures
  ([managed security](https://learn.microsoft.com/azure/databricks/security/network/deployment-architecture/managed-security)).
  Record any inspection exception under GR-001 and GR-002.
- For classic compute plane Private Link, use the Premium plan and a
  VNet-injected workspace
  ([Private Link](https://learn.microsoft.com/azure/databricks/security/network/classic/private-link-standard)).

**Data, sources and secrets.** Under GR-001, reach data storage, data sources and
Key Vault through private endpoints with private DNS, with public access
disabled. Record an exception where a service cannot. Test name resolution and
access from a cluster node.

#### Workspace storage network

By default the workspace storage account accepts authenticated connections from
all networks
([storage firewall](https://learn.microsoft.com/azure/databricks/security/network/storage/firewall-support)).
Enable the workspace storage firewall with its private endpoints, or record an
exception (GR-001). It needs:

- The Premium plan, VNet injection and secure cluster connectivity.
- A separate private endpoint subnet, `/28` or larger.
- Private endpoints for both the `dfs` and `blob` sub-resources.
- A private path for outside clients that read the account, including tools
  that download query results directly.

**Warning.** Enabling the firewall with Azure CLI or PowerShell permanently
deletes the access connector in the managed resource group. Unity Catalog
external locations that use it lose access until you remap them
([storage firewall](https://learn.microsoft.com/azure/databricks/security/network/storage/firewall-support)).
Before you use either tool, the platform team must:

1. Note all external locations mapped to that connector.
2. Create a replacement access connector outside the managed resource group.
   Grant it the roles those external locations require.

After enabling the firewall, remap those locations to the replacement connector
and test that they can be read.

#### Encryption between worker nodes

Data exchanged between worker nodes in a cluster is not encrypted by default
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). GR-002
applies: enable encryption, or record an approved exception.

| Option | Fit and trade-off |
| --- | --- |
| Azure virtual network encryption | Assess first. It needs supported virtual machine sizes with Accelerated Networking. It currently allows unencrypted traffic to unsupported machines ([virtual network encryption](https://learn.microsoft.com/azure/virtual-network/virtual-network-encryption-overview)). Confirm encryption with virtual network flow logs. Not tested with Databricks. |
| Databricks init script ([procedure and example](https://learn.microsoft.com/azure/databricks/security/keys/encrypt-otw)) | Premium plan. Record the residual risk below. Queries can be slower. |

The example script derives its shared secret from a keystore file in DBFS. Any
user with DBFS access can retrieve the secret from a notebook. If you rotate the
secret, restart all running clusters
([encrypt worker traffic](https://learn.microsoft.com/azure/databricks/security/keys/encrypt-otw)).

New workspaces have no access to DBFS root and mounts
([disable DBFS root](https://learn.microsoft.com/azure/databricks/dbfs/disable-dbfs-root-mounts)).
So the example may not work unchanged. Init scripts stored on DBFS can no longer
be used
([init scripts](https://learn.microsoft.com/azure/databricks/init-scripts/)).

If you use the script:

1. Store it in a supported location where only platform administrators can write.
2. Keep it in source control and alert on changes.
3. Enforce it through compute policy.
4. Test it. The Databricks page gives no verification step (DB-OPEN-006).

#### Encryption at rest

Managed disks use Microsoft-managed keys by default
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). The Premium
tier has three customer-managed key features
([keys](https://learn.microsoft.com/azure/databricks/security/keys)):

| Customer-managed key feature | Scope |
| --- | --- |
| Managed services | Managed services data in the control plane. |
| Managed disks | Disks of classic compute. |
| DBFS root or workspace storage | The workspace storage account. |

Keys can come from Key Vault or Managed HSM (hardware security module)
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). Where a
serverless workspace uses customer-managed keys, only the managed services key
applies
([serverless workspaces](https://learn.microsoft.com/azure/databricks/admin/workspace/serverless-workspaces)).
Adopt keys only for a documented need, with named owners for rotation and
recovery (GR-002). Whether each must be set at creation, key loss behaviour and
the minimum TLS version are unverified.

### DB-D3: availability and recovery (S-REQ-003)

Agree RPO and RTO for the workspace, jobs, metadata and data together.
Rebuilding compute does not recover data.

#### Zone failure

- In regions with availability zones, the control plane runs in several zones
  and fails over within about 15 minutes
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
- If the driver node is lost, the cluster and job restart completely
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
  Make jobs safe to rerun.
- Workspace storage defaults to geo-redundant storage (GRS). Use zone-redundant
  (ZRS) or geo-zone-redundant (GZRS) storage, where available, for zone
  resilience
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).

Redundancy and cross-region copying are organisation inputs, including data
residency, because the default keeps a copy in another region. GZRS keeps a
second-region copy and ZRS does not. Set redundancy only through the supported
workspace deployment setting, never by editing the managed account.

Choose ZRS or GZRS when you create the workspace. Moving an existing workspace
from GRS or LRS (locally redundant storage) to ZRS or GZRS needs an Azure support
request. The conversion has no downtime
([storage redundancy](https://learn.microsoft.com/azure/databricks/admin/workspace/workspace-storage-redundancy)).
Workspaces created before 6 March 2023 do not support ZRS or GZRS.

#### Region failure

Azure Databricks is a single-region service: if the region is unavailable, so is
the workspace
([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
Do not rely on GRS to copy workspace root storage to another region for disaster
recovery
([disaster recovery](https://learn.microsoft.com/azure/databricks/admin/disaster-recovery)).

Azure Databricks recommends managed disaster recovery (DR) for cross-region
recovery
([disaster recovery](https://learn.microsoft.com/azure/databricks/admin/disaster-recovery)).
This design does not make it the default because access is gated. Revisit that
once access is granted.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Redeploy from code | Keep infrastructure, jobs, code and permissions in source control. | Lowest standing cost and longest recovery. Metadata and data recovery still need design. |
| Own secondary workspace | A second workspace and replication that you design and operate. | Shorter recovery, with added cost and effort. |
| Managed disaster recovery | Gated. Apply through the account team ([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)). It does not create or replicate your cloud storage. Its exclusions include managed volumes, secrets, ML (machine learning) models and Model Serving endpoints ([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)). | Do not assume access. Design storage replication and the excluded items separately. |

For managed DR, provision storage in the secondary region, register it in
Unity Catalog and test connectivity before creating the failover group.
Databricks replicates data and metadata for supported Unity Catalog managed
Delta tables. For external tables and volumes it replicates metadata only.
Arrange a separate copy of the external data. During rehearsal, read known
records from both types of table and check the secondary job schedules
before resuming writes.

Check these managed DR limits before you choose it
([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)):

- You cannot run compute on the secondary workspace while it is enabled.
- Writes to a replicated managed table from engines other than Azure Databricks
  might not replicate and can be lost during failover.
- Replication of row filters, column masks and attribute-based access
  control policies is in private preview. Check for failed replication on
  affected tables and tagged resources. A policy function in another catalog
  blocks replication even when both catalogs belong to the failover group.
  Resolve the failure before relying on the recovery point.

#### Data and metadata recovery

The customer defines the RPO for its data in its own storage and sources
([disaster recovery](https://learn.microsoft.com/azure/databricks/admin/disaster-recovery)).
Recovery must be separate from replication. These are candidates, each
unverified for this use (DB-OPEN-005):

| Item | Candidate mechanism and limit |
| --- | --- |
| Tables | Delta table history, with retention that meets the RPO. Assume `VACUUM` removes older versions. Add an independent copy. |
| Files and volumes | Storage soft delete and an independent copy. Storage point-in-time restore does not apply to hierarchical namespace accounts. See the [Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md). |
| Catalog metadata and permissions | Definitions and grants as code. |
| Jobs and workspace objects | Source control and redeployment. |

The adopting organisation supplies retention periods. Test restoring from a
destructive job.

### DB-D4: capacity, cost and lifecycle (S-REQ-004–006)

#### Capacity

- Profile workloads before choosing compute size and type.
- Check subscription vCPU quota and virtual machine size availability in each
  region, including any recovery region. Alert on quota use and name who
  requests increases.
- For Databricks limits that are not fixed, request increases through the
  account team
  ([limits](https://learn.microsoft.com/azure/databricks/resources/limits)).
- If anyone uses serverless SQL warehouses, their quotas apply per region across
  all workspaces in the account
  ([serverless quotas](https://learn.microsoft.com/azure/databricks/admin/account-settings/serverless-quotas)).

#### Cost

- Classic compute cost includes Databricks units (DBUs) plus virtual machine,
  disk and network costs. For serverless services, the DBU cost already includes
  the virtual machine cost
  ([cost optimisation](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/cost-optimization/best-practices)).
- Also estimate storage, the NAT gateway and firewall, Private Link, log
  ingestion and any secondary region. Prices are unverified.
- Enable cluster auto termination to avoid paying for idle time
  ([cost optimisation](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/cost-optimization/best-practices)).
  The adopting organisation supplies the idle period.
- Set tags from the start, because new tags apply only to future usage
  ([cost optimisation](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/cost-optimization/best-practices)).
- Enforce auto termination, size limits and tags with compute policies
  (unverified, DB-OPEN-006).
- Quotas are not a spend control
  ([serverless quotas](https://learn.microsoft.com/azure/databricks/admin/account-settings/serverless-quotas)).
  Set budgets and alerts in Azure Cost Management. Check which Databricks costs
  it separates, and whether Databricks account budgets are also needed
  (unverified).

### DB-D5: workspace, catalog and administration boundaries (S-REQ-001, 002)

The adopting organisation chooses these boundaries before onboarding.

| Workspace option | Fit and trade-off |
| --- | --- |
| Per environment | Recommended minimum: separates production. Consumers share a workspace and need catalog and compute controls. |
| Per environment and domain | Clearer ownership and cost, with more networks, address space and operation. |
| Per environment and consumer | Strongest separation and highest overhead. |

| Catalog and managed table storage option | Fit and trade-off |
| --- | --- |
| Shared managed location for the metastore | Least setup, but weak separation of data, keys and cost. |
| Managed location per catalog | Recommended: separates storage permissions, recovery and cost by domain or environment, with more accounts or containers to run. Product support unverified (DB-OPEN-006). |

Workspaces in the same region can share a metastore. So catalog permissions and
bindings, not workspace separation alone, must isolate data. Binding behaviour
is unverified.

**Administrators.**

- Name least-privilege holders for account admin, metastore admin and workspace
  admin, plus emergency access. Use groups and time-bound access where
  supported.
- Assume Azure Owner or Contributor on a workspace gives workspace admin rights
  (unverified), and review those assignments too.

## Security and threat model

Assets include data, code, query results, credentials, keys, configuration and
logs. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DB-T1: unauthorised notebook, job or storage access | S-REQ-002; GR-001/002 | Entra identities, OAuth, catalog permissions, compute policies, restricted storage roles and private paths. Security and platform. | Test allowed and denied access at each boundary and from each permitted compute type. Confirm users cannot create non-enforcing compute or read storage directly. Compromised identities remain. |
| DB-T2: destructive jobs, deletion or compromised credentials | S-REQ-002/003 | Least privilege, restricted workspace and storage deletion, resource locks where they do not block the service, tested data recovery. Data and security owners. | Test isolation and restore. Lock compatibility is unverified. Changes after the last recovery point are lost. |
| DB-T3: data exfiltration from compute | S-REQ-002; GR-001 | Filtering firewall with approved destinations for classic compute. Serverless access restrictions and restricted network policy (DB-D1). Audit review. Security and network. | Test denied destinations for classic and serverless compute. **Open exposure:** serverless is not fully blocked, including in Standard workspaces upgraded to Premium that meet its requirements. Misuse of approved destinations remains. |
| DB-T4: compromised account, metastore or workspace administrator | S-REQ-002; GR-001/002 | Few named holders, time-bound access, emergency access and admin change alerts. Security owner. | Review holders and test alerts. A compromised administrator can change tenant-wide or data-wide controls. |

### Audit logging

Use both sources:

1. The `system.access.audit` system table, which Databricks recommends for
   account audit logs
   ([audit log delivery](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-log-delivery)).
2. A diagnostic setting on each workspace, sending to a protected monitoring
   destination. Diagnostic logs need the Premium plan
   ([audit log delivery](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-log-delivery))
   and omit account-level events
   ([audit logs](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-logs)).
   Do not rely on them alone.

Databricks highly discourages moving audit data off the platform, because it can
expose sensitive data and put the deployment at risk
([audit log delivery](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-log-delivery)).
Diagnostic settings do move it. Give every export destination restricted access
and a named owner.

Restrict who can read the audit table. The adopting organisation supplies audit
retention. The audit table keeps 395 days free, and account admins can set 30 to
3,650 days for supported tables
([system tables](https://learn.microsoft.com/azure/databricks/admin/system-tables/)).
System table delay is unverified.

Alert on these events:

| Event | Source that records it |
| --- | --- |
| Account-level admin grants and network policy changes | `system.access.audit` only. Diagnostic logs omit them. |
| Unity Catalog permission changes (`updatePermissions`) and catalog deletion | `system.access.audit` only. Diagnostic settings do not offer Unity Catalog events. |
| Workspace admin changes, workspace object permission changes and token creation | Diagnostic logs or `system.access.audit`. |
| Azure network setting changes and workspace deletion | Azure Activity Log (unverified for this use). |

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Classic workspace pattern](../../patterns/data/databricks-standard.md), with a narrow Premium component and mock tests. | Catalogue, browser authentication, serverless and workload validation remain separate. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DB-D3 | A second region adds cost and effort. Failover and restore untested. |
| Security | DB-D2, DB-D5 | Private paths and central governance add dependencies. Negative tests missing. |
| Cost Optimization | DB-D4 | Auto termination adds startup delay. Budgets and allocation unknown. |
| Operational Excellence | DB-D3, DB-D4 | Source control, runtime upgrades and runbooks not evidenced. |
| Performance Efficiency | DB-D1, DB-D4 | No benchmark of data layout, concurrency or compute choice. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.** Enable system tables for billing, compute, workflow and audit
data
([operational excellence](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/operational-excellence/best-practices)).
Microsoft does not automatically notify you of a zone outage. Use the Azure
Databricks status page and subscribe to status updates
([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
As a local recommendation, also set Azure Service Health alerts.

| Alert | Candidate source (unverified) |
| --- | --- |
| Job failures | Job notifications or workflow system tables. |
| Idle compute | Compute system tables. |
| Quota pressure | Azure quota monitoring and Databricks limits. |
| Cost | Azure Cost Management and billing system tables. |
| Runtime end of support | Runtime release notes against the compute inventory. |
| Audit events | See [Audit logging](#audit-logging). |

System table delay may make them unsuitable for urgent alerts. The adopting
organisation supplies thresholds and alert routing.

| Activity | Platform | Consumer or data owner |
| --- | --- | --- |
| Onboard | Assign workspace, compute policy, catalog and storage access. | Supply classification, workload profile and recovery needs. Test access. |
| Operate | Monitor health, capacity, cost and audit events. | Own jobs, data quality and application alerts. |
| Change | Plan runtime upgrades. Review plans for replacement. | Test jobs, libraries and rollback. |
| Offboard | Revoke access. Remove compute and endpoints. Check the workspace does not host web sign-in. Delete only with authorisation. | Data owner authorises export, retention and disposal. |

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify workspace and catalogue identities, data privileges and secret scopes. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify audit events, external data and metadata recovery, and approved egress. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify runtime support, reviewed jobs and workspace drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Deployment and guardrails

### Setup order

This order is a recommendation and has not been run. The tool and the
least-privilege role for several steps are unverified (DB-OPEN-002).

| Step | Do this | Who | It worked when |
| --- | --- | --- | --- |
| 1 | Choose DB-D5 boundaries, region, redundancy, subnet size and recovery targets. | Platform, security and data owners | Choices are recorded with an approver. |
| 2 | Establish account admins and sync identities. | Account admin | Expected groups appear in the account. |
| 3 | Restrict the default serverless network policy. | Account admin | The policy shows restricted access. |
| 4 | Build the virtual network, subnets, outbound path, firewall and private DNS zones. | Network team | Routes and DNS links match the design. |
| 5 | Deploy the Premium workspace with VNet injection, secure cluster connectivity and chosen redundancy. | Deployment identity (see below) | Workspace is running. |
| 6 | Create the Private Link endpoints, then disable public access. | Network and platform | `nslookup` is private, sign-in works, public access fails. |
| 7 | Enable the workspace storage firewall. With Azure CLI or PowerShell, read the [access connector warning](#workspace-storage-network) first. | Platform | A test cluster starts and public access to storage fails. |
| 8 | Attach the metastore. Create the storage credential, external location and catalog, with private endpoints to data storage. | Account or metastore admin, plus a role assigner | The catalog appears and a cluster reads it. |
| 9 | Restrict serverless access, set compute policies, disable tokens, set up secrets and worker encryption. | Workspace admin | The denial tests in the checklist pass. |
| 10 | Add diagnostic settings and enable system tables. | Platform and monitoring | A test event appears in both sources. |
| 11 | Grant consumer access and run the validation checklist. | Platform and consumers | Allowed access works and denied access fails. |

### Terraform

A workspace can be deployed with the `azurerm` provider
([Terraform workspace](https://learn.microsoft.com/azure/databricks/dev-tools/terraform/azure-workspace)),
and an AzAPI form exists
([template reference](https://learn.microsoft.com/azure/templates/microsoft.databricks/workspaces)).

Databricks maintains templates, linked from the
[Terraform quickstart](https://learn.microsoft.com/azure/databricks/getting-started/starter-journey/infra-setup/create-workspaces/azure/terraform).
Neither meets this design on its own.

| Template | Covers | Does not give you |
| --- | --- | --- |
| Workspace and catalog | Virtual network, NAT gateway, workspace with secure cluster connectivity, metastore, access connector, storage and catalog. | Private Link, firewall filtering. |
| Private Link | Compute plane Private Link, private endpoints for workspace storage, a serverless connectivity configuration and optional metastore assignment. | Inbound Private Link. The web interface stays public. |

Neither description includes identity sync, compute policies, token controls,
serverless restrictions or diagnostic settings.

The templates need Contributor at subscription scope. Resource group Contributor
is not enough because of the managed resource group. Templates that create role
assignments also need Owner, or Contributor plus User Access Administrator. The
general least-privilege role for other deployments is unverified.
Recommendations:

- Use a dedicated subscription or the narrowest workable custom role.
- Use workload identity federation, with no stored secret.
- Require approval on the deployment pipeline.

The [Databricks module](../../../infra/terraform/modules/data/databricks/README.md) and [example](../../../infra/terraform/examples/databricks/README.md) configure a narrow Premium classic workspace.
Use the [runbook](../../runbooks/databricks-operations.md) for outstanding checks.
Catalogue, browser authentication, serverless and workload behaviour are not proved.

### Guardrails

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002; [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | No Databricks Checkov, OPA or Azure Policy control established. Assignment not evidenced. | Network and policy |
| S-REQ-002; [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Same gap. | Security and engineering |
| S-REQ-004; [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, administrators, threat model and residual risk.
- [ ] Confirm region, compute and feature support with current sources.
- [ ] Size subnets and prove the outbound path before deployment.
- [ ] Confirm vCPU quota and virtual machine sizes in each region.
- [ ] Test private DNS, allowed and denied access, and that public access fails
  or matches the approved exception.
- [ ] From a cluster node, test resolution of data storage and Key Vault, and
  that a denied destination fails.
- [ ] As a normal user, test that serverless notebooks and jobs cannot start and
  that no serverless warehouse can be created. Record what still can.
- [ ] Test that serverless traffic to a denied destination fails.
- [ ] Test compute policies, personal access token denial and worker traffic
  encryption.
- [ ] Test data restore and the chosen region recovery option.
- [ ] Confirm system tables, logs, audit access and alerts.
- [ ] Establish pattern, module and guardrail evidence.
- [ ] Record separate gate acceptances.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| DB-OPEN-001 | Choose the DB-D5 workspace and catalog options and name administrator holders. | Platform and security owners |
| DB-OPEN-002 | Candidate workspace pattern (`databricks-standard.md`), module, example and mock tests exist. Verify provider argument support, built-in Azure Policy definitions, automated controls, setup tools and bootstrap roles in Azure. | Engineering and policy owners |
| DB-OPEN-003 | Test inbound and compute plane Private Link, private DNS resolution, serverless network controls and the workspace storage firewall. Verify IP access controls, minimum TLS version, key loss behaviour and resource lock compatibility. | Network, security and evidence verifier |
| DB-OPEN-004 | Verify region and feature availability, control plane placement, SLA percentage, prices, the bill effect of the tier upgrade and the secure cluster connectivity date. | Platform and evidence verifier |
| DB-OPEN-005 | Design and verify data, metadata and workspace recovery. | Data and platform owners |
| DB-OPEN-006 | Verify access modes, compute policy controls, legacy path settings, secret scopes, token controls, catalog storage and binding behaviour, and a test for worker traffic encryption. | Security, platform and evidence verifier |
| DB-OPEN-007 | List the outbound destinations the firewall must allow for the region and workloads. | Network and platform owners |
| DB-OPEN-008 | Find and verify a way to block every serverless product, or obtain risk acceptance for DB-T3. | Security owner |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
- [ADR catalogue](../../standards/decisions/README.md) and [data patterns](../../patterns/data/README.md)
- DB-SRC-001: [Azure Databricks introduction](https://learn.microsoft.com/azure/databricks/introduction/).
  Further reading. No statement in this design rests on it.
- DB-SRC-002: [High-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)
- DB-SRC-003: [Standard tier](https://learn.microsoft.com/azure/databricks/admin/account-settings/standard-tier)

Product statements rest on the Microsoft Learn pages linked beside them.
AI agents drafted this document and collected quotes into
`sources/claims/azure-databricks-platform.yaml`. A script checks that each quote
is on its page. It does not check that the quote supports the whole statement,
and not every statement has a quote. No person has checked the sources, so
`sources_checked` is not set. Before you rely on a statement, open its page and
read it. No Azure deployment, test or independent review is evidenced.
