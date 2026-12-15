---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Batch platform

Azure Batch runs large numbers of parallel or high-performance computing (HPC)
jobs on pools of virtual machines that it creates and schedules for you
(BT-SRC-003). This document recommends how a platform team could offer Batch
to other teams as a shared service. It is guidance only. The narrow implementation below supplies selected configuration. No architecture approval or Azure acceptance is recorded.

- **Check fit:** read [Business need and applicability](#business-need-and-applicability).
- **Decide early:** pool allocation mode, network design, authentication,
  region and recovery. See [the decisions](#platform-architecture-and-decisions).
- **Do next:** follow [Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Exception candidate (needs architecture review before use), not deployable |
| Version | 0.1 |
| Domain | Compute, with data, networking and operations dependencies |
| Owner | Compute platform owner recommended, unassigned |
| Last reviewed | 2026-12-08. Author read the Microsoft Learn pages. Independent check pending |

## Business need and applicability

The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
lists Azure Batch as a candidate for batch or HPC work that needs an
architecture review. Get that review before you start. Your organisation
supplies the approver and records the decision. No exception is approved here.

| Your situation | Choose |
| --- | --- |
| Your application can submit independent tasks, or Message Passing Interface (MPI) jobs, through an API | Batch (BT-SRC-003) |
| You must keep an existing scheduler's job scripts, queues, policies or integrations | Azure CycleCloud (BT-SRC-003) |
| You require the Slurm scheduler and want a ready-made environment | Azure CycleCloud Workspace for Slurm (BT-SRC-003) |
| You only want to stop managing virtual machines | Not a reason to choose Batch on its own (BT-SRC-003) |

The compute guide also names Azure Container Apps as a review candidate for
this kind of work.

Before production, record why Batch fits and which alternatives you rejected.
Also record peak task and capacity estimates, recovery behaviour for
interrupted work, and benchmarked time and cost per job (BT-SRC-003).

This design is a reusable job execution platform. It does not design any
team's workload scheduling. Check job, parallelism, data, image, licence and
network needs against current service capabilities. Baseline, target, region
and demand are unknown.

### How Batch works

| Term | Meaning |
| --- | --- |
| Batch account | The regional resource that holds pools, jobs and tasks |
| Pool | A group of nodes with one configuration: image, size, count, scaling and network |
| Node | A virtual machine in a pool that runs tasks. Its local storage is temporary |
| Job | A collection of tasks, assigned to a pool |
| Task | An application or script that runs on a node |
| Node communication | How nodes talk to the Batch service. In simplified mode the node starts the connection |
| Pool allocation mode | Whether Batch creates node resources in its own subscriptions or yours |
| Data staging | Copying packages and input to a node, and results off it |

Sources: BT-SRC-005, BT-SRC-008 and BT-SRC-009.

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams submit and monitor jobs and tasks through agreed APIs or tooling. Interface versions, tenancy and eligibility are to be decided (TBD). |
| Variants and prerequisites | Assess pool, node image, size, allocation, scaling and data-staging choices against quota, region and service support. No variant is agreed. |
| Consumer provides | Task package, data access, dependencies, security classification and workload recovery needs. |
| Expectations | Queue time, throughput, availability, support, retention, recovery point objective (RPO), recovery time objective (RTO) and budget are TBD. No service level objective (SLO) is agreed. |
| Platform team | Recommended: governs the account, pools and access. |
| Consumers | Own jobs, task logic and result verification. |
| Data and network owners | Provide dependencies. |
| To agree | Node patching, provider boundary and incident hand-offs. |

### Do not use these in new pools

| Excluded | Use instead | How to find it in an existing pool |
| --- | --- | --- |
| Azure Disk Encryption (ADE) for pools. Retires on 15 September 2028 (BT-SRC-004) | Encryption at host, set up as in [Disk and data protection](#disk-and-data-protection-bt-dec-002) (BT-SRC-012) | `diskEncryptionConfiguration` targets include `TemporaryDisk`. Then check [the Learn table](https://learn.microsoft.com/azure/batch/disk-encryption) |
| Classic node communication. Its 31 March 2026 retirement date has passed (BT-SRC-004) | Simplified node communication | Read `currentNodeCommunicationMode` (BT-SRC-008) |
| Batch account certificates. Retired 29 February 2024 (BT-SRC-013) | Key Vault virtual machine extension with a pool user-assigned managed identity | Certificates added to the account or linked to pools |
| `CloudServiceConfiguration` pools. Retirement date 29 February 2024 (BT-SRC-013) | `VirtualMachineConfiguration` pools | Pool configuration type |
| Task authentication token. Retired 30 September 2024 (BT-SRC-014) | Pool user-assigned managed identity | Tasks that set authentication token settings |

## Start here

The account-only profile performs account configuration. Pool and task steps remain separately owned.
Use a non-production subscription.

**Warning: nodes are temporary.** Files on a node are lost when it leaves a
pool, including on resize or pool deletion (BT-SRC-009, BT-SRC-010). Tasks
must copy results and logs to durable storage before they finish.

1. Confirm fit and get the architecture review. Done when your approver has
   recorded the decision.
2. Name the platform, network, security, operations and cost owners. Done when
   each open item below has a named person.
3. Decide BT-DEC-002, BT-DEC-005, BT-DEC-006, the region and the account name.
   The account name cannot be changed later (BT-SRC-014). Done when the choices
   are recorded.
4. Create the network, then the
   [Batch account](https://learn.microsoft.com/azure/batch/batch-account-create-portal)
   and storage. Set public network access and authentication mode as decided.
   Done when the account shows those settings.
5. [Check the account quotas](https://learn.microsoft.com/azure/batch/batch-quota-limit).
   Some new accounts have a quota of zero (BT-SRC-015). In user subscription
   mode, check subscription quotas instead. Done when quota covers the test pool.
6. [Create the private endpoints](https://learn.microsoft.com/azure/batch/private-connectivity)
   and their Domain Name System (DNS) records. Done when `nslookup` from the
   virtual network returns private addresses.
7. Create a small pool. For a private pool, follow
   [pools without public IP addresses](https://learn.microsoft.com/azure/batch/simplified-node-communication-pool-no-public-ip).
   To attach a [pool managed identity](https://learn.microsoft.com/azure/batch/managed-identity-pools),
   use the Batch management API or SDK. Done when allocation state is Steady and
   nodes are Idle.
8. Submit a job with one test task. The
   [portal quickstart](https://learn.microsoft.com/azure/batch/quick-create-portal)
   shows the job and task steps. Its account and pool settings are not this
   design. Done when the task completes with exit code 0 and its output is in
   storage.
9. Try an account operation from outside the permitted network. Done when it is
   refused.
10. Copy off anything you need, then delete the test pool. Done when the pool no
    longer appears. Nodes are billed while they exist in a pool (BT-SRC-010).

If nodes show `unusable`, check the path and DNS to the node management
endpoint first (BT-SRC-006). From the pool subnet, run
`nc -v <nodeManagementEndpoint> 443` on Linux.

## Requirements and traceability

The sources are listed under [Additional sources](#additional-sources). The
repository guardrails (BT-SRC-002) were read on 2026-12-08. On the same date the
author read the Microsoft Learn pages used for the cited statements. The facts
file records quotes from them. No independent check has been recorded, so
`sources_checked` is not set. Configuration-specific product claims, service
limits and availability remain **unverified**. The authoring request is not an
approved versioned requirement.

| Requirement and source | Response | Pass condition | Owners |
| --- | --- | --- | --- |
| BT-REQ-001 (BT-SRC-001, BT-SRC-003): expose a managed job execution interface. | BT-DEC-001, BT-DEC-005. Contract, pools and jobs. | A test task on each offered image completes with exit code 0. Quota covers the agreed peak. | Platform and consumer |
| BT-REQ-002 (BT-SRC-002): protect job, data, identities and paths. | BT-DEC-002. GR-001 and GR-002. | Permitted calls succeed. Shared Key calls and calls from outside the network are refused. Encryption and transport settings match the design. | Security and network |
| BT-REQ-003 (BT-SRC-001): recover jobs and data. | BT-DEC-003, BT-DEC-006. | An interrupted task reruns and gives one correct result. A rebuild meets the agreed RTO and RPO. | Operations and consumer |
| BT-REQ-004 (BT-SRC-001, BT-SRC-002): manage throughput, capacity and cost attribution. | BT-DEC-004. GR-003. | Representative load meets the agreed queue time and budget. Idle pools scale down. Tags show on taggable resources. | Platform and financial operations (FinOps) |
| BT-REQ-005 (BT-SRC-001): operate job lifecycle and change. | BT-DEC-003, BT-DEC-004. | Alerts reach the named owner. An image change and its rollback are rehearsed. Offboarding removes access. | Operations |

No test has been run. IDs are local to v0.1. Canonical requirements, decision
authority, repository revision and shared machine-readable traceability are
unverified.

## Platform architecture and decisions

### Limits you cannot easily undo

| Choice or event | Effect |
| --- | --- |
| Account name | Cannot be changed after creation (BT-SRC-014) |
| Pool allocation mode | Chosen when you create the account (BT-SRC-004). Treat it as fixed: the pages checked show no way to change it |
| Availability zone placement | Chosen when you create a pool. An existing pool cannot be changed (BT-SRC-009) |
| Key Vault extension on a pool | The migration guide says to recreate the pool, because these properties cannot be updated (BT-SRC-013) |
| Pool or node removal | Files on the nodes are lost (BT-SRC-009) |
| Region failure | Batch does not replicate accounts, pools, jobs, packages or task data to another region (BT-SRC-009) |

### Logical view

Version 0.1, 2026-12-15, guidance maturity, owner unassigned. It shows how work,
data and monitoring flow between recommended and external parts. Solid arrows
are required flows in this design. Dashed arrows, where used, are optional. It shows no
deployed component. The account private endpoint carries job submissions and
status queries, with status responses returning through that path. The logical
source passed validation and was rendered. Visual inspection remains open.
Editable source:
[batch-platform-logical.mmd](../../diagrams/batch-platform-logical.mmd).

```mermaid
flowchart LR
  accTitle: Azure Batch logical architecture
  accDescr: Submitters use the Batch private endpoint for jobs and status responses. Nodes use a separate endpoint to access storage and dependencies.
  submitter["External: job submitter"]
  entra["External: Microsoft Entra ID"]
  accountpe["Recommended: batchAccount private endpoint"]
  account["Recommended: Batch account, jobs and tasks"]
  nodepe["Recommended: nodeManagement private endpoint"]
  subgraph pool["Trust boundary: pool subnet"]
    nodes["Recommended: nodes without public IP addresses"]
  end
  stores["External: input, output and package storage"]
  egress["External: outbound path for workload dependencies"]
  monitor["External: Azure Monitor and alerts"]

  submitter -->|"Submit jobs / query status"| accountpe
  accountpe -->|"Private Link request"| account
  account -->|"Job status response"| accountpe
  accountpe -->|"Return job status"| submitter
  nodes -->|"node management"| nodepe
  nodepe -->|"private connection"| account
  nodes -->|"read input, write results"| stores
  nodes -->|"fetch dependencies"| egress
  submitter -->|"authenticate"| entra
  account -->|"metrics and logs"| monitor
```

In text: a submitter authenticates and sends jobs to the account. Nodes connect
to the account for work, read input from storage and write results back. Check
scheduling, connectivity, data movement and retry behaviour for your
configuration. The [diagram standard](../../diagrams/README.md) also asks for
a deployment view and an inspected render. See the deployment view below. Visual inspection remains open.

### Deployment view

Separate job submission, node management and task data. Batch account and storage remain managed services outside the customer subnet.

![Batch private control and data paths. Separate job submission, node management and task data. Batch account and storage remain managed services outside the customer subnet.](../../diagrams/batch-platform-deployment.drawio.svg)

Choose a supported storage access method. Check both Batch endpoint DNS names, node readiness, permissions and durable output independently.

[Editable Draw.io source](../../diagrams/batch-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Network design

**Batch is public by default** (BT-SRC-004). The account has a public endpoint,
and pool nodes are assigned public IP addresses.

Recommended for BT-DEC-002:

1. Disable public network access when you create the account.
2. Use simplified node communication and pools without public IP addresses.
3. Create a `nodeManagement` private endpoint in the pool's virtual network.
   It is required when pools have no public IP addresses, or public access is
   disabled (BT-SRC-006).
4. Create a `batchAccount` private endpoint for submitters on private networks
   (BT-SRC-007).
5. Configure private DNS. The current zone is `privatelink.batch.azure.com`. If
   the network already uses `privatelink.<region>.batch.azure.com`, read
   [the migration guidance](https://learn.microsoft.com/azure/batch/private-connectivity)
   first.
6. Allow TCP 443 from the pool subnet to the private endpoint subnet.
7. Provide a separate outbound path for workload dependencies only, such as a
   NAT gateway or a firewall route. Do not rely on default outbound access
   (BT-SRC-006).
8. Give nodes a separately authorised path to task storage and any container
   registry, then test it. A private endpoint to Batch does not provide that
   path. Resolve and test the `batchAccount` and `nodeManagement` names from
   their respective client and pool networks before testing durable task output.
   Do not treat a public egress route as a substitute for the private endpoints
   in this design.

Check these conditions before you choose:

- Pools without public IP addresses are available only in select regions
  (BT-SRC-006). Simplified mode has its own
  [region list](https://learn.microsoft.com/azure/batch/simplified-compute-node-communication).
- They need Microsoft Entra authentication, and a virtual network in the same
  subscription and region as the account (BT-SRC-006). The subnet needs a free
  address for every node.
- Application packages and storage-based file system mounts do not work with
  storage accounts that have firewall rules or a hierarchical namespace
  (BT-SRC-005). Whether private endpoint-only storage counts is a gap. Test it.
- With public access disabled, account operations from outside the private
  network fail (BT-SRC-007). Plan where operators and pipelines run.

**Gap: Microsoft pages differ on timing.** The
[security page](https://learn.microsoft.com/azure/batch/security-best-practices)
says private endpoints need public access disabled when the account is created.
The [private endpoint page](https://learn.microsoft.com/azure/batch/private-connectivity)
only recommends disabling it. The
[public access page](https://learn.microsoft.com/azure/batch/public-network-access)
shows disabling and restoring it on an existing account. Disabling at creation
is this design's recommendation, not a confirmed product requirement.

If you cannot use private endpoints, public access can be limited to selected IP
addresses (BT-SRC-016). That is an exception to GR-001, which needs recorded
approval.

### Components and decisions

| Component | Role and dependency |
| --- | --- |
| Account, jobs and tasks | Submission and execution control (BT-REQ-001, BT-REQ-005). Interface version and tenancy unverified. |
| Pools and nodes | Compute capacity (BT-REQ-001, BT-REQ-004). Image, size, quota, lifecycle and scaling support unverified. |
| Data and packages | External inputs, outputs and executable supply (BT-REQ-002, BT-REQ-003). Storage and provenance owners must validate access and recovery. |
| Identity, network and monitoring | BT-REQ-002 and BT-REQ-005. Your enterprise supplies scoped access, DNS, paths, alerts and incident routing. |

All decisions are recommendations. None is accepted, and the named owner roles
are unconfirmed.

| Decision | Recommendation and trade-off | Owners |
| --- | --- | --- |
| BT-DEC-001 | Limit pool and image variants after workload review. A smaller catalogue is easier to support but limits specialised work. | Platform |
| BT-DEC-002 | Use the network design above. Separate submission, node and data permissions. Apply the identity rules below. | Security and network |
| BT-DEC-003 | Agree task retry, checkpoint and output recovery with consumers. Retries can repeat side effects and add cost. | Operations and consumer |
| BT-DEC-004 | Test pool capacity, queue time and cost under representative load. Autoscale pools, or delete them when no jobs need them. Spare capacity costs more, and scaling to zero delays job start. | Platform and FinOps |
| BT-DEC-005 | Use Batch service allocation mode unless you need what only user subscription mode gives. See the comparison below. | Platform, security and FinOps |
| BT-DEC-006 | Define accounts, pools and dependencies as code. Decide zone placement, a second region, data replication and who resubmits jobs. A second region adds cost and work. | Operations and consumer |

#### Identity and access (BT-DEC-002)

- Allow only Microsoft Entra ID on the account through
  `allowedAuthenticationModes`. Shared Key calls are then rejected (BT-SRC-004).
- Give pools a user-assigned managed identity for storage, registry and Key
  Vault access (BT-SRC-004).
- Keep secrets in Key Vault, not in task settings or command lines.
- Create pools with API version `2024-07-01` or later. Earlier versions permit
  external remote desktop (RDP) or secure shell (SSH) access by default
  (BT-SRC-004).
- Run tasks without administrator rights unless a recorded need exists. Open no
  inbound path to nodes.
- Put work that must be isolated in separate pools. The pool is the security
  isolation boundary (BT-SRC-010).

#### Disk and data protection (BT-DEC-002)

- Managed disks are encrypted at rest by default (BT-SRC-012). Choose a VM size
  that supports encryption at host when you need temporary disk encryption.
- In a Batch service pool, do not explicitly disable encryption at host
  (BT-SRC-012).
- In a user subscription pool, Batch does not enable encryption at host
  automatically. Register `Microsoft.Compute/EncryptionAtHost` in the
  subscription that holds the pool resources. Set
  `securityProfile.encryptionAtHost` to `true`. Otherwise the pool can depend on
  ADE (BT-SRC-012).
- Microsoft also advises Trusted Launch, secure boot and a virtual trusted
  platform module (vTPM). These need compatible images and sizes (BT-SRC-004).
- Configure clients to use TLS 1.2 (BT-SRC-004).
- Customer-managed keys for Batch data are optional (BT-SRC-004). Use them only
  for a documented requirement, as GR-002 states.

#### Pool allocation mode (BT-DEC-005)

| | Batch service (default) | User subscription |
| --- | --- | --- |
| When to choose | Most cases (BT-SRC-005) | You need reserved VM instances, Azure Policy on scale sets, or subscription core quota (BT-SRC-004) |
| Where scale sets live | Batch-owned subscriptions, not directly visible to you (BT-SRC-004) | Your Batch account's subscription |
| Quota | Batch account core quotas (BT-SRC-015) | Subscription compute quotas (BT-SRC-015) |
| Extra setup | None listed | Register the Batch provider, assign Batch its role, and link a Key Vault in the same subscription and region (BT-SRC-014). For temporary disk encryption, also [enable encryption at host](#disk-and-data-protection-bt-dec-002) (BT-SRC-012) |
| Authentication | Entra ID or Shared Key | Entra ID (BT-SRC-014) |
| Policy and tags (GR-001 to GR-003) | Scale set policy cannot be used. Node resource tags are unlikely to be yours to set (unverified) | Scale set policy possible. Tag results unverified |

Landing zone, governance, identity, data, network and telemetry are external
dependencies with unagreed owners. The [account-only profile](../../patterns/compute/batch-standard.md) leaves these dependencies external.

## Security and Well-Architected assessment

A threat model and risk acceptance are missing. Residual risk and the
accountable approver are unverified.

| Threat or failure | Response |
| --- | --- |
| Untrusted task packages compromise nodes and data (BT-REQ-002) | Release and security owners validate provenance and least privilege. |
| Excess job submission exhausts capacity and budget (BT-REQ-004) | Platform owner tests quotas, alerts and access. |
| Node or data store failure loses results (BT-REQ-003) | Consumer and operations owners exercise checkpoint, retry and restore. |
| Zone or region failure (BT-REQ-003) | Operations owner applies BT-DEC-006. |

| Pillar | Response and gap |
| --- | --- |
| Reliability | BT-REQ-003: exercise node, task, data, zone and region failures. Recovery objectives are missing. |
| Security | BT-REQ-002: separate identities and data paths. Threat review and controls are missing. |
| Cost Optimization | BT-REQ-004: assess pool use and idle capacity. Pricing and demand are unverified. |
| Operational Excellence | BT-REQ-005: monitor job failures and image lifecycle. Candidate runbook exists. Rehearsal and ownership remain unagreed. |
| Performance Efficiency | BT-REQ-004: test concurrency, node capacity and data staging bottlenecks. Limits for your workload are unverified. |

### Failure and recovery behaviour

- A failed task is not retried by default: `maxTaskRetryCount` is 0. Batch can
  still rerun a task after a node failure (BT-SRC-009).
- Make every task safe to run twice. Checkpoint long work. Set
  `maxWallClockTime` to stop stuck work (BT-SRC-009).
- A task can live at most 180 days. Completed task data is kept for seven days
  by default, only while the node still exists (BT-SRC-015).
- Zone placement spreads nodes on a best-effort basis. Batch replaces lost
  nodes up to the target count, if quota and capacity allow (BT-SRC-009).
- Batch has no built-in failover between regions (BT-SRC-009). To recover,
  redeploy from code, restore data and resubmit unfinished work.
- The Batch service level agreement (SLA) covers operations against the Batch
  API, not your end-to-end workload (BT-SRC-009).

### Cost drivers

Batch itself has no extra charge. You pay for the resources it uses
(BT-SRC-003). You are billed for every node in a pool, in any state
(BT-SRC-010).

| Driver | Your choice | Owner |
| --- | --- | --- |
| Node hours | VM size, node count, autoscale or pool deletion | Platform and consumer |
| Dedicated or [Spot nodes](https://learn.microsoft.com/azure/batch/batch-spot-vms) | Spot costs less but has no SLA and can be taken back at any time (BT-SRC-017) | Consumer |
| Disks and images | Ephemeral OS disks avoid managed disk cost (BT-SRC-010). They do not work with Spot nodes (BT-SRC-017) | Platform |
| Storage and data transfer | Redundancy, retention and data volume | Data and consumer |
| Network | Private endpoints, outbound path, and load balancers where used. See [cost planning](https://learn.microsoft.com/azure/batch/plan-to-manage-costs) | Network and FinOps |
| Logs and metrics | What you collect and how long you keep it | Operations |

## Operating model, deployment and guardrails

| Stage | What happens |
| --- | --- |
| Onboarding | Consumer supplies packages, licence, data and throughput needs. Platform team checks pool support and quota, then grants access. |
| Operations | Operations monitors job failures, node states, spend and dependencies. Scale down or delete idle pools after results are copied off. |
| Change | Assess image and API compatibility. Drain or coordinate jobs, validate rollback and recover outputs separately. |
| Offboarding | Stop jobs, revoke access, then dispose of or keep packages and results under agreed authority. |

Runbooks, support, review dates and retention are unagreed. Plan these
maintenance tasks:

- Track image and VM size end-of-support dates and move pools before them
  (BT-SRC-010).
- Resize a pool to zero, or replace it, to get a newer node agent. It does not
  upgrade while the pool has nodes (BT-SRC-010).
- Collect node and task logs before you remove a problem node (BT-SRC-009).

[Profile](../../patterns/compute/batch-standard.md), [standard](../../standards/batch.md), [module](../../../infra/terraform/modules/compute/batch/README.md), [example](../../../infra/terraform/examples/batch/README.md) and [runbook](../../runbooks/batch-operations.md) exist.

The delivered profile creates only a BatchService allocation-mode account with public access disabled, Entra-only authentication and system identity.
Pool owners supply simplified node communication, private nodes, both private endpoints and workload egress.
Task identities, durable storage, pools, jobs and tasks remain outside the module.

[Named mock assertions](../../../infra/terraform/modules/compute/batch/tests/requirements.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

The reference landing zone does not compose pools or task execution. Agree protected state ownership before use.

| Guardrail and requirement | Checkov, OPA and tests, Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, BT-REQ-002 | Profile mocks inspect account public access, Entra authentication and tags. Live enforcement remains unverified. | Validate node, control and data flows, DNS and policy assignment. Policy and network owners. |
| GR-002, BT-REQ-002 | Profile mocks inspect account public access, Entra authentication and tags. Live enforcement remains unverified. | Verify encryption, transport and credentials. Security and policy owners. |
| GR-003, BT-REQ-004 | Profile mocks inspect account public access, Entra authentication and tags. Live enforcement remains unverified. | Verify taggable resources and cost attribution. Governance and policy owners. |

The [control inventory](../../../infra/policy-as-code/README.md) records no
Batch control. Its partial
[virtual network checks](../../../infra/policy-as-code/VNet.md) apply only to
the subnets they match. No live assignment or test is inferred.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/batch.md), [profile](../../patterns/compute/batch-standard.md) and [runbook](../../runbooks/batch-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | BT-STD-004, BT-STD-005 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | BT-STD-005 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | BT-STD-005, BT-STD-006 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | BT-STD-009 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | BT-STD-008, BT-STD-012 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | BT-STD-010, BT-STD-011 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | BT-STD-006, BT-STD-008 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | BT-STD-012 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | BT-STD-001, BT-STD-002, BT-STD-009 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and open items

| Gate | Who checks what |
| --- | --- |
| Design | Platform architect checks sources and contract. |
| Architecture | Architecture, security, engineering and operations review design, threats and exception. |
| Deployable | Engineering and operations verify implementation, controls, tests and runbooks. |

Verification of a deployment in a specific environment is separate. All
acceptance is missing.

| Open item | Action |
| --- | --- |
| BT-OPEN-001 | Architecture owner assesses the exception and consumer contract. |
| BT-OPEN-002 | Evidence owner independently checks the Microsoft Learn sources and the selected variants, including the gaps noted above. |
| BT-OPEN-003 | Security and policy owners assess threats and control coverage. |
| BT-OPEN-004 | Engineering and operations provide implementation, remaining diagrams, job recovery and test evidence. |

All are open. Review dates for these items are unverified. No cloud deployment,
workload test or approval is recorded.

## Additional sources

- BT-SRC-001: [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
  and the authoring request.
- BT-SRC-002: [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
  [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
  [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- BT-SRC-003: [Azure Batch overview](https://learn.microsoft.com/azure/batch/batch-technical-overview)
- BT-SRC-004: [Batch security best practices](https://learn.microsoft.com/en-us/azure/batch/security-best-practices)
- BT-SRC-005: [Batch accounts and storage accounts](https://learn.microsoft.com/azure/batch/accounts)
- BT-SRC-006: [Pools without public IP addresses](https://learn.microsoft.com/azure/batch/simplified-node-communication-pool-no-public-ip)
- BT-SRC-007: [Private endpoints for Batch](https://learn.microsoft.com/azure/batch/private-connectivity)
- BT-SRC-008: [Simplified node communication](https://learn.microsoft.com/azure/batch/simplified-compute-node-communication)
- BT-SRC-009: [Reliability in Azure Batch](https://learn.microsoft.com/azure/reliability/reliability-batch)
- BT-SRC-010: [Batch best practices](https://learn.microsoft.com/azure/batch/best-practices)
- BT-SRC-011: [Plan to manage Batch costs](https://learn.microsoft.com/azure/batch/plan-to-manage-costs)
- BT-SRC-012: [Pool disk encryption](https://learn.microsoft.com/azure/batch/disk-encryption)
- BT-SRC-013: [Migrate account certificates to Key Vault](https://learn.microsoft.com/azure/batch/batch-certificate-migration-guide)
- BT-SRC-014: [Create a Batch account](https://learn.microsoft.com/azure/batch/batch-account-create-portal)
- BT-SRC-015: [Batch quotas and limits](https://learn.microsoft.com/azure/batch/batch-quota-limit)
- BT-SRC-016: [Public network access](https://learn.microsoft.com/azure/batch/public-network-access)
- BT-SRC-017: [Spot VMs with Batch](https://learn.microsoft.com/azure/batch/batch-spot-vms)
