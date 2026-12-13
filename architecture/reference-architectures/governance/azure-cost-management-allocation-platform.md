---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure cost management and allocation platform

This is guidance for a shared service that lets teams see, budget and allocate
Azure spending with Microsoft Cost Management. It is for platform, finance and
billing owners who run cost reporting for several teams. It is not deployable.
To begin, follow [Start here](#start-here).

Know these before you decide anything:

- **A budget does not cap spend.** Resources are not affected and consumption is
  not stopped.
- **Cost Management figures are estimates until an invoice is issued.**
- **Some changes lose access to history.** Export and check cost data before you
  change a subscription's offer, billing owner, directory or management group.
  See [Change and recovery](#operating-model-and-consumer-lifecycle).
- **A daily export overwrites the earlier file by default.** Decide whether you
  need each day's version.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Governance, with finance, identity, management and security dependencies |
| Owner | Cost platform owner, unassigned |
| Last reviewed | Repository context 2026-12-08. No independent review. |

## Business need and platform outcome

Reusable Azure cost management and allocation is a topic in this repository's
backlog (COST-SRC-001). Your organisation supplies its own business need,
sponsor and approval.

The recommended service gives platform and finance teams a basis to review
spending, budgets and allocation evidence. It does not define a workload,
invoice, chargeback agreement or actual cost. Existing estate, finance sponsor,
billing agreements, cost model and business outcomes are unverified.

## Applicability and boundaries

Use this where billing and resource owners can agree access, scope, allocation
rules and operational response.

Azure billing, identity, landing-zone, network, storage, monitoring and finance
systems are external dependencies. Workload owners provide tags and ownership
details, and respond to their spending. Finance owns financial rules and
reconciliation.

General ledger integration, taxation and workload optimisation designs are
outside scope. Baseline, deployment topology, service limits, billing agreement
compatibility and regional availability are unverified.

### Terms

| Term | Meaning |
| --- | --- |
| Enterprise Agreement (EA), Microsoft Customer Agreement (MCA) | Two kinds of agreement to buy Azure. Features and roles differ between them. |
| Cloud Solution Provider (CSP), Microsoft Partner Agreement (MPA) | Buying through a partner, and the partner's agreement with Microsoft. |
| Scope | The boundary where you view or manage cost, such as a billing account or a subscription (COST-SRC-009). |
| Billing hierarchy | Scopes above subscriptions that organise billing and cost, such as an EA department or an MCA invoice section. EA departments do not appear on the invoice PDF (COST-SRC-004, COST-SRC-009). |
| Resource hierarchy | Management groups, subscriptions and resource groups, which organise resources and Azure role-based access control (RBAC). It is separate from the billing hierarchy, so establish how the two relate. Do not assume it. |
| Export | A scheduled copy of cost data into a storage account. |
| Allocation | Assigning cost to the teams that are accountable for it. |
| Allocation rule | A Cost Management setting that moves shared cost from source subscriptions, resource groups or tags to targets. Example: split a shared network subscription between two teams. |
| Tag inheritance | A Cost Management setting that adds billing, subscription and resource group tags to the usage records of child resources. It does not tag the resources. |
| Chargeback | Billing internal teams for their share. This happens in your organisation, outside Azure. |
| Actual cost | Charges as billed, including commitment discount purchases when bought. |
| Amortised cost | Commitment discount purchases spread across the usage that benefits. It does not match the invoice. |
| Commitment discount | A reservation or savings plan. |

### Start here

Your organisation names the people for each step. Do not go to the next step
until the check passes.

1. Identify your agreement type and the scopes you need, using
   [Understand and work with scopes](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-work-scopes).
   Check that your offer is supported in
   [Understand Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data).
2. Ask the billing or subscription owner for access, using
   [Assign access to Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/assign-access-acm-data)
   and the [role table](#enterprise-integration). It worked when you can open
   cost analysis at the scope. A new subscription can take up to 48 hours before
   all features work.
3. Agree owners, tag values, cost basis and shared-cost treatment with finance
   (COST-OPEN-001 and COST-OPEN-002). Record who agreed and when.
4. Create a budget with Microsoft's
   [budget tutorial](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
   It worked when the budget shows in cost analysis and a test alert reaches the
   responder.
5. Check the destination requirements under
   [Export destination](#export-destination). Then create an export with
   Microsoft's
   [export tutorial](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-improved-exports).
6. If your agreement supports them, decide on
   [tag inheritance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/enable-tag-inheritance)
   and
   [allocation rules](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/allocate-costs).
   Read the [limits](#alternatives-and-variants) first.
7. Run the [minimum checks](#validation-checklist).

### Platform service contract

| Element | Recommended interface or gap | Owner and evidence |
| --- | --- | --- |
| Consumers | Finance, platform and workload owners review authorised cost data and alerts. Operators manage configuration. Portal, API and export versions, access and eligibility are TBD. | Finance and platform owners. Agreement missing. |
| Variants and prerequisites | Central reporting with delegated views, or separate reporting, are candidates. Consumers supply scope, ownership, classification, allocation and response contacts. Billing access and data destinations are external. | Finance, billing and consumer owners. Scope and capability unverified. |
| Expectations | Data freshness, reconciliation tolerance, reporting cadence, support, availability, recovery and alert response are TBD. No service target or budget is agreed. | Service and finance owners. Evidence missing. |
| Responsibilities | Platform recommends shared configuration and protected reporting. Finance agrees allocation and reconciliation. Consumers maintain tags and ownership details, and respond. Provider support boundary is TBD. | Roles recommended, not assigned. |

## Requirements and traceability

Requirements are design needs derived from the backlog topic, not approved
enterprise requirements. Acceptance criteria and authority require agreement.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| COST-SRC-001 | [Programme](../../../COVERAGE.md) and task request | Repository programme agreed for delivery 2026-12-08. This is not your organisation's approval. The request is not a versioned requirements record. |
| COST-SRC-002 | [Governance patterns](../../patterns/governance/README.md) | Operating cost-allocation pattern exists. No Terraform export component. |
| COST-SRC-003 | [Guardrails GR-001, GR-002 and GR-003](../../standards/all-resources/) | Repository requirements. Applicability depends on selected resources and paths. |
| COST-SRC-004 | [Cost Management and Billing overview](https://learn.microsoft.com/en-us/azure/cost-management-billing/cost-management-billing-overview) | Checked during authoring on 2026-12-08 for billing scopes, budgets, alerts, exports and the effect of moving a subscription. No independent verifier review. |
| COST-SRC-005 | [Allocate costs](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/allocate-costs) | Checked 2026-12-08 for allocation rule eligibility, limits and invoice matching. |
| COST-SRC-006 | [Understand Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data) | Checked 2026-12-08 for tags, data timing, inclusions and retention. |
| COST-SRC-007 | [Create and manage budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) | Checked 2026-12-08 for budget behaviour and timing. |
| COST-SRC-008 | [Tag inheritance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/enable-tag-inheritance) | Checked 2026-12-08. No independent verifier review. |
| COST-SRC-009 | [Understand and work with scopes](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-work-scopes) | Checked 2026-12-08 for scopes and roles. No independent verifier review. |
| COST-SRC-010 | [Create and manage exports](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-improved-exports) | Checked 2026-12-08 for exports and firewalled storage. No independent verifier review. |
| COST-SRC-011 | [Azure product transfer hub](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/subscription-transfer) and [transfer to a Microsoft Customer Agreement](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/mca-request-billing-ownership) | Search excerpts checked 2026-12-08 for history after a billing transfer. Full pages not reviewed. |
| COST-SRC-012 | [Transfer a subscription to another directory](https://learn.microsoft.com/en-us/azure/role-based-access-control/transfer-subscription) | Search excerpt checked 2026-12-08 for role assignment loss. Full page not reviewed. |
| COST-SRC-013 | [Azure Monitor activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log) | Search excerpt checked 2026-12-08 for retention and resource logs. Full page not reviewed. |

| Requirement | Source and design response | Acceptance and validation gap |
| --- | --- | --- |
| COST-REQ-001 | Offer scoped cost review, budgets, alerts and export interfaces (COST-SRC-001, COST-SRC-004). See COST-DEC-001. | Eligible scopes, interface versions and response criteria TBD. Billing and platform owners test access and delivery. |
| COST-REQ-002 | Support transparent allocation and reconciliation (COST-SRC-001, COST-SRC-003). See COST-DEC-002 and GR-003. | Rules, value catalogue, cost basis, treatment of unallocated and shared costs, and tolerances TBD. Finance signs off and reconciles. |
| COST-REQ-003 | Protect financial data and management paths (COST-SRC-001, COST-SRC-003). See COST-DEC-003, with GR-001 and GR-002 where they apply. | Classification and permitted access TBD. Security and network owners test paths and data access. |
| COST-REQ-004 | Operate and recover reporting (COST-SRC-001). See COST-DEC-004. | Freshness, availability, retention, recovery and response targets TBD. Operations to exercise failure and recovery. |
| COST-REQ-005 | Manage scale, platform cost and evidence (COST-SRC-001 to COST-SRC-003). See COST-DEC-005. | Volume, limits, cost, controls and versioned test criteria TBD. Engineering and finance to assess. |

All requirements map to the pattern and deployment gaps below.

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| COST-REQ-001–005 and COST-DEC-001–005 | This design v0.1. Enterprise authority and canonical record unverified. | Platform and finance owners to agree criteria and decision rights. |
| Pattern and component | COST-SRC-002. The cost allocation pattern and procedure exist. A Terraform export component remains unimplemented. | All requirements. Engineering to identify implementation and version. |
| GR-001–003 and controls | COST-SRC-003 and [control inventory](../../../infra/policy-as-code/README.md). Working-tree revision unverified. | COST-REQ-002, COST-REQ-003 and COST-REQ-005. Policy owner to assess coverage. |
| Deployment, tests and evidence | No cost platform deployment root, tested revision or results identified. | All requirements. Engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance
and revisions. Links and IDs do not prove enforcement or approval.

## Platform architecture

### Topology and flows

**Cost Management logical and allocation view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-cost-management-allocation-platform-logical.mmd). Visual inspection remains open.

```mermaid
flowchart LR
  subgraph azure["Azure billing and resource scopes"]
    data["Cost and usage records"]
    cm["Microsoft Cost Management"]
    invoice["Billing invoice"]
  end
  operators["Authorised FinOps operators"]
  responders["Budget responders"]
  subgraph protected["Protected reporting boundary"]
    raw["Original exports and manifests"]
    process["Validate complete run and reconcile"]
    allocate["Optional: approved internal allocation"]
    publish["Approved reporting dataset"]
  end
  rules["Versioned ownership and allocation rules"]
  finance["Finance and authorised consumers"]
  data -->|"cost and usage"| cm
  operators -->|"configure scope, budget and exports"| cm
  cm -->|"budget notifications"| responders
  cm -->|"scheduled export"| raw
  raw -->|"one complete run per scope and period"| process
  invoice -->|"reconcile actual charges"| process
  rules -->|"approved mapping and version"| process
  process -.->|"optional chargeback adjustment"| allocate
  allocate -.->|"allocated view"| publish
  process -->|"reconciled source view"| publish
  publish -->|"reports and exceptions"| finance
```

Native Cost Management reporting, the invoice and internal allocations are separate records. The protected reporting process validates the complete export and keeps the original cost data distinct from any adjusted view. Dashed paths are optional.

**Cost reporting deployment view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-cost-management-allocation-platform-deployment.mmd). Visual inspection remains open.

```mermaid
flowchart TB
  subgraph billing["Agreement-specific billing scope"]
    invoice["Invoice and actual charges"]
    export["Supported cost export"]
  end
  subgraph subscription["Reporting subscription"]
    subgraph storage["Protected storage boundary"]
      raw["Raw export partitions and manifest"]
      history["Retained validated snapshots"]
    end
    processor["Reporting workload: not built"]
    reports["Approved reporting dataset: not built"]
    id["Export managed identity where supported"]
  end
  finance["External: finance and report readers"]
  alert["External: budget responder"]
  export -->|"deliver complete export run"| raw
  id -.->|"scoped write grant for firewalled destination"| raw
  raw -->|"validate schema, partition counts and scope"| processor
  processor -->|"retain approved source snapshot"| history
  invoice -->|"reconcile actual charges"| processor
  processor -->|"publish separate actual and allocated views"| reports
  reports -->|"authorised reads"| finance
  export -.->|"monitor export health separately"| alert
```

The supported billing scope exports to a controlled reporting subscription. The workload, identity permissions, storage network requirements, reconciliation and publication must be designed and tested separately. The export service is not a private endpoint client in the reporting subnet.

Text view:

1. Authorised reviewers view cost at agreed billing or other supported scopes.
2. Operators configure budgets, alerts and exports where supported
   (COST-SRC-004).
3. Alerts go to agreed responders.
4. Exports go to a protected storage account that the operator provides. For a
   firewalled account, the export uses a system-assigned managed identity.
5. If native features are not enough, a separately governed process combines
   cost records with approved ownership details and rules.
6. Finance and consumers receive reports and reconcile them.

Access, scope support, delivery, data completeness and integration are
unverified. The separate allocation process is a design
recommendation. Azure does not automatically allocate every charge.

### Components, standards and interfaces

| Building block | Role and requirement | Interface, dependency and owner gap |
| --- | --- | --- |
| Cost and billing scope | Cost review, COST-REQ-001 and COST-REQ-002. | Billing owner supplies agreement, scope and access. Check the [management group limits](#management-group-limits). Coverage and version TBD. |
| Budgets and alerts | Spending visibility and response, COST-REQ-001 and COST-REQ-004. | Agree thresholds, recipients, delivery and response locally. See [Budget behaviour](#budget-behaviour). |
| Export and destination | Reporting input, COST-REQ-001, COST-REQ-003 and COST-REQ-004. | Operator selects format, cadence, retention, storage, network and encryption. Service support for these choices is unverified. See [Export destination](#export-destination). |
| Allocation catalogue and reconciliation | Map charges to agreed owners, COST-REQ-002 and COST-REQ-005. | Finance supplies rules, approved values, cost basis, shared and unattributed cost treatment and reconciliation evidence. |
| Identity and operations | Access, change and monitoring, COST-REQ-003 to COST-REQ-005. | External enterprise services, access reviews, recovery and incident tooling TBD. |

#### Budget behaviour

**Budgets do not cap spend.** Resources are not affected and consumption is not
stopped (COST-SRC-007). A subscription or resource group budget can call an
action group that runs automation (COST-SRC-004). This design does not include
that automation.

- Alerts lag. Cost data is typically available within 8 to 24 hours for EA and
  MCA, and can take up to 72 hours for pay-as-you-go (COST-SRC-006).
- Budgets are evaluated every 24 hours. Email normally follows within an hour of
  the evaluation (COST-SRC-007).
- Budgets can alert on actual or forecasted cost based on actual-cost data,
  not amortised cost (COST-SRC-007). Set both thresholds where supported.
  Budget notifications are not admission controls. Use separate approved
  capacity limits, quotas and cost safeguards. If automation is selected,
  test the responder identity, allowed actions and unintended interruption
  before permitting any shutdown or resource change.
- An expired budget is deleted automatically (COST-SRC-007).
- Subscriptions in a budget scope must use one currency, or you may miss alerts.
  An MCA billing account budget is evaluated in US dollars, except in some
  sovereign clouds (COST-SRC-007).

#### Management group limits

Do not plan central reporting around management groups until you check these
limits (COST-SRC-009, COST-SRC-010):

- Cost Management does not currently support management groups for MCA
  subscriptions, or in CSP scopes.
- They include only usage charges. Purchases such as reservations and
  third-party Marketplace offers are missing.
- Exports at this scope work for EA, but not for MCA or other subscription
  types. They exclude purchases, amortised cost and FOCUS (FinOps Open Cost and
  Usage Specification) data. Multiple currencies are not supported.
- The new exports experience does not fully support this scope. It offers only
  the usage dataset, in uncompressed CSV.

#### Export destination

Apply the [Blob Storage standard](../../standards/blob-storage.md) to the
destination account. It covers Microsoft Entra authorisation, TLS 1.2, logging,
delete protection and a default of no public network access.

Microsoft documents these export requirements (COST-SRC-010):

- At Azure RBAC scopes, Microsoft recommends Cost Management Contributor as the
  least privilege role. Also assign Storage Account Contributor on the
  destination's resource group (COST-SRC-009). Billing roles are listed under
  [Enterprise integration](#enterprise-integration).
- Changing the configured storage account needs write permission on it.
- For a firewalled account, enable the trusted Azure services exception.
- To create or change an export to a firewalled account, the user needs Owner on
  it, or a custom role with `Microsoft.Authorization/roleAssignments/write` and
  `Microsoft.Authorization/permissions/read`.
- The export then uses a system-assigned managed identity with Storage Blob Data
  Contributor on the container.
- Removing that role assignment automatically needs
  `Microsoft.Authorization/roleAssignments/delete`. Without it, remove the
  assignment by hand after you change the destination or delete the export.
- Set **Permitted scope for copy operations (preview)** to **From any storage
  account**. Security owners must accept this preview setting.
- If you change the storage network settings, update and save the export.
- Firewalls are not supported for cross-tenant exports.
- Do not export to a container that is an object replication destination.

The trusted services exception departs from BLOB-STD-001's private endpoint
default. Record a GR-001 exception if your organisation approves it. These are
not verified: export to an account with public network access disabled, and
export with Shared Key access disallowed. Test both before you rely on them.

### Enterprise integration

| Area | Boundary and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Landing-zone owners supply resource hierarchy and inventory. Finance maps it to billing scopes. | Hierarchy correspondence and coverage unverified. |
| Identity | Identity and billing owners grant access. Platform and finance define access needs. | Candidate roles are below. Least privilege and reviews unverified. |
| Networking | Network owner supplies paths to selected destinations and consumers. | Apply GR-001 where relevant and supported. See [Export destination](#export-destination). DNS and private endpoint capability unverified. |
| Governance | Policy and resource owners maintain tag quality. Finance agrees catalogue, shared-cost rules and exceptions. | No tag value catalogue, enforcement or allocation approval evidenced. |
| Monitoring | Operations and finance define alert recipients, failure detection and escalation. | Delivery, retention, routing and response evidence missing. |

Candidate roles to request, from COST-SRC-009 unless stated:

| Task | Subscription or resource group | EA billing scope | MCA billing scope |
| --- | --- | --- | --- |
| View cost | Cost Management Reader | Enterprise read-only user | Reader |
| Budgets and exports | Cost Management Contributor | Enterprise read-only user can already manage them | Reader on the billing account can already manage them |
| Allocation rules | Not available | Enterprise Administrator (COST-SRC-005) | Billing account owner (COST-SRC-005) |
| Tag inheritance | Cost Management Contributor, subscription scope only (COST-SRC-008) | Enterprise Administrator (COST-SRC-008) | Billing profile contributor (COST-SRC-008) |

**Some billing "read" roles can create, change and delete exports.** Treat them
as write access to financial data flows. Sources conflict in two places. The
scopes page lets an MCA billing account Contributor manage allocation rules,
which the allocation page does not mention. It also shows tag inheritance as
view-only for subscription roles. Confirm both in your tenant.

Viewing under EA can also depend on the view charges settings. Cost Management
roles do not give access to invoices (COST-SRC-009).

## Technical design and decisions

All decisions below are community recommendations, not Microsoft requirements or
accepted architecture decision records (ADRs). The
[ADR catalogue](../../standards/decisions/README.md) lists cost allocation,
hierarchy and identity as candidates. No governance ADR is recorded.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended and applies only where a relevant network dependency is selected.

| Decision | Requirements | Recommendation, rationale and trade-off | Owner and status |
| --- | --- | --- | --- |
| COST-DEC-001 | COST-REQ-001, COST-REQ-004 | Scope reporting and budgets to agreed accountable owners, and test alert delivery. Fine granularity improves accountability but increases administration. | Billing and platform owners. Recommended. |
| COST-DEC-002 | COST-REQ-002 | Version allocation rules. State unallocated and shared-cost treatment. Choose actual or amortised cost, and how to allocate commitment purchases and unused commitment. Reconcile to the invoice. Detailed allocation adds effort and can mislead if data is incomplete. | Finance owner. Recommended, values and methodology unapproved. |
| COST-DEC-003 | COST-REQ-003 | Classify reports and restrict readers, export creators, destinations and paths. Test access and protection. Isolation adds operational overhead. | Security and data owners. Recommended. |
| COST-DEC-004 | COST-REQ-004 | Monitor exports and alerts, keep recoverable configuration, and exercise recovery and reconciliation. Recovery of missed data depends on source availability. Microsoft documents rerunning exports for past dates (COST-SRC-010). This is untested here. | Operations and finance owners. Recommended. |
| COST-DEC-005 | COST-REQ-005 | Assess data volumes, service limits, destination costs and guardrail evidence before expanding scope. No capacity target is assumed. | Engineering and finance owners. Recommended. |

Record exceptions with scope, rationale, risk, compensating controls, owner,
approval and review or expiry. No exception or allocation rule is approved here.

### Reconciliation

The invoice is the final record. When you match Cost Management data to it:

- Expect differences before the invoice. Figures are estimates, can be rerated,
  and do not apply tiered pricing in the open month (COST-SRC-006).
- Allow for what is missing: credits and taxes (COST-SRC-006). Treat support
  charges as missing too. One page excludes them for all, another only for
  non-MCA accounts (COST-SRC-004, COST-SRC-006).
- Use actual cost. Amortised cost does not match the invoice (COST-SRC-009).
- Filter out allocation rows, using the `costAllocationRuleName` column
  (COST-SRC-005). Keep actual invoice reconciliation separate from allocated
  or amortised showback. Verify the sum of allocations and unallocated amounts
  against the original applicable dataset. Do not add actual and amortised
  totals together or treat a change in chargeback as a change to the invoice.
- Check your offer. History for credit-based and pay-in-advance offers might not
  match the invoice (COST-SRC-006).

### Alternatives and variants

| Option | Requirement and decision | Pick it when, and the trade-off |
| --- | --- | --- |
| Central reporting with delegated access | COST-REQ-001 to COST-REQ-003, COST-DEC-001, COST-DEC-003 | Recommended when you need common reconciliation. It increases central access and dependency risk. |
| Separate scope-specific reporting | COST-REQ-001, COST-REQ-002, COST-DEC-001, COST-DEC-002 | Pick for different ownership or isolation. It duplicates configuration and reconciliation. |
| Tag-led allocation with explicit mappings | COST-REQ-002, COST-DEC-002 | Pick where tags are reliable. Unsupported or untagged charges and shared costs need agreed mappings. |
| Native allocation rules and tag inheritance | COST-REQ-002, COST-DEC-002 | Assess these before you build separate allocation processing. Check the limits below. |
| Manual finance reconciliation | COST-REQ-002, COST-REQ-004, COST-DEC-002, COST-DEC-004 | Pick as a fallback or for a small scope. It is labour-intensive and requires independent review. |

Allocation rule limits (COST-SRC-005):

- They need an EA or MCA.
- They do not support purchases, including reservations and savings plans.
- They do not change the invoice or billing responsibility.
- Percentages stay fixed until you edit the rule. Rules run in creation order
  and can take up to 24 hours. A later rule can have no remaining source cost
  after an earlier rule allocates it. Test overlapping source and target rules
  using representative cost records and check the unallocated balance. Retain
  the rule order and effective-date record for each reporting period.
- The Cost Management Power BI app, the Power BI Desktop connector and the Usage
  Details API do not support allocation data.
- A target with no cost receives none.
- For EA, reservation purchase unit prices show as 0 in usage details files when
  rules are enabled.

Tag inheritance limits (COST-SRC-008):

- It is available only for EA, MCA, and MPA with Azure plan subscriptions.
- It changes usage records, not resources.
- **A change restates the current month** from its first day, using the tags
  that exist on the date of the change. Updates take about 8 to 24 hours.
- A resource's own tag wins by default. You can choose the inherited tag
  instead.
- Purchases, and resources that do not emit usage at subscription scope, do not
  get subscription tags. Keep an explicit unallocated category for those costs.
  Store the approved mapping and retained source records with the reporting
  period. Tag inheritance changes the current month's usage records, so a
  rerun can change an already distributed report. Do not treat cost tags as
  proof that an Azure resource satisfies GR-003.

## Security and threat model

No threat model or risk acceptance is evidenced. Security and finance owners
must assess cost records, allocation rules, exports, alerts and identities. They
must include the billing-to-reporting and reporting-to-finance trust boundaries.

| Risk | Requirement and control | Recommended mitigation and owner | Evidence and residual risk |
| --- | --- | --- | --- |
| COST-RISK-001: unauthorised cost data disclosure | COST-REQ-003. GR-001 and GR-002 where applicable. | Restrict access, export creators and destinations. Protect transport and stored exports. Security, network and data owners. | Access and path tests missing. Residual risk and acceptance TBD. |
| COST-RISK-002: incorrect or manipulated allocation | COST-REQ-002, COST-REQ-005. GR-003. | Review rule changes, tags and reconciliation, including unattributed charges. Finance and resource owners. | Rule approval and reconciliation evidence missing. Inaccurate data may remain. |
| COST-RISK-003: missing export or alert | COST-REQ-001, COST-REQ-004 | Monitor delivery, escalate failures and reconcile gaps. Operations and finance. | Failure and recovery tests missing. Response and residual risk ownership TBD. |

### Audit and detection

Audit and alert on these changes. Keep the logs under an owner other than the
cost operators.

- Billing and Azure role grants.
- Export creation, deletion and destination changes.
- Budget and alert changes or deletion.
- Allocation rule and tag inheritance changes.
- Access to the export storage account.

The Azure activity log records management operations and keeps them for 90 days.
Longer retention needs a diagnostic setting. Storage data access needs resource
logs, which are not collected by default (COST-SRC-013). Which cost changes are
logged, especially at billing scopes, is **not verified**. Test each one and
record any gap. The
[central monitoring pattern](../../patterns/management/central-monitoring.md)
covers a shared log destination.

## Pattern selection

The [cost allocation pattern](../../patterns/governance/costmanagement-standard.md) and
[operating procedure](../../runbooks/cost-management-operations.md) cover one cost export and reconciliation cycle.
Apply the [Cost Management standard](../../standards/cost-management.md) to COST-REQ-001–005 and COST-DEC-001–005.
This is an operating design. It supplies no Terraform export component or live reconciliation result.
The finance owner must agree allocation rules, reporting periods and tolerances before relying on the output.

## Well-Architected Framework and evidence

This applies the Well-Architected Framework (WAF) to the platform only. It is
not certification. COST-SRC-004 supports the core capabilities described, not
the allocation methodology or recommendations. Other product behaviour, limits
and availability require primary-source verification. The
[Microsoft WAF pillar overview](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
is a framework reference. It was opened and checked 2026-12-08.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | COST-REQ-004, COST-DEC-004 | Recovery and reconciliation reduce reporting gaps. Export reruns are untested and recovery objectives are unverified. |
| Security | COST-REQ-003, COST-DEC-003 | Restricted cost access improves confidentiality but can impede consumer reporting. Access tests missing. |
| Cost Optimization | COST-REQ-002, COST-REQ-005, COST-DEC-002, COST-DEC-005 | Allocation and budgets aid review but add processing and operating costs. No estimate or allocation agreement. |
| Operational Excellence | COST-REQ-001, COST-REQ-004, COST-DEC-001, COST-DEC-004 | Clear alert and reconciliation ownership reduces ambiguity. Use the cost operating procedure. Responders and rehearsal remain unverified. |
| Performance Efficiency | COST-REQ-005, COST-DEC-005 | Reporting cadence and volume affect freshness and processing. Limits and measurements missing. |

The platform's own spend depends on these choices. Prices are unverified.

- Export frequency, number of scopes and datasets.
- Retained volume and storage redundancy.
- Storage transactions.
- Private networking, if chosen.
- Log collection and Defender for Storage on the destination.
- Downstream processing and reporting tools.
- Reconciliation effort.

The [Cost Management standard](../../standards/cost-management.md) defines the service requirements.
The operating procedure maps those requirements to manual checks. No financial reconciliation has been demonstrated here.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility, and gap |
| --- | --- | --- |
| Onboarding | Follow [Start here](#start-here). Establish eligible scopes, access, reporting and alert interfaces, and test delivery. | Billing and finance owners approve access and rules. Consumers provide tags and responders. Agreement missing. |
| Operations | Monitor export and alert failures, capacity, access and costs. Escalate incidents. | Finance reconciles. Consumers investigate spend and maintain tags. Agree cadence and tolerances, then rehearse the linked operating procedure. |
| Change and recovery | Version configuration and rules, assess historical and downstream impact, and test staged change and rollback. Keep prior rules and configuration. Export history first, as below. | Finance validates reporting periods and reconciliation. Operations exercises recovery. Reports already consumed may need correction, not simple rollback. |
| Exceptions and deprecation | Track missing tags, compensating allocation and expiry. Communicate retirement and replacement. | Finance or risk owner approves exceptions. Consumers migrate. Authority and notice period missing. |
| Offboarding | Revoke authorised access, retire configuration, and keep or dispose of records only as agreed. | Finance and records owners authorise final reconciliation, retention and handover. Evidence missing. |

**Before any move or transfer, export the cost history and check the files.**

| Change | Effect on history |
| --- | --- |
| Move a subscription to another management group | Management group views show all its historical cost under the new group (COST-SRC-004). Export or download the old group's data first, where your agreement supports it. |
| Transfer billing ownership | Usage and billing history does not transfer. The new account sees history only from the transfer (COST-SRC-011). For a transfer to an MCA, Microsoft says cost and usage data is not accessible afterwards. |
| Change a subscription's offer | Costs before the change are not available (COST-SRC-006). |
| Move a subscription to another directory | All role assignments in the source directory are permanently deleted (COST-SRC-012). The effect on cost history is not verified. |

An EA to MCA migration is described differently: you keep access to the old
billing scope (COST-SRC-009). Confirm your transfer type before you act.

Recovery facts for exports (COST-SRC-010):

- The portal reruns past months one at a time, up to 13 months.
- The REST API reaches up to 7 years for cost and usage data and reservation
  transactions.
- Through the REST API, reservation details are limited to 13 months. The price
  sheet is limited to 13 months for MCA and MPA, or 25 months for EA.
- Reservation recommendations give only the current snapshot.
- A daily export created on days 1 to 5 of a month does not produce the previous
  month.
- The current export experience partitions data by default and provides a
  manifest for each run. Do not guess file names or ingest all runs in one month
  as if they were incremental data. Read the manifest, check the expected
  partitions, byte and row counts, period, data version and scope, then publish
  only a complete validated run. A missing or partial run is a reporting
  incident, not zero spend. Retain previously reconciled snapshots separately
  from overwrite-enabled delivery folders. Preserve null subscription IDs for
  unused commitments and rounding adjustments and allocate them only under an
  approved rule (COST-SRC-010).

## Deployment and guardrails

The [cost allocation pattern](../../patterns/governance/costmanagement-standard.md) is an operating design without a Terraform export module.
The [procedure](../../runbooks/cost-management-operations.md) covers export validation and reconciliation, not a completed financial service.
The [landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network.
Its optional inspection candidate remains policy-blocked. It does not compose Cost Management exports.
Engineering must agree export scope, state ownership, permissions and dependencies before adding automation.

**No automated control covers this platform or its financial data.** Check each
guardrail by hand.

| Requirement and guardrail | Manual check | Owner |
| --- | --- | --- |
| COST-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Review destination public access, trusted services exception, network paths and DNS. Record any exception. | Network and policy owners |
| COST-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Check encryption, minimum TLS and secure transfer on the destination and on each downstream path. | Security and policy owners |
| COST-REQ-002 and COST-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Check required tags on every taggable platform resource, and check values against the agreed catalogue. | Finance, engineering and policy owners |

GR-001 and GR-002 apply to selected networks, data stores and paths where
relevant. GR-003 applies to taggable resources. The
[coverage register](../../standards/all-resources/coverage.yaml) records
controls for other services, such as AKS, PostgreSQL flexible server and Event
Hubs. You do not need to apply those here.

Examples for other services, which cover only what they name:

- GR-001, ACR public access only: [Checkov](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), [OPA](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), [Azure Policy definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json).
- GR-002, ACR admin account only, not a TLS or encryption check: [Checkov](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), [OPA](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), [Azure Policy definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json).
- GR-003 ACR, tag presence only: [Checkov](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [OPA](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego), [Azure Policy definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json).
- GR-003 VNet, tag presence only: [Checkov](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py), [OPA](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego), [Azure Policy definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json).

GR-003 specifies `cost_centre`, `owner`, `environment` and
`data_classification`. Values, shared-resource treatment and allocation methods
need local agreement. Tag presence checks assure neither approved values nor
cost attribution.

Tags alone do not guarantee charge attribution (COST-SRC-006):

- Without tag inheritance, resource group and subscription tags do not reach the
  cost records of their resources. Tags must be on the resource itself.
- Tags are not applied to historical cost data, so fixing a tag does not fix
  past records. Tag inheritance is the exception for the current month only
  (COST-SRC-008).
- Some resources do not support tags or do not include them in usage data.

See [ACR limitations](../../../infra/policy-as-code/ACR.md) and
[VNet limitations](../../../infra/policy-as-code/VNet.md): casing, whitespace,
unknown inputs and Azure evaluation differ. Definitions are not assignments, and
no assignment is verified. Custom evaluation is unverified in Azure. No control
tests were run for this document, so revision, command, date and result evidence
are missing. Engineering owns shift-left controls and tests. The policy owner
owns definition and assignment evidence.

## Current guardrail applicability

COST-REQ-001 and COST-DEC-001 inherit COST-STD-004 for delivery and freshness. COST-REQ-003 and COST-DEC-003 inherit COST-STD-001–003 for paths, access and encryption. COST-REQ-004 inherits COST-STD-005–006 for retained history and alert delivery.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace COST-REQ-001–005 through the [cost-management standard](../../standards/cost-management.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Finance approves export readers and destinations. COST-REQ-001–005. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate billing, export-creation and stored-data access. COST-REQ-001–005. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect export credentials and downstream secrets. COST-REQ-001–005. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Record export changes, failed delivery and reconciliation actions. COST-REQ-001–005. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Retain independent reconciled snapshots and rehearse history recovery. COST-REQ-001–005. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review export schema and downstream parser compatibility. COST-REQ-001–005. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve locations for cost exports, processing and retained history. COST-REQ-001–005. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review allocation rules, manifests and the exact reporting revision. COST-REQ-001–005. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect missing partitions, stale exports and unauthorised rule changes. COST-REQ-001–005. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates, subject to repository owner agreement. No acceptance is
recorded.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, traceability, contract and risks complete enough for review. | Platform architect and finance owner. Pending. |
| Architecture approval | Threat model, allocation rules, alternatives, exceptions, responsibilities and criteria. | Architecture, finance, security, engineering and operations each accept separately. Pending. |
| Deployable | Versioned entrypoint, test results, guardrail coverage, runbooks and support arrangements. | Engineering, security, finance and operations. Pending. |
| Environment verification | Separately authorise deployment and verify actual scope, access, alert delivery, exports, reconciliation and handover. | Billing, finance, environment and operations owners. Pending. |

Architecture approval is not deployability. Deployability is not live assignment
or operational acceptance.

## Validation checklist

Minimum checks in an authorised environment:

- [ ] Budget alert: set a low test threshold. The named responder receives the
      email. Allow for data and evaluation delay.
- [ ] Export: run history shows the run, and `manifest.json` and its files are
      in the container. A new export can take up to 24 hours.
- [ ] Access: an unauthorised user cannot read the files or change the export.
- [ ] Reconciliation: after the invoice, totals match within your
      organisation's tolerance, using the [reconciliation](#reconciliation)
      rules.
- [ ] Allocation, if used: cost analysis grouped by **Cost allocation** shows
      the expected split.

Before promotion:

- [ ] Agree requirements, allocation source of truth, service targets and owners.
- [ ] Review boundaries, threats, residual risks, WAF trade-offs and sources.
- [ ] Verify patterns, entrypoints, controls, test revision and live scope.
- [ ] Exercise onboarding, reconciliation, change, recovery and offboarding.
- [ ] Record separate promotion decisions and environment evidence.

On 2026-12-08 the repository link checker was run on relative links. No control
tests, Azure operation or independent review was run. Tested revision is
unverified.

## Open items

| ID | Related IDs | Gap and action | Recommended owner | Status |
| --- | --- | --- | --- | --- |
| COST-OPEN-001 | COST-REQ-001–005 | Agree billing scopes, service contract, targets and decision rights, and supply a dated agreement. | Repository, billing and platform owners | Open |
| COST-OPEN-002 | COST-REQ-002, GR-003 | Agree values, data completeness, cost basis, commitment purchase and unused commitment allocation, shared and unallocated costs, effective dates and reconciliation tolerance. Provide approval evidence. | Finance and resource owners | Open |
| COST-OPEN-003 | COST-DEC-001, COST-DEC-003–005 | Verify scope eligibility, export identity and roles, destination network restrictions, alert, recovery, limits and region or offer support against current primary sources. Request evidence-verifier review. | Cost platform owner and evidence verifier | Open |
| COST-OPEN-004 | COST-REQ-003, COST-REQ-005, GR-001–003 | Complete threat model, audit logging coverage, control lifecycle coverage and tests. Obtain security and engineering acceptance. | Security, engineering and policy owners | Open |
| COST-OPEN-005 | COST-REQ-004, COST-REQ-005 | Define integration, state, runbooks, capacity and costs. Add the diagram source. Add the deployment view when scopes and placement are agreed. Validate with dependency owners. | Operations and engineering owners | Open |

## Related artefacts and sources

Sources and traceability are listed above. See the
[pattern index](../../patterns/README.md). The
[technology selection guides](../../tech-select-guide/README.md) contain no
identified cost-specific guide. Workload compositions and a cost service guide
are not identified. No Azure operations or independent review are claimed.
