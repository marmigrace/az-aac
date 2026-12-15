---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure portal dashboards platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.3 |
| Domain | Management, with identity, governance and networking dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | 2026-12-08. Sources 001 to 011 checked in a separate evidence pass. Sources 012 to 014 added and read on the same date while fixing review findings. No design review recorded |

This design covers Azure portal dashboards: pages of tiles that show Azure
resources, metrics, notes and links. Read it if you run or build shared
operational views.

1. Check [Applicability](#applicability) to confirm a portal dashboard is the
   right tool.
2. Decide the audiences, owners, resource groups and access groups.
3. Follow [First shared dashboard](#first-shared-dashboard).

**Warning:** redeploying a dashboard from source control loses portal edits. No
backup statement was found for portal dashboards, so keep each shared
definition in source control.

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. **Inference**
marks a reading of the sources that no source states. Other cited statements
describe documented behaviour, which has not been tested in Azure. Keys such as
`PD-SRC-001` are listed under [Related artefacts and sources](#related-artefacts-and-sources).

## Problem

Operations teams need a common view of Azure resources and a quick way to start
day-to-day tasks [PD-SRC-001]. Views that each person builds alone are not
shared, reviewed or owned.

A dashboard is a view. It is not an alerting service, a data store or evidence
that anyone is watching. Alerts and telemetry belong to the
[Azure Monitor platform](azure-monitor-platform.md).

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Shared operational view with controlled access | PD-SRC-001, PD-SRC-002 | Recommended. Audiences unverified |
| No sensitive content in shared tiles | PD-SRC-004, PD-SRC-005, GR-002 | Repository guardrail for secrets |
| No public or anonymous path to an optional Markdown storage account | GR-001, [Blob Storage standard](../../standards/blob-storage.md) | Repository guardrail. Portal read through a private endpoint unverified |
| Cost metadata on published dashboards | GR-003 | Repository guardrail. Tag behaviour untested |

## Benefits

Expected, not measured:

- one owned view per audience and task
- access to the view granted to groups through Azure role-based access control
  (RBAC)
- dashboards that can be reviewed and redeployed from source control.

## Scope

### Applicability

Use portal dashboards where operators need resource tiles, metrics, Markdown
notes and links to portal tasks in one place. A dashboard can combine Azure
Monitor data with data from other Azure services [PD-SRC-008].

Assess another tool first where:

- only Azure Monitor data is needed. **Microsoft recommends** that dashboards
  with Grafana "should be your first choice" in that case [PD-SRC-009]
- richer analysis is needed. A workbook provides richer functionality
  [PD-SRC-008]
- business reporting on long-term measures is needed. Microsoft describes Power
  BI as useful for this [PD-SRC-008]
- Grafana alerts, scheduled reports or external data sources are needed.
  Microsoft points to Azure Managed Grafana [PD-SRC-009].

The adopting organisation supplies the audiences, required views, regions and
operating split.

### Inclusions

Private and published dashboards, access, tile content standards,
dashboards-as-code, network access to the portal and lifecycle.

### Exclusions

- Alert rules, telemetry collection and retention (Azure Monitor platform).
- Workbooks, Grafana and Power BI design.
- The meaning of workload measures (consumer teams).

### Backlog

Not designed. Priority and dates are TBD, and none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Dashboard component, deployment root and controls | PD-OPEN-002 | Engineering, TBD |
| Comparison of dashboards with Grafana, workbooks and portal dashboards | PD-OPEN-003 | Architecture, TBD |
| Agree targets, owners and acceptance for the portal dashboards standard | PD-OPEN-001 | Architecture, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Operators view published dashboards in the Azure portal. Authors submit dashboard JSON for review. | Platform and consumer owners. Agreement unverified. |
| Variants and prerequisites | Private or published dashboard. Consumers need access to the dashboard and, separately, to the data behind tiles. | Platform, identity and consumer owners. |
| Service expectations | Support hours, change turnaround and review frequency TBD. No zone, failover or service level statement was found (see [recovery](#recovery-scale-and-monitoring)). | Platform owner. No commitment. |
| Ownership and boundaries | The platform team maintains shared dashboards and editor access. Consumers own workload content and decide what to act on. | Hand-offs unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations.
Provisioning requirements are recorded in the
[portal dashboards resource standard](../../standards/portal-dashboards.md).

| Source ID | Source | Verification status |
| --- | --- | --- |
| PD-SRC-000 | Request to author a portal dashboards platform design | Not a versioned record. Business requirements unverified |
| PD-SRC-001 to 014 | Microsoft Learn pages listed at the end | Checked 2026-12-08. Not tested in Azure |
| GR | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| PD-REQ-001 | Provide owned, shared operational views (PD-SRC-000, 001) | Each published dashboard has an owner and review date | PD-D1, PD-D5 | Inventory missing |
| PD-REQ-002 | Limit who can view and change dashboards (PD-SRC-002) | Groups and editor list TBD | PD-D2 | Allowed and denied tests missing |
| PD-REQ-003 | Keep secrets and sensitive notes out of shared tiles (GR-002, PD-SRC-005) | No inline sensitive content. No SAS token or anonymous access for linked files | PD-D4 | Content review and policy result missing |
| PD-REQ-004 | Recreate dashboards after loss or error (PD-SRC-004) | Redeployment from source control demonstrated, with saved links and reader access still working | PD-D3 | Redeployment test missing |
| PD-REQ-005 | Do not depend on a dashboard to detect failure (PD-SRC-000, 011) | Each critical condition has an alert rule | PD-D6 | Alert test missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.3,
2026-12-08, owner TBD. They have not been rendered or visually reviewed and use
generic shapes. Dotted arrows are management or deployment flows.

### Context and logical view

**Portal dashboards platform, context and logical view.** Status: recommended,
not deployed.
[Source](../../diagrams/portal-dashboards-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: operator"]
  author["External: dashboard author"]
  identity["External: identity and role assignments"]
  review["Recommended: source control and review"]
  subgraph azure["Trust boundary: Azure control and data access"]
    portal["External: Azure portal"]
    dashboard["Recommended: published dashboard resource"]
    data["External: monitored resources, metrics and workspaces"]
    markdown["Optional: Markdown file in blob storage"]
    alerts["External: Azure Monitor alert rules"]
  end

  operator -->|"sign in"| identity
  operator -->|"HTTPS"| portal
  author -.->|"submit change"| review
  review -.->|"deploy"| dashboard
  portal -->|"read definition, access check 1"| dashboard
  portal -->|"query tile data, access check 2"| data
  portal -->|"read file if permitted"| markdown
  alerts -->|"evaluate, independent of dashboard"| data
```

Text description: an operator signs in and opens the portal. Access to the
dashboard resource and access to each tile's data are separate checks. An
author submits changes to source control, and a reviewed change is deployed to
the dashboard. An optional Markdown file is read from blob storage. Alert rules
evaluate monitored data without using the dashboard.

### Deployment view

**Portal dashboards platform, deployment view.** Status: recommended, not
deployed.
[Source](../../diagrams/portal-dashboards-platform-deployment.mmd).

```mermaid
flowchart TB
  repo["Recommended: dashboard JSON in source control"]
  pipeline["Recommended: reviewed deployment, tooling TBD"]
  subgraph sub["Subscription (adopter input)"]
    subgraph rg["Dashboard resource group (adopter input)"]
      dash["Recommended: Microsoft.Portal/dashboards, location holds JSON only"]
    end
    storage["Optional: storage account for Markdown"]
    policy["Optional: built-in inline Markdown policy"]
  end

  repo -.->|"review and release"| pipeline
  pipeline -.->|"deploy"| dash
  dash -.->|"tile links to file"| storage
  policy -.->|"audit or deny"| dash
```

Text description: dashboard definitions are reviewed in source control and
deployed as resources into a chosen resource group. Optional Markdown sits in a
storage account. A policy assignment, if made, audits or denies inline
Markdown. Deployment state placement is not designed (PD-OPEN-002). The view
does not show network controls for the storage account (see
[Content and Markdown](#content-and-markdown)).

## Variants and key decisions

No decision is accepted. The [ADR catalogue](../../standards/decisions/README.md) has no
dashboard record.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| PD-D1 | PD-REQ-001 | Publish team dashboards to an agreed resource group with a named owner. Use one resource group for each access audience. Private copies are quicker. That they drift and are lost with their user is unverified. | Recommended. PD-SRC-001, 002 | TBD |
| PD-D2 | PD-REQ-002 | Grant view and edit access to Microsoft Entra groups, with few editors. Assign at the resource group, or on each dashboard where audiences share a group. Ad hoc changes are slower. | Recommended. PD-SRC-002 | TBD |
| PD-D3 | PD-REQ-004 | Keep shared dashboards as reviewed code and treat portal edits as temporary. Review adds effort. | Recommended. PD-SRC-004 | TBD |
| PD-D4 | PD-REQ-003 | Keep secrets, identifiers and sensitive notes out of Markdown tiles. A Markdown file in blob storage is an option for notes that need their own access control, only under the [conditions below](#content-and-markdown). Consider the built-in inline Markdown policy, starting with Audit. | Recommended. PD-SRC-005, 006 | TBD |
| PD-D5 | PD-REQ-001 | For views of Azure Monitor data only, assess dashboards with Grafana first, in line with Microsoft's recommendation. Use portal dashboards for mixed resource tiles, notes and task links. | Recommended. PD-SRC-009. Status conflict noted below | TBD |
| PD-D6 | PD-REQ-005 | Create alert rules for critical conditions, separately from any chart. | Recommended. PD-SRC-011 | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| Private dashboard | PD-REQ-001, PD-D1 | Personal or trial views | Up to 100 per user. Not shared. |
| Dashboards with Grafana | PD-D5 | Azure Monitor data only | Private networking is not supported [PD-SRC-009]. |
| Azure Managed Grafana | PD-D5 | Grafana alerts, reports or external data | Per-user pricing plus compute costs for the Standard SKU [PD-SRC-009]. New workspaces cannot use the deprecated Essential tier. Existing Essential workspaces are scheduled for complete deprecation by 31 March 2027, so plan their migration [PD-SRC-013]. |
| Azure Monitor workbooks | PD-D5 | Richer analysis | Separate design, not assessed here. |
| Power BI | PD-D5 | Business-centric long-term reporting | Separate design, not assessed here. |

**Source conflict.** The sources disagree about dashboards with Grafana:

- One page labels "Dashboards with Grafana (Preview)" with Azure Monitor and
  Azure Managed Prometheus as data sources [PD-SRC-008].
- Another shows no preview label and also lists Azure Data Explorer and Azure
  Resource Graph, although its own comparison table omits Data Explorer
  [PD-SRC-009].
- The how-to page shows no preview label. It lists Azure Monitor, Azure Data
  Explorer and Prometheus, and documents export as an Azure Resource Manager
  (ARM) template. One resource type in that template,
  `dashboardDefinitions`, was introduced in API version `2025-09-01-preview`
  [PD-SRC-012].

A missing preview label is not a statement of general availability. Confirm the
status and data sources before selecting it.

No exception is approved.

## Platform design

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Published dashboard | Shared view. PD-REQ-001, 002 | `Microsoft.Portal/dashboards` | Platform. PD-SRC-003 |
| Tiles | Content. PD-REQ-001, 003 | Tile gallery, pinned resource content, metrics chart, Markdown and video | Consumer content owners. PD-SRC-001, 003 |
| Markdown file | Separately protected notes. PD-REQ-003 | Blob storage | Content owner. PD-SRC-005 |
| Definition and deployment | Repeatable change. PD-REQ-004 | Exported JSON, ARM template, Azure CLI or PowerShell | Engineering. PD-SRC-003, 004 |

### Capabilities and limits

- No SKU or tier was found in the pages read. This is an absence, not a
  documented statement.
- Dashboards are private when created. Each user can create up to 100 private
  dashboards [PD-SRC-001].
- A published dashboard is an Azure resource and does not count towards the
  private limit [PD-SRC-001].
- Log query tiles support `areachart`, `columnchart`, `piechart` (shown as a
  donut), `scatterchart` and `timechart` [PD-SRC-010].
- Log tiles can be pinned from several resources only if they are of the same
  resource type. Changing query scope while a tile is in edit mode is not
  supported [PD-SRC-010].
- A single metrics chart can query up to 30 days of data. You can pan the chart
  to view the full retention. The 30-day limit does not apply to log-based
  metrics. Most Azure metrics are stored for 93 days [PD-SRC-011].
- Unchecked: dashboard JSON size, tiles per dashboard, shared dashboards per
  subscription, log tile refresh interval and row limits, and regional
  availability.

### Identity and access

Documented behaviour [PD-SRC-002]:

- Permissions are inherited from higher scopes. Subscription Owners and
  Contributors can list, view, create, modify or delete dashboards.
- Subscription Readers can list and view dashboards, but not modify or delete
  them.
- A custom role with `Microsoft.Portal/Dashboards/Read` can list and view
  dashboards, but not modify or delete them.
- A custom role with `Microsoft.Portal/Dashboards/Write` can list, view,
  create, modify and delete dashboards.
- Assignments can be made to Microsoft Entra groups or users, per dashboard or
  resource group.
- Readers can make private copies and local edits but cannot publish those
  changes back.
- Individual tiles can enforce their own access requirements, so a person may
  open a dashboard and not see some tiles.
- Publishing uses a resource group named `dashboards` by default.

**Recommended** assignments, at the scope chosen in PD-D2:

| Who | Role |
| --- | --- |
| Viewers | Reader, or a custom role with `Microsoft.Portal/Dashboards/Read` |
| Editors | A custom role with `Microsoft.Portal/Dashboards/Read` and `Microsoft.Portal/Dashboards/Write`, or Contributor |

Contributor at resource group scope also covers other resources in that group,
so keep only dashboards there. The custom roles have not been tested in Azure.

Viewers also need the appropriate permissions on the resources behind each tile
[PD-SRC-002]. The portal dashboard pages read do not name the data roles. Each
resource or data owner chooses them (PD-OPEN-001).

Review inherited subscription access. It is often wider than the intended
editor list. Dashboard and tile-data permissions are separate. Do not grant
workspace-wide Reader or Log Analytics Reader merely to make a tile visible.
Test a dashboard-only reader, an authorised data reader and an unauthorised
user. Distinguish access errors, no data and valid data. A blank tile is not a
healthy signal. Apply the [workspace access design](log-analytics-workspace-platform.md#identity-and-data-access)
to sensitive logs and review both dashboard JSON and tile queries.

### Content and Markdown

- The portal removes `<script>`, inline JavaScript, `<iframe>` and `<style>`
  from Markdown tiles [PD-SRC-005].
- **Microsoft recommends**, for added security, storing Markdown in an
  encrypted blob, optionally with customer-managed keys. Only users with
  permission to the file can see its content [PD-SRC-005].
- A URL-hosted file may need a cross-origin resource sharing (CORS) rule that
  allows `https://portal.azure.com/` [PD-SRC-005].
- The built-in policy "Shared dashboards should not have markdown tiles with
  inline content" supports Audit, Deny and Disabled (version 1.1.0). It also
  restricts users to the `2020-09-01-preview` or later shared dashboards REST
  API [PD-SRC-006].

How the portal authenticates to the blob is unverified. Encryption at rest and
CORS do not control who can read the file. **Recommended** conditions for a
storage account that holds Markdown:

- Meet the [Blob Storage standard](../../standards/blob-storage.md) and
  [GR-001](../../standards/all-resources/GR-001-network-isolation.md).
- Allow no anonymous access and no Shared Key. Authorise with Microsoft Entra
  ID.
- Never put a shared access signature (SAS) token in the tile URL. It would be
  stored in the dashboard JSON and source control.
- Turn off public network access and use a private endpoint with private DNS.
  Whether the portal can read the file this way is unverified. If it cannot,
  record an approved GR-001 exception before enabling public access.
- Limit any CORS rule to the portal origin.

Until a test shows that each user's own Entra access works within these
conditions, do not rely on this option to protect sensitive notes. Keep those
notes off the dashboard.

[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) allows
customer-managed keys only where a documented regulatory, contractual or risk
requirement calls for them and the service supports the design. Document key
ownership, access, rotation, recovery and availability before adopting them.

### Dashboards as code

- Microsoft calls this the most practical way to generate the dashboard JSON:
  create an initial dashboard in the portal, then export the JSON and use it as
  a template [PD-SRC-004].
- Deploy with an ARM template, `az portal dashboard create` or
  `New-AzPortalDashboard` [PD-SRC-004].
- Samples use preview API versions only (`2022-12-01-preview` for export and
  `2020-09-01-preview` for the template) [PD-SRC-003, PD-SRC-004].
- A `hidden-title` tag sets a renamable display name. Exported JSON omits `id`,
  and importing a file assigns a new one [PD-SRC-003].
- A programmatic deployment can use any valid resource name [PD-SRC-003].

**Recommended:**

- Fix the resource name in the template. **Inference:** the same name,
  subscription and resource group keep the same resource ID, so saved links
  still work. A new ID would break them.
- Keep role assignments with the definition. Apply per-dashboard assignments
  again after recreating a dashboard.
- Remove real resource identifiers from any published example, and
  parameterise them for each environment.

### Network access

- **Microsoft recommends** that proxies and firewalls allow the portal URLs.
  The public cloud list includes `*.portal.azure.com` and
  `management.azure.com`. Public cloud service tags are
  `AzureActiveDirectory`, `AzureResourceManager`, `AzureFrontDoor.Frontend` and
  `AzureFrontDoor.FirstParty` [PD-SRC-007]. Use the full current list, not this
  extract.

### Recovery, scale and monitoring

- Dashboards have no runtime component. `location` is where the JSON is stored
  [PD-SRC-003].
- No availability zone, regional failover, service level or backup statement
  was found for portal dashboards. This design claims none. Zone redundancy
  described for dashboards with Grafana does not apply to portal dashboards.
- **Inference:** keeping dashboard JSON in source control is the practical
  recovery path.
- No scaling controls were found beyond the limits above.
- Alert rules are separate. Metrics criteria can be used to create one
  [PD-SRC-011].
- **Inference, unchecked:** because a dashboard is an Azure Resource Manager
  resource, writes and deletes should appear in the activity log.
  Dashboard-specific diagnostics were not checked.

### Cost

No Microsoft Learn statement was found that portal dashboards are free or
charged. **Inference:** cost comes from the telemetry and queries behind tiles.
The "no cost" statement for dashboards with Grafana does not apply to portal
dashboards.

### Enterprise integration

| Integration area | Interface and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription and resource groups for dashboards | Enterprise owner provides scopes | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification |
| Identity | Groups and role assignments | Identity owner manages group lifecycle | See [platform identity and access](../security/platform-identity-access.md). Untested |
| Networking | Portal URLs through proxies and firewalls | Network owner maintains the allow list | Untested |
| Governance | Tags and optional policy assignment | Governance owner agrees effect and exceptions | No assignment evidence |
| Monitoring | Alert rules and incident routing | Monitoring owner operates alerts | See [Azure Monitor platform](azure-monitor-platform.md) |

## Security and threat model

Assets are dashboard definitions, tile notes and the resource information they
reveal. No threat model exists, so this table is preliminary.

| Threat or risk ID | Requirement and control IDs | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| PD-T1: a tile or note discloses information to a wider audience | PD-REQ-002, 003. PD-D2, PD-D4. GR-001, GR-002 | Group access, no sensitive inline notes, no anonymous or SAS file links. Security owner | Test with a least-privileged reader. Missing | Inherited access may be broad. Not accepted |
| PD-T2: a stale or partly hidden view is read as healthy, including a metrics chart that shows at most 30 days at once (panning reaches the rest of retention) | PD-REQ-005. PD-D6 | Independent alerts and named review owner. Operations | Check alerts fire without the dashboard. Missing | Readers may still rely on the view. Not accepted |
| PD-T3: unreviewed edit or deletion of a shared dashboard | PD-REQ-002, 004. PD-D2, PD-D3 | Few editors, source-controlled definition. Platform | Redeployment test. Missing | Portal edits lost on redeployment. Not accepted |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Gap |
| --- | --- | --- | --- |
| [Dashboard operating pattern](../../patterns/management/dashboards-standard.md), guidance | None | PD-REQ-001 to 005 | Operating pattern and procedure exist. No Terraform dashboard component or live persona test |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. No Well-Architected service guide
was listed for portal dashboards on 2026-12-08.

| Pillar | Requirement and decision IDs | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | PD-REQ-004, 005. PD-D3, PD-D6 | No resilience statement for the service | PD-SRC-003 |
| Security | PD-REQ-002, 003. PD-D2, PD-D4 | Policy not assigned. Reader tests missing | PD-SRC-002, 005 |
| Cost Optimization | PD-REQ-001. PD-D5 | Charging unverified. Query cost not measured | PD-SRC-009 |
| Operational Excellence | PD-REQ-001, 004. PD-D1, PD-D3 | Preview API versions in samples | PD-SRC-004 |
| Performance Efficiency | PD-REQ-001. PD-D1 | Keep each dashboard to one audience and task (recommendation). Load time not measured | PD-SRC-010, 011 |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Agree views, resource group, groups and owner | Supply audience, content and data access needs | Follow the steps below. No tested runbook |
| Operations | Review access, owners and broken tiles. Clone, edit and delete as needed | Confirm content still matches the workload | Review cycle TBD |
| Change and transition | Release through review. Test with a reader account | Approve workload content | Rollback is redeploying earlier JSON. Untested |
| Exceptions and deprecation | Record inline Markdown or access exceptions with expiry | Accountable owner accepts risk | None recorded |
| Offboarding | Remove access and delete dashboards without an owner. Deleting a shared dashboard needs modify permission [PD-SRC-001] | Confirm retired resources and replacement view | Evidence missing |

### First shared dashboard

**Recommended** path. It has not been run in Azure. Use a non-production
dashboard the first time. Step 7 deletes it, which removes it for every user.

1. Agree the audience, owner, review date, resource group, viewer group, editor
   group and data access. It worked when each has a recorded value.
2. Create a private dashboard in the portal and add tiles, with no secrets or
   sensitive notes [PD-SRC-001]. It worked when the tiles show data.
3. As Owner or Contributor, or with a custom role that has
   `Microsoft.Portal/Dashboards/Write` on the resource group, select **Share**,
   then **Publish**. Clear the default resource group checkbox, choose yours and
   add the [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)
   tags [PD-SRC-002]. It worked when the dashboard is a resource in that group.
4. With `Microsoft.Authorization/roleAssignments/write`, for example Role Based
   Access Control Administrator [PD-SRC-014], assign the
   [viewer and editor roles](#identity-and-access). Ask data owners for tile
   data access. It worked when the role assignments list both groups.
5. As an editor, select **Export**, then **Download**. Make an ARM template,
   parameterise resource IDs and set the resource name to the published
   dashboard's name [PD-SRC-003, PD-SRC-004]. It worked when the reviewed
   template is in source control with its role assignments.
6. With write access to the resource group, deploy the template
   [PD-SRC-004]. Then sign in as a least-privileged viewer. It worked when the
   viewer sees the expected tiles and cannot publish changes. Check that someone
   outside the audience is denied.
7. Save the dashboard link. Delete the non-production dashboard, redeploy it
   from source control and apply its per-dashboard role assignments. It worked
   when the saved link opens and the viewer has the same access.

## Deployment and guardrails

This repository implements an [operating pattern](../../patterns/management/dashboards-standard.md)
and [runbook](../../runbooks/portal-dashboards-operations.md), but no dashboard
Terraform module, root or policy.

The Azure Verified Modules
[Terraform resource module index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(not Microsoft Learn) lists `avm-res-portal-dashboard` as Available, version
0.3.0, on 2026-12-08. The repository rules prefer such a module, pinned to an
exact version. The resource types and provider it uses were not checked, so
engineering must check them before writing policy.

| Requirement ID | Pattern and component | Deployment root | Inputs and version | Status and owner |
| --- | --- | --- | --- | --- |
| PD-REQ-001 to 004 | [Operating pattern](../../patterns/management/dashboards-standard.md). Candidate `avm-res-portal-dashboard` remains unevaluated | None | Subscription, resource group, region, groups, definition | Not built. Engineering |

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| PD-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): optional Markdown storage account off public networks | None for this design | None for this design | None assigned here | Not verified. Security and network owners |
| PD-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): no secrets in unprotected configuration | None | None | Built-in inline Markdown policy exists [PD-SRC-006]. Not assigned here. It does not detect secrets elsewhere | Partial at best. Security and policy owners |
| PD-REQ-001, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): tags | None | None | Unverified | Tag coverage untested. Policy owner |

## Current guardrail applicability

PD-REQ-002–003 and PD-D2/D4 inherit PD-STD-001–002 and PD-STD-005 for audience, tile access and secret handling. PD-REQ-004 and PD-D3 inherit PD-STD-003 for versioned definitions. PD-REQ-005 and PD-D6 inherit PD-STD-004 for independent alerts.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace PD-REQ-001–005 through the [portal-dashboards standard](../../standards/portal-dashboards.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify signed-in viewers and independent tile-data identities. PD-REQ-001–005. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate dashboard edits from tile-data access. PD-REQ-001–005. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Exclude secrets and sensitive inline notes or shared links. PD-REQ-001–005. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Retain dashboard-change and data-access evidence where available. PD-REQ-001–005. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Redeploy the saved definition and restore access separately. PD-REQ-001–005. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review tile compatibility and independent alert behaviour. PD-REQ-001–005. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve locations for definitions, Markdown content and linked telemetry. PD-REQ-001–005. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review the dashboard definition and audience before publication. PD-REQ-001–005. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect portal edits, stale tiles and changed inherited permissions. PD-REQ-001–005. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Example gates, subject to owner agreement.

| Gate | Evidence to obtain | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Scope, sources, traceability and open items | Platform architecture. Not recorded |
| Architecture approval | Tool choice, access model, threat model | Architecture, security and operations. Not recorded |
| Deployable | Component, root, tests and controls | Engineering, security and operations. Not recorded |

## Validation checklist

- [ ] Agree audiences, owners, groups and review cycle.
- [ ] Test view and denied access with a least-privileged reader.
- [ ] Redeploy a dashboard from source control, then check its link and access.
- [ ] Confirm critical conditions alert without the dashboard.
- [ ] Decide on the inline Markdown policy and its effect.
- [ ] If a Markdown storage account is used, test the portal read under the
      stated conditions.
- [ ] Recheck dashboards with Grafana status before applying PD-D5.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| PD-OPEN-001 | PD-REQ-001, 002 | Audiences, ownership, review cycle, tile data roles and acceptance of the [portal dashboards standard](../../standards/portal-dashboards.md) unknown | Operations owners | Agreed record | Open |
| PD-OPEN-002 | PD-D3, PD-D4 | An operating pattern and procedure exist. A Terraform component, state design and performed lifecycle checks remain open. Built-in policy not assessed in a subscription | Engineering and policy owners | Module check, tests, assignment decision | Open |
| PD-OPEN-003 | PD-D5 | Dashboards with Grafana status conflicts between sources. No explicit general availability statement found | Architecture owner | Evidence review | Open |
| PD-OPEN-004 | PD-REQ-004 | Limits, resilience, charging and regional availability unchecked | Architecture and evidence-verifier | Source review | Open |
| PD-OPEN-005 | PD-REQ-001 to 005 | Diagrams not rendered. Threat model absent | Architecture and security owners | Review record | Open |
| PD-OPEN-006 | PD-REQ-003, PD-D4 | Portal authentication to a Markdown blob, and reading it through a private endpoint, unverified | Security and network owners | Source review and test | Open |

## Related artefacts and sources

- Service guides, selection guides and ADRs for dashboards: none.
- Apply the [portal dashboard standard](../../standards/portal-dashboards.md) to PD-REQ-001–005. Rehearse the [procedure](../../runbooks/portal-dashboards-operations.md). The optional Markdown storage
  account follows the [Blob Storage standard](../../standards/blob-storage.md).
- Guardrails: GR-001, GR-002 and GR-003.

Microsoft Learn pages, checked 2026-12-08 (001 to 011 in a separate evidence
pass). A date in brackets is the page's last update:

- PD-SRC-001: [Create a dashboard](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards) (2026-05-27)
- PD-SRC-002: [Share dashboards with Azure RBAC](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboard-share-access) (2025-06-30)
- PD-SRC-003: [Dashboard structure](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards-structure) (2026-10-29)
- PD-SRC-004: [Create dashboards programmatically](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboards-create-programmatically) (2026-10-29)
- PD-SRC-005: [Markdown tile](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-markdown-tile) (2025-06-30)
- PD-SRC-006: [Built-in policy reference](https://learn.microsoft.com/en-us/azure/azure-portal/policy-reference) (2026-03-10)
- PD-SRC-007: [Portal URLs to allow](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-safelist-urls) (2026-02-03)
- PD-SRC-008: [Visualisation best practices](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/best-practices-visualize) (2026-04-02)
- PD-SRC-009: [Grafana in Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview) (2026-04-02)
- PD-SRC-010: [Log query dashboards](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/tutorial-logs-dashboards) (2026-04-02)
- PD-SRC-011: [Analyse metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/metrics/analyze-metrics) (2026-09-22)
- PD-SRC-012: [Use Azure Monitor dashboards with Grafana](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-use-grafana-dashboards)
- PD-SRC-013: [Azure Managed Grafana overview](https://learn.microsoft.com/en-us/azure/managed-grafana/overview)
- PD-SRC-014: [Steps to assign an Azure role](https://learn.microsoft.com/en-us/azure/role-based-access-control/role-assignments-steps)
