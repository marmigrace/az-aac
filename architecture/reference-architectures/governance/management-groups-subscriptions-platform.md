---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Management groups and subscriptions reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; governance domain
with identity, networking, management and finance dependencies; owner and
independent review unverified. It covers the resource hierarchy above resource
groups. Policy definitions are in
[Azure Policy governance](azure-policy-governance-platform.md), network
topology in [hub-spoke landing zone](../networking/hub-spoke-landing-zone.md)
and spend in
[cost management and allocation](azure-cost-management-allocation-platform.md).

[Management groups](https://learn.microsoft.com/en-us/azure/governance/management-groups/overview)
are a governance scope above subscriptions; access and policy assigned there
are inherited (MG-SRC-001). Subscriptions are
[units of management, billing and scale](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-subscriptions)
(MG-SRC-002).

Recommended split of responsibility: the platform team owns the hierarchy,
shared assignments and subscription issue; workload owners own resources,
budgets and compliance fixes in their subscriptions. Names, regions, tag
values, billing agreement, approvals and risk acceptance are inputs for the
adopting organisation.

## Facts that constrain the design

- One hierarchy per Microsoft Entra directory, under a root group that cannot be
  moved or deleted. All subscriptions in a management group trust the same
  tenant (MG-SRC-001).
- Up to six levels of depth, excluding the root and subscription levels, and
  10,000 management groups per directory. Each group or subscription has one
  parent.
- By default, new subscriptions join the root group, and any user can create
  management groups (MG-SRC-003).
- Management groups are not currently supported in cost management features for
  Microsoft Customer Agreement subscriptions (MG-SRC-001).
- Azure Resource Manager can cache the hierarchy for up to 30 minutes.

## Topology and decisions

The [Cloud Adoption Framework hierarchy](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)
(MG-SRC-004) is the starting point:

```text
Tenant root group
└── Intermediate root (organisation prefix)
    ├── Platform: Security, Management, Connectivity, Identity
    ├── Landing zones: Corp, Online, Local
    ├── Sandboxes
    └── Decommissioned
```

Keep only the branches that are needed. No other figure exists.

| ID | Recommended choice from Microsoft guidance and trade-off; adopter decides |
| --- | --- |
| MG-D1 | Keep the hierarchy flat, ideally three to four levels. Group by policy need, not by organisation chart; use tags for other views (MG-SRC-004). |
| MG-D2 | Separate production, development and test by subscription, not by management group. Do not add groups only for regions; location-based regulation is the exception (MG-SRC-004). |
| MG-D3 | Use separate platform subscriptions for management, security, connectivity and identity where required. This isolates policy, access and cost but adds subscriptions to operate (MG-SRC-002). |
| MG-D4 | Give workload teams access at subscription or resource group scope, not management group scope. Control platform access at group scope with Privileged Identity Management (MG-SRC-004). |
| MG-D5 | [Protect the hierarchy](https://learn.microsoft.com/en-us/azure/governance/management-groups/how-to/protect-resource-hierarchy): require authorisation to create groups, and set a default group for new subscriptions, such as Sandboxes (MG-SRC-003, MG-SRC-004). |
| MG-D6 | Limit root assignments to what must apply to the whole directory (MG-SRC-001, MG-SRC-004). |
| MG-D7 | Issue workload subscriptions through [subscription vending](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/subscription-vending), capturing owner, budget, classification and network needs (MG-SRC-005). |
| MG-D8 | Block subscription transfer into and out of the tenant, with a short exempted-user list. Legitimate moves then need an agreed process (MG-SRC-002). |

Subscriptions are not tied to a region. Add one per region only for needs such
as data sovereignty or quota scale (MG-SRC-002).

## Flows and lifecycle

| Step | Recommended activity |
| --- | --- |
| Request | Collect owner, purpose, environment, budget, classification and connectivity; apply the organisation's approval. |
| Provision | Create or reuse a subscription, place it, assign groups and workload identities, tags, budget and network. Programmatic creation needs a supporting commercial agreement. |
| Operate | Review access, policy compliance, quota and cost; enable Service Health alerts. Budgets alert but do not cap spend. |
| Move | Assess policy and role changes first. A custom role assignment can block a move if its definition is out of scope at the destination (MG-SRC-001). A move also takes all the subscription's historical cost with it, which changes management group cost history ([MG-SRC-007]). Warn finance before a move. |
| Retire | Export required data and confirm retention and dependencies first, then move to Decommissioned and cancel under authorised change. Cancellation deletes data; see the warning below. |

**Warning: cancelling a subscription leads to permanent data deletion
([MG-SRC-006]).** Microsoft waits 30 to 90 days before permanently deleting
data. The Cloud Adoption Framework page (MG-SRC-004) instead gives 30 to 60
days for Decommissioned subscriptions. Do not rely on either window: export and
check everything you need, and confirm deletion timing, before cancelling.

Azure Blueprints [retires on 31 January 2027](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview)
([MG-SRC-008]). Estates that use it to set up subscriptions must export and
migrate first; follow
[Azure Blueprints migration](../management/arm-bicep-deployment-platform.md#azure-blueprints-migration).

## Threats, WAF and operations

MG-T1: a wrong assignment high in the hierarchy affects many subscriptions;
test changes on a limited scope and keep a rollback. MG-T2: excessive inherited
access; review role assignments and monitor changes in activity logs. MG-T3: an
ungoverned subscription lands at the root; test default placement (MG-D5).
Formal threat model, test results and residual-risk acceptance are absent.

Reliability: plan quota per subscription and region; quota is not a capacity
guarantee. Security: least privilege and protected hierarchy settings. Cost
Optimization: assign a budget and cost owner at vending. Operational
Excellence: manage the hierarchy as code with reviewed changes; runbooks are
missing. Performance Efficiency: scale out subscriptions before service limits
are reached.

## Infrastructure as code

The Azure Verified Modules (AVM) management group resource module is not
usable yet: the
[Terraform resource module index](https://github.com/Azure/Azure-Verified-Modules/blob/main/docs/static/module-indexes/TerraformResourceModules.csv)
lists `avm-res-management-managementgroup` with status `Proposed`. No
subscription resource module was found there. The
[pattern module index](https://github.com/Azure/Azure-Verified-Modules/blob/main/docs/static/module-indexes/TerraformPatternModules.csv)
lists `avm-ptn-alz` (management groups and policy) and
`avm-ptn-alz-sub-vending` as `Available`. Both indexes were checked
2026-12-08; neither pattern module has been evaluated or tested here.

This repository has no hierarchy or vending Terraform. Compose it only in line
with repository rules, after assessing the pattern modules, required tenant
permissions, state protection and import of existing groups and subscriptions.

## Sources and open items

MG-SRC-001 to MG-SRC-005 are the Microsoft Learn links above, opened and
checked 2026-12-08. The module indexes are Azure project sources on GitHub, not
Microsoft Learn. Current estate, licensing for Privileged Identity Management
and sovereign cloud differences are **unverified**.

- [MG-SRC-006] — [Cancel your Azure subscription](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/cancel-azure-subscription), checked 2026-12-08.
- [MG-SRC-007] — [Cost Management and Billing overview](https://learn.microsoft.com/en-us/azure/cost-management-billing/cost-management-billing-overview), checked 2026-12-08.
- [MG-SRC-008] — [Azure Blueprints overview](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview), checked 2026-12-08.

MG-OPEN-001: governance and platform owners confirm hierarchy, names and
default placement. MG-OPEN-002: billing owners confirm the agreement and who
may create subscriptions. MG-OPEN-003: engineering assesses the AVM pattern
modules and proves rollback. All open.
