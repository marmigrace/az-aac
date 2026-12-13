---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Management groups and subscriptions reference architecture

This design covers how to arrange Azure management groups and subscriptions, and
how to issue subscriptions to workload teams. Use it if you run a shared Azure
platform. Workload teams can read it to see what a subscription request involves.

What to do next:

1. Read [irreversible actions and data loss](#irreversible-actions-and-data-loss).
2. Decide on the choices in
   [technical design and decisions](#technical-design-and-decisions).
3. Follow the [first-time setup](#first-time-setup) once your organisation has
   approved those choices.

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Governance, with dependencies on identity, networking, management and finance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08. |

Product statements rest on quotes held in the
[facts file](../../../sources/claims/management-groups-subscriptions-platform.yaml).
A matching quote is not a person's review of the source. Statements marked
"recommended" are design recommendations, not Microsoft requirements.

## Business need and platform outcome

We recommend a shared resource hierarchy and a subscription issue service.
Workload teams then receive governed subscriptions instead of building their
own. The repository coverage register lists this capability (MG-SRC-020). No
business case, baseline estate, funding or approval evidence has been supplied.

## Applicability and boundaries

Use this design for the resource hierarchy above resource groups.
[Management groups](https://learn.microsoft.com/azure/governance/management-groups/overview)
are a governance scope above subscriptions. Conditions applied to a management
group are inherited by what sits under it [MG-SRC-001]. Subscriptions are
[units of management, billing and scale](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-subscriptions)
[MG-SRC-002].

Words used throughout:

- **Directory** or **tenant**: your organisation's Microsoft Entra ID instance.
- **Subscription vending**: an automated process that creates or reuses a
  subscription and configures it for a workload team.
- **Intake record**: the details a team supplies with its subscription request.
- **Placement**: which management group a subscription sits under.

Out of scope:

- policy definitions, in
  [Azure Policy governance](azure-policy-governance-platform.md)
- network topology, in
  [hub-spoke landing zone](../networking/hub-spoke-landing-zone.md)
- spend management, in
  [cost management and allocation](azure-cost-management-allocation-platform.md).

The adopting organisation supplies region, names, tag values, billing agreement,
targets, approvals and risk acceptance. No existing or target estate is
evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner |
| --- | --- | --- |
| Consumers and interfaces | Workload teams request a subscription through an intake process. They receive it placed, with access, budget and network set. | Platform and consumer roles. Agreement unverified. |
| Variants and prerequisites | Subscription variants follow hierarchy branches. Prerequisites are a directory, a billing arrangement and privileged access to the hierarchy. | Platform, identity and billing roles. |
| Expectations | Request turnaround, support hours and recovery objectives are not set. | Service owner to agree. |
| Responsibilities | Platform owns the hierarchy, shared assignments and subscription issue. Workload owners own resources, budgets and compliance fixes in their subscriptions. | Recommended split. Unverified. |

## Irreversible actions and data loss

Read this before you change the hierarchy, transfer a subscription or retire one.

### Cancelling a subscription

- **Cancelling leads to permanent data deletion.** Microsoft waits 30 to 90 days
  before permanently deleting data [MG-SRC-006]. The subscription is deleted
  automatically 90 days after cancellation [MG-SRC-006].
- The Cloud Adoption Framework hierarchy page instead gives 30 to 60 days for
  Decommissioned subscriptions [MG-SRC-004]. Do not rely on any of these windows.
  Export and check everything needed before cancelling.
- **A cancelled subscription can be deleted much sooner.** A subscription Owner
  sees the manual delete option 3 days after cancelling, or 7 days for field and
  partner channel subscriptions [MG-SRC-006].
- Removal through Microsoft Support allows only seven days to reactivate
  [MG-SRC-006]. Do not delete a cancelled subscription, or ask Support to remove
  it, until the export is confirmed complete and readable.
- **Cancellation stops services at once.** Services are disabled, virtual
  machines are deallocated, temporary IP addresses are freed and storage becomes
  read-only [MG-SRC-006].
- Cancelling does not automatically cancel every software as a service (SaaS)
  subscription. Cancel SaaS subscriptions by hand first. Only pay-as-you-go ones
  are cancelled automatically [MG-SRC-006].

### Transferring a subscription to another directory

- **A transfer can make data unrecoverable.** A resource, such as a storage
  account or SQL database, may be encrypted with a key from a key vault being
  transferred. Microsoft warns this can be unrecoverable [MG-SRC-011]. Use a
  different key vault, or temporarily disable customer-managed keys, first.
- **Azure role assignments and custom roles are permanently deleted** from the
  source directory. They are not transferred [MG-SRC-011].
- **System-assigned and user-assigned managed identities break** [MG-SRC-011].
- **Azure Policy objects are affected**: custom definitions, assignments,
  exemptions and compliance data [MG-SRC-011]. Export definitions first.
- Key vaults need a new tenant ID. For vaults using access policies, replace
  the source-tenant policies. For vaults using Azure RBAC, rebuild the data-plane
  role assignments instead of assuming access policies apply. Preserve the
  chosen access model and validate actual key, secret and certificate operations
  from the intended target identities before declaring recovery complete.
- Some resources cannot be transferred, including Azure Kubernetes Service (AKS)
  clusters, and Azure SQL or MySQL databases with Microsoft Entra authentication
  [MG-SRC-011].
- Azure Database for PostgreSQL with Microsoft Entra authentication or
  customer-managed keys cannot be transferred unless you disable them first
  [MG-SRC-011].
- These are examples only. Check every row of the
  [impact table](https://learn.microsoft.com/azure/role-based-access-control/transfer-subscription)
  before a transfer. Microsoft says the page is not comprehensive.
- Cloud Solution Provider (CSP) subscriptions do not support changing the
  Microsoft Entra directory [MG-SRC-011].
- Removing role assignments does not revoke access keys, certificates or remote
  credentials held by the former tenant's users. Inventory those access paths,
  plan approved rotation or revocation, and test that old credentials no longer
  work. Treat the transfer as irreversible. Moving back does not restore the
  deleted role assignments [MG-SRC-011].

### Changing the hierarchy

- The root management group cannot be moved or deleted [MG-SRC-001].
- Moving a subscription between management groups moves all of its historical
  cost with it in management group cost views [MG-SRC-007]. Tell finance before
  a move.

A same-directory hierarchy move is not a directory transfer. Moving a
subscription changes which parent access and policy assignments it inherits.
Record the before and after effective RBAC, denies, assignments, exemptions,
resource selectors and expected remediation. Compare access for operators and
workloads, including emergency recovery. A move can be refused if the mover
has Owner only through the current management group and would lose Owner at
the destination [MG-SRC-001]. Verify direct versus inherited roles and all
required permissions on both parents before approval.

Where an existing destination policy would block an approved move, Microsoft
documents a preview exemption route with `assignmentScopeValidation` set to
`DoNotValidate` in the [exemption structure](https://learn.microsoft.com/azure/governance/policy/concepts/exemption-structure).
Use the narrowest approved destination assignment and initiative reference IDs,
expiry and compensating controls. Reassess and remove or renew the exception
after placement. Do not relax the parent baseline for unrelated subscriptions.

### Azure Blueprints retirement

Azure Blueprints retires on 31 January 2027, with a phased retirement that began
on 31 July 2026 [MG-SRC-008]. The
[retirement phases](https://learn.microsoft.com/azure/governance/blueprints/blueprint-retirement)
are [MG-SRC-023]:

| When | Effect |
| --- | --- |
| Since 31 July 2026 | New definitions and versions cannot be created. |
| Since 31 October 2026 | Definitions cannot be modified and no new assignments can be made, so vending cannot rely on new assignments. |
| From 31 December 2026 | Existing assignments cannot be modified. |
| 31 January 2027 | Unexported definitions, versions and assignments are permanently deleted. Blueprint locks stop working. Resources created through blueprints remain. |

If your estate uses Blueprints:

1. Export definitions, versions and assignments now.
2. Put replacement protection in place before the locks stop working.
3. Follow
   [Azure Blueprints migration](../management/arm-bicep-deployment-platform.md#azure-blueprints-migration).

## Requirements and traceability

MG-REQ-001 to MG-REQ-006 are **design requirements** derived from the coverage
register and repository guidance. They are not a signed requirements baseline.
MG-D numbers are the design choices under
[technical design and decisions](#technical-design-and-decisions).

| ID | Requirement and source | Response | Acceptance and validation |
| --- | --- | --- | --- |
| MG-REQ-001 | Provide a hierarchy that applies shared conditions by scope (MG-SRC-020). | MG-D1, D2, D6 | Hierarchy agreed and inheritance tested in the test branch. Not run. |
| MG-REQ-002 | Control who can change the hierarchy and shared access (MG-SRC-020). | MG-D4, D5, D8, D11, GR-002 (automation identity only) | Allowed and denied access tests. Not run. |
| MG-REQ-003 | Issue and retire subscriptions with a named owner (MG-SRC-020). | MG-D3, D7 | Intake, placement and retirement exercised. Not run. |
| MG-REQ-004 | Recover intended hierarchy configuration (MG-SRC-020). | MG-D9 | Redeployment from source control tested. Not run. |
| MG-REQ-005 | Allocate cost and watch quota (MG-SRC-020, GR-003). | MG-D7 | Budget, cost owner and quota review in place. Unverified. |
| MG-REQ-006 | Record changes and service events (MG-SRC-020). | MG-D10 | Log export and Service Health alerts tested. Not run. |

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-08, guidance maturity, owner unverified. It
answers how the hierarchy, subscription issue and telemetry relate. Editable
source:
[management-groups-subscriptions-platform-logical.mmd](../../diagrams/management-groups-subscriptions-platform-logical.mmd).
Solid arrows are primary flows. Dotted arrows are optional supporting flows. The diagram
has not been rendered or visually inspected, and shows no deployed component.

```mermaid
flowchart TB
  requester["External: workload team"]
  operators["External: platform operators and deployment pipeline"]
  entra["External: Microsoft Entra ID"]
  gate["Reviewed placement, inherited access and policy gate"]
  subgraph tenant["Trust boundary: one Microsoft Entra directory"]
    root["Root management group"]
    top["Recommended: intermediate root"]
    platform["Recommended: Platform group and platform subscriptions"]
    zones["Recommended: Landing zones group and workload subscriptions"]
    sandbox["Recommended: Sandboxes group, default for new subscriptions"]
    retired["Recommended: Decommissioned group"]
    test["Recommended: Test group and canary subscription"]
  end
  logs["External: log store and alerts"]

  requester -->|"subscription request"| operators
  operators -->|"propose hierarchy and subscription changes"| gate
  gate -->|"approve tested placement"| root
  entra -->|"authenticate"| operators
  root -->|"inheritance"| top
  top -->|"inheritance"| platform
  top -->|"inheritance"| zones
  top -->|"inheritance"| sandbox
  top -->|"inheritance"| retired
  top -->|"inheritance"| test
  root -.->|"activity log export"| logs
  platform -.->|"activity log and Service Health"| logs
  zones -.->|"activity log and Service Health"| logs
  sandbox -.->|"activity log and Service Health"| logs
  retired -.->|"activity log and Service Health"| logs
  test -.->|"activity log and Service Health"| logs
  entra -.->|"audit and sign-in logs"| logs
```

Text view: a workload team requests a subscription. Platform operators, signed
in through Microsoft Entra ID, create or reuse one and place it under a branch
of the hierarchy. Access and policy flow down from higher scopes. Management
group events, subscription events and Microsoft Entra logs are exported
separately.

**Subscription move and inheritance view.** Guidance, 12 December 2026. [Editable source](../../diagrams/management-groups-subscriptions-platform-deployment.mmd). Visual inspection remains open.

```mermaid
flowchart TB
  operator["Authorised placement operator"]
  gate["Approved move and recovery plan"]
  subgraph tenant["One Microsoft Entra tenant"]
    root["Root management group"]
    top["Intermediate governance group"]
    subgraph current["Current management group"]
      oldpolicy["Current inherited policy and access"]
    end
    subgraph destination["Destination management group"]
      newpolicy["Destination inherited policy and access"]
    end
    subscription["Subscription being moved"]
    direct["Direct subscription role assignments"]
    exception["Optional: pre-approved destination exemption"]
  end
  finance["External: finance and monitoring"]
  operator -->|"compare effective controls and recovery access"| gate
  gate -->|"approved placement change"| subscription
  root -->|"inherit governance"| top
  top -->|"parent"| current
  top -->|"parent"| destination
  oldpolicy -->|"before move"| subscription
  newpolicy -->|"after move"| subscription
  direct -->|"direct access remains within tenant"| subscription
  exception -.->|"approved narrow destination exception"| newpolicy
  subscription -->|"verify access, policy and cost attribution"| finance
```

The subscription has only one management group parent at a time. The two policy arrows describe before and after, not concurrent membership. Direct grants, approved destination exceptions, effective inherited controls and reporting need separate verification. A directory transfer is a different operation and is not shown.

The starting hierarchy below is a recommendation based on the
[Cloud Adoption Framework hierarchy](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)
[MG-SRC-004]. The Test branch is an addition by this design.

```text
Root management group
└── Intermediate root (organisation prefix)
    ├── Platform: Security, Management, Connectivity, Identity
    ├── Landing zones: Corp, Online, Local (optional)
    ├── Sandboxes
    ├── Decommissioned
    └── Test (canary subscription)
```

Keep only the branches you need:

| Branch | What goes in it | Keep it when |
| --- | --- | --- |
| Platform | Shared security, management, connectivity and identity subscriptions. | You run shared platform services. |
| Corp | Workloads that need connectivity to the corporate network through the hub. | Workloads need that connectivity. |
| Online | Workloads that might need direct internet traffic, or might not need a virtual network. | You host such workloads. |
| Local | Azure Local clusters and the workloads on them. | You use Azure Local. |
| Sandboxes | Testing and exploration, isolated from Corp and Online. Policies are less restrictive. | Teams need to experiment. |
| Decommissioned | Cancelled landing zones. | You retire subscriptions. |
| Test | A non-production canary subscription, which receives changes first. | Recommended always. |

### Facts that constrain the design

| Constraint | Source |
| --- | --- |
| All subscriptions in a management group must trust the same Microsoft Entra tenant. | [MG-SRC-001] |
| A directory supports 10,000 management groups. Each group and subscription has only one parent. | [MG-SRC-001] |
| The tree supports up to six levels of depth, excluding the root and subscription levels. | [MG-SRC-004] |
| Up to 500 role assignments are supported per management group. This differs from the subscription limit. | [MG-SRC-012] |
| Custom roles with `DataActions` (permissions on data) cannot be assigned at management group scope. | [MG-SRC-001] |
| A move is not allowed when it would break the link between a role assignment and its custom role definition. | [MG-SRC-001] |
| Azure Resource Manager caches the hierarchy for up to 30 minutes. | [MG-SRC-001] |
| A management group can be deleted only when it has no child groups or subscriptions. | [MG-SRC-010] |
| Subscriptions are not tied to a region. | [MG-SRC-002] |
| Subscription quotas apply per region and are not capacity guarantees. | [MG-SRC-002] |
| Virtual networks cannot be shared across subscriptions. They can be connected, for example by peering or ExpressRoute. | [MG-SRC-002] |
| Management groups are not currently supported in cost management features for Microsoft Customer Agreement (MCA) subscriptions. | [MG-SRC-001] |
| Creating a subscription programmatically needs a commercial agreement. Configuring a subscription can be automated without one. | [MG-SRC-005] |

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner |
| --- | --- | --- | --- |
| Management group hierarchy | Scope for shared conditions, MG-REQ-001. | Azure Resource Manager. | Platform. |
| Subscriptions | Unit of management, billing and scale, MG-REQ-003/005. | Billing arrangement and quota per region. | Platform issues. Workload owns contents. |
| Identity and privileged access | MG-REQ-002. | Microsoft Entra ID and Privileged Identity Management. | Identity and security. |
| Subscription vending | Intake and configuration, MG-REQ-003. | Pipeline, intake record and network address allocation. | Platform. |
| Logs and alerts | MG-REQ-006. | Activity log export, Microsoft Entra logs and Service Health. | Platform, identity and monitoring. |

### Enterprise integration

| Area | Dependency and responsibilities | Gap |
| --- | --- | --- |
| Identity | Identity team provides groups, privileged access and Microsoft Entra log export. Platform assigns at the right scope. | Roles, reviews and emergency access unverified. |
| Networking | Network team allocates address space. Vending should never allow overlapping IP addresses in one routing domain [MG-SRC-005]. | Address plan not supplied. |
| Finance and billing | Billing owner confirms agreement type and who may create subscriptions. | Not confirmed. |
| Monitoring | Monitoring team provides the log destination and alert routing. | Destination, retention and routing not set. |

## Technical design and decisions

These are recommendations for the adopting organisation, not accepted decisions
or Architecture Decision Records (ADRs).

| ID | Requirements | Recommended choice and trade-off | Source |
| --- | --- | --- | --- |
| MG-D1 | MG-REQ-001 | Keep the hierarchy reasonably flat, ideally no more than three to four levels. Group by policy need, not organisation chart, and use tags for other views. A flat tree gives fewer places to vary policy. | [MG-SRC-004] for depth |
| MG-D2 | MG-REQ-001 | Do not create management groups for production, testing and development. Separate environments by subscription. Add region-based groups only where regulation needs them. | [MG-SRC-004] for environments |
| MG-D3 | MG-REQ-003 | Use separate platform subscriptions and do not combine platform responsibilities in one. This isolates access and cost but adds subscriptions to operate. | [MG-SRC-002] |
| MG-D4 | MG-REQ-002 | Give workload teams access at subscription or resource group scope, not management group scope. Control platform access at group scope with Privileged Identity Management (PIM), which grants roles only when needed. PIM needs Microsoft Entra ID P2 or Microsoft Entra ID Governance licences. | [MG-SRC-004], [MG-SRC-013] |
| MG-D5 | MG-REQ-002 | Protect the hierarchy. By default any principal in the tenant can create management groups, so turn on the hierarchy setting that requires authorisation. New subscriptions join the root group by default, so set a dedicated default group, such as Sandboxes, with at least the [default group baseline](#default-group-baseline). | [MG-SRC-004], [MG-SRC-003] |
| MG-D6 | MG-REQ-001/002 | Assign at the root only what must apply to every resource in the directory, because root assignments apply to all of them. | [MG-SRC-001] |
| MG-D7 | MG-REQ-003/005 | Issue workload subscriptions through subscription vending. Capture budget, owner, networking expectations, business criticality and confidentiality classification. Recommended: vending also creates the activity log diagnostic setting. | [MG-SRC-005] |
| MG-D8 | MG-REQ-002 | Block subscription transfer into and out of the tenant, with a limited list of exempted users. Legitimate moves then need an agreed process. | [MG-SRC-002], [MG-SRC-024] |
| MG-D9 | MG-REQ-004 | Keep the intended hierarchy, assignments and placement in source control as infrastructure as code, and test redeploying or reconciling it. | [MG-SRC-009] |
| MG-D10 | MG-REQ-006 | Export management group and subscription activity logs, and enable Service Health alerts on every subscription. Recommended: also export Microsoft Entra audit and sign-in logs, with an identity owner. Protect the exports as described under [Monitoring](#monitoring). | [MG-SRC-014], [MG-SRC-002] |
| MG-D11 | MG-REQ-002 | Treat automation identities as the most privileged principals in this design. See [automation identities](#automation-identities). Separate identities add setup and review work. | Recommended, GR-002 |

Blocking transfers is already the default in some tenants. Since 1 May 2026,
[subscription policies](https://learn.microsoft.com/azure/cost-management-billing/manage/manage-azure-subscription-policy)
block transfers unless a Global Administrator allows them [MG-SRC-024]. An
explicit policy set earlier still applies, so check yours.

Add a subscription per region only for a stated need, such as data sovereignty
or quota scale.

### Automation identities

All of this is recommended. Who approves and who reviews are organisation
inputs.

- Use one identity for hierarchy, policy and shared access changes, and another
  for subscription vending.
- Give each only the roles it needs, at the narrowest scope that works.
- Limit which roles the vending identity can assign, and to whom. Otherwise it
  could grant itself or others privileged roles. Role assignment
  [conditions](https://learn.microsoft.com/azure/role-based-access-control/delegate-role-assignments-overview)
  can constrain both [MG-SRC-025].
- Do not let it assign Owner, User Access Administrator or similar roles, or
  assign roles to itself. Whether a condition achieves this at your scopes is
  **unverified**, so test it.
- Use a managed identity or workload identity federation, with no stored
  secrets. Whether the chosen pipeline tool supports either is unverified.
- Apply only from a protected branch, after approval by someone other than the
  author.
- Restrict access to deployment state and saved plans.
- Alert on changes to these identities' role assignments and credentials.
- Test that each identity is denied actions outside its scope. Include assigning
  a privileged role and assigning a role to itself.
- Test that an unapproved change cannot be applied.

### Default group baseline

A default group is where unplanned subscriptions land, so it should not be the
loosest branch. The minimum and the candidate mechanisms below are recommended.

| Minimum | Candidate mechanism | How to check |
| --- | --- | --- |
| No connection to the corporate network | Azure Policy that denies network peering and gateways on the group. | Try to create a peering and confirm it is denied. |
| Restricted role assignment | Assignments made only by the platform, plus role assignment conditions. | List role assignments and try a disallowed one. |
| A budget and a named cost owner (budgets are not hard limits [MG-SRC-005]) | Vending creates the budget and records the owner. | Confirm both exist on each subscription. |
| Activity log export | Vending creates the setting and policy enforces it. | Confirm a test event reaches the log store. |

These mechanisms have not been designed or tested, and this repository has no
definitions for them. A subscription that arrives without vending gets nothing
from vending, so review the default group regularly. Do not treat the default
group as safe until each check passes (MG-OPEN-009).

If sandbox users need looser conditions than this, create a separate,
restrictive intake group and make it the default instead of Sandboxes.

### Testing and rolling back hierarchy changes

Recommended:

1. Keep the Test branch under the intermediate root, holding a non-production
   canary subscription. It inherits root and intermediate root assignments, but
   not those on other branches. Copy to it the assignments of the branch you are
   testing for.
2. Apply a policy or access change there first. Do not edit a policy definition
   that is in use, because an in-place edit can reach every assignment of it.
   Create a separate definition and assign it to the Test branch only. See
   [roll out a policy change](azure-policy-governance-platform.md#roll-out-a-change).
3. Test both what the change should allow and what it should deny.
4. Promote it to one workload branch, then to the remaining branches, and only
   then to a higher scope.
5. To revert, apply the last reviewed version from source control. Check for
   changes already made to resources. Do not assume that removing an assignment
   reverses them.
6. Allow for hierarchy caching, up to 30 minutes [MG-SRC-001]. Verify the
   actual parent, effective grants, policy assignments and fresh compliance
   results before accepting a move or rollback. Cache expiry is not a guarantee
   that all policy evaluations and remediation have completed. Check allowed
   and denied operations, including recovery access. A successful placement
   API call alone is insufficient.

A change that can only be made at the root cannot be fully rehearsed in a lower
branch. Record that residual risk when approving it.

### Alternatives and variants

| Option | Fit and trade-off |
| --- | --- |
| Hierarchy by policy need | Recommended (MG-D1). Organisation changes do not force moves. |
| Hierarchy that mirrors the organisation chart | Familiar, but reorganisation causes moves that change inherited access, policy and cost history. |
| Few shared subscriptions | Pick for less to operate, accepting weaker isolation and shared quota. |
| Subscription per workload and environment | Pick for stronger isolation and separate quota. There is more to issue, connect and review. |
| Manual subscription issue | Suits very small estates. Harder to repeat and audit than vending. |

### Reliability and recovery

Management groups and subscriptions are global scopes not tied to a region, so
resource group failover behaviour does not apply to them [MG-SRC-009]. Microsoft
manages Resource Manager regional resilience. Customers cannot configure it,
choose a backup region or start failover [MG-SRC-009]. Microsoft publishes no
uniform expected amount of control-plane metadata loss for a region outage
[MG-SRC-009]. No service level, recovery time or recovery point specific to
management groups is verified. MG-D9 is the recommended recovery route. Whether
a deleted management group can be restored is **unverified**.

## Security and threat model

Assets are the hierarchy, role and policy assignments, subscription placement,
deployment identities and logs. Trust boundaries are operator-to-management,
tenant-to-tenant and platform-to-workload. A formal threat model and risk
acceptance are missing.

| Risk | Controls and mitigation | Test and residual risk |
| --- | --- | --- |
| MG-T1: a wrong assignment high in the hierarchy affects many subscriptions | MG-D6, D9. [Test branch, promotion order and rollback](#testing-and-rolling-back-hierarchy-changes). | Not tested. A reviewed change can still be wrong. |
| MG-T2: excessive inherited access | MG-D4. Review assignments, monitor changes and control [Global Administrator elevation](#global-administrator-elevation). | Not tested. Privileged identity compromise remains. |
| MG-T3: an ungoverned subscription lands at the root or in a weak default group | MG-D5. Test default placement and each item of the default group baseline. | Not tested. Existing subscriptions need a separate review. |
| MG-T4: loss of access, identity or data through subscription transfer | MG-D8. Complete the [pre-transfer inventory](#pre-transfer-inventory) before an authorised transfer. | No procedure tested. Deletion of role assignments and custom roles is permanent, and a key vault dependency can make encrypted data unrecoverable. |
| MG-T5: data deleted after cancellation | Complete the [retirement inventory](#retirement-inventory), confirm retention and dependencies, and require authorised change. | No export or restore evidence. |
| MG-T6: a compromised pipeline or its identity changes access, policy or placement across many subscriptions | MG-D11. Protected approvals, narrow scope, limited role assignment, no stored secrets and alerts. Run the denial tests. | Not tested. An approver or privileged identity can still be compromised. |

### Global Administrator elevation

No one has default access to the root management group. Microsoft Entra Global
Administrators can elevate to gain it [MG-SRC-001]. Elevating assigns the User
Access Administrator role at root scope (`/`) [MG-SRC-022].

Recommended: elevate only for a stated task and time, remove the access
afterwards, alert on elevation and name an owner for emergency access.

Elevation is recorded in
[two logs](https://learn.microsoft.com/azure/role-based-access-control/elevate-access-global-admin)
[MG-SRC-022]:

- Microsoft Entra directory audit logs. These elevation entries are in
  **preview**. Export them with Microsoft Entra diagnostic settings for alerting.
- The Azure activity log, under Directory Activity. Do not assume the management
  group or subscription exports include these entries.

### Pre-transfer inventory

Check these, and every other row of the impact table [MG-SRC-011]:

- role assignments, custom roles and managed identities
- key vaults, and every resource that uses a customer-managed key from them
- Azure Policy definitions, assignments and exemptions
- AKS clusters and other resources that cannot be transferred
- databases that use Microsoft Entra authentication or customer-managed keys.

Stop if any item cannot be transferred or recovered and has no agreed plan.

No encryption or customer-managed key setting for management group metadata,
and no private network access option for management group operations, was
verified.

## Pattern selection

| Requirements | Pattern and readiness | Gap |
| --- | --- | --- |
| MG-REQ-001 to 006 | [Governance patterns](../../patterns/governance/README.md): a placement operating candidate exists. Vending remains external. | Use the placement candidate below. Architecture and engineering still need a vending design. |

## Well-Architected Framework

Platform assessment only, not certification.

| Pillar | Response | Trade-off and gap |
| --- | --- | --- |
| Reliability | MG-D9. Plan quota per subscription and region. | Redeployment untested. Quota does not guarantee capacity. |
| Security | MG-D4, D5, D6, D8, D11. | Tighter control slows changes and legitimate moves. |
| Cost Optimization | MG-D7: budget and cost owner at vending. Budgets audit spend and are not hard limits [MG-SRC-005]. See cost drivers below. | Charges for management groups or subscriptions themselves are **unverified**. Azure Monitor features enabled by default carry no charge [MG-SRC-015]. Price log destinations and alert rules separately. |
| Operational Excellence | MG-D9, D10: reviewed changes as code. | Runbooks missing. |
| Performance Efficiency | Scale out across subscriptions before service limits are reached. | Workload limits and growth unknown. |

Cost drivers this design creates. Amounts are unverified inputs:

- Microsoft Entra ID P2 or Microsoft Entra ID Governance licences for
  Privileged Identity Management (MG-D4) [MG-SRC-013]
- activity log retention and alert rules (MG-D10). Log Analytics has no
  ingestion charge for activity logs, and charges retention only beyond 90 days
  [MG-SRC-014]
- other log destinations, such as storage or Event Hubs, and Microsoft Entra
  logs (MG-D10), priced separately
- shared resources in each separate platform subscription (MG-D3)
- spend in Sandboxes or an intake group, where budgets do not cap it.

## Operating model and consumer lifecycle

Activities are recommendations. No role has accepted them.

| Step | Platform | Consumer or dependency |
| --- | --- | --- |
| Request | Check the intake record and apply the organisation's approval. | Supply owner, purpose, environment, budget, classification and connectivity. |
| Provision | Create or reuse the subscription, place it, assign access and workload identities, tags, budget, network and log export. | Confirm access and connectivity. |
| Operate | Review access, policy compliance, quota and cost. Handle Service Health alerts. | Fix compliance findings. Manage resources and spend. |
| Move | Compare inherited policy and roles at the destination first, check custom role scope and tell finance. | Test the workload after the move. |
| Retire | Follow the retirement order below under authorised change. | Export data and confirm retention and dependencies first. |

Retirement order (recommended):

1. Complete the [retirement inventory](#retirement-inventory) and confirm
   dependencies and retention.
2. Export, and verify the export is complete and readable.
3. Tell finance. Move the subscription to Decommissioned. Check first that the
   access and policy there do not block anything still needed.
4. Find and cancel SaaS subscriptions by hand.
5. Cancel the subscription. Do not delete it manually until step 2 is confirmed.

### Retirement inventory

List every resource in the subscription, then record each category below. The
sign-off roles are recommendations, and the organisation names the people.

| Category | Sign-off | Proof before cancelling |
| --- | --- | --- |
| Stored data, including virtual machine disks and images | Workload owner | A copy outside this subscription opens, and counts or checksums match. |
| Databases | Workload and data owner | A restore outside this subscription passes agreed queries. |
| Secrets, keys and certificates, including keys that protect data elsewhere | Security and workload owner | Dependants work with the replacement. |
| Logs and audit records | Monitoring and compliance | Required records can be queried at their new location. |
| Configuration, code and deployment state | Platform and workload owner | The files open and are in source control or protected storage. |
| Backups and their retention duties | Workload and compliance | A restore works without this subscription. |
| SaaS subscriptions and external dependencies | Workload owner and finance | Each is cancelled or moved. |

Do not cancel while any category lacks sign-off or proof.

### Monitoring

A diagnostic setting on the highest-level management group is enough for
management group events. It does not capture every subscription-level activity
log event [MG-SRC-014], so configure subscription export too. Azure keeps
activity log events for 90 days and then deletes them [MG-SRC-014], so export
anything needed for longer.

Protecting the logs (recommended):

- create the subscription diagnostic setting during vending, and enforce it
  with policy (no definition exists in this repository)
- send logs to a restricted central subscription that workload owners cannot
  change
- set access, retention and immutability to the organisation's requirements.

Recommended alerts, each needing a named owner. Queries have not been designed
or verified. Signal sources have not been either, except the elevation logs
above:

- Service Health events
- a subscription moved between management groups
- a role or policy assignment changed at management group scope
- a hierarchy setting or the default group changed
- [Global Administrator elevation](#global-administrator-elevation)
- a diagnostic setting changed or deleted, or log export stopped
- a role assignment or credential changed for an automation identity. Which
  Microsoft Entra log records the credential change is unverified.

## Deployment and guardrails

### First-time setup

This order is recommended and has not been run. Do it under authorised change.
The organisation names who holds each role.

1. **Get access.** A Global Administrator
   [elevates access](#global-administrator-elevation). They assign the platform
   group the Hierarchy Settings Administrator role and management group write
   access on the root group. Steps 4 and 5 need more access, so they also assign
   it to the holders the organisation names. Then they remove the elevation.
   Expected: each holder has its roles and no unplanned root-scope (`/`)
   assignment remains.
2. **Restrict group creation.** Turn on **Permissions for creating new management
   groups**, following
   [protect the resource hierarchy](https://learn.microsoft.com/azure/governance/management-groups/how-to/protect-resource-hierarchy)
   [MG-SRC-003]. Creating a group then needs
   `Microsoft.Management/managementGroups/write` on the root group. Expected: an
   account without it is refused. Read the error it receives, because the
   activity log does not record requests refused at authorisation [MG-SRC-014].
3. **Create the groups** in the agreed hierarchy, including Test. See
   [manage management groups](https://learn.microsoft.com/azure/governance/management-groups/manage)
   [MG-SRC-010]. Expected: `az account management-group show --name <id> -e -r`
   on the intermediate root lists every branch.
4. **Export logs.** Create the management group diagnostic setting through the
   REST API [MG-SRC-001], then the subscription and Microsoft Entra exports.
   Access needed:
   - Management group setting: **unverified** (MG-OPEN-011).
   - Subscription setting: Monitoring Contributor on the subscription. A storage
     account or event hub destination also needs the ListKeys permission on it
     [MG-SRC-027].
   - Microsoft Entra setting: at least the Security Administrator Microsoft Entra
     role [MG-SRC-026].

   Expected: a test change appears in the log store.
5. **Apply and test the [default group baseline](#default-group-baseline).**
   First create or choose a non-production test subscription and move it into the
   intended default group. The move needs the access listed in step 8. Create its
   log export as in step 4. Access needed on the default group:
   - Policy assignments: Resource Policy Contributor [MG-SRC-001].
   - Role assignments and their conditions: Role Based Access Control
     Administrator [MG-SRC-025].

   Access to create the budget is **unverified** (MG-OPEN-011). Expected: every
   check in the baseline table passes on the test subscription.
6. **Set the default group** on the same hierarchy settings page. Expected: a new
   test subscription appears under that group.
7. **Check transfer policy.** A Global Administrator with a direct role
   assignment [elevates access](#global-administrator-elevation). They set both
   directions to **Allow no users** and agree the exempted users [MG-SRC-024].
   Then they remove the elevation. Expected: **Manage Policies** shows both
   settings.
8. **Move existing subscriptions.** Rehearse with the
   [Test branch](#testing-and-rolling-back-hierarchy-changes), then move one at a
   time. Tell finance first. The mover needs management group and role assignment
   write on the subscription [MG-SRC-001]. The mover also needs group write on
   both parents, except where a parent is the root group [MG-SRC-001]. See the
   full list in
   [manage management groups](https://learn.microsoft.com/azure/governance/management-groups/manage).
   Expected: the subscription shows under its target, effective access and
   policy match the reviewed destination record, intended workload operations
   pass, disallowed operations fail, and finance confirms reporting attribution.
   Keep a separately authorised recovery operator and a tested reversal plan.

### Resource types and modules

These resource types can be written with the AzAPI provider or deployed through
a module that creates them:

| Resource type | Use |
| --- | --- |
| `Microsoft.Management/managementGroups` | Management groups [MG-SRC-016] |
| `Microsoft.Management/managementGroups/subscriptions` | Moves an existing subscription [MG-SRC-017] |
| `Microsoft.Management/managementGroups/settings` | Sets the default group for new subscriptions [MG-SRC-018]. Also requires authorisation to create management groups (`requireAuthorizationForGroupCreation`) [MG-SRC-003] |
| `Microsoft.Subscription/aliases` | Creates a new subscription, or an alias for an existing one. It does not update a subscription [MG-SRC-019] |

Changes made to subscription properties through an alias are not retained
[MG-SRC-019]. Manage and reconcile name, tags and placement another way.

An earlier outline recorded the Azure Verified Modules pattern modules
`avm-ptn-alz` and `avm-ptn-alz-sub-vending` as candidates, and no usable
management group resource module. Their status was not rechecked and is
**unverified**. Check the
[Azure Verified Modules indexes](https://azure.github.io/Azure-Verified-Modules/)
before choosing. This repository has no hierarchy or vending Terraform. Before
adding any, assess tenant permissions, state protection and import of existing
groups and subscriptions.

**Guard against destructive plans (recommended).** Block any plan that deletes
or replaces a subscription, subscription alias, placement or management group
unless a separate change authorises it. Destroying or replacing such a resource
might cancel a subscription or move it out of its branch, losing inherited
access and policy. The destroy behaviour of each provider and module,
including any cancellation protection in `azurerm`, is **unverified**. Verify it
before use.

No Checkov check, OPA policy or Azure Policy definition for management groups or
vending was found in the repository.

| Guardrail | Relevance | Coverage |
| --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Networks issued with a subscription. | Not evidenced for vending. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Identity use by deployment automation. | Not evidenced for vending. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Cost tags on issued subscriptions and resources. | Not evidenced. Tag support at each scope needs review. |

## Current all-resource applicability

The [coverage register](../../standards/all-resources/coverage.yaml) records automated target types and remaining checks.
The dispositions below assess this design. A pilot check for another service supplies no evidence here.
Owners retain results with the reviewed revision. No new assignment, exception or acceptance is recorded.

| Guardrail | Disposition, owner and evidence |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | Applies to management and supported workload callers. Identity owners verify intended and denied access, credential fallback and retirement. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | Applies to administrators, automation and dependency grants. Security owners review effective scopes, elevation, separation of duties and denied operations. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Conditional on keys, secrets, certificates and protected state. Security owners verify custody, rotation and recovery for each dependency. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Applies to security and change events. Operations owners verify destination delivery, retention, denied-operation records and alert receipt. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Applies to hierarchy, assignments and evidence exports. Recovery owners verify protection of persistent data and reconstruction of disposable state against adopter targets. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Conditional on client or appliance images. Compute owners verify image provenance, support, patching and vulnerability findings. This profile does not create a guest image. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Applies to hierarchy, assignments and evidence exports. Data owners approve classification, locations, transfers, retention and disposal, including logs and recovery destinations. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Applies to deployment, repair and rollback. Release owners bind the reviewed revision, inputs, dependencies and exact saved artefact to the change decision. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Applies after changes and at the agreed interval. Service owners compare expected inventory and configuration, track drift and recheck stale or failed evidence. |

## Current operating candidate

Use the [resource standard](../../standards/management-groups-subscriptions.md), [operating pattern](../../patterns/governance/managementgroups-standard.md) and [runbook](../../runbooks/management-groups-subscriptions-operations.md).
These are guidance, with untested operator checks. They create no standalone Terraform deployment.
The profile places one pilot subscription under a reviewed parent. It does not implement subscription vending.

`assignmentScopeValidation: DoNotValidate` is a preview destination-move option in the linked source.
Confirm the current supported API and client before choosing it. No production support or executed move is implied.
If support or the exemption cannot be verified, pause the move. Agree another supported destination-policy procedure with the policy owner.
Retain narrow assignment references, expiry, compensating controls and the post-move removal or renewal check.

## Outcome links to canonical requirements

These links relate platform outcomes to service controls. They do not replace the canonical requirement wording.

| Outcome | Related MGS-STD controls | Evidence owner and remaining check |
| --- | --- | --- |
| MG-REQ-001 | 003, 008, 009 | Governance owner checks inherited policy, hierarchy rationale and target access. |
| MG-REQ-002 | 001, 002, 006, 009, 010 | Identity owner tests approved and denied changes, transfers and emergency access. |
| MG-REQ-003 | 007, 010 | Platform owner verifies placement, vending and retirement records. Vending remains outside the placement candidate. |
| MG-REQ-004 | 004 | Recovery owner rehearses reconciliation from retained configuration. |
| MG-REQ-005 | 011 | FinOps owner reconciles subscription ownership, allocation and costs. |
| MG-REQ-006 | 005, 006 | Operations owner verifies activity export, health alerts and privileged-change response. |

Read IDs in the [canonical standard](../../standards/management-groups-subscriptions.yaml). No test result or acceptance is implied.

## Promotion gates and acceptance

All gates are open.

| Gate | Evidence needed |
| --- | --- |
| Design | Sources opened and checked, and requirements and gaps reviewed. |
| Architecture approval | Hierarchy, threat model, trade-offs and responsibilities accepted. |
| Deployable | Module choice, versions, permissions, import and rollback proven. |
| Environment verification | Actual placement, access, settings, log export and alerts verified under separate authority. |

## Validation checklist

- [ ] Open each cited source and confirm it supports its statement.
- [ ] Agree the hierarchy, names, default group and owners.
- [ ] Test access allowed and denied, including each automation identity.
- [ ] Test that group creation is refused without authorisation.
- [ ] Test default placement and the default group baseline.
- [ ] Test a change and its rollback in the test branch.
- [ ] Confirm destructive plans are blocked.
- [ ] Test redeployment from source control.
- [ ] Test activity log export and each recommended alert.
- [ ] Exercise vending, move and retirement, including data export.

## Open items

| ID | Gap and action | Owner |
| --- | --- | --- |
| MG-OPEN-001 | Confirm hierarchy, names and default placement. | Governance and platform |
| MG-OPEN-002 | Confirm the billing agreement, who may create subscriptions and the default number allowed per billing account (unverified). | Billing |
| MG-OPEN-003 | Assess module options and prove rollback. | Engineering |
| MG-OPEN-004 | Verify charges, metadata encryption, private access, service levels, restore of deleted groups and sovereign cloud differences. | Evidence verifier and platform |
| MG-OPEN-005 | Render and inspect the diagram, and rehearse the existing operating runbook. | Platform and operations |
| MG-OPEN-007 | Verify pipeline credential support and the destroy behaviour of the chosen provider or module. | Evidence verifier and engineering |
| MG-OPEN-008 | Name owners for automation identities, emergency access and alerts. | Security and platform |
| MG-OPEN-009 | Design and test enforcement of the default group baseline. | Platform and security |
| MG-OPEN-010 | Verify and test role assignment conditions for the vending identity. | Security and engineering |
| MG-OPEN-011 | Verify the access needed for the management group diagnostic setting and for budgets. Name who holds each first-time setup role. | Evidence verifier and platform |

## Related artefacts and sources

Microsoft Learn sources, quoted in the facts file:

- [MG-SRC-001] [Management groups overview](https://learn.microsoft.com/azure/governance/management-groups/overview)
- [MG-SRC-002] [Subscription considerations](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-subscriptions)
- [MG-SRC-003] [Protect the resource hierarchy](https://learn.microsoft.com/azure/governance/management-groups/how-to/protect-resource-hierarchy)
- [MG-SRC-004] [Management group design](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)
- [MG-SRC-005] [Subscription vending](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/subscription-vending)
- [MG-SRC-006] [Cancel your Azure subscription](https://learn.microsoft.com/azure/cost-management-billing/manage/cancel-azure-subscription)
- [MG-SRC-007] [Cost Management and Billing overview](https://learn.microsoft.com/azure/cost-management-billing/cost-management-billing-overview)
- [MG-SRC-008] [Azure Blueprints overview](https://learn.microsoft.com/azure/governance/blueprints/overview)
- [MG-SRC-009] [Reliability in Azure Resource Manager](https://learn.microsoft.com/azure/reliability/reliability-resource-manager)
- [MG-SRC-010] [Manage management groups](https://learn.microsoft.com/azure/governance/management-groups/manage)
- [MG-SRC-011] [Transfer a subscription to another directory](https://learn.microsoft.com/azure/role-based-access-control/transfer-subscription)
- [MG-SRC-012] [Troubleshoot Azure RBAC limits](https://learn.microsoft.com/azure/role-based-access-control/troubleshoot-limits)
- [MG-SRC-013] [Microsoft Entra ID Governance licensing](https://learn.microsoft.com/entra/id-governance/licensing-fundamentals)
- [MG-SRC-014] [Activity log](https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log)
- [MG-SRC-015] [Azure Monitor cost and usage](https://learn.microsoft.com/azure/azure-monitor/fundamentals/cost-usage)
- [MG-SRC-016] [Management group template reference](https://learn.microsoft.com/azure/templates/microsoft.management/managementgroups)
- [MG-SRC-017] [Management group subscription template reference](https://learn.microsoft.com/azure/templates/microsoft.management/managementgroups/subscriptions)
- [MG-SRC-018] [Management group settings template reference](https://learn.microsoft.com/azure/templates/microsoft.management/managementgroups/settings)
- [MG-SRC-019] [Subscription alias template reference](https://learn.microsoft.com/azure/templates/microsoft.subscription/aliases)
- [MG-SRC-022] [Elevate access](https://learn.microsoft.com/azure/role-based-access-control/elevate-access-global-admin)
- [MG-SRC-023] [Azure Blueprints retirement](https://learn.microsoft.com/azure/governance/blueprints/blueprint-retirement)
- [MG-SRC-024] [Manage Azure subscription policies](https://learn.microsoft.com/azure/cost-management-billing/manage/manage-azure-subscription-policy)
- [MG-SRC-025] [Delegate Azure access management](https://learn.microsoft.com/azure/role-based-access-control/delegate-role-assignments-overview)
- [MG-SRC-026] [Configure Microsoft Entra diagnostic settings](https://learn.microsoft.com/entra/identity/monitoring-health/howto-configure-diagnostic-settings)
- [MG-SRC-027] [Roles and permissions in Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/fundamentals/roles-permissions-security)

Repository sources:

- [MG-SRC-020] [Resource coverage register](../../resource-coverage.yaml).
- [MG-SRC-021] [Template](../../../template/reference-architecture-template.md),
  [ADR catalogue](../../standards/decisions/README.md) and
  [diagram standard](../../diagrams/README.md).
