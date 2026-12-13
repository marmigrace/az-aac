---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Chaos Studio platform reference architecture

This is a draft design for running Azure Chaos Studio as a shared resilience
testing service. It is for platform teams that offer fault tests and workload
teams that run them. Nothing here is deployed or tested.

**Chaos Studio injects real faults. Some destroy data or leave state changed, and
cancel is not a rollback.** Check [what each template does](#scope-discovery-and-scenarios)
before you approve it.

Decide:

1. Which environments may be tested, and who approves.
2. The Workspace region, residency and scope for each application.
3. Who may run, watch, cancel and recover.

Then follow [run a first test](#run-a-first-test) in a non-production
environment.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.2, replaces outline 0.1 |
| Domain | Management, with identity, networking, security, governance and workload dependencies |
| Owner | Resilience testing platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Sources checked on that date during research for this document. No design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Statements
marked **Conflict** are places where sources disagree. Other cited statements
describe documented product behaviour, which has not been tested in Azure. Keys
such as [OV] are listed under [sources](#related-artefacts-and-sources).

## Problem

Teams often assume a workload will survive a failure that they have never
tried. Testing by hand is hard to repeat. Fault injection without limits can
damage more than intended. A shared capability needs scoped permissions, health
signals, a way to stop and a way to recover.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Repeatable resilience testing | CS-SRC-003 | Authoring request, not an approved requirements record |
| Workspaces is replacing Experiments (classic) | CS-SRC-001, [OV] | Product direction. No retirement date found |
| Controlled network paths | CS-SRC-004, GR-001 | Repository guardrail |
| Managed identity and protected data | CS-SRC-004, GR-002 | Repository guardrail |
| Cost metadata | CS-SRC-004, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- planned tests find weaknesses in recovery
- each run has a defined scope, identity and record
- teams practise recovery steps before they need them

## Scope

### Applicability

Chaos Studio is a managed service for chaos engineering and Azure resilience
testing [OV]. Both its models inject real faults into your resources [CMP].
Microsoft lists uses such as reproducing incidents, game days, business
continuity and disaster recovery testing, pipeline gates and compliance
evidence [OV].

It is a testing capability, not a resilience design. A successful run does not
by itself prove that the application was resilient or recovered.
**Microsoft recommends** testing your own solution, not Microsoft's platform
resilience features [REL].

Do not start without health signals, a recovery owner and authority to test.
The adopting organisation supplies environments, test windows, approvals, risk
acceptance, region and residency.

### Inclusions

Workspaces, Scenarios, identities and permissions, network needs for faults,
safety and recovery arrangements, reports and operating boundaries.

### Exclusions

Workload resilience design, load test design, monitoring design, recovery of a
specific application and production change approval. See the
[Azure Monitor](azure-monitor-platform.md) and
[Azure Backup](azure-backup-platform.md) platforms.

### Backlog

Not designed. Priority and dates are TBD, and none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component and deployment root | CS-OPEN-002 | Engineering role, TBD |
| Requirements register entry | CS-OPEN-003 | Architecture role, TBD |
| Threat model and custom roles | CS-REQ-002, CS-OPEN-004 | Security role, TBD |
| Test and recovery runbook | CS-REQ-003, CS-OPEN-005 | Operations role, TBD |
| Review of classic experiments | CS-REQ-006, CS-OPEN-006 | Platform role, TBD |

### Key terms

- **Workspace:** the Azure resource that holds your Scenarios and their runs
  [REL].
- **Scope:** the subscription, resource group or service group a Workspace may
  look in [PERM]. A service group is a set of resources for a workload, across
  resource groups and subscriptions [REL].
- **Discovery:** the Workspace listing the resources in its scope [WS].
- **Scenario:** a resilience test made of one or more actions [SCN].
- **Action:** one operation against a target, such as a shutdown or a failover
  [REL].
- **Service-direct action:** changes a resource through Azure management APIs.
  An **agent-based action** runs inside a virtual machine (VM) through the Chaos
  Studio agent [SCN].
- **Scenario configuration:** the saved parameters and resource filters for a
  run [CLI].
- **Validation:** a check that the Workspace identity has the roles a
  configuration needs on its targets [CLI].
- **Workspace identity:** the managed identity that performs the actions [PERM].

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request a Workspace scope and run agreed Scenarios by CLI, REST or SDK [LIM]. Eligible environments TBD. | Platform and workload owners. Agreement unverified. |
| Variants and prerequisites | Service-direct or agent-based Scenarios. Agent-based target VMs and scale sets need their own managed identity [SCN], [LIM]. DB Failover Under Load and DB Restart Under Load also need an Azure Load Testing resource and test in the Workspace scope [SCN], [ACT]. Consumers supply hypothesis, health signals, stop criteria and recovery steps. | Workload owners. Load testing owner TBD. Inputs unverified. |
| Service expectations | Support hours during runs, notice and escalation TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | Platform provides scoped Workspaces, identities and rules. Workload owners own hypothesis, impact and recovery. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for Chaos Studio. Requirements for a resource belong in its
[resource standard](../../standards/README.md) once one is written.

| Source ID | Source | Verification status |
| --- | --- | --- |
| CS-SRC-001 | Workspaces and Experiments (classic), [CMP] | Checked 2026-12-08 |
| CS-SRC-002 | Workspaces overview, [WS] | Checked 2026-12-08 |
| CS-SRC-003 | Request to author a Chaos Studio platform design | Not a versioned record. Business requirements unverified |
| CS-SRC-004 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| CS-SRC-005 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08. Not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| CS-REQ-001 | Offer scoped, repeatable fault tests (CS-SRC-001–003) | Scenario, scope and target region support confirmed | CS-D1, D5 | Validation run missing |
| CS-REQ-002 | Limit who can run tests and what they affect (CS-SRC-004, 005) | Denied start and out-of-scope tests pass | CS-D2 | Access tests missing |
| CS-REQ-003 | Stop and recover safely (CS-SRC-005) | Stop criteria, recovery time and restore checks TBD | CS-D3, D6 | Recovery exercise missing |
| CS-REQ-004 | Judge results from workload evidence (CS-SRC-003, 005) | Hypothesis and health thresholds per test | CS-D4 | Test records missing |
| CS-REQ-005 | Control cost and attribute it (CS-SRC-004) | Budget and GR-003 values TBD | CS-D5 | Cost evidence missing |
| CS-REQ-006 | Manage the model change and previews (CS-SRC-001, 005) | Classic use inventoried and preview use accepted | CS-D1 | Inventory missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08, owner TBD. Not rendered or visually reviewed, and the shapes are
generic. Legend:

- "Recommended" is proposed here, "Optional" depends on the Scenario and
  "External" is owned elsewhere.
- A solid arrow is initiation or action. A dotted arrow is a signal or
  reference.

Related: [decisions](#variants-and-key-decisions) and
[ADR (architecture decision record) catalogue](../../standards/decisions/README.md).

### Context and logical view

**Chaos Studio platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/chaos-studio-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: authorised operator or pipeline"]
  gate["Reviewed target inventory and action approval"]
  subgraph control["Trust boundary: fault injection control"]
    workspace["Recommended: Chaos Studio Workspace and Scenarios"]
    identity["Recommended: Workspace managed identity"]
  end
  subgraph targets["Trust boundary: workload under test (external)"]
    resources["External: target resources in scope"]
    agent["Optional: agent on target VM that has a managed identity"]
    loadtest["Optional: Azure Load Testing resource"]
  end
  health["External: workload health signals"]
  recovery["External: recovery owner and runbooks"]
  report["Recommended: restricted run report store"]

  operator -->|"reconcile targets and permissions"| gate
  gate -->|"authorise run only when scope matches"| workspace
  operator -->|"request cancellation"| workspace
  workspace -->|"uses"| identity
  identity -->|"service-direct actions"| resources
  identity -->|"starts load test"| loadtest
  loadtest -->|"load"| resources
  agent -->|"outbound TCP 443"| workspace
  resources -.->|"telemetry"| health
  operator -->|"download and file report"| report
  health -.->|"stop decision"| operator
  recovery -->|"restore without Workspace dependency"| resources
```

Text description: an authorised operator runs a Scenario in a Workspace. The
Workspace identity performs actions on resources in scope. Some Scenarios use an
agent on a VM, and two start an Azure Load Testing run. The operator checks the approved target inventory before running the Scenario,
then watches workload health and decides whether to cancel. A recovery owner restores state
using steps that do not depend on the Workspace.

### Deployment view

**Chaos Studio platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/chaos-studio-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline using AzAPI, protected state"]
  assign["Recommended: separate, constrained role assignment step"]
  subgraph wsregion["Supported Workspace region (adopter input)"]
    workspace["Recommended: Workspace per application and environment"]
    identity["Recommended: managed identity"]
  end
  subgraph targetregion["Target region, may differ"]
    subgraph scope["Scope: subscription, resource group or service group"]
      resources["External: target resources"]
      vm["Optional: VM with managed identity, chaos agent and outbound path"]
      loadtest["Optional: Azure Load Testing resource"]
    end
    monitor["External: monitoring"]
  end

  deploy -->|"deploys"| workspace
  assign -->|"assigns approved roles on targets"| identity
  workspace -.->|"scoped to"| scope
  identity -->|"acts on"| resources
  identity -->|"starts load test"| loadtest
  vm -->|"TCP 443"| workspace
  resources -.->|"telemetry"| monitor
```

Text description: the Workspace is created in one of a limited set of regions
and can target resources in any region. A pipeline deploys it. A separate,
constrained step gives its identity roles on the targets. Agent-based targets
need their own managed identity and an outbound path to the Workspace region's
endpoint. An Azure Load Testing resource, where used, sits in the scope.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| CS-D1 | CS-REQ-001, 006 | Use Workspaces for new tests. Some faults and features still need Experiments (classic). | Recommended. [CMP], [LIM] | TBD |
| CS-D2 | CS-REQ-002 | Give each application and environment a narrow scope and its own least-privileged identity, with custom roles built from validation output. Give operators a custom run role, not Contributor. More Workspaces and roles to manage. | Recommended. [LP], [REL], [PERM] | TBD |
| CS-D3 | CS-REQ-003 | Start outside production. Production tests need explicit approval, stop criteria, a recovery owner and a rehearsed cancel. Destructive actions need explicit approval in any environment, and SQL failover keeps `ForceAllowDataLoss` false. | Recommended, following [REL], [ACT] | TBD |
| CS-D4 | CS-REQ-004 | Judge results against workload health signals and per-action status, not run status alone. Needs monitoring before testing. | Recommended. [REP] | TBD |
| CS-D5 | CS-REQ-001, 005 | Choose the Workspace region from the supported list against residency and failure scope. Avoid the region under test. | Recommended. [REG], [REL] | TBD |
| CS-D6 | CS-REQ-003 | Keep recovery runbooks that work without the Workspace, and verify resource state after every run. Adds preparation effort. | Recommended, following [REL] | TBD |

No ADR records a Chaos Studio decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Experiments (classic) | CS-REQ-001, 006, CS-D1 | A fault or capability Workspaces lacks | No further feature development, only critical fixes [CMP]. |
| Service-direct Scenarios | CS-REQ-001 | Faults applied through Azure to the resource | Work with private networking and need no Private Link configuration [LIM]. |
| Agent-based Scenarios | CS-REQ-001 | CPU or memory pressure on a VM | Only those two Scenarios. Needs public outbound access and an agent [LIM]. |
| Manual exercise without Chaos Studio | CS-REQ-003–004 | No supported action, region or acceptable permission | Harder to repeat and needs its own safety review. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Resource models

Microsoft states that both models are generally available [CMP]:

- **Workspaces** discovers resources in a scope, runs Scenarios and produces a
  downloadable report for each run [WS], [REP].
- **Experiments (classic)** is the legacy model that Workspaces is replacing
  [OV]. No retirement date was found.

A Scenario may not test the same resources and faults as a classic experiment.
**Microsoft recommends** checking each replacement in pre-production [MIG].

### Scope, discovery and Scenarios

- A Workspace scope is a subscription, resource group or service group. You can
  change it later, and discovery is automatic [WS]. **Inference:** a wider
  scope can add targets, so review scope changes like access changes.
- Resource exclusions are set per Scenario [SCN]. Before each run, compare the
  discovered resource IDs and effective execution permissions with the exact
  approved target inventory. An exclusion list or a successful validation is
  not proof of that inventory. Stop if membership, permissions or intended
  actions differ from the approved record. Review new resources created after
  the last exercise. The `2026-08-01-preview` API
  replaces filters and exclusions with `resourceTargeting`, and the two cannot
  be combined [CLI].
- A Workspace can be set per application, environment, team or compliance
  boundary [WS]. No capacity settings are documented for users.
- A Scenario designer lets you build custom Scenarios [SCN].
- The Key Vault outage Scenario does not affect private endpoints [SCN].

Check this table before you approve a template. The types are explained under
[action types](#action-types). "Changes state" means you must check and may need
to restore the target.

| Template | Actions and type [SCN], [ACT] | Data loss or lasting change |
| --- | --- | --- |
| DNS Outage, Microsoft Entra ID Outage, Key Vault Public Endpoint Outage | Apply NSG (network security group) rule: Cancelable | Disrupts traffic. No data action listed |
| Compute Zone Down | VM and scale set shutdown: Cancelable | **Inference:** temporary disk data can be lost when a VM stops [DISK] |
| Compute Zone Down + PostgreSQL | Shutdowns and PostgreSQL failover: Cancelable | Changes state. Check `FailoverMode` and `RestoreOnStop`, as the template values are not stated |
| Compute Zone Down + SQL Database | Shutdowns and SQL geo-failover: Cancelable | Changes state. Check that `ForceAllowDataLoss` is false |
| Compute Zone Down + SQL Managed Instance | Shutdowns: Cancelable. Managed instance failover: Discrete | Failover is not undone |
| Zone Down | Scale set shutdown: Cancelable. Azure Cache for Redis primary reboot: Discrete. Optional runbook: Cancelable | Reboot is not undone. A runbook can do whatever its code and permissions allow |
| DB Failover Under Load | Load test start: Discrete. MySQL **forced** failover: Cancelable | The server is restored to its original state when the run ends [SCN] |
| DB Restart Under Load | Load test start and MySQL restart: Discrete | Restart is not undone |
| Cache Stampede | Azure Managed Redis Flush database, MySQL restart and App Service restart: all Discrete | **Destroys cached data** |
| Cache Stampede with Process Crash | Flush database, MySQL restart and App Service process kill: all Discrete. Windows App Service only | **Destroys cached data** |
| Event-Driven Messaging Disruption | Disable Service Bus queues and Event Hubs entities: Cancelable | Re-enabled automatically when the run ends |
| Dependency Blackout | NSG rule, queue and Event Hubs state: Cancelable | Reverted automatically when the run ends |
| VM Hibernate | Hibernate: Cancelable | **Temporary disk data is not persisted** [HIB]. VMs resume on completion or cancel |
| VM Maintenance Reboot | VM restart then redeploy: Discrete | **Redeploy loses temporary and ephemeral disk data** and updates dynamic IP addresses [RDP] |
| CPU Pressure, Physical Memory Pressure | Agent-based pressure: Continuous | No data action listed. The agent stays installed |

Automatic reversal depends on Chaos Studio being available (see
[zones and regional resilience](#zones-and-regional-resilience)). Templates can
change, and new ones appear automatically [SCN]. Inspect the actions and
parameters of the actual Scenario before approval. Do the same for any template
or custom Scenario not in this table.

**Inference:** temporary disk data can be lost when a VM stops [DISK]. This
applies to every template that shuts down VMs or scale sets: Zone Down and all
Compute Zone Down rows.

The Zone Down Redis step targets Azure Cache for Redis, which is retiring. Basic,
Standard and Premium tiers retire on 30 September 2028. Enterprise and
Enterprise Flash tiers retire on 31 March 2027 [RET].

### Action types

| Type | Behaviour [ACT] |
| --- | --- |
| Discrete | Performs an operation and does not undo it |
| Continuous | Stops at the end of its duration |
| Cancelable | Stops at the end of its duration or on cancel |

Record the type of every action in a test plan. A Discrete action needs its own
restore step. Some actions have a parameter, such as `RestoreOnStop`, that
controls what happens at stop [ACT]. A Cancelable failover is therefore not
necessarily restored. Check the parameters of each action.

**Some actions destroy data or capacity, or leave state changed** [ACT]:

- SQL failover has a `ForceAllowDataLoss` parameter: "`true` uses a forced
  failover, which can lose data"
- Delete instances removes random scale set instances
- Flush database is used by both cache stampede templates
- Azure Managed Redis Force unlink (Discrete) removes linked databases from a
  geo-replication group
- Storage Planned failover is Discrete, so it is not undone
- Change subscription state and Change topic state are Discrete and do not
  restore the original state
- VM Redeploy loses temporary and ephemeral disk data [RDP].

**Recommended:** require explicit approval for each of these actions. Keep
`ForceAllowDataLoss` false. Write the restore step for each Discrete action. Run
these actions only where the data and instances can be lost or rebuilt.

### Regions

- Workspaces can be created only in East US 2, West US 2, West Central US,
  North Europe, Sweden Central, UK South and Japan East. They can target any
  region [REG].
- **Recommended:** if no Workspace region meets your residency rules, check
  where Experiments (classic) can be created [REG]. The classic model gets no
  further feature development.
- Example: there is no Australian Workspace region (**Inference** from the
  list above). Experiments (classic) can be created in Australia East [REG].
- The service does not store customer data outside the region where the
  instance is deployed [REG].

### Limitations and previews

- No customer-managed keys, PowerShell, scheduled runs, dynamic targeting or
  full classic fault library in Workspaces [LIM].
- Agent-based Scenarios do not support Arm VM sizes [LIM].
- Pod faults in Azure Kubernetes Service (AKS) need the AKS extension, which is
  in public preview [LIM].
- "Fix Permissions" might fail for service group scopes (known issue) [LIM].
- Custom Scenario samples, the action catalogue call and least-privilege role
  guidance use preview API versions [SCN], [ACT], [LP]. Treat these as preview
  dependencies in automation.
- The command reference marks the `az chaos scenario` command group, including
  `run start`, `run show` and `run cancel`, as Preview [CANCEL].
- The overview describes a `startchaos` AI plugin (CLI skill and Model Context
  Protocol server) [OV]. **Recommended:** do not enable it without the same
  approval and access controls as any other way of starting a run.
- Quotas documented for Chaos Studio apply to Experiments (classic) only. Do
  not apply them to Workspaces [CQ]. No numeric Workspace quota was found.

### Identity and access

Two layers apply: permission on the Workspace, and the identity's roles on the
targets [PERM]. Azure role-based access control (RBAC) governs both.

**Recommended:** treat permission to start a run as equal to holding the Workspace
identity's roles. The person who starts a run does not need those roles on the
targets (**Inference** from the two layers).

| Who | Needs |
| --- | --- |
| Viewer | Reader on the Workspace [PERM] |
| Operator who starts runs | Contributor, or a custom role with `Microsoft.Chaos/workspaces/scenarios/run/action` [PERM] |
| Watcher and backup who cancel | `Microsoft.Chaos/workspaces/scenarios/runs/cancel/action` and `Microsoft.Chaos/workspaces/scenarios/runs/read` [OPS] |
| Person who creates or changes the Workspace | Contributor or Owner [PERM] |
| Person who assigns the identity's roles | Owner or User Access Administrator on the targets [PERM], or an equivalent custom role [CLI] |

**Conflict:** [PERM] names the run permission above. The provider operations
list does not show it, and shows
`Microsoft.Chaos/workspaces/scenarios/configurations/execute/action` [OPS]. Test
which permission allows a start before you rely on a custom role.

**Recommended:**

- Give operators a custom run role through an eligible assignment in Privileged
  Identity Management (PIM). Do not use Contributor, which can also change the
  Workspace [PERM].
- Give the named watcher and a backup person the cancel permission. Test cancel
  with that role before you enable each environment.
- Use one identity per application and environment. Do not share an identity
  across them.
- Keep role assignment out of routine deployment. If automation must assign
  roles, limit it with conditions to the approved roles and the Workspace
  identity [DEL].

Other documented behaviour:

- The Workspace can use a system-assigned identity, a user-assigned identity or
  both. Microsoft suggests user-assigned where several Workspaces share role
  assignments, or the identity must outlive the Workspace [PERM].
- Discovery needs the identity to have Reader on the scope [TS].
- Examples are Virtual Machine Contributor for VM actions, Network Contributor
  for network security group injection and Contributor for SQL, PostgreSQL and
  MySQL failover [PERM].
- **Conflict:** the action list gives the narrower SQL DB Contributor and SQL
  Managed Instance Contributor for SQL actions [ACT]. Use the validation output
  for the actual Scenario.
- The load test actions list Load Test Contributor as the recommended role
  [ACT].
- **Microsoft recommends** only the roles and scope needed [REL].
- **Inference:** a Scenario can start Automation runbooks (this needs
  Automation Operator [ACT]), so what the runbook can do adds to the affected
  scope. See the [Automation platform](azure-automation-platform.md).

**Validation and least privilege.** Validation checks a Scenario configuration
against the resources in scope [LP]. It reports the roles and permissions the
Workspace identity is missing on each target [PERM], [LP].

- Whoever prepares the configuration runs
  `az chaos scenario config validate` [CLI]. The provider permission is
  `Microsoft.Chaos/workspaces/scenarios/configurations/validate/action` [OPS].
- Build custom roles from the `requiredPermissions` it returns [LP]. Rerun it
  after you change the Scenario, its configuration or the resources in scope
  [LP].
- "Fix Permissions" assigns built-in roles, which are broader than needed [LP].
  **Recommended:** do not use it, or `fix-permissions`, on shared or production
  scopes. Review and remove any roles it has already added.

### Network requirements

- Service-direct Scenarios need no Private Link configuration and work with
  targets that use private networking [LIM].
- Agent-based targets need public outbound access. VMs restricted to private
  networking are not supported [LIM].
- Agent-based target VMs and scale sets need a managed identity of their own,
  separate from the Workspace identity [SCN], [LIM].
- Agent traffic to Chaos Studio uses HTTPS (TCP 443), to
  `as.<region>.chaos-prod.azure.com` for the Workspace region. The agent also
  needs link-local HTTP access to the instance metadata address
  `169.254.169.254`. Do not limit that to port 443. A `ChaosStudio` service tag
  exists. Explicit proxy support is not provided [TS].
- New virtual networks created with API versions released after 31 March 2026,
  or in the portal, default to private subnets, so those need an explicit
  outbound method [DOA]. The troubleshooting page states this more broadly
  [TS].
- Record agent outbound access as an egress flow under
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md).

### Safety, cancellation and recovery

- **Cancellation is not a rollback.** It might leave changes in place, or fail
  to stop an operation that has already been dispatched [REL].
- No automatic health-based stop was found. **Recommended:** name a person to
  watch health signals and cancel, and a backup. Write the stop criteria before
  the run.
- **Microsoft recommends** non-production first, and confirming operators have
  the permissions and procedures to cancel before starting [REL].
- Verify resource state after each run. A retry or resume does not guarantee an
  action happens exactly once [REL]. Maintain a recovery owner, separate
  credentials and a runbook reachable without the Workspace or its region.
  Record restoration parameters and expected final state for every Action.
  Rehearse recovery when the control service is unavailable. Do not rely on
  cancellation or a second Workspace to restore the affected workload.
- **Inference:** the load test start action is Discrete [ACT], so confirm the
  load test has stopped after a run or cancel.

### Zones and regional resilience

- In supported regions the service is automatically zone redundant at no extra
  cost. This needs a region with both Workspaces and availability zones [REL].
- It is a single-region service with no automatic cross-region recovery [REL].
- **If the Chaos Studio region fails during a run, injected faults could remain
  in place.** AKS extension faults are the exception and expire on their own
  [REL].
- A second Workspace cannot take over or cancel another's run. A system-assigned
  identity changes when redeployed [REL].
- Microsoft does not notify you of zone loss. Use Service Health alerts [REL].

### Monitoring, results and reports

- Run status is Succeeded, Failed or Canceled. Action status is Succeeded,
  Skipped or Failed [REP].
- **Skipped actions do not affect the run status**, so a run can look
  successful and test nothing [REP]. Check each action.
- Service-direct operations appear in the target resource's activity log [TS].
  Agent-based actions run inside the VM, so you may also need host logs
  (**Inference**).
- Reports contain resource names and identifiers. **Review them before sharing
  outside the organisation** [REP].
- No Workspace diagnostic settings, metrics or run alert page was found. This is
  unverified, not shown to be absent.
- Azure keeps activity log entries for 90 days, then deletes them [AL].
  Requests rejected at authentication or authorisation create no entry [AL], so
  the log will not show a denied start.

**Recommended:** send the activity log for the Workspace and target
subscriptions to your monitoring platform. Set the retention you need. Alert on
run start, Workspace or scope change (`Microsoft.Chaos/workspaces/write`) and
role assignment change. Which entries Chaos Studio writes for a run start or
cancel is unverified. Confirm them in a test before you rely on an alert.

### Cost

The Chaos Studio price was not found on the pages read, and the price list was
not checked. **Inference:** cost also comes from test environments, Azure Load
Testing (used by DB Failover Under Load and DB Restart Under Load), any added
outbound service and monitoring.

### Agent clean-up and classic offboarding

- **Conflict:** the Scenarios and reliability pages say the agent extension
  stays installed after a run [SCN], [REL]. The migration page says agent-based
  Scenarios install and remove it automatically [MIG]. Assume it remains, and
  verify and remove it at offboarding.
- **Any experiment data stored in Chaos Studio is deleted when the experiment
  is deleted** [REG].
- **Classic run results are also removed automatically after 120 days** [CQ].
- **Recommended:** export required history on a schedule shorter than 120 days,
  and again before you delete an experiment.
- To retire classic use, delete experiments, remove role assignments, disable
  targets and uninstall the agent [MIG]. Disable only targets, and remove only
  agents, that no other experiment needs. Check for shared user-assigned
  identities [MIG].

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Workspace and Scenarios | Define and run tests, CS-REQ-001 | `az chaos`, REST, SDKs, Bicep, ARM (Azure Resource Manager) templates, AzAPI [LIM] | Platform owner. Workspace-only component, no Scenario creation or execution |
| Managed identity and roles | Bound effect, CS-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and security owners. Unverified |
| Health signals | Stop and judge, CS-REQ-003–004 | Workload monitoring | Workload owner. Unverified |
| Recovery runbooks | Restore state, CS-REQ-003 | Independent of the Workspace | Workload and operations owners. None exists |
| Report store | Evidence, CS-REQ-004 | Downloaded reports, restricted access | Platform owner. Unverified |
| Azure Load Testing, two Scenarios only | Drive load, CS-REQ-001 | Load testing resource and test in scope. Load Test Contributor for the identity [SCN], [ACT] | Owner TBD. No component |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Test subscriptions, Workspace region, state | Enterprise supplies scope. Platform creates Workspaces | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification |
| Identity | Run and cancel permission, identity roles, PIM | Identity team assigns. Workload owner approves reach | Untested |
| Networking | Agent outbound path | Network owner supplies. Workload owner justifies | Untested |
| Governance | Allowed environments, change windows, preview use | Governance and risk owners decide | None agreed |
| Monitoring | Health signals, activity log, Service Health, incident routing | Workload and operations owners | [Central monitoring](../../patterns/management/central-monitoring.md) maps no chaos signals |

## Security and threat model

Assets are:

- the target workload and its data
- the Workspace and its Scenario definitions
- the Workspace identity and its role assignments
- the deployment and role assignment pipeline identities
- reports

Trust boundaries are operator to Workspace and Workspace identity to targets. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| CS-T1: a run affects more than intended | CS-REQ-002 | CS-D2. Review discovered resources, exclusions and roles. Platform and security owners | Scope review per run missing | Shared dependencies may be hit. Acceptance TBD |
| CS-T2: unauthorised use disrupts a service | CS-REQ-002, GR-002 | Custom run role with eligible assignment. Alert on activity. Security owner | Denied start test missing | Broad Contributor holders can run. Acceptance TBD |
| CS-T3: faults remain after cancel or region failure | CS-REQ-003 | CS-D5, D6. Recovery owner | Recovery exercise missing | Acceptance TBD |
| CS-T4: a run is reported as success but tested nothing | CS-REQ-004 | CS-D4. Check action status and signals. Workload owner | Result review missing | Acceptance TBD |
| CS-T5: report discloses resource details | CS-REQ-002 | Restrict and review before sharing. Platform owner | Access review missing | Acceptance TBD |
| CS-T6: agent and outbound path widen exposure | CS-REQ-002, GR-001 | Restrict egress to need and remove unused agents. Network and host owners | Egress and agent checks missing | Acceptance TBD |
| CS-T7: a destructive action loses data or instances | CS-REQ-003 | CS-D3. Explicit approval and `ForceAllowDataLoss` false. Workload owner | Action parameter review missing | Approved actions can still destroy data. Acceptance TBD |
| CS-T8: a pipeline identity that can assign roles is misused | CS-REQ-002 | Separate role assignment from deployment and constrain it [DEL]. Identity and security owners | Role condition test missing | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Results](#monitoring-results-and-reports) | CS-REQ-004 | Workload signals are the consumer's |
| [Workspace preparation pattern](../../patterns/management/chaos-standard.md), guidance | Workspace, identity, safety and reports | CS-REQ-001–006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Chaos Studio
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | CS-REQ-003–004, CS-D4, D6 | Test stated failure modes, then restore and verify | Testing itself can cause outage. Targets missing |
| Security | CS-REQ-002, CS-D2 | Narrow scope, custom roles, protected reports | Preview API use for some guidance |
| Cost Optimization | CS-REQ-005, CS-D5 | Time-boxed environments. Remove unused resources | Prices unchecked |
| Operational Excellence | CS-REQ-003, 006, CS-D1, D3 | Windows, approvals, follow-up actions | Workspace component and operating procedure exist. Scenario execution and recovery remain unperformed |
| Performance Efficiency | CS-REQ-004, CS-D4 | Observe latency and capacity during faults | No baseline measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check region, Scenario and action support, and target VM identities. Create Workspace and roles | Supply hypothesis, health signals, stop criteria and tested recovery | [Procedure](../../runbooks/chaos-studio-operations.md) exists. Rehearse a tabletop stop and recovery before [the first test](#run-a-first-test) |
| Operations | Review scope before each run. Confirm cancel works | Watch health, decide stop, verify state, record actions | Windows and approvals TBD |
| Change and transition | Review Scenario, API and scope changes. Move classic experiments | Retest replacements in pre-production | No inventory |
| Exceptions and deprecation | Record production and preview use with expiry | Accept risk through the accountable authority | None approved |
| Offboarding | First download required reports and export classic experiment history. Then remove Workspaces, role assignments, identities and installed agents that nothing else uses | Restore state left by actions. Keep reports as required | A downloaded report cannot restore run history [REL]. **Inference:** deleting a Workspace removes its history |

**Recommended** for every run:

1. Before the start, tell the incident service and the owners of affected and
   dependent services. Give the window, scope and watcher.
2. At the start, record the run identifier and scope, and mark the window in
   monitoring.
3. Do not blanket-suppress alerts. A real fault during the window must still
   reach a responder.
4. If a real incident starts, cancel the run, hand over to incident response and
   verify resource state.
5. At the end, tell the same people the result and any state still changed.

### Run a first test

**Recommended** first test: Compute Zone Down against a disposable non-production
VM and scale set, both in the chosen zone, in a resource group that holds nothing
else. It is service-direct and Cancelable, with no data action listed. Temporary
disk data can still be lost. This procedure has not been run.

**Inference:** you need both for the Workspace to offer the template. It has a VM
action and a scale set action. For Scenarios with actions across resource types,
all required types must be in the scope [SCN].

Before you start, get approval from the authority your organisation names
(CS-OPEN-001). Have health signals, stop criteria, restore steps, a watcher and a
backup. Announce the window. Install the `chaos` CLI extension and register the
`Microsoft.Chaos` provider [CLI].

1. A person with Contributor on the Workspace resource group creates the
   Workspace [CLI]:

   ```azurecli
   az chaos workspace create \
     --name <workspace-name> \
     --resource-group <resource-group> \
     --location <region> \
     --scopes "/subscriptions/<subscription-id>/resourceGroups/<target-resource-group>" \
     --system-assigned ""
   ```

2. The role assigner gives the identity Reader on the scope [TS]. Then refresh
   with `az chaos workspace refresh-recommendation` and list resources with
   `az chaos discovered-resource list` [CLI]. Expected: only the disposable
   targets appear. Stop if anything else does.
3. Create a Scenario configuration with a short duration and one zone, using
   `az chaos scenario config create` [CLI]. Expected: the configuration is saved.
4. Run `az chaos scenario config validate` [CLI]. The role assigner grants
   custom roles from the output [LP]. Rerun until it passes. Role assignments
   can take a few minutes to apply [CLI].
5. The operator starts the run with `az chaos scenario run start --no-wait`
   [CANCEL]. The command still waits for pre-flight validation. Expected: it
   returns a run ID. The operator gives the run ID to the watcher.
6. Once an action is running, the watcher cancels with their own role:

   ```azurecli
   az chaos scenario run cancel \
     --workspace-name <workspace-name> \
     --resource-group <resource-group> \
     --scenario-name <scenario-name> \
     --run-id <run-id>
   ```

7. Check with `az chaos scenario run show` [CLI]. Expected: the run is Canceled.
   Then confirm every target is running and healthy. The run status alone does
   not prove this [REL].
8. Download the report, check each action status and record findings [REP].

Commands without all their arguments are in [CLI].

## Deployment and guardrails

The [module](../../../infra/terraform/modules/management/chaos-studio/README.md) and [example](../../../infra/terraform/examples/chaos-studio/README.md) register one Workspace through an incremental ARM template.
They create and run no Scenario. Confirm the deployment group is empty of shared and production resources.
Retain nested resources when removing the deployment record, then reconcile ownership and cleanup separately.
Apply the [standard](../../standards/chaos-studio.md) through the [pattern](../../patterns/management/chaos-standard.md) for CS-REQ-001–006.
Mock plans inspect declared settings. Discovery, API acceptance, identity grants and fault recovery remain unperformed. Azure Verified Modules lists no Chaos Studio module in
its
[Terraform resource module index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn, checked 2026-12-08 by a
summarised search of the whole index). The AzureRM provider has no native
resources for Workspaces or Scenarios. Use AzAPI [LIM].

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| CS-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for this design | Agent egress record and checks. Network and policy owners |
| CS-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for this design | Identity and report protection. No customer-managed keys [LIM]. Security owner |
| CS-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for Chaos Studio resources | Tag support, values and controls. Governance owner |

Where an obligation requires customer-managed keys, record it as a blocker or
exception before using Workspaces.

## Current guardrail applicability

CS-REQ-002 and CS-D2 inherit CHAOS-STD-001–004 for paths, identity scope, run approval and reports. CS-REQ-003 and CS-D3/D5 inherit CHAOS-STD-005–006 for abort criteria and recovery rehearsal. Workspace creation does not prove scenario safety.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace CS-REQ-001–006 through the [chaos-studio standard](../../standards/chaos-studio.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify Workspace, operator and cancellation identities. CS-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate run, cancel and role-assignment authority with narrow target scope. CS-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect reports, state and any agent credentials. CS-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Record run starts, action status, cancellation and recovery signals. CS-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Preserve reports and rehearse target recovery independently of cancellation. CS-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review supported actions, agents and region compatibility. CS-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve discovery, report and target-data locations. CS-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review exact scenario, discovered scope, loss parameters and stop criteria. CS-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Recheck group membership, identity grants and stale test evidence. CS-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Allowed environments, access model, threat model and recovery | Architecture, security, risk and operations. Open |
| Deployable | Component, roles, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised run, cancel and recovery tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm environments, approvals, Workspace region and residency.
- [ ] Recheck Scenario, action, region and preview status.
- [ ] Inspect each Scenario's actions and parameters.
- [ ] Test denied start and review effective identity roles.
- [ ] Test cancel with the watcher's and backup's role.
- [ ] Confirm agent targets have a managed identity and both network paths.
- [ ] Approve each destructive or non-restoring action and confirm
      `ForceAllowDataLoss` is false.
- [ ] Rehearse cancel, restore and recovery without the Workspace.
- [ ] Confirm which activity log entries and alerts a run produces.
- [ ] Check every action status against health signals.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| CS-OPEN-001 | CS-REQ-003, CS-D3 | Environments that may be tested, approvals and targets not agreed | Workload and risk owners | Open |
| CS-OPEN-002 | CS-D1–D6 | Workspace-only template component exists. Dedicated policy coverage and live proof remain open | Engineering owner | Open |
| CS-OPEN-003 | CS-REQ-001–006 | Workspace profile is registered. Accountable owners and deployment-specific records remain open | Architecture and repository owners | Open |
| CS-OPEN-004 | CS-T1–T8 | No threat model, risk acceptance or custom roles. Run permission name conflicts between sources | Security owner | Open |
| CS-OPEN-005 | CS-REQ-003–004 | Workspace procedure exists. Fault and recovery exercises remain unperformed | Operations owner | Open |
| CS-OPEN-006 | CS-REQ-006 | Classic use not inventoried. Recent changes not fully checked | Platform and evidence-verifier roles | Open |

SLA, prices, Azure security baseline, AKS extension pages, Workspace quotas and
diagnostic settings were not checked or not found.

## Related artefacts and sources

- Reference architectures: [Azure Monitor](azure-monitor-platform.md),
  [Azure Automation](azure-automation-platform.md),
  [Azure Backup](azure-backup-platform.md).
- Patterns: [central monitoring](../../patterns/management/central-monitoring.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and selection guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- [OV] — [Chaos Studio overview](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)
- [CMP] — [Workspaces and Experiments (classic)](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-vs-experiments)
- [WS] — [Workspaces overview](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-overview)
- [LIM] — [Workspaces limitations](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-limitations)
- [PERM] — [Workspace permissions](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspace-permissions)
- [LP] — [Least-privilege roles](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-least-privilege-roles)
- [SCN] — [Scenarios](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-scenarios)
- [ACT] — [Supported resources and actions](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-workspaces-supported-resources)
- [REG] — [Region availability](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-region-availability)
- [REP] — [Scenario reports](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-scenario-reports)
- [TS] — [Troubleshoot Workspaces Scenarios](https://learn.microsoft.com/en-us/azure/chaos-studio/troubleshoot-workspaces-scenarios)
- [MIG] — [Migrate from classic](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-migrate-from-classic)
- [CQ] — [Service limits](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-service-limits)
- [REL] — [Reliability in Chaos Studio](https://learn.microsoft.com/en-us/azure/reliability/reliability-chaos-studio)
- [DOA] — [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
- [CLI] — [Manage Workspaces with the Azure CLI](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-manage-cli)
- [CANCEL] — [`az chaos scenario run` command reference](https://learn.microsoft.com/en-us/cli/azure/chaos/scenario/run)
- [OPS] — [Azure permissions for Microsoft.Chaos](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/devops#microsoftchaos)
- [DEL] — [Delegate role assignment with conditions](https://learn.microsoft.com/en-us/azure/role-based-access-control/delegate-role-assignments-overview)
- [AL] — [Activity log in Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log)
- [RET] — [Azure Cache for Redis retirement FAQ](https://learn.microsoft.com/en-us/azure/azure-cache-for-redis/retirement-faq)
- [RDP] — [Redeploy a VM to a new node](https://learn.microsoft.com/en-us/troubleshoot/azure/virtual-machines/linux/redeploy-to-new-node-linux)
- [DISK] — [Managed disks overview, temporary disk](https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview#temporary-disk)
- [HIB] — [Hibernation for Azure virtual machines](https://learn.microsoft.com/en-us/azure/virtual-machines/hibernate-resume)
