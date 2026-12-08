---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Chaos Studio platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Management; identity, networking, security, governance and workload dependencies |
| Owner | Resilience testing platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Teams often assume a workload will survive a failure that they have never
tried. Testing by hand is hard to repeat, and fault injection without limits
can damage more than intended. A shared capability needs scoped permissions,
health signals, a way to stop and a way to recover.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Repeatable resilience testing | CS-SRC-003 | Authoring request; not an approved requirements record |
| Workspaces is replacing Experiments (classic) | CS-SRC-001, [OV] | Product direction; no retirement date found |
| Controlled network paths | CS-SRC-004, GR-001 | Repository guardrail |
| Managed identity and protected data | CS-SRC-004, GR-002 | Repository guardrail |
| Cost metadata | CS-SRC-004, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- weaknesses in recovery are found in planned tests;
- each run has a defined scope, identity and record;
- recovery steps are exercised before they are needed.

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
Environments, test windows, approvals, risk acceptance, region and residency
are adopter inputs.

### Inclusions

Workspaces, Scenarios, identities and permissions, network needs for faults,
safety and recovery arrangements, reports and operating boundaries.

### Exclusions

Workload resilience design, load test design, monitoring design, recovery of a
specific application and production change approval. See the
[Azure Monitor](azure-monitor-platform.md) and
[Azure Backup](azure-backup-platform.md) platforms.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component and deployment root | CS-OPEN-002 | Engineering role, TBD |
| Requirements register entry | CS-OPEN-003 | Architecture role, TBD |
| Threat model and custom roles | CS-REQ-002, CS-OPEN-004 | Security role, TBD |
| Test and recovery runbook | CS-REQ-003, CS-OPEN-005 | Operations role, TBD |
| Review of classic experiments | CS-REQ-006, CS-OPEN-006 | Platform role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request a Workspace scope and run agreed Scenarios by CLI, REST or SDK [LIM]. Eligible environments TBD. | Platform and workload owners; agreement unverified. |
| Variants and prerequisites | Service-direct or agent-based Scenarios. Agent-based target VMs and scale sets need their own managed identity [SCN], [LIM]. Consumers supply hypothesis, health signals, stop criteria and recovery steps. | Workload owners; inputs unverified. |
| Service expectations | Support hours during runs, notice and escalation TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform provides scoped Workspaces, identities and rules. Workload owners own hypothesis, impact and recovery. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for Chaos Studio; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| CS-SRC-001 | Workspaces and Experiments (classic), [CMP] | Checked 2026-12-08 |
| CS-SRC-002 | Workspaces overview, [WS] | Checked 2026-12-08 |
| CS-SRC-003 | Request to author a Chaos Studio platform design | Not a versioned record; business requirements unverified |
| CS-SRC-004 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| CS-SRC-005 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| CS-REQ-001 | Offer scoped, repeatable fault tests (CS-SRC-001–003) | Scenario, scope and target region support confirmed | CS-D1, D5 | Validation run missing |
| CS-REQ-002 | Limit who can run tests and what they affect (CS-SRC-004, 005) | Denied start and out-of-scope tests pass | CS-D2 | Access tests missing |
| CS-REQ-003 | Stop and recover safely (CS-SRC-005) | Stop criteria, recovery time and restore checks TBD | CS-D3, D6 | Recovery exercise missing |
| CS-REQ-004 | Judge results from workload evidence (CS-SRC-003, 005) | Hypothesis and health thresholds per test | CS-D4 | Test records missing |
| CS-REQ-005 | Control cost and attribute it (CS-SRC-004) | Budget and GR-003 values TBD | CS-D5 | Cost evidence missing |
| CS-REQ-006 | Manage the model change and previews (CS-SRC-001, 005) | Classic use inventoried; preview use accepted | CS-D1 | Inventory missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on the Scenario,
"External" is owned elsewhere; a solid arrow is initiation or action and a
dotted arrow is a signal or reference. Related:
[decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Chaos Studio platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/chaos-studio-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: authorised operator or pipeline"]
  subgraph control["Trust boundary: fault injection control"]
    workspace["Recommended: Chaos Studio Workspace and Scenarios"]
    identity["Recommended: Workspace managed identity"]
  end
  subgraph targets["Trust boundary: workload under test (external)"]
    resources["External: target resources in scope"]
    agent["Optional: agent on target VM that has a managed identity"]
  end
  health["External: workload health signals"]
  recovery["External: recovery owner and runbooks"]
  report["Recommended: restricted run report store"]

  operator -->|"validate, run, cancel"| workspace
  workspace -->|"uses"| identity
  identity -->|"service-direct actions"| resources
  agent -->|"outbound TCP 443"| workspace
  resources -.->|"telemetry"| health
  operator -->|"download and file report"| report
  health -.->|"stop decision"| operator
  recovery -->|"restore state"| resources
```

Text description: an authorised operator runs a Scenario in a Workspace. The
Workspace identity performs actions on resources in scope; some Scenarios use
an agent on a VM. The operator watches workload health and decides whether to
cancel. A recovery owner restores state using steps that do not depend on the
Workspace.

### Deployment view

**Chaos Studio platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/chaos-studio-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline using AzAPI, protected state"]
  subgraph wsregion["Supported Workspace region (adopter input)"]
    workspace["Recommended: Workspace per application and environment"]
    identity["Recommended: managed identity"]
  end
  subgraph targetregion["Target region, may differ"]
    subgraph scope["Scope: subscription, resource group or service group"]
      resources["External: target resources"]
      vm["Optional: VM with managed identity, chaos agent and outbound path"]
    end
    monitor["External: monitoring"]
  end

  deploy -->|"deploys"| workspace
  deploy -->|"assigns roles on scope"| identity
  workspace -.->|"scoped to"| scope
  identity -->|"acts on"| resources
  vm -->|"TCP 443"| workspace
  resources -.->|"telemetry"| monitor
```

Text description: the Workspace is created in one of a limited set of regions
and can target resources in any region. Its identity receives roles on the
target scope. Agent-based targets need their own managed identity and an
outbound path to the Workspace region's endpoint.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| CS-D1 | CS-REQ-001, 006 | Use Workspaces for new tests. Some faults and features still need Experiments (classic). | Recommended; [CMP], [LIM] | TBD |
| CS-D2 | CS-REQ-002 | Give each application and environment a narrow scope and a least-privileged identity, with custom roles built from validation output. More Workspaces and roles to manage. | Recommended; [LP], [REL] | TBD |
| CS-D3 | CS-REQ-003 | Start outside production. Production tests need explicit approval, stop criteria, a recovery owner and a rehearsed cancel. Destructive actions need explicit approval in any environment, and SQL failover keeps `ForceAllowDataLoss` false. | Recommended, following [REL], [ACT] | TBD |
| CS-D4 | CS-REQ-004 | Judge results against workload health signals and per-action status, not run status alone. Needs monitoring before testing. | Recommended; [REP] | TBD |
| CS-D5 | CS-REQ-001, 005 | Choose the Workspace region from the supported list against residency and failure scope. Avoid the region under test. | Recommended; [REG], [REL] | TBD |
| CS-D6 | CS-REQ-003 | Keep recovery runbooks that work without the Workspace, and verify resource state after every run. Adds preparation effort. | Recommended, following [REL] | TBD |

No ADR records a Chaos Studio decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Experiments (classic) | CS-REQ-001, 006, CS-D1 | A fault or capability Workspaces lacks | No further feature development, only critical fixes [CMP]. |
| Service-direct Scenarios | CS-REQ-001 | Faults applied through Azure to the resource | Work with private networking and need no Private Link configuration [LIM]. |
| Agent-based Scenarios | CS-REQ-001 | CPU or memory pressure on a VM | Only those two Scenarios; needs public outbound and an agent [LIM]. |
| Manual exercise without Chaos Studio | CS-REQ-003–004 | No supported action, region or acceptable permission | Harder to repeat; needs its own safety review. |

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

- A Workspace scope is a subscription, resource group or service group. It can
  be changed later, and discovery is automatic [WS]. **Inference:** a wider
  scope change can add targets, so review scope changes like access changes.
- Resource exclusions are set per Scenario [SCN].
- Templates include DNS outage, Entra ID outage, compute zone down (with
  PostgreSQL, SQL Database and SQL Managed Instance variants), zone down, Key
  Vault public endpoint outage, database failover or restart under load, two
  cache stampede templates, event-driven messaging disruption, dependency
  blackout, VM hibernate, VM maintenance reboot, and CPU and memory pressure.
  There is also a designer for custom Scenarios [SCN].
- The Key Vault outage Scenario does not affect private endpoints [SCN].
- A Workspace can be set per application, environment, team or compliance
  boundary [WS]. No capacity settings are documented for users.

### Action types

| Type | Behaviour [ACT] |
| --- | --- |
| Discrete | Performs an operation and does not undo it |
| Continuous | Stops at the end of its duration |
| Cancelable | Stops at the end of its duration or on cancel |

Record the type of every action in a test plan. A Discrete action needs its own
restore step. Some actions have a parameter, such as `RestoreOnStop`, that
controls what happens at stop [ACT]. A Cancelable failover is therefore not
necessarily restored; check the parameters of each action.

**Some actions destroy data or capacity, or leave state changed** [ACT]:

- SQL failover has a `ForceAllowDataLoss` parameter: "`true` uses a forced
  failover, which can lose data";
- Delete instances removes random scale set instances;
- Flush database is used by both cache stampede templates;
- SQL Force unlink (Discrete) removes linked databases from a geo-replication
  group;
- Storage Planned failover is Discrete, so it is not undone;
- Change subscription state and Change topic state are Discrete and do not
  restore the original state.

**Recommended:** require explicit approval for each of these actions, keep
`ForceAllowDataLoss` false, write the restore step for each Discrete action, and
run these only where the data and instances can be lost or rebuilt.

### Regions

- Workspaces can be created only in East US 2, West US 2, West Central US,
  North Europe, Sweden Central, UK South and Japan East. They can target any
  region [REG].
- **Inference:** there is no Australian Workspace region. This matters where
  the adopting organisation requires residency.
- Experiments (classic) can be created in Australia East [REG]. Consider this
  where residency matters, noting that the classic model gets no further feature
  development.
- The service does not store customer data outside the region where the
  instance is deployed [REG].

### Limitations and previews

- No customer-managed keys, PowerShell, scheduled runs, dynamic targeting or
  full classic fault library in Workspaces [LIM].
- Agent-based Scenarios do not support Arm VM sizes [LIM].
- AKS pod faults need the AKS extension, which is in public preview [LIM].
- "Fix Permissions" might fail for service group scopes (known issue) [LIM].
- Custom Scenario samples, the action catalogue call and least-privilege role
  guidance use preview API versions [SCN], [ACT], [LP]. Treat these as preview
  dependencies in automation.
- The overview describes a `startchaos` AI plugin (CLI skill and MCP server)
  [OV]. **Recommended:** do not enable it without the same approval and access
  controls as any other way of starting a run.
- Quotas documented for Chaos Studio apply to Experiments (classic) only; do
  not apply them to Workspaces [CQ]. No numeric Workspace quota was found.

### Identity and access

Two layers apply: permission on the Workspace, and the identity's roles on the
targets [PERM].

- The Workspace can use a system-assigned identity, a user-assigned identity or
  both. User-assigned suits shared roles or an identity that outlives the
  Workspace [PERM].
- Starting a run needs Contributor, or a custom role with
  `Microsoft.Chaos/workspaces/scenarios/run/action`. Viewing needs Reader.
  Assigning the identity's roles needs Owner or User Access Administrator on
  the target scope [PERM].
- Discovery needs the identity to have Reader on the scope [TS].
- Examples are Virtual Machine Contributor for VM actions, Network Contributor
  for network security group injection and Contributor for SQL, PostgreSQL and
  MySQL failover [PERM].
- **Conflict:** the action list gives the narrower SQL DB Contributor and SQL
  Managed Instance Contributor for SQL actions [ACT]. Use the validation output
  for the actual Scenario.
- The built-in roles added by the automatic permission fix are broader than
  needed. Build custom roles from validation output [LP].
- **Microsoft recommends** only the roles and scope needed [REL].
- **Inference:** a Scenario can start Automation runbooks (this needs
  Automation Operator [ACT]), so what the runbook can do adds to the affected
  scope. See the [Automation platform](azure-automation-platform.md).

### Network requirements

- Service-direct Scenarios need no Private Link configuration and work with
  targets that use private networking [LIM].
- Agent-based targets need public outbound access; VMs restricted to private
  networking are not supported [LIM].
- Agent-based target VMs and scale sets need a managed identity of their own,
  separate from the Workspace identity [SCN], [LIM].
- Agent traffic to Chaos Studio uses HTTPS (TCP 443), to
  `as.<region>.chaos-prod.azure.com` for the Workspace region. The agent also
  needs link-local HTTP access to the instance metadata address
  `169.254.169.254`; do not limit that to port 443. A `ChaosStudio` service tag
  exists. Explicit proxy support is not provided [TS].
- New virtual networks created with API versions released after 31 March 2026,
  or in the portal, default to private subnets, so those need an explicit
  outbound method [DOA]. The troubleshooting page states this more broadly
  [TS].
- Agent outbound access is an egress flow to record under
  [GR-001](../../guardrails/GR-001-network-isolation.md).

### Safety, cancellation and recovery

- **Cancellation is not a rollback.** It might leave changes in place, or fail
  to stop an operation that has already been dispatched [REL].
- No automatic health-based stop was found. **Recommended:** name a person to
  watch health signals and cancel, and write the stop criteria before the run.
- **Microsoft recommends** non-production first, and confirming operators can
  cancel before starting [REL].
- Verify resource state after each run. A retry or resume does not guarantee an
  action happens exactly once [REL].

### Zones and regional resilience

- In supported regions the service is automatically zone redundant at no extra
  cost. This needs a region with both Workspaces and availability zones [REL].
- It is a single-region service with no automatic cross-region recovery [REL].
- **If the Chaos Studio region fails during a run, injected faults could remain
  in place.** AKS extension faults are the exception and expire on their own
  [REL].
- A second Workspace cannot take over or cancel another's run. A system-assigned
  identity changes when redeployed [REL].
- Microsoft does not notify you of zone loss; use Service Health alerts [REL].

### Monitoring, results and reports

- Run status is Succeeded, Failed or Canceled. Action status is Succeeded,
  Skipped or Failed [REP].
- **Skipped actions do not affect the run status**, so a run can look
  successful and test nothing [REP]. Check each action.
- Service-direct operations appear in the target resource's activity log [TS].
- Reports contain resource names and identifiers; **review them before sharing
  outside the organisation** [REP].
- No Workspace diagnostic settings, metrics or run alert page was found. This is
  unverified, not shown to be absent.

### Cost

The Chaos Studio price was not found on the pages read, and the price list was
not checked. **Inference:** cost also comes from test environments, load testing
used by two Scenarios, any added outbound service and monitoring.

### Agent clean-up and classic offboarding

- **Conflict:** the Scenarios and reliability pages say the agent extension
  stays installed after a run [SCN], [REL]. The migration page says agent-based
  Scenarios install and remove it automatically [MIG]. Assume it remains, and
  verify and remove it at offboarding.
- **Any experiment data stored in Chaos Studio is deleted when the experiment
  is deleted** [REG]. **Recommended:** export required history first.
- To retire classic use, delete experiments, remove role assignments, disable
  targets and uninstall the agent [MIG]. Disable only targets, and remove only
  agents, that no other experiment needs, and check for shared user-assigned
  identities [MIG].

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Workspace and Scenarios | Define and run tests; CS-REQ-001 | `az chaos`, REST, SDKs, Bicep, ARM, AzAPI [LIM] | Platform owner; no component |
| Managed identity and roles | Bound effect; CS-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and security owners; unverified |
| Health signals | Stop and judge; CS-REQ-003–004 | Workload monitoring | Workload owner; unverified |
| Recovery runbooks | Restore state; CS-REQ-003 | Independent of the Workspace | Workload and operations owners; none exists |
| Report store | Evidence; CS-REQ-004 | Downloaded reports, restricted access | Platform owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Test subscriptions, Workspace region, state | Enterprise supplies scope; platform creates Workspaces | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Run permission, identity roles, PIM | Identity team assigns; workload owner approves reach | Untested |
| Networking | Agent outbound path | Network owner supplies; workload owner justifies | Untested |
| Governance | Allowed environments, change windows, preview use | Governance and risk owners decide | None agreed |
| Monitoring | Health signals, Service Health, incident routing | Workload and operations owners | [Central monitoring](../../patterns/management/central-monitoring.md) maps no chaos signals |

## Security and threat model

Assets are the target workload and its data, the Workspace, its identity and
role assignments, Scenario definitions and reports. Trust boundaries are
operator to Workspace and Workspace identity to targets. No formal threat model
or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| CS-T1: a run affects more than intended | CS-REQ-002 | CS-D2; review discovered resources, exclusions and roles; platform and security owners | Scope review per run missing | Shared dependencies may be hit; acceptance TBD |
| CS-T2: unauthorised use disrupts a service | CS-REQ-002, GR-002 | Limit run permission; review activity; security owner | Denied start test missing | Broad Contributor holders can run; acceptance TBD |
| CS-T3: faults remain after cancel or region failure | CS-REQ-003 | CS-D5, D6; recovery owner | Recovery exercise missing | Acceptance TBD |
| CS-T4: a run is reported as success but tested nothing | CS-REQ-004 | CS-D4; check action status and signals; workload owner | Result review missing | Acceptance TBD |
| CS-T5: report discloses resource details | CS-REQ-002 | Restrict and review before sharing; platform owner | Access review missing | Acceptance TBD |
| CS-T6: agent and outbound path widen exposure | CS-REQ-002, GR-001 | Restrict egress to need and remove unused agents; network and host owners | Egress and agent checks missing | Acceptance TBD |
| CS-T7: a destructive action loses data or instances | CS-REQ-003 | CS-D3; explicit approval and `ForceAllowDataLoss` false; workload owner | Action parameter review missing | Approved actions can still destroy data; acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Results](#monitoring-results-and-reports) | CS-REQ-004 | Workload signals are the consumer's |
| No Chaos Studio pattern exists | Workspace, identity, safety and reports | CS-REQ-001–006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Chaos Studio
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | CS-REQ-003–004, CS-D4, D6 | Test stated failure modes; restore and verify | Testing itself can cause outage; targets missing |
| Security | CS-REQ-002, CS-D2 | Narrow scope, custom roles, protected reports | Preview API use for some guidance |
| Cost Optimization | CS-REQ-005, CS-D5 | Time-boxed environments; remove unused resources | Prices unchecked |
| Operational Excellence | CS-REQ-003, 006, CS-D1, D3 | Windows, approvals, follow-up actions | No runbook or component |
| Performance Efficiency | CS-REQ-004, CS-D4 | Observe latency and capacity during faults | No baseline measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check region, Scenario and action support, and target VM identities; create Workspace and roles | Supply hypothesis, health signals, stop criteria and tested recovery | No runbook |
| Operations | Review scope before each run; confirm cancel works | Watch health, decide stop, verify state, record actions | Windows and approvals TBD |
| Change and transition | Review Scenario, API and scope changes; move classic experiments | Retest replacements in pre-production | No inventory |
| Exceptions and deprecation | Record production and preview use with expiry | Accept risk through the accountable authority | None approved |
| Offboarding | First download required reports and export classic experiment history. Then remove Workspaces, role assignments, identities and installed agents that nothing else uses | Restore state left by actions; keep reports as required | A downloaded report cannot restore run history [REL]. **Inference:** deleting a Workspace removes its history |

## Deployment and guardrails

This repository has no Chaos Studio module, pattern, deployment root or
Terragrunt unit. Azure Verified Modules lists no Chaos Studio module in its
[Terraform resource module index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn; checked 2026-12-08, by a
summarised search of the whole index). The AzureRM provider has no native
resources for Workspaces or Scenarios; use AzAPI [LIM].

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| CS-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for this design | Agent egress record and checks; network and policy owners |
| CS-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for this design | Identity and report protection; no customer-managed keys [LIM]; security owner |
| CS-REQ-005, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for Chaos Studio resources | Tag support, values and controls; governance owner |

Where an obligation requires customer-managed keys, record it as a blocker or
exception before using Workspaces.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Allowed environments, access model, threat model and recovery | Architecture, security, risk and operations; open |
| Deployable | Component, roles, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised run, cancel and recovery tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm environments, approvals, Workspace region and residency.
- [ ] Recheck Scenario, action, region and preview status.
- [ ] Test denied start and review effective identity roles.
- [ ] Confirm agent targets have a managed identity and both network paths.
- [ ] Approve each destructive or non-restoring action and confirm
      `ForceAllowDataLoss` is false.
- [ ] Rehearse cancel, restore and recovery without the Workspace.
- [ ] Check every action status against health signals.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| CS-OPEN-001 | CS-REQ-003, CS-D3 | Environments that may be tested, approvals and targets not agreed | Workload and risk owners | Open |
| CS-OPEN-002 | CS-D1–D6 | No deployment component or policy coverage | Engineering owner | Open |
| CS-OPEN-003 | CS-REQ-001–006 | Owners and register entry missing | Architecture and repository owners | Open |
| CS-OPEN-004 | CS-T1–T7 | No threat model, risk acceptance or custom roles | Security owner | Open |
| CS-OPEN-005 | CS-REQ-003–004 | No test or recovery runbook | Operations owner | Open |
| CS-OPEN-006 | CS-REQ-006 | Classic use not inventoried; recent changes not fully checked | Platform and evidence-verifier roles | Open |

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
