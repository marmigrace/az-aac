---
type: runbook
maturity: guidance
sources_checked: '2026-12-09'
review_by: '2027-03-09'
---

# User-assigned managed identity operations and recovery

Maturity: guidance. A module, example root and tag control exist. The
[11 December Azure component test](../../infra/tests/azure/managed-identity/evidence-2026-12-11.md)
proved lock enforcement and tag drift correction, not all procedures below.
Token exchange, target authorisation, alert delivery and recovery require
separate rehearsals. The Microsoft
Learn pages were partly checked on 2026-12-09 and there are no claims files yet.
A command, operation name or statement is unverified unless the text beside it
links a page that supports it. The pattern's
[Gaps and limits](../patterns/security/user-assigned-managed-identity.md#gaps-and-limits)
lists what is still unverified. Rehearse outside production before relying on it.

## Scope

Access reviews, signals, recreating a deleted identity, rehearsal, deletion and
rollback, for an identity designed from the
[user-assigned managed identity pattern](../patterns/security/user-assigned-managed-identity.md).
Lines named MI-STD-nnn are in the [standard](../standards/managed-identity.md).
The principal ID is the identifier Azure gives the identity. Role assignments name
it, so a new identity has a different one.

The [module](../../infra/terraform/modules/security/managed-identity/README.md)
manages the identity, its lock and its federated credentials, and no code manages
role assignments. Whatever your code manages, a change made in the portal or CLI
can differ from state. Plan before the next apply, and stop if
the plan replaces or destroys the identity.

## Data loss and one-way choices

- **Deleting the identity cannot be undone by recreating it.** Every workload that
  signs in as it stops. A new identity has a
  [new principal ID](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting)
  and none of the old role assignments or federated credentials. The
  [FAQ](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq)
  says the old service principal is soft deleted for 30 days and cannot be
  restored. Tokens already issued stay valid until they expire. Hosts keep a
  dangling reference to the deleted identity. See the
  [platform identity design](../reference-architectures/security/platform-identity-access.md#recovering-a-deleted-or-recreated-identity).
- **Role assignments stay behind** when the identity is deleted and show as
  "Identity not found". Remove them yourself.
- **Replacing the identity in a plan is a delete and a create** (inferred,
  untested). The approver must agree.
- **Removing a federated credential, or changing its issuer or subject,** stops
  the workload that used it from signing in (inferred, untested).
- **Removing or reordering a credential replaces every credential after it,**
  and the workloads on them cannot sign in meanwhile. Append new credentials
  only. Remove from the end.
- Moving the subscription to another tenant stops the identity and permanently
  deletes role assignments. See
  [workload cannot sign in](#workload-cannot-sign-in).
- **A lock on the identity also blocks deleting role assignments scoped on it.**
  Lift the lock before you remove them, and restore it after.
- **A lock on the identity blocks deleting a federated credential.** One Azure CLI
  run showed `ScopeLocked` on the delete, while creating a credential succeeded
  ([evidence](../../infra/tests/azure/managed-identity/evidence-2026-12-15.md)).
  Delete through a plan was not tested. Lift the lock first
  ([Delete the identity](#delete-the-identity), step 4) and restore it after.

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Identity and security owner | Role assignments, credentials, reviews, incidents and exceptions | Exceptions, deletes |
| Workload owner | The host, the target calls and testing | Consumer changes |
| Platform operator | Identity configuration, plans and rehearsals | Nothing |
| Monitoring owner | Activity log alerts and responders | Alert changes |
| Approver | Adopter input | Delete, replace, recreate and removal of a credential |

Who approves a recreate during an incident, when the approver cannot be reached,
is an adopter input. This runbook does not set it.

## Prerequisites

- Inputs the adopting organisation supplies: access review interval, recovery
  rehearsal interval, approvers, alert responders, escalation path and the
  record location (a place that survives deletion of the identity).
- An identity record outside the identity (MI-STD-009): workload, environment,
  region, owner, principal ID, each role assignment (role, scope, task) and each
  federated credential (name, issuer, subject, owner). Check it now: every row
  exists, and its date is inside the review interval.
- A saved plan or code that holds the same facts, where you have it.
- Rights to read role assignments and the identity, and to lift and restore the
  lock. Confirm who holds them before an incident.
- A list of every host the identity is assigned to. Get it with
  `az identity list-resources --resource-group <resource-group> --name <identity-name>`
  (not run), and check the output against your record.

Never put a token, secret or real identifier in tickets, logs, evidence or this
repository.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Identity deleted | Activity log alert rule on the identity's delete operation (MI-STD-011). The activity log operation name is unverified, and a delete blocked by the lock may leave no entry | [Recreate a deleted identity](#recreate-a-deleted-identity) |
| Role assignment or credential changed | Activity log alert rule (MI-STD-012), scoped to the target scopes in your record. It fires for every principal in that scope and cannot filter by principal, so accept the noise or filter it downstream. Names are unverified. No alert covers a lock change | [Access review](#access-review) |
| Workload gets 401 or 403 from a target | The workload's own logs. No verified signal at the identity | [Workload cannot sign in](#workload-cannot-sign-in) |
| Federated sign-in refused | The issuer's log and the Entra sign-in logs (MI-STD-013) | [Workload cannot sign in](#workload-cannot-sign-in) |
| Who used the identity | Entra `ManagedIdentitySignInLogs`, if a tenant setting sends them (MI-STD-013). Managed identity sign-ins are aggregated into one row, so the evidence per sign-in is limited | [Access review](#access-review) |

Activity log entries are kept 90 days and appear within 3 to 20 minutes
([activity log](https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log)).
Deletion shows only if the alert exists. Without it, it shows when someone reads
the activity log, or when a workload fails. The cost of the alert rules and the
log destination is the adopter's and is not stated here.

## Access review

When to use this: on your review cadence (MI-STD-007), and after any change of
host or workload. The identity and security owner runs it.

1. Read the identity. Expected: the principal ID matches the record, and the four
   tags have non-blank values (MI-STD-019). The `--query` property names are
   unverified.

   ```sh
   az identity show --resource-group <resource-group> --name <identity-name> \
     --query "{principalId:principalId, tags:tags}"
   ```

2. List the role assignments. Expected: each row matches a record row, and none
   is Owner, Contributor or User Access Administrator at subscription or
   management group scope without an approval (MI-STD-002). If not, remove the
   assignment through a checked plan. If the lock blocks the removal, lift it first
   ([Delete the identity](#delete-the-identity), step 4) and restore it after. The
   first command covers one subscription,
   so repeat it for each subscription in your record. It does not cover
   management group scope, so run the second for each management group.

   ```sh
   az role assignment list --assignee <principal-id> --all -o table
   az role assignment list --scope <management-group-scope> --include-inherited \
     --assignee <principal-id> -o table
   ```

3. List the federated credentials. Expected: each row matches a record row, with an
   exact subject for one workload (MI-STD-005, MI-STD-006). If not, remove the
   credential through a plan, after approval. The lock blocks the removal (one Azure
   CLI run, see the lock note under
   [Data loss and one-way choices](#data-loss-and-one-way-choices)), so lift it first
   ([Delete the identity](#delete-the-identity), step 4) and restore it after.

   ```sh
   az identity federated-credential list --resource-group <resource-group> \
     --identity-name <identity-name> -o table
   ```

4. List who holds the right to assign the identity to a resource. Expected: only
   the named assigner group (MI-STD-003). The action is
   `Microsoft.ManagedIdentity/userAssignedIdentities/assign/action`. The built-in
   Managed Identity Operator role holds it, and so do Owner and Contributor at a
   wider scope. Managed Identity Contributor does not
   ([built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/identity)).
   The Operator role also holds alert rule, deployment and support actions, so it is
   broader than assigning. The identity and security owner counts every holder as
   follows (commands not run, and the JMESPath is unverified):

   1. List the role definitions that contain the action, including custom roles and
      wildcard actions such as `*` or `Microsoft.ManagedIdentity/*`.

      ```sh
      az role definition list --query "[?permissions[0].actions[?contains(@, 'Microsoft.ManagedIdentity') || @=='*']].roleName" -o tsv
      ```

   2. For each role found, list its assignments at each scope in your record,
      including inherited ones.

      ```sh
      az role assignment list --role "<role-name>" --scope <scope> --include-inherited -o table
      ```

   3. Compare the holders with the named assigner group. If the method fails or you
      cannot read every scope, this check is manual. Record the gap.
5. Read the lock. Expected: a `CanNotDelete` lock shows with the identity itself
   as its scope (MI-STD-014). The list also shows locks inherited from the group
   or subscription, so check the scope before you accept one.

   ```sh
   az lock list --resource-group <resource-group> --resource-name <identity-name> \
     --resource-type Microsoft.ManagedIdentity/userAssignedIdentities -o table
   ```

6. Where your organisation uses Microsoft Entra diagnostic settings, check the
   tenant setting for managed identity sign-in logs (MI-STD-013). The identity and
   security owner does it, and creating the setting needs the Security Administrator
   role. Open the tenant's diagnostic settings (portal path unverified) and confirm
   one setting sends the `ManagedIdentitySignInLogs` category to an approved
   destination. Then query that destination for the newest row (table and column
   names unverified). Expected: the setting exists and a row is recent. If not,
   tell the owner of the destination and record the gap.
7. Record the date, the result and who confirmed each item. Update the identity
   record from step 1 (MI-STD-009). Expected: each unconfirmed item has a removal
   date, and the record shows today's date.

## Workload cannot sign in

When to use this: a workload gets 401 or 403, or its token request fails.

1. Decide where it fails. Check that the workload calls with a token for this
   identity and that the identity is still assigned to the host. Expected: the
   host lists the identity.
2. Check the role assignment on the target scope with step 2 of the
   [access review](#access-review). An assignment shown as "Identity not found"
   belongs to a deleted principal. A recreated identity has a new principal ID and
   needs a new assignment.
3. Allow for delay. Role assignment changes can take up to 10 minutes. Managed
   identity tokens are cached for about 24 hours for each resource, and group or
   role membership changes can take several hours
   ([RBAC troubleshooting](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting)).
   A new federated credential can take minutes to work.
4. For a federated credential, compare the issuer and subject in the token with
   the credential. Expected: they match exactly, and wildcards are not allowed
   ([considerations](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations)).
   Whether case matters is not stated, so copy them exactly. A wrong subject is
   created without error and fails only at exchange. If it does not match, fix the
   credential through a plan, one change at a time.
5. Check the target accepts Microsoft Entra tokens from managed identities and the
   resource's own firewall allows the host's path. Do not add a stored secret
   to work around it (MI-STD-004).
6. After a subscription moved to another tenant, treat the identity as lost and
   [recreate it](#recreate-a-deleted-identity).

## Recreate a deleted identity

When to use this: the identity was deleted, or a plan replaced it. There is no
recovery of the old identity. Get approval first.

1. Stop. Do not create a second identity with the same name until you hold your
   record. Expected: the record lists every role assignment and credential.
2. Recreate the identity through your reviewed code, with the same name, region, tags
   and lock. Run your plan command and review the plan before any apply. How the
   recreated identity reconciles with state is untested. Expected: it exists with a
   **new principal ID**, and the lock and tags read back as in the
   [access review](#access-review). Record that ID. Whether the client ID also changes is
   unverified, so read it back and update every workload setting that holds it.
3. Remove the old role assignments, which show as "Identity not found". Expected:
   each old assignment from the record is gone, and the assignment list in step 2
   of the [access review](#access-review) shows only the new principal ID. Orphaned
   assignments show an empty principal name. One `--all` call covers one
   subscription only. To find them, use the PowerShell command on the
   [best practice page](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations),
   `Get-AzRoleAssignment | Where ObjectType -eq "Unknown"`, or list at each scope in
   your record with `az role assignment list --scope <scope> --include-inherited`
   (not run). Removing one by the old principal's object ID with
   `--assignee-object-id` is suggested, and is not documented for deleted
   principals (inferred, untested).
4. Create new role assignments from the record, through code. Expected: the list
   matches the record. Reusing an old assignment name fails (per the
   [platform identity design](../reference-architectures/security/platform-identity-access.md#recovering-a-deleted-or-recreated-identity)).
5. Recreate the federated credentials **one at a time**, because creating several
   under one identity at once fails with HTTP 409. Expected: each matches the
   record. A federated trust matches on issuer and subject, so the issuer's side
   needs no change for a new principal ID, unless the issuer side holds the client
   ID (inferred, untested). Update any other place that names the old principal ID,
   such as a grant at the target (inferred). Allow minutes before you test.
6. Assign the identity to each host and test each workload, and test one expected
   refusal. Expected: calls succeed with the new identity, and an unassigned host
   is refused.
7. Update the identity record with the new principal ID, assignments and credentials
   (MI-STD-009). Expected: the record shows today's date and matches the lists in
   the [access review](#access-review).

## Recovery rehearsal

When to use this: before production use, then on your rehearsal cadence
(MI-STD-010). Run it outside production, with a throwaway identity and a test
target. The platform operator runs it. Check first that the tenant is below 98
percent of its directory object quota, because the
[FAQ](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq)
says identity creation is blocked above it. There is no verified method here to
read the quota. Ask the identity owner to read it and record the gap if they
cannot. The alerts from the pattern (step 8) must already exist before step 1.
If they do not, the monitoring owner creates them first.

1. Build the throwaway identity from the
   [pattern](../patterns/security/user-assigned-managed-identity.md#build-it),
   steps 3 to 6, with its own state. Give it one role on a test target and, if you
   use them, one federated credential. Expected: a call from a test host works.
2. Record the principal ID, the role assignments and the credential, outside the
   identity.
3. Try to delete it. Expected: refused because of the lock (MI-STD-014). If it
   deletes, the lock is missing, so check production identities.
4. Lift the lock, remove any role assignment scoped on the identity itself, then
   delete the identity. Leave the assignment at the target scope in place, so it
   is orphaned on purpose and step 3 of the recreate section is tested. Expected:
   the call from the test host now fails, which can take until its cached token
   expires. Record how long it took to show. Also check that the delete alert
   (MI-STD-011) fired and reached the named responder. Record the activity log
   operation name you see. If no alert fired, a delete blocked by a lock may leave
   no entry, so confirm the delete went through.
5. [Recreate it](#recreate-a-deleted-identity) from the record, steps 2 to 7.
   Expected: the call works again. Record the time taken, the new principal ID,
   what you had to set again and anything missing from the record.
6. Test the role assignment and credential alerts from the pattern (step 8,
   MI-STD-012). Send a test notification from each action group. Expected: each rule
   fires on a test change, and the named responder acknowledges each test
   notification, including the one for the delete alert. Record the activity log
   operation names you see, so the standard can state them. If the responder does
   not acknowledge, fix the action group and test again.
7. Destroy the rehearsal resources with its own state. Remove leftover role
   assignments.

If any result differs, record it and correct this runbook before you rely on it.

## Delete the identity

When to use this: a workload is retired. The approver agrees first (MI-STD-015).

1. List every host the identity is assigned to with `az identity list-resources`
   (not run). Expected: none are left that a workload needs. If any remain, stop.
   A delete does not remove the identity from hosts, so remove it from each host
   first.
2. Confirm no workload signed in as the identity recently, using the sign-in logs
   if you have them. Expected: no use since the workload stopped.
3. Remove the role assignments through a checked plan (MI-STD-016). A lock on the
   identity also blocks deleting role assignments scoped on the identity itself.
   Lift the lock before this step only if such an assignment exists. Otherwise
   lift it in step 4. Expected: the lists from step 2 of the
   [access review](#access-review) return no rows for the principal ID.
4. Lift the lock through a plan if you have not already. Apply that plan, then wait
   before step 6. Expected: `az lock list` shows no `CanNotDelete` lock with the
   identity as its scope.
5. Remove the federated credentials through the plan, after approval. Remove
   from the end of the list, so no later credential is replaced.
6. Apply step 4 first, wait, then destroy. Delete the identity through a destroy
   plan that you reviewed. If the destroy fails with `ScopeLocked`, wait and try
   again, because Azure can take a short time to stop enforcing a lock it has just
   lost (the module README notes this). Expected: the identity is gone and no
   assignment shows as "Identity not found".
7. Do not restore the lock. Step 4 lifted it and the identity no longer exists.
   Update the record and the review calendar.

## Rollback

- Role assignment or lock change: assign again, or apply the lock again.
- Federated credential change: restore the old issuer and subject from the
  record. A workload that failed meanwhile needs a retry.
- Delete or replace: no rollback. Follow
  [recreate a deleted identity](#recreate-a-deleted-identity).
- Tenant move: no rollback.

## Not covered

Regional recovery, system-assigned identities, app registrations, conditional
access for workload identities, incident response for a misused identity and
cross-tenant use. These are gaps. The identity and security owner's organisation
owns writing them.

## Evidence to keep

Keep outside source control, with restricted access: approvals, review and
rehearsal results, times, and incident notes. Do not store tokens, credentials or
real identifiers in this repository.
