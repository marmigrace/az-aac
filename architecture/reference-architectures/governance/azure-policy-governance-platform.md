---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Policy governance platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Governance (security, identity, networking and management dependencies) |
| Owner | Policy platform owner, unassigned |
| Last reviewed | Repository context 2026-12-08, no independent review |

## Business need and platform outcome

This design describes a shared Azure Policy service. Teams use it to define,
assign, review and report rules for Azure resources.

Read it if you own governance rules, or the Azure scopes they apply to. First,
decide who owns each rule, where it applies, and whether it only reports or
also blocks or changes resources. Then follow [Start here](#start-here).

The approved program requests a reusable Azure Policy governance capability
(POL-SRC-001). This is not a workload design. It does not claim that policy
gives complete compliance. The estate, sponsor, existing controls, business
outcomes and target state are unverified.

Four terms are used throughout (POL-SRC-004):

- A **policy definition** is one rule. Its **effect** is what happens when a
  resource matches the rule.
- An **initiative** is a group of definitions managed as one item.
- An **assignment** applies a definition or initiative to a scope.
- A **scope** is a management group (a container for subscriptions),
  subscription, resource group or resource.

## Applicability and boundaries

Use this design for Azure resource governance where scope owners can agree what
each rule is for. Azure Policy does not replace identity authorisation, network
controls, pre-deployment checks or security review.

These are outside this platform:

- non-Azure assets
- workload-specific design
- implementation of policy as code (rules kept and tested as source files)

The platform depends on a management group hierarchy, identity, connectivity,
telemetry and change processes that others supply. Their availability, service
limits, regional applicability, version compatibility and ownership require
verification. No existing environment or target deployment is evidenced.

## Start here

> **Warning:** Azure Blueprints (Preview) retires on 31 January 2027. If you
> assign policy through it, read [Azure Blueprints retirement](#azure-blueprints-retirement)
> first. Content you do not export is permanently deleted.

These steps are recommended. They have not been run for this repository.

1. List the management groups, subscriptions and resource groups in question.
   Done when each one has a named scope owner.
2. Name the people and access in [Roles and access](#roles-and-access). Done
   when someone can create assignments on a test scope.
3. Pick one definition with an `audit` or `auditIfNotExists` effect. A built-in
   definition is the quickest. Done when its owner agrees what it should flag.
4. Prepare a test scope with one resource that breaks the rule and one that
   meets it.
5. [Assign the definition](https://learn.microsoft.com/en-us/azure/governance/policy/assign-policy-portal)
   to the test scope only. Microsoft advises using an initiative even for one
   definition, unless you need to evaluate it on its own (POL-SRC-004).
6. [Read the compliance result](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/get-compliance-data)
   under **Policy**, then **Compliance**. It worked when the first resource
   shows **Non-compliant** and the second shows **Compliant**.
7. Widen the scope in stages, as in [Roll out a change](#roll-out-a-change).
8. Only after impact review, consider `deny`. It worked when a request that
   breaks the rule is refused with `403 (Forbidden)` (POL-SRC-009).

Results are not immediate (POL-SRC-010):

- A new assignment takes about five minutes to apply. Evaluation then starts,
  with no predefined completion time.
- A created or updated resource shows its result after about 15 minutes.
- Every assignment is re-evaluated once every 24 hours.

### Roles and access

All roles are recommended, not assigned. Your organisation names the people.
Give only the minimum access each task needs (POL-SRC-004).

| Role | Decides or does | Azure access | Needed at |
| --- | --- | --- | --- |
| Policy owner (policy platform owner) | Rules, effects, rollout and the service contract. | Resource Policy Contributor covers most policy operations (POL-SRC-004). | All steps. |
| Governance owner | Control intent and escalation, with the security owner. | Read access. | Steps 3 and 8. |
| Scope owner (resource or workload owner) | Impact and remediation of their resources. | Reader sees policy results. Contributor might trigger remediation but cannot create or update definitions or assignments (POL-SRC-004). | Steps 1, 4, 6 and 7. |
| Hierarchy owner (landing zone owner) | Management group structure and placement. | Not specified here. | Step 1. |
| Identity owner | Administrator, reviewer and assignment identity access. | User Access Administrator is needed to grant roles to an assignment identity (POL-SRC-004). | Step 2, and before any remediating effect. |
| Security owner | Threats, controls and exemptions. | Exemption write access, if they create exemptions (see [Exclusions and exemptions](#exclusions-and-exemptions)). | Steps 3 and 8. |
| Risk owner | Approves exceptions. | Not specified here. | Exceptions. |
| Network, operations, engineering and finance owners | Paths, incidents and recovery, code and tests, and cost. | Not specified here. | Steps 7 and 8, and operations. |

### Platform service contract

| Element | Recommended interface or gap | Owner and evidence |
| --- | --- | --- |
| Consumers | Platform and scope owners request control coverage, review compliance and raise exceptions. Operators manage definitions and assignments. Portal, API and tool versions and eligibility are TBD. | Policy owner and scope owners. Agreement missing. |
| Variants and prerequisites | Options are a shared baseline with scoped variants, or delegated controls. Consumers provide resource inventory, scope, control needs and contacts. Hierarchy and access are external. | Governance and hierarchy owners. Capability and scope unverified. |
| Expectations | Coverage, compliance freshness, availability, incident response, recovery, support hours and exception review targets are TBD. | Policy owner. No agreement. |
| Responsibilities | The platform recommends the control lifecycle and reporting. Scope owners validate impact and remediate resources. Identity, security and operations provide dependencies. Provider escalation is TBD. | Roles recommended, not assigned. |

## Requirements and traceability

Requirements are design needs derived from the program. They are not approved
enterprise requirements. Acceptance criteria, authority and control scope need
owner agreement. Source IDs are listed in the
[appendix](#appendix-sources-and-records).

| Requirement | Source and design response | Acceptance and validation gap |
| --- | --- | --- |
| POL-REQ-001: offer scoped control definitions, assignments and compliance visibility. | POL-SRC-001, POL-SRC-004. POL-DEC-001. | Scope, effects and consumers TBD. Review inventory and representative evaluation with the policy owner. |
| POL-REQ-002: protect management and evidence paths. | POL-SRC-001, POL-SRC-003. POL-DEC-002, POL-DEC-006. GR-001 and GR-002 conditionally. | Access and path criteria TBD. Security and network owners test allow, deny and flows. |
| POL-REQ-003: operate, recover and change the service. | POL-SRC-001. POL-DEC-003. | Recovery, availability and response targets TBD. Operations to exercise recovery and routing. |
| POL-REQ-004: manage evaluation scale and platform cost. | POL-SRC-001, POL-SRC-003. POL-DEC-004. GR-003 where applicable. | Coverage, capacity and cost criteria TBD. Owners assess limits, test and reconcile. |
| POL-REQ-005: trace guardrails, exceptions and evidence. | POL-SRC-001 to POL-SRC-003. POL-DEC-005. | Control equivalence, acceptance and evidence TBD. Engineering and security review. |

All requirements are affected by the pattern and deployment gaps below.

## Platform architecture

### Topology and flows

**Azure Policy logical view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-policy-governance-platform-logical.mmd). Visual inspection remains open.

```mermaid
flowchart LR
  author["Policy author"]
  reviewer["Independent change reviewer"]
  subgraph gov["Governance administration boundary"]
    definition["Versioned policy definition or initiative"]
    assignment["Policy assignment and scope"]
    exception["Optional: approved exemption"]
    identity["Optional: remediation managed identity"]
  end
  subgraph workload["Governed resource boundary"]
    caller["Deployment caller"]
    evaluate["Azure Policy evaluation"]
    resources["Azure resources"]
  end
  ops["Compliance reviewer and responder"]
  author -->|"propose reviewed definition"| definition
  reviewer -->|"approve effect, scope and change"| assignment
  definition -->|"assign"| assignment
  assignment -->|"apply effect"| evaluate
  exception -.->|"approved scoped waiver"| evaluate
  caller -->|"submit create, update or applicable delete"| evaluate
  evaluate -->|"allow or deny applicable request"| resources
  evaluate -->|"compliance record"| ops
  assignment -.->|"optional modifying effect"| identity
  identity -.->|"approved remediation using scoped grants"| resources
  ops -->|"verify actual resource settings"| resources
```

The caller's request is evaluated against an assignment. A separate, scoped identity performs remediation when required. A compliance record alone is not proof of enforcement. Dashed paths are optional.

**Azure Policy deployment view.** Guidance, 12 December 2026. [Editable source](../../diagrams/azure-policy-governance-platform-deployment.mmd). Visual inspection remains open.

```mermaid
flowchart TB
  pipeline["Reviewed governance deployment pipeline"]
  subgraph tenant["Microsoft Entra tenant"]
    subgraph hierarchy["Governance hierarchy"]
      definitions["Higher-scope definitions and initiatives"]
      parent["Parent assignments"]
      subgraph test["Canary management group"]
        trial["Trial assignment"]
        canary["Canary subscription and test resources"]
      end
      subgraph prod["Approved workload management group"]
        live["Enforced assignment"]
        sub["Workload subscription"]
        exception["Optional: scoped time-bound exemption"]
      end
    end
    identity["Optional: assignment managed identity"]
    control["Azure Policy and Policy Insights"]
  end
  records["External: controlled evidence and incident routing"]
  pipeline -->|"publish reviewed policy"| definitions
  definitions -->|"reference"| trial
  definitions -->|"reference approved revision"| live
  parent -->|"inherit"| canary
  parent -->|"inherit"| sub
  trial -->|"evaluate and test"| canary
  live -->|"enforce within supported scope"| sub
  exception -.->|"exception to named assignment"| live
  live -.->|"managed identity for remediation"| identity
  identity -.->|"approved repair at target scope"| sub
  control -->|"compliance and event evidence"| records
```

The canary and workload branches inherit parent assignments. A staged assignment and an approved exemption do not cancel other inherited policies. Scope placement, managed identity grants and telemetry are adopter decisions. No deployed configuration is shown.

Recommended logical flow:

1. Authorised operators cross the identity boundary to manage definitions and
   assignments.
2. Scope owners submit resources within governed scopes.
3. Azure Policy evaluates them against assigned definitions and reports
   compliance to authorised reviewers (POL-SRC-004).
4. Owners investigate results, agree exceptions and remediate through
   separately controlled processes.

Policy configuration and evidence cross an operational boundary to change and
incident systems. Exact integration and data paths are unverified. Nothing here
establishes a live assignment or complete coverage.

Evaluation runs when (POL-SRC-004, POL-SRC-010):

- a resource in scope is created or updated
- a policy or initiative is newly assigned, or an assigned one is updated
- an exemption is created, updated or deleted
- the 24-hour cycle runs
- someone starts an on-demand scan of a subscription or resource group

Not all resource providers support on-demand scans. A management group
assignment evaluates only resources at subscription or resource group level.

### Components, standards and interfaces

| Building block | Role and requirement | Interface, dependency and owner gap |
| --- | --- | --- |
| Definitions and assignments | Express and scope controls, POL-REQ-001 and POL-REQ-005. | Azure Policy management interfaces. Policy owner to verify versions, effects, supported scope and control mapping. |
| Compliance view | Review evaluation, POL-REQ-001 and POL-REQ-003. | Authorised reporting and inventory. Freshness target, interpretation and operational workflow TBD. |
| Control catalogue and exception record | Recommended traceability, POL-REQ-005. | Versioned repository and owner-approved process. Catalogue authority, exception process and evidence TBD. |
| Assignment managed identity | Azure identity that makes changes for `modify` and `deployIfNotExists` assignments, POL-REQ-002. | Needed only for those effects (POL-SRC-007). Identity owner to agree roles. |
| Identity, telemetry and deployment | External dependencies, POL-REQ-002 to POL-REQ-004. | Access, monitoring, protected state and change tooling. Enterprise owners and compatibility TBD. |

Use the [Azure Policy resource standard](../../standards/azure-policy.md) for the operating candidate.

### Enterprise integration

| Area | Boundary and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Hierarchy owner supplies scopes and inventory. Policy owner recommends assignment boundaries. Scope owners assess impact. See the [management groups design](management-groups-subscriptions-platform.md) and its [test branch promotion order](management-groups-subscriptions-platform.md#testing-and-rolling-back-hierarchy-changes). | Placement, inherited coverage and scope access unverified. |
| Identity | Identity owner supplies administrator and reviewer access. Policy owner defines role needs. | Privilege, lifecycle, emergency access and review unverified. |
| Networking | Network owner supplies operator and evidence paths. Policy owner documents flows. | GR-001 applies to relevant networks and supported dependencies, not automatically to every management endpoint. Service support unverified. |
| Governance | Security and governance owners agree controls, effects, exemptions and escalation. Scope owners remediate their resources. | Exception authority and coverage unverified. |
| Monitoring | Operations supplies incident and telemetry integration. Policy owner defines signals. | Routing, retention and monitoring capability unverified. |

## Technical design and decisions

All decisions below are community recommendations. They are not Microsoft
mandates or accepted architecture decision records (ADRs). The
[ADR catalogue](../../standards/decisions/README.md) lists policy, hierarchy and
identity decisions as candidates. No governance ADR is recorded.
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
is Recommended. It is relevant only to applicable network dependencies and is
not an accepted organisation-wide topology.

| Decision | Requirements | Recommendation, rationale and trade-off | Owner and status |
| --- | --- | --- | --- |
| POL-DEC-001 | POL-REQ-001, POL-REQ-005 | Version control intent and choose scope and effect per control. Start by observing, and expand only after impact review. Safer rollout trades speed for feedback. | Policy and governance owners. Recommended. |
| POL-DEC-002 | POL-REQ-002 | Separate change, review and resource-owner access. Restrict who can create exemptions. Protect evidence and paths. More roles add administration. | Security and identity owners. Recommended. |
| POL-DEC-003 | POL-REQ-003 | Keep definitions, assignments, exemptions and procedures as code with manual review, and test restoration before relying on it. Restoring definitions alone may not restore assignment state. | Operations owner. Recommended. |
| POL-DEC-004 | POL-REQ-004 | Check object limits, evaluation load and cost drivers before expansion. Keep capacity headroom only when agreed. | Policy and finance owners. Recommended. Load at your scale is unverified. |
| POL-DEC-005 | POL-REQ-005 | Pair policy with pre-deployment and manual evidence. Independently review control coverage and exceptions. Multiple checks add maintenance. | Engineering and security owners. Recommended. |
| POL-DEC-006 | POL-REQ-002, POL-REQ-003 | Decide whether Policy may change resources at all. Default to no until the [conditions below](#effects-that-change-resources) are met. Manual remediation is slower. | Policy, identity and security owners. Recommended. |

### Choose an effect

| Aim | Effect or setting | What happens |
| --- | --- | --- |
| Observe | `audit`, `auditIfNotExists` | Reports non-compliance. `auditIfNotExists` checks a related resource. Microsoft advises starting here (POL-SRC-004). |
| Observe an enforcing assignment | `enforcementMode` set to `DoNotEnforce` | Evaluates compliance without enforcing the effect on create or update. Writes no Activity log entry for it (POL-SRC-007). |
| Staged enrolment (preview) | `enforcementMode` set to `Enroll` | Enforce on enrolled scopes or resources. Unenrolled resources normally have compliance records without enforcement. See POL-SRC-017. Not selected for production here. |
| Block | `deny`, `denyAction` | `deny` refuses a create or update. `denyAction` currently supports only the delete action, with important cascade limits (POL-SRC-009, POL-SRC-018). |
| Change | `modify`, `append`, `deployIfNotExists` | Alters the request or resource, or deploys related resources (POL-SRC-004, POL-SRC-009). |
| Switch off | `disabled` | The rule is not evaluated (POL-SRC-009). |

This is not the full effect list. Check
[effect basics](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-basics)
before using another. A `deny` assignment also marks matching existing resources
non-compliant (POL-SRC-009). Setting an enforcing effect can break existing
automation (POL-SRC-004).

> **Warning:** `DoNotEnforce` does not stop remediation. A remediation task for
> `deployIfNotExists` can still be started and can change resources
> (POL-SRC-007).

**Deletion coverage:** `denyAction` does not block resource removal during
subscription deletion. Resource group deletion protection depends on indexed
resources and the configured cascade behaviour. Protection of a child or
extension resource does not stop deletion through its parent
([denyAction](https://learn.microsoft.com/azure/governance/policy/concepts/effect-deny-action)).
Test each deletion path separately. Do not count this effect as a backup,
retention or subscription-cancellation control.

**Enrolment preview:** Microsoft's [enrolment structure](https://learn.microsoft.com/azure/governance/policy/concepts/enrollment-structure)
describes a distinct enforcement path. Verify the effective enrolment scope,
definition reference IDs, selectors and any configured behaviour for unenrolled
resources. Do not use a compliance result to infer enrolment. Use the existing
staged `DoNotEnforce` and `Default` approach until preview adoption is separately
approved and provider compatibility is proved. Never change a production
assignment to preview enrolment merely to stage a rollout.

### Effects that change resources

`modify` and `deployIfNotExists` assignments need a managed identity to
remediate (POL-SRC-007). A **remediation task** applies the change to existing
non-compliant resources. Before allowing either effect:

- Agree who owns each assignment identity and each remediation task.
- Grant only the roles needed, at the narrowest scope that works
  (POL-SRC-011). One identity per assignment is recommended where practical.
- Grant and check roles. Only the portal grants the listed roles automatically.
  With any other method, grant them by hand. Even with the portal, grant them by
  hand for resources outside the assignment scope, or for roles added to the
  definition later (POL-SRC-011).
- Recheck access after editing a definition. The edit does not update the
  assignment identity or its roles (POL-SRC-011). Policy evaluation uses the
  caller's identity for the initiating API request, while deployment or
  modification by the assignment uses its managed identity. Test both paths.
  A successful evaluation is not proof that the assignment can remediate.
  Keep manual remediation authority separate from the observation-only stage.
- Review who can edit the definition. Inference: they can change what the
  identity deploys.
- Agree how to reverse the change. Disabling the policy is not a rollback of
  changes already made. No rollback procedure is verified.

For `modify`, an alias must be modifiable for the request API version and the
operation must use the correct token type. Otherwise the configured conflict
effect applies. Microsoft's [modify effect guidance](https://learn.microsoft.com/azure/governance/policy/concepts/effect-modify)
also describes skipped changes for omitted nested properties. Test actual
Terraform and portal request shapes, conflicting assignments, existing
resources and post-remediation resource state. An audit conflict effect can
leave a change unapplied. A deny conflict effect can block an otherwise
legitimate request. Choose the behaviour explicitly and record the residual
risk rather than assuming automatic correction.

### Roll out a change

A deny inherited from a parent scope still applies, whatever a child assignment
says. Trial on a limited scope. Microsoft's
[safe deployment guidance](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/policy-safe-deployment-practices)
(POL-SRC-012) uses these tools:

- **Resource selectors** limit an assignment by resource location or type, then
  widen in stages (POL-SRC-007).
- **Effect overrides** change the effect on an assignment without editing the
  definition (POL-SRC-007).

1. For `deny` or `append`, assign with the effect overridden to `audit` on the
   least critical resources.
2. For `modify` or `deployIfNotExists`, assign with `DoNotEnforce` on the least
   critical resources.
3. Check compliance results and application health. Stop if either is not as
   expected.
4. Widen the selectors one stage at a time, repeating step 3.
5. Once all stages pass, turn on enforcement for the first stage only. Test it,
   then widen again.

To roll back (recommended), return to `audit` or `DoNotEnforce`, or narrow the
selectors. Then restore the previous definition from source control. This does
not undo changes already made to resources.

**Definition versions.** Policy assignments use the latest state of their
definition when evaluating (POL-SRC-004). An in-place edit can therefore reach
every assignment of it. An assignment also has a `definitionVersion` property
(POL-SRC-007):

- By default it takes the latest major version, with its minor and patch changes.
- It can be held to a minor version (`#.#.*`). Patch changes are always taken.
- Overriding the version in stages works for built-in definitions and
  initiatives only, not custom ones.
- The portal labels the field **Version (preview)** (POL-SRC-015).

For a custom definition, trial a change as a separate definition on a limited
scope before editing one in use. After the trial passes, move assignments to the
new version in stages. How version pinning protects an in-place custom edit is
unverified.

### Alternatives and variants

| Option | Requirement and decision | Fit and trade-off |
| --- | --- | --- |
| Shared baseline plus scoped variants | POL-REQ-001, POL-REQ-005, POL-DEC-001 | Recommended starting point for common governance. Scope mistakes can have broad impact. |
| Delegated scope-specific controls | POL-REQ-001, POL-REQ-005, POL-DEC-001 | Pick when scopes have distinct ownership. Risks duplication and inconsistent coverage. |
| Manual review only | POL-REQ-001, POL-REQ-005, POL-DEC-005 | Useful for unsupported or narrow controls. Weaker repeatability and slower feedback. Not a substitute for agreed automated controls. |

Microsoft recommends creating definitions at a higher level, such as a
management group, and assigning at the next child level (POL-SRC-004).

### Exclusions and exemptions

Azure Policy is an explicit deny system. An assignment at a child scope cannot
relax a deny inherited from a parent (POL-SRC-004). Choose one of these, at the
narrowest scope that works, and record it as an exception:

| Mechanism | What it is | Use when |
| --- | --- | --- |
| Exclusion (`notScopes`) | A list on the assignment of scopes or resources it does not evaluate (POL-SRC-007). It has no expiry field. | The scope is permanently outside the rule by design. |
| Exemption | A separate object on the exempted scope or resource that names the assignment (POL-SRC-006). It can name particular definitions in an initiative and can expire. | The exception is time-bound or specific. Recommended default. |

About exemptions (POL-SRC-006):

- Set `expiresOn`. It is optional, so Azure does not force an end date. After it,
  the object stays but is no longer honoured.
- Choose a category: `Mitigated` (the intent is met another way) or `Waiver`
  (non-compliance is temporarily accepted).
- The creator needs `Microsoft.Authorization/policyExemptions/write` on the
  scope, and `exempt/Action` on the assignment.
- Identity-based selectors can let a user, managed identity, service principal
  or security group bypass enforcement. Restrict creation and membership,
  require expiry and independently review effective permissions. Exempted
  resources contribute to reported compliance without being evaluated normally.
  Report exempt, compliant, non-compliant, unknown and not applicable separately.
- The `assignmentScopeValidation` property normally checks that an exemption
  is within the assignment scope. `DoNotValidate` is a preview option for a destination-scope
  exemption before a subscription move. Use it only for a reviewed move,
  with the specific assignment and definition references, expiry, compensating
  controls and a post-move removal or renewal decision (POL-SRC-006).

**When a deny blocks urgent work.** Recommended: create a short exemption on the
affected resource or resource group. If that is not enough, set the assignment
to `DoNotEnforce`, which affects its whole scope. Other deny assignments still
apply. Restore enforcement afterwards. Your organisation names who may authorise
this. The delay before the change takes effect is unverified.

### Azure Blueprints retirement

Azure Blueprints (Preview)
[retires on 31 January 2027](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview)
(POL-SRC-005). The
[retirement timeline](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement)
(POL-SRC-008) is:

- Since 31 October 2026, definitions cannot be modified and new assignments
  cannot be made.
- From 31 December 2026, existing assignments cannot be modified.
- On 31 January 2027, definitions, versions and assignments that were not
  exported are permanently deleted and cannot be recovered.
- Also on that date, blueprint locks ("Do Not Delete" and "Read Only") stop
  working. Resources created through blueprints remain.

Export now. Estates that assign policy through Blueprints must export and
migrate first. Follow the dated steps in
[Azure Blueprints migration](../management/arm-bicep-deployment-platform.md#azure-blueprints-migration).

## Security and threat model

No threat model or risk acceptance is evidenced. The security owner is to assess
assets (definitions, assignment scope, compliance results and exception
records), identity, management and reporting boundaries, and external flows.

| Risk | Requirement and control | Recommended mitigation and owner | Evidence and residual risk |
| --- | --- | --- | --- |
| POL-RISK-001: unauthorised assignment change, exemption or scope bypass | POL-REQ-002, POL-REQ-005. GR-001 and GR-002 as applicable. | Least privilege, independent change review, inventory reconciliation and [change detection](#detect-changes). Identity and policy owners. | Access and drift tests missing. Privileged misuse remains. Acceptance unverified. |
| POL-RISK-002: misleading compliance or unmanaged resources | POL-REQ-001, POL-REQ-005. GR-001 to GR-003 by resource. | Compare inventory, scope, control intent and results, including exempt and excluded items. Policy and scope owners. | Coverage, evaluation and exception tests missing. Gaps may remain undetected. |
| POL-RISK-003: exposure or loss of evidence | POL-REQ-002, POL-REQ-003. GR-001 and GR-002 for selected storage and paths. | Restrict access, protect transport and storage, exercise recovery. Security and operations owners. | Controls and recovery evidence missing. Residual risk owner and acceptance TBD. |
| POL-RISK-004: over-privileged or misused assignment identity | POL-REQ-002. POL-DEC-006. | Meet [Effects that change resources](#effects-that-change-resources). Review role grants. Remove them when no longer needed. Identity owner. | No role review or test. A standing privileged identity can change resources. |

### Detect changes

The Azure Activity log records create, update and delete operations on Azure
resources. Azure keeps entries for 90 days, then deletes them (POL-SRC-013).
Recommended:

- Export it with a diagnostic setting on the highest management group used,
  and one on each subscription you monitor. Select all categories if you need
  every subscription event. The management group setting covers that group and
  the management groups under it. It does not capture every subscription event,
  even on the root management group. Expect duplicate events where both send
  the same event to one destination. Keep the subscription settings
  (POL-SRC-013).
- Alert on writes and deletes of definitions, assignments, exemptions and
  related role assignments.
- Keep the exported records where policy operators cannot delete them.

## Pattern selection

The [audit-only pattern](../../patterns/governance/policy-standard.md) exists as operating guidance. It supplies no Terraform root. POL-REQ-001 to POL-REQ-005 still need a
selected golden (approved, reusable) component. The `policy-guardrails` module is
planned (POL-SRC-002). Engineering must define scope, inputs, tests and
compatibility before use.

## Well-Architected Framework and evidence

This is a platform view against the Azure Well-Architected Framework (WAF), not
certification. The cited sources support the stated product behaviour, not the
recommendations. Other behaviour, limits and availability require primary-source
verification. The
[Microsoft WAF pillar overview](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
is a framework reference. It was opened and checked 2026-12-08.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | POL-REQ-003, POL-DEC-003 | Recoverable configuration reduces change risk. Recovery sequence and targets untested. |
| Security | POL-REQ-002, POL-REQ-005, POL-DEC-002, POL-DEC-005, POL-DEC-006 | Separation reduces privilege exposure but increases access administration. Threat review missing. |
| Cost Optimization | POL-REQ-004, POL-DEC-004 | Shared governance reduces duplicated effort. Cost drivers below are not estimated. |
| Operational Excellence | POL-REQ-001, POL-REQ-003, POL-REQ-005, POL-DEC-001, POL-DEC-003, POL-DEC-005 | Staged changes reduce disruption but delay broad coverage. Candidate runbook exists. Rehearsal and adopted ownership remain open. |
| Performance Efficiency | POL-REQ-004, POL-DEC-004 | Documented limits are below. Evaluation time at your scale needs measuring. |

The [Azure Policy standard](../../standards/azure-policy.md) exists
([standards index](../../standards/README.md)).

**Limits** (POL-SRC-004). Recheck them before design sign-off.

| Object | Maximum |
| --- | --- |
| Policy definitions per management group or subscription | 500 |
| Initiative definitions per management group or subscription | 200 |
| Initiative definitions per tenant | 2,500 |
| Policy or initiative assignments per scope | 200 |
| Exemptions per scope | 1,000 |
| Exclusions per assignment | 400 |
| Resources per remediation task | 50,000 (default 500, POL-SRC-011) |

**Cost drivers.** Amounts are unverified inputs your organisation supplies.

- Azure Policy has no charge for use with Azure resources (POL-SRC-014).
- Machine configuration on Azure Arc-enabled servers can be a paid purchase,
  depending on licensing (POL-SRC-016).
- Resources that remediation deploys, and the data they send to logging.
- Retaining exported records. Activity log retention beyond 90 days in Log
  Analytics is charged (POL-SRC-013).
- People's time for reviewing results and exemptions.

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility and gap |
| --- | --- | --- |
| Onboarding | Inventory scope and controls, agree access and test representative resources. | Scope owner supplies inventory and contacts. Candidate runbook exists. Acceptance and rehearsal remain open. |
| Operations | Review results, failed changes, drift, capacity and incident routing. | Scope owner investigates and remediates. Telemetry, support and escalation targets missing. |
| Change and recovery | Assess effect and scope impact. Version changes, test staged rollout and rollback. Preserve prior configuration and assignment inventory. | Consumers test impact. Operations verify restore and communicate. Some effects or remediation may make lasting changes that need separate recovery. Procedures unverified. |
| Exceptions and deprecation | Record scope, rationale, risk, compensating controls, owner, approval evidence and review or expiry. Notify and plan replacement before retirement. | Risk owner approves. Consumers migrate. Authority, notice period and evidence missing. No exception is approved here. |
| Offboarding | Remove authorised access, assignment identity roles and scoped configuration only after impact and retention review. | Scope and records owners authorise handover and disposal. Evidence missing. |

## Deployment and guardrails

No runnable governance root was identified. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
builds the documented network composition. It supplies no Policy governance deployment. POL-SRC-002 lists a planned flat
`policy-guardrails` module. It is not an entrypoint. Cross-domain composition
belongs in the landing zone. Provider versions, inputs, state and backend
ownership, dependency ordering and migration are unverified. The engineering
owner is to define and test them. POL-REQ-001 to POL-REQ-005 all depend on this
gap.

**No control exists for this platform.** Guardrails (GR) are this repository's
rules for resources. The existing code checks particular resources only. Use it
as a worked example, not as coverage. Guardrails apply only to the resources
and paths actually in scope. Applying a guardrail here does not mean each Azure
Policy service endpoint supports configurable networking or encryption.

The [coverage register](../../standards/all-resources/coverage.yaml) records
partial, resource-specific controls for Azure Container Registry (ACR), virtual
network (VNet), Azure Kubernetes Service (AKS), PostgreSQL flexible server and
Event Hubs. The examples below use Checkov and Open Policy Agent (OPA), which
check plans before deployment, and Azure Policy definitions.

> **Warning:** the repository's Azure Policy definitions default to `Audit`.
> Assigned as written, they block nothing. An owner must set `Deny` after impact
> testing.

- [GR-001](../../standards/all-resources/GR-001-network-isolation.md), network
  paths (POL-REQ-002):
  [Checkov](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py),
  [OPA](../../../infra/policy-as-code/opa/acr/GR_001.rego),
  [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego),
  [definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json).
  Checks ACR public access only. No end-to-end network, DNS or platform
  coverage. Network and policy owners to assess.
- [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md)
  (POL-REQ-002):
  [Checkov](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py),
  [OPA](../../../infra/policy-as-code/opa/acr/GR_002.rego),
  [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego),
  [definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json).
  Checks the ACR admin account only, not TLS or encryption. Security and policy
  owners to assess actual paths.
- [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), tags
  (POL-REQ-004, POL-REQ-005). For ACR:
  [Checkov](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py),
  [OPA](../../../infra/policy-as-code/opa/acr/GR_003.rego),
  [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego),
  [definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json).
  For VNet:
  [Checkov](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py),
  [OPA](../../../infra/policy-as-code/opa/vnet/GR_003.rego),
  [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego),
  [definition](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json).
  Checks tag presence only. Values and attribution are not assured. Finance,
  engineering and policy owners to assess applicable resources.

See [ACR limitations](../../../infra/policy-as-code/ACR.md) and
[VNet limitations](../../../infra/policy-as-code/VNet.md). Casing, whitespace,
unknown inputs and Azure evaluation differ. Definitions are not assignments.
Assignments are unverified, and so is custom evaluation in Azure. No control
tests were run for this design. Revision, command, date and result evidence are
missing. Engineering owns pre-deployment implementation and tests. The policy
owner owns definition and environment-specific assignment evidence.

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

Use the [resource standard](../../standards/azure-policy.md), [operating pattern](../../patterns/governance/policy-standard.md) and [runbook](../../runbooks/azure-policy-operations.md).
These are guidance, with untested operator checks. They create no standalone Terraform deployment.
The profile evaluates one versioned definition through an audit-only pilot assignment. Enforcement and remediation require separate review.

`assignmentScopeValidation: DoNotValidate` is a preview destination-move option in the linked source.
Confirm the current supported API and client before choosing it. No production support or executed move is implied.
If support or the exemption cannot be verified, pause the move. Agree another supported destination-policy procedure with the policy owner.
Retain narrow assignment references, expiry, compensating controls and the post-move removal or renewal check.

## Outcome links to canonical requirements

These relationships preserve the wider platform outcomes. The [canonical standard](../../standards/azure-policy.yaml) remains the source of control wording.

| Outcome | Related POL-STD controls | Evidence owner and remaining check |
| --- | --- | --- |
| POL-REQ-001 | 004, 008, 009 | Policy owner verifies inventory, aliases and representative audit results. |
| POL-REQ-002 | 001, 002, 003 | Security owner checks effective grants and evidence protection. Remediation identities remain conditional. |
| POL-REQ-003 | 004, 005, 006, 009, 010 | Operations owner rehearses recovery and impact tests. The audit pilot supplies no remediation proof. |
| POL-REQ-004 | 011 | FinOps and policy owners test evaluation scale and costs of changed resources. |
| POL-REQ-005 | 006, 007, 008, 009, 010 | Policy owner reconciles scope, expiry, versions and approved remediation records. |

Numbered runbook checks define observations to collect. They are not completed environment evidence.

## Promotion gates and acceptance

Gates are recommended, subject to repository owner agreement. No acceptance is
recorded.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, traceability, contract and risks complete enough for review. | Platform architect and policy owner. Pending. |
| Architecture approval | Threat model, alternatives, exceptions, responsibilities and agreed criteria. | Architecture, security, engineering and operations each accept separately. Pending. |
| Deployable | Versioned entrypoint, test results, guardrail coverage, runbooks and support arrangements. | Engineering, security and operations. Pending. |
| Environment verification | Separately authorise deployment. Verify scoped assignments, actual evaluation, remediation and operational handover. | Environment, policy and operations owners. Pending. |

Architecture approval is not deployability. Deployability is not live assignment
or operational acceptance.

## Validation checklist

- [ ] Agree requirements, source of truth, measurable service contract and owners.
- [ ] Review boundaries, threats, residual risks, WAF trade-offs and sources.
- [ ] Verify patterns, entrypoints, controls, test revision and live scope.
- [ ] Exercise onboarding, change, recovery, exceptions and offboarding.
- [ ] Record separate promotion decisions and environment evidence.

No control tests, Azure operation or independent review has been run. The tested
revision is unverified.

## Open items

| ID | Related IDs | Gap and action | Recommended owner | Status |
| --- | --- | --- | --- | --- |
| POL-OPEN-001 | POL-REQ-001 to POL-REQ-005 | Agree estate, scopes, targets, service contract and decision rights. Supply dated source and approval. | Repository and policy owners | Open |
| POL-OPEN-002 | POL-DEC-001, POL-DEC-003, POL-DEC-005, POL-DEC-006 | Test effects, evaluation, scale, remediation, recovery and availability, and confirm them with current primary sources. Close the gaps marked unverified above. Request evidence-verifier review. | Policy owner and evidence verifier | Open |
| POL-OPEN-003 | POL-REQ-002, POL-REQ-005, GR-001 to GR-003 | Complete threat model, lifecycle coverage, exceptions and tests. Obtain separate acceptance. | Security, engineering and policy owners | Open |
| POL-OPEN-004 | POL-REQ-003, POL-REQ-004 | Define integration, state, operating runbooks, costs and diagram views. Validate with dependency owners. | Operations and engineering owners | Open |

## Appendix: sources and records

"Read 2026-12-08" means the page was opened while writing. It is not source
approval or independent review.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| POL-SRC-001 | [Program](../../../COVERAGE.md) and task request | Program agreed for delivery 2026-12-08. The request is not a versioned requirements record. |
| POL-SRC-002 | [Governance patterns](../../patterns/governance/README.md) | An audit-only operating pattern exists. No deployment root is supplied. |
| POL-SRC-003 | [Guardrails GR-001, GR-002 and GR-003](../../standards/all-resources/) | Repository requirements. Service and resource applicability must be assessed. |
| POL-SRC-004 | [Azure Policy overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview) | Read 2026-12-08: objects, effects, access, evaluation, deny inheritance, updates and limits. |
| POL-SRC-005 | [Azure Blueprints overview](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview) | Checked 2026-12-08 for the retirement date. |
| POL-SRC-006 | [Exemption structure](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/exemption-structure) | Read 2026-12-08. |
| POL-SRC-007 | [Assignment structure](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/assignment-structure) | Read 2026-12-08. |
| POL-SRC-008 | [Azure Blueprints retirement](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement) | Read 2026-12-08. |
| POL-SRC-009 | [Effect basics](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-basics) and [deny effect](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-deny) | Read 2026-12-08. |
| POL-SRC-010 | [Get compliance data](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/get-compliance-data) | Read 2026-12-08. |
| POL-SRC-011 | [Remediate non-compliant resources](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/remediate-resources) | Read 2026-12-08. |
| POL-SRC-012 | [Safe deployment of assignments](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/policy-safe-deployment-practices) | Read 2026-12-08. |
| POL-SRC-013 | [Activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log) | Read 2026-12-08. |
| POL-SRC-014 | [Arc data services FAQ](https://learn.microsoft.com/en-us/azure/azure-arc/data/faq) | Search extract read 2026-12-08. |
| POL-SRC-015 | [Assign a policy in the portal](https://learn.microsoft.com/en-us/azure/governance/policy/assign-policy-portal) | Read 2026-12-08. |
| POL-SRC-016 | [Windows Server Management enabled by Azure Arc](https://learn.microsoft.com/en-us/azure/azure-arc/servers/windows-server-management-overview) | Search extract read 2026-12-08. |
| POL-SRC-017 | [Enrolment structure (preview)](https://learn.microsoft.com/azure/governance/policy/concepts/enrollment-structure) | Opened 2026-12-12. Preview, not selected or tested. |
| POL-SRC-018 | [denyAction effect](https://learn.microsoft.com/azure/governance/policy/concepts/effect-deny-action) | Opened 2026-12-12 for delete and cascade limits. |
| POL-SRC-019 | [Modify effect](https://learn.microsoft.com/azure/governance/policy/concepts/effect-modify) | Opened 2026-12-12 for API version, conflict and skip behaviour. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| POL-REQ-001 to POL-REQ-005 and POL-DEC-001 to POL-DEC-006 | This design v0.1. Enterprise authority and the master record are unverified. | Policy owner to agree criteria and decision rights. |
| Pattern and component | POL-SRC-002. Audit-only operating pattern exists. No `policy-guardrails` deployment root. | All requirements. Engineering to identify version and implementation. |
| GR-001 to GR-003 and control files | POL-SRC-003 and [control inventory](../../../infra/policy-as-code/README.md). Working-tree revision unverified. | POL-REQ-002, POL-REQ-004, POL-REQ-005. Policy owner to verify applicability and coverage. |
| Deployment, tests and evidence | No policy platform deployment root, tested revision or results identified. | All requirements. Engineering and operations to supply evidence. |

No agreed master record links requirements, decisions, code and evidence. No
shared record that a script can read was identified. The repository owner is to confirm provenance and revisions.
Links and IDs are not evidence of approval or enforcement.

## Related artefacts and sources

Sources and records are in the [appendix](#appendix-sources-and-records). See
also the [pattern index](../../patterns/README.md). The
[technology selection guides](../../tech-select-guide/README.md) contain no
identified Policy-specific guide. Workload compositions are not identified, and
the [Azure Policy standard](../../standards/azure-policy.md) exists
([standards index](../../standards/README.md)). No Azure operations or
independent review are claimed.
