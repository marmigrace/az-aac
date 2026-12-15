---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate workload identity from operator access

Guidance version 0.1, 13 December 2026. Proposed owner is the security service owner. Azure tests have not run for this profile.

**Recreating an identity can leave grants on the previous principal. Preserve the principal mapping and a separately authorised recovery path.**

## Use this pattern?

Use one user-assigned managed identity per workload and environment. Separate the operator attaching it from the owner granting access to the target.
[Resource locks protect management operations](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/security/platform-identity-access.md) to check fit.
You need Azure platform access and identity interfaces for workloads, with an existing tenant and authorised administrators.

| Outside this profile | Decision |
| --- | --- |
| You need application design, workforce HR processes, tenant creation or a complete conditional access configuration. | Revisit the service choice with the workload owner before committing capacity. |

Estimate dependent services and retained sign-in logs against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment. Reuse the [identity component](../../../infra/terraform/examples/managed-identity/README.md) for identity creation, its lock and optional federation. The resource owner grants access separately.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Map the host, token audience, target action and smallest viable scope. Reject a shared identity spanning unrelated consumers. | Security service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Recreating an identity can leave grants on the previous principal. Preserve the principal mapping and a separately authorised recovery path.
[Use the activity log to review management operations](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Separate workload identity from operator access. The service owner checks the scope and operations checks the outcome.](../../diagrams/security-identity-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/security-identity-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Map the host, token audience, target action and smallest viable scope. Reject a shared identity spanning unrelated consumers.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Map the host, token audience, target action and smallest viable scope. Reject a shared identity spanning unrelated consumers.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use one user-assigned managed identity per workload and environment. Separate the operator attaching it from the owner granting access to the target.
4. From the assigned host perform one allowed operation and one denied write. Check the principal and audience in the target logs.

## Requirement inheritance

Apply the [resource standard](../../standards/managed-identity.md) at the stated level. The [operating procedure](../../runbooks/managed-identity.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| MI-STD-001 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). Each identity lists one workload and one environment in its record. |
| MI-STD-002 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). Each role assignment names a role that matches one task, at a resource or resource group scope. |
| MI-STD-003 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). The action `Microsoft.ManagedIdentity/userAssignedIdentities/assign/action` is held only by a named group. |
| MI-STD-004 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). No secret, certificate or key was created for the identity or its workload to sign in as it. |
| MI-STD-005 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). Each federated credential has a record with its owner, name, issuer and subject. |
| MI-STD-006 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). Each credential's subject names one workload, such as one repository environment or one service account in one namespace. |
| MI-STD-007 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A dated review record inside the interval lists each role assignment and federated credential, and who confirmed it. |
| MI-STD-008 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A dated record names the identity's region, the workload's region, and what happens to token requests during a region outage. |
| MI-STD-009 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). The record lists each role, scope, issuer and subject, in a place that survives deletion of the identity. |
| MI-STD-010 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A dated rehearsal record inside the interval, with the time taken, the new principal ID, the assignments and credentials made again, and what failed. |
| MI-STD-011 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). An activity log alert rule on the delete operation of the identity names an action group, which is a list of people or systems to notify. |
| MI-STD-012 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). An activity log alert rule covers role assignment writes and deletes at the target scopes in the record, because the identity's roles sit there, and writes and deletes of its federated credentials. |
| MI-STD-013 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A tenant diagnostic setting sends the `ManagedIdentitySignInLogs` category to an approved destination, and a recent row exists. |
| MI-STD-014 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A lock with level `CanNotDelete` exists on the identity itself, and not only inherited from the group or subscription, because `az lock list` shows inherited locks too. |
| MI-STD-015 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). Each delete has a recorded approval and a list of the workloads that used the identity, taken from `az identity list-resources`. |
| MI-STD-016 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). After the removal, a role assignment listing for the identity's principal ID returns no rows. |
| MI-STD-017 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). The name follows your convention and Azure's rules for this type, which are 3 to 128 characters of letters, numbers, hyphens and underscores, starting with a letter or number. |
| MI-STD-018 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). A saved plan shows no unreviewed difference between the code and the identity, its assignments and its credentials. |
| MI-STD-019 | Inherited | Verify the role boundary and principal lifecycle through the [identity procedure](../../runbooks/managed-identity.md). The identity carries all four tag keys with non-blank values. |

## Run it

If a request fails, distinguish token acquisition from target authorisation. Compare the attached identity, principal ID, token audience and effective grant.
Use the [recovery procedure](../../runbooks/managed-identity.md). Restore the approved host binding and reconcile orphaned grants with the identity owner. Retest after propagation without adding broad privileges.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/identity-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
