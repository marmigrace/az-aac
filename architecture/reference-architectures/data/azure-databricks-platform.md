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
| Status and version | Design, 0.3 |
| Domain | Data and analytics; dependencies on networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified; written 2026-12-08 |

## Business need and platform outcome

A reusable data engineering and analytics capability is recommended for
workload teams. The design was selected from the analytics guide (S-SRC-001).
No business case, baseline, target estate, funding or approval has been
supplied.

## Applicability and boundaries

Use the
[analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
to confirm fit. This is not a workload pipeline, a data model, a machine
learning design or a production deployment. Consumers own data meaning, code,
classification and recovery requirements. Assume enterprise identity,
connectivity, DNS, governance and monitoring can be provided; their readiness is
unverified.

The [shared baseline](selection-platform-common.md) defines S-REQ-001–006,
source provenance, lifecycle activities, control gaps and gates. The shared
baseline's statement that sources were checked does not extend to this document.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Data engineers and analysts use workspace and compute interfaces. API, client and compute variants TBD. | Platform and consumer roles recommended. |
| Variants and prerequisites | Classic compute, network and encryption options are candidates. Serverless compute is not offered yet (DB-D1). Region, identity, network, classification, workload profile and recovery needs are inputs the adopting organisation supplies. | Platform, security and consumer roles; agreement unverified. |
| Expectations | Availability, support hours, job timeliness, RPO, RTO, retention and cost allocation targets are unverified. | Service and business owners to agree. |
| Responsibilities | Platform recommends workspace, network and governance configuration; data owners control data and permissions; enterprise teams provide dependencies. | Responsibility agreement unverified. |

## Requirements and traceability

S-REQ-001–006 are recommended design needs from the shared baseline, not signed
requirements. Decisions DB-D1–D5 are local recommendations, not ADRs.

| Requirement | Response in this design | Acceptance and validation |
| --- | --- | --- |
| S-REQ-001 | DB-D1, DB-D5: compute variants and workspace boundaries. | Client and workload tests not run; platform and consumer. |
| S-REQ-002 | DB-D2, DB-D5: identity, data access, network, encryption and administration; DB-T1, DB-T3, DB-T4. | Allowed and denied access, DNS and egress tests not run; security and network. |
| S-REQ-003 | DB-D3: deletion, zone and region failure, recovery; DB-T2. | RPO, RTO and rebuild test unverified; data and service owners. |
| S-REQ-004 | DB-D4: capacity, limits and cost. | Workload profile and benchmark absent; platform and finance. |
| S-REQ-005 | DB-D4 and operating model. | Runbooks, alerts and support unverified; operations. |
| S-REQ-006 | Deployment and guardrails. | No implementation or control evidence; engineering and security. |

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
- **Catalog data.** The default workspace catalog and its managed table files
  are retained after workspace deletion. Force deletion instead permanently
  removes all data in the workspace catalog, including managed tables and
  volumes
  ([delete a workspace](https://learn.microsoft.com/azure/databricks/admin/workspace/delete-workspace)).
  Do not force delete without the data owner's written authorisation.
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
- **Subnet ranges.** Subnet CIDR ranges cannot be changed after deployment
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
  The same page says to ask the account team for a subnet CIDR increase when you
  need more capacity
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
  Do not plan on that request. Size for growth, and review every plan for
  workspace replacement.
- **Tier.** New workspaces must be Premium from 1 April 2026, and remaining
  Standard workspaces are upgraded automatically in phases from 1 October 2026
  ([Standard tier](https://learn.microsoft.com/azure/databricks/admin/account-settings/standard-tier)).
  Use Premium and check the bills of upgraded workspaces.
- **Runtime end of life.** New workloads cannot start on an end-of-life runtime,
  and existing workloads on it fail
  ([runtime releases](https://learn.microsoft.com/azure/databricks/release-notes/runtime/databricks-runtime-ver)).
- **Deprecated storage.** DBFS root and DBFS mounts are deprecated for storing
  and accessing data
  ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)).
  Do not use them for new data.

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-08, guidance maturity, owner unverified. It
answers where management, compute and data cross trust boundaries. Editable
source:
[databricks-platform-logical.mmd](../../diagrams/databricks-platform-logical.mmd).
Solid arrows are primary flows; dotted arrows are supporting or optional flows.
The diagram has not been rendered or visually inspected, and shows no deployed
component.

```mermaid
flowchart LR
  users["External: engineers, analysts and applications"]
  operators["External: operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  inbound["Recommended: inbound private connectivity and private DNS"]
  subgraph account["Trust boundary: Azure Databricks account"]
    control["Control plane"]
    serverless["Deferred: serverless compute plane, not offered"]
    metastore["Recommended: Unity Catalog metastore"]
  end
  subgraph subscription["Trust boundary: customer Azure subscription"]
    classic["Recommended: classic compute in injected virtual network"]
    wsstorage["Workspace storage"]
  end
  data["External: data storage and sources"]
  egress["Recommended: explicit outbound path"]
  logs["External: Azure Monitor and alerts"]

  users -->|"workspace access"| inbound
  operators -->|"workspace administration"| inbound
  inbound -->|"private connection"| control
  operators -->|"Azure resource management"| subscription
  entra -.->|"identities and sign-in"| account
  classic -->|"secure cluster connectivity"| control
  control -.->|"manage"| serverless
  metastore -.->|"data permissions"| classic
  metastore -.->|"data permissions"| serverless
  classic -->|"read and write"| data
  serverless -.->|"read and write"| data
  classic -.->|"other outbound traffic"| egress
  control -.->|"workspace data"| wsstorage
  subscription -.->|"diagnostic logs"| logs
```

Text view: people and applications reach a workspace in the control plane,
by default over private connectivity. Classic compute in your subscription then
reads and writes data. Serverless compute is shown but not offered yet.
Operators use a separate privileged path. Treat workspace, compute, catalog and
storage permissions as separate trust decisions; network reachability alone does
not authorise data access. Compute plane Private Link is not drawn.

The account is the top-level construct for managing Azure Databricks across the
organisation. The control plane and serverless compute are in the Databricks
account, and classic compute runs in your Azure subscription
([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)).

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Account and workspace | S-REQ-001, 005. | Resource type `Microsoft.Databricks/workspaces` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.databricks/workspaces)). | Platform |
| Compute | Job and query execution, S-REQ-001, 004. | Classic; serverless deferred. | Platform and consumers |
| Metastore | Data governance, S-REQ-002. | One metastore can serve several workspaces in the same region ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Platform and data owners |
| Data and workspace storage | S-REQ-002, 003. | External data storage is designed separately; see the [Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md). | Data owners and platform |
| Network and DNS | S-REQ-002. | VNet injection, secure cluster connectivity and private connectivity; GR-001 and [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) (Recommended). | Network |
| Secret store | External credentials, S-REQ-002. | Managed secret store (DB-D2). | Security and platform |
| Monitoring | S-REQ-005. | System tables and diagnostic logs. | Monitoring and platform |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription placement and governance scope. | Region and workspace boundaries are organisation inputs (DB-D5). |
| Identity | Identity team provides identities and groups; platform assigns workspace and catalog access. | Role holders, access review and emergency access unverified. |
| Networking | Network team provides virtual network, outbound path and DNS. | Address plan and end-to-end resolution unverified. |
| Governance | Governance sets policy and exceptions; consumers supply classification and cost owner. | Tag catalogue and exceptions unverified. |
| Monitoring | Monitoring team provides collection and routing. | Retention and alert routing unverified. |

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements.

### DB-D1: compute (S-REQ-001)

Offer workspace-based data engineering. Assess SQL analytics and machine
learning needs separately. Standard compute configurations reduce variation but
constrain consumers.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Classic compute | Runs in your Azure subscription ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Offered. More network control; you design and operate the virtual network. |
| Serverless compute | Runs in the Databricks account ([high-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)). | Not offered until its egress and private data access controls are verified (DB-OPEN-003). Less infrastructure to run, but different trust, network and quota boundaries. |

Control compute with compute policies. Access mode and policy behaviour is
unverified (DB-OPEN-006).

- Allow only access modes that enforce Unity Catalog.
- Remove unrestricted compute creation from users.
- Block storage keys and SAS tokens in compute and notebook configuration.
- Disable legacy data access paths, including the legacy Hive metastore.
- Cap compute size, require auto termination and set tags.

Prefer long-term support runtimes for scheduled production jobs. Their support
ends three years after general availability
([runtime releases](https://learn.microsoft.com/azure/databricks/release-notes/runtime/databricks-runtime-ver)).

### DB-D2: identity, data access, network and encryption (S-REQ-002)

**Identity and secrets.**

- Sync identities from Microsoft Entra ID with automatic identity management,
  which Databricks recommends
  ([authentication](https://learn.microsoft.com/azure/databricks/security/auth)).
- Use OAuth rather than personal access tokens, as Databricks recommends
  ([authentication](https://learn.microsoft.com/azure/databricks/security/auth)).
  Disable personal access tokens. Where an exception is approved, limit their
  lifetime and monitor creation. Test that an unapproved user cannot create one.
- Run production jobs and pipelines as service principals or managed
  identities, not as people.
- Keep external credentials in a managed secret store, such as Key Vault-backed
  secret scopes (support unverified), with least-privilege access and rotation
  (GR-002).
- Have Unity Catalog reach storage with an Azure managed identity
  ([managed identities](https://learn.microsoft.com/azure/databricks/connect/unity-catalog/cloud-storage/azure-managed-identities)).
  A managed identity needs no credentials to maintain or rotate
  ([managed identities](https://learn.microsoft.com/azure/databricks/connect/unity-catalog/cloud-storage/azure-managed-identities)).
- Restrict direct storage permissions so they do not bypass catalog permissions.

**User and API access.**

Assume a workspace is reachable from the internet unless configured otherwise
(unverified).

| Option | Fit and trade-off |
| --- | --- |
| Public network access disabled, with inbound Private Link | Default under GR-001. Needs private DNS and a network path for every user and pipeline. |
| Public access limited by IP access lists or an equivalent ingress control | Exception only, with reason, approver and review date. Support and behaviour unverified. |

The private DNS zone is `privatelink.azuredatabricks.net`
([Private Link](https://learn.microsoft.com/azure/databricks/security/network/classic/private-link-standard)).
Inbound Private Link requirements and name resolution are untested and
unverified (DB-OPEN-003).

**Network for classic compute.**

- Use VNet injection. The virtual network must be in the workspace's region and
  subscription. Subnets cannot be shared between workspaces or hold other
  resources, and each cluster node uses one address in each of the two subnets
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- Do not modify or delete the network security group rules that Databricks
  requires
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
- Enable secure cluster connectivity, which leaves no open inbound ports and no
  public IP addresses on classic compute
  ([secure cluster connectivity](https://learn.microsoft.com/azure/databricks/security/network/classic/secure-cluster-connectivity)).
  Databricks plans to require it for all classic workspaces; no date is
  verified
  ([secure cluster connectivity](https://learn.microsoft.com/azure/databricks/security/network/classic/secure-cluster-connectivity)).
- Provide explicit outbound connectivity, such as a NAT gateway. New virtual
  networks after 31 March 2026 need it
  ([VNet injection](https://learn.microsoft.com/azure/databricks/security/network/classic/vnet-inject)).
  Budget for the NAT gateway or firewall on this path.
- Do not apply TLS inspection to traffic between clusters and the control plane;
  it causes cluster failures
  ([managed security](https://learn.microsoft.com/azure/databricks/security/network/deployment-architecture/managed-security)).
  Record any inspection exception under GR-001 and GR-002.
- For classic compute plane Private Link, use the Premium plan and a
  VNet-injected workspace
  ([Private Link](https://learn.microsoft.com/azure/databricks/security/network/classic/private-link-standard)).

**Workspace storage network.** Enable the workspace storage firewall with its
private endpoints, or record an exception (GR-001). Its default exposure,
firewall option and prerequisites are unverified (DB-OPEN-003).

**Encryption between worker nodes.** Data exchanged between worker nodes in a
cluster is not encrypted by default
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). An init
script can enable encryption on the Premium tier
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). GR-002
applies: enable it, or record an approved exception. Enforce the script through
compute policy and test it.

**Encryption at rest.** Managed disks use Microsoft-managed keys by default
([keys](https://learn.microsoft.com/azure/databricks/security/keys)). The Premium
tier has three customer-managed key features
([keys](https://learn.microsoft.com/azure/databricks/security/keys)):

| Customer-managed key feature | Scope |
| --- | --- |
| Managed services | Managed services data in the control plane. |
| Managed disks | Disks of classic compute. |
| DBFS root or workspace storage | The workspace storage account. |

Keys can come from Key Vault or Managed HSM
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

**Zone failure.**

- In regions with availability zones, the control plane runs in several zones
  and fails over within about 15 minutes
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
- If the driver node is lost, the cluster and job restart completely
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).
  Make jobs safe to rerun.
- Workspace storage defaults to geo-redundant storage; configure ZRS or GZRS,
  where available, for zone resilience
  ([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).

Redundancy and cross-region copying are organisation inputs, including data
residency: the default keeps a copy in another region. GZRS keeps a
second-region copy and ZRS does not. Set redundancy only through the supported
workspace deployment setting, never by editing the managed account. The method,
and whether a later change is safe or replaces the workspace, are unverified
(DB-OPEN-005).

**Region failure.** Azure Databricks is a single-region service: if the region
is unavailable, so is the workspace
([reliability](https://learn.microsoft.com/azure/reliability/reliability-databricks)).

Microsoft recommends managed disaster recovery for cross-region recovery
([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)).
This design does not make it the default because access is gated. Revisit that
once access is granted.

| Option | Behaviour | Fit and trade-off |
| --- | --- | --- |
| Redeploy from code | Keep infrastructure, jobs, code and permissions in source control. | Lowest standing cost; longest recovery. Metadata and data recovery still need design. |
| Own secondary workspace | A second workspace and replication that you design and operate. | Shorter recovery; added cost and effort. |
| Managed disaster recovery | Gated; apply through the account team ([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)). It does not create or replicate your cloud storage, and its exclusions include managed volumes, secrets, ML models and Model Serving endpoints ([managed DR](https://learn.microsoft.com/azure/databricks/admin/managed-disaster-recovery)). | Do not assume access. Design storage replication and the excluded items separately. |

**Data and metadata recovery.** The customer defines the RPO for its data in its
own storage and sources
([disaster recovery](https://learn.microsoft.com/azure/databricks/admin/disaster-recovery)).
Recovery must be separate from replication. These are candidates, each
unverified for this use (DB-OPEN-005):

| Item | Candidate mechanism and limit |
| --- | --- |
| Tables | Delta table history, with retention that meets the RPO; assume `VACUUM` removes older versions. Add an independent copy. |
| Files and volumes | Storage soft delete and an independent copy. Storage point-in-time restore does not apply to hierarchical namespace accounts; see the [Data Lake Storage Gen2 design](azure-data-lake-storage-gen2-platform.md). |
| Catalog metadata and permissions | Definitions and grants as code. |
| Jobs and workspace objects | Source control and redeployment. |

The adopting organisation supplies retention periods. Test restoring from a
destructive job.

### DB-D4: capacity, cost and lifecycle (S-REQ-004–006)

**Capacity.**

- Profile workloads before choosing compute size and type.
- Check subscription vCPU quota and VM size availability in each region,
  including any recovery region. Alert on quota use and name who requests
  increases.
- For Databricks limits that are not fixed, request increases through the
  account team
  ([limits](https://learn.microsoft.com/azure/databricks/resources/limits)).
- Serverless SQL warehouse quotas apply per region across all workspaces in the
  account
  ([serverless quotas](https://learn.microsoft.com/azure/databricks/admin/account-settings/serverless-quotas)).

**Cost.**

- Classic compute cost includes Databricks units (DBUs) plus virtual machine,
  disk and network costs. For serverless services, the DBU cost already includes
  the virtual machine cost
  ([cost optimisation](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/cost-optimization/best-practices)).
- Also estimate storage, the NAT gateway or firewall, Private Link, log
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
| Per environment and domain | Clearer ownership and cost; more networks, address space and operation. |
| Per environment and consumer | Strongest separation; highest overhead. |

| Catalog and managed table storage option | Fit and trade-off |
| --- | --- |
| Shared managed location for the metastore | Least setup; weak separation of data, keys and cost. |
| Managed location per catalog | Recommended: separates storage permissions, recovery and cost by domain or environment; more accounts or containers to run. Product support unverified (DB-OPEN-006). |

Workspaces in the same region can share a metastore, so catalog permissions and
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
| DB-T1: unauthorised notebook, job or storage access | S-REQ-002; GR-001/002 | Entra identities, OAuth, catalog permissions, compute policies, restricted storage roles and private paths; security and platform. | Test allowed and denied access at each boundary and from each permitted compute type. Confirm users cannot create non-enforcing compute or read storage directly. Compromised identities remain. |
| DB-T2: destructive jobs, deletion or compromised credentials | S-REQ-002/003 | Least privilege, restricted workspace and storage deletion, resource locks where they do not block the service, tested data recovery; data and security owners. | Test isolation and restore. Lock compatibility is unverified; changes after the last recovery point are lost. |
| DB-T3: data exfiltration from compute | S-REQ-002; GR-001 | Controlled outbound path, approved destinations, audit review and no serverless compute yet; security and network. | Test denied destinations for classic compute. Misuse of approved destinations remains. |
| DB-T4: compromised account, metastore or workspace administrator | S-REQ-002; GR-001/002 | Few named holders, time-bound access, emergency access and admin change alerts; security owner. | Review holders and test alerts. A compromised administrator can change tenant-wide or data-wide controls. |

**Audit logging.** Use the `system.access.audit` system table, which Databricks
recommends for account audit logs
([audit log delivery](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-log-delivery)).
Azure diagnostic logs need the Premium plan
([audit log delivery](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-log-delivery))
and omit account-level events
([audit logs](https://learn.microsoft.com/azure/databricks/admin/account-settings/audit-logs)).
Do not rely on them alone. Restrict who can read the audit table. The adopting
organisation supplies audit retention. System table retention and delay are
unverified; export audit records if retention is too short. Alert on admin
grants, token creation, network setting changes and workspace or catalog
deletion.

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| S-REQ-001–006 | [Data patterns](../../patterns/data/README.md): none documented or deployable for Databricks. | Engineering and architecture owners to define and verify one. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DB-D3 | A second region adds cost and effort; failover and restore untested. |
| Security | DB-D2, DB-D5 | Private paths and central governance add dependencies; negative tests missing. |
| Cost Optimization | DB-D4 | Auto termination adds startup delay; budgets and allocation unknown. |
| Operational Excellence | DB-D3, DB-D4 | Source control, runtime upgrades and runbooks not evidenced. |
| Performance Efficiency | DB-D1, DB-D4 | No benchmark of data layout, concurrency or compute choice. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted. The shared baseline lifecycle applies.

**Monitoring.** Enable system tables for billing, compute, workflow and audit
data
([operational excellence](https://learn.microsoft.com/azure/databricks/lakehouse-architecture/operational-excellence/best-practices)).
Microsoft does not automatically notify you of a zone outage; use the Azure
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
| Audit events | `system.access.audit` and Azure Activity Log. |

System table delay may make them unsuitable for urgent alerts. The adopting
organisation supplies thresholds and alert routing.

| Activity | Platform | Consumer or data owner |
| --- | --- | --- |
| Onboard | Assign workspace, compute policy, catalog and storage access. | Supply classification, workload profile and recovery needs; test access. |
| Operate | Monitor health, capacity, cost and audit events. | Own jobs, data quality and application alerts. |
| Change | Plan runtime upgrades; review plans for replacement. | Test jobs, libraries and rollback. |
| Offboard | Revoke access; remove compute and endpoints; delete only with authorisation. | Data owner authorises export, retention and disposal. |

## Deployment and guardrails

A workspace can be deployed with the `azurerm` provider
([Terraform workspace](https://learn.microsoft.com/azure/databricks/dev-tools/terraform/azure-workspace)),
and an AzAPI form exists
([template reference](https://learn.microsoft.com/azure/templates/microsoft.databricks/workspaces)).

The Databricks-maintained Terraform templates in the
[Terraform quickstart](https://learn.microsoft.com/azure/databricks/getting-started/starter-journey/infra-setup/create-workspaces/azure/terraform)
need Contributor at subscription scope; resource group Contributor is not enough
because of the managed resource group. Role assignments in a deployment also
need Owner, User Access Administrator or equivalent. The general least-privilege
role for other deployments is unverified. Recommendations:

- Use a dedicated subscription or the narrowest workable custom role.
- Use workload identity federation, with no stored secret.
- Require approval on the deployment pipeline.

This repository implements no Databricks module. Azure Verified Module support
and version are unverified.

| Requirement and guardrail | Coverage | Owner |
| --- | --- | --- |
| S-REQ-002; [GR-001](../../guardrails/GR-001-network-isolation.md) | No Databricks Checkov, OPA or Azure Policy control established; assignment not evidenced. | Network and policy |
| S-REQ-002; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Same gap. | Security and engineering |
| S-REQ-004; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Same gap. | Governance and engineering |

## Promotion gates and acceptance

The gates in the [shared baseline](selection-platform-common.md) apply. Design,
architecture approval, deployable and environment verification are all open,
with no reviewer acceptance.

## Validation checklist

- [ ] Agree requirements, measurable targets, contract and owners.
- [ ] Review boundaries, administrators, threat model and residual risk.
- [ ] Confirm region, compute and feature support with current sources.
- [ ] Size subnets and prove the outbound path before deployment.
- [ ] Confirm vCPU quota and VM sizes in each region.
- [ ] Test private DNS, allowed and denied access, and that public access fails
  or matches the approved exception.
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
| DB-OPEN-002 | Identify a pattern, deployment root and controls, including module version, provider argument support and built-in Azure Policy definitions. | Engineering and policy owners |
| DB-OPEN-003 | Verify inbound Private Link and IP access controls, private DNS resolution, serverless network controls, workspace storage firewall, minimum TLS version, key loss behaviour and resource lock compatibility. | Network, security and evidence verifier |
| DB-OPEN-004 | Verify region and feature availability, control plane placement, SLA percentage, prices, the bill effect of the tier upgrade and the secure cluster connectivity date. | Platform and evidence verifier |
| DB-OPEN-005 | Design and verify data, metadata and workspace recovery, and how workspace storage redundancy is set or changed. | Data and platform owners |
| DB-OPEN-006 | Verify access modes, compute policy controls, legacy path settings, secret scopes, token controls and catalog storage and binding behaviour. | Security, platform and evidence verifier |

## Related artefacts and sources

- [Shared design baseline](selection-platform-common.md)
- [Analytics selection guide](../../tech-select-guide/technology-selection-guide-analytics.md)
- [ADR catalogue](../../adrs/README.md) and [data patterns](../../patterns/data/README.md)
- DB-SRC-001 — [Azure Databricks introduction](https://learn.microsoft.com/azure/databricks/introduction/):
  further reading; no statement in this design rests on it.
- DB-SRC-002 — [High-level architecture](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture)
- DB-SRC-003 — [Standard tier](https://learn.microsoft.com/azure/databricks/admin/account-settings/standard-tier)

Product statements rest on the Microsoft Learn pages linked beside them, with
quotes recorded in `sources/claims/azure-databricks-platform.yaml`. Some
statements added at review have no quote yet; that file lists them under
`unverified`. The pages were not opened while writing, so `sources_checked` is
not set. No Azure deployment, test or independent review is evidenced.
