---
type: pattern
maturity: buildable
sources_checked: null
review_by: '2027-03-09'
---

# User-assigned managed identity for one workload

Buildable, version 0.3, 2026-12-10. Owning role: identity and security owner
(a generic role, recommended, not appointed, and not the Azure Owner role). A
[module](../../../infra/terraform/modules/security/managed-identity/README.md), an
[example root](../../../infra/terraform/examples/managed-identity/README.md) and a
tag control for GR-003 exist. The mock-provider tests are separate from the
[11 December Azure component test](../../../infra/tests/azure/managed-identity/evidence-2026-12-11.md),
which verified deployment settings, lock enforcement and owner-tag drift.
It did not exchange a workload token or test target authorisation. The Microsoft Learn pages were partly
checked on 2026-12-09 and there are no claims files yet, so `sources_checked`
stays null. Statements marked unverified are still unchecked, and the
[Gaps and limits](#gaps-and-limits) section lists them. Lines named MI-STD-nnn
are in the [standard](../../standards/managed-identity.md).

Four terms, in plain words:

- **Principal ID:** the identifier Azure gives the identity. Role assignments
  name it, so a new identity has a different one.
- **Issuer, subject and audience:** the three values of a federated credential.
  The issuer is the outside system that signs the token, such as a pipeline
  service. The subject names the one workload at that issuer. The audience is
  who the token is for. In the public cloud Azure fixes it to
  `api://AzureADTokenExchange`, and sovereign clouds are unverified.
- **Action group:** an Azure Monitor list of people or systems that an alert
  notifies.
- **CanNotDelete:** an Azure lock level that lets you read and change a resource
  but blocks deleting it.

## Data loss and one-way choices

Read this before you build. These choices cannot be undone by recreating the
identity.

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Deleting the identity | Every workload that signs in as it stops working. Role assignments are [not deleted with the identity](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations) and show as "Identity not found". A new identity with the same name has a [new principal ID](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting) and gets none of the old assignments or credentials back. Whether its client ID also changes is unverified. The [FAQ](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq) says the old service principal is soft deleted for 30 days and cannot be restored. Tokens already issued stay valid until they expire, and hosts keep a dangling reference to the deleted identity | Name an approver (MI-STD-015). Use the lock (MI-STD-014). Keep a record outside the identity (MI-STD-009) |
| Deleting a federated credential, or changing its issuer or subject | The workload that presented that external token can no longer sign in as the identity (inferred, untested, see [Gaps and limits](#gaps-and-limits)) | Read the plan. Keep the record (MI-STD-005) |
| Deleting the resource group | The identity goes with it, with the same loss. [A delete lock on a child resource blocks the delete of the whole group](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources), so the lock protects against it until someone lifts the lock | Lock the identity and read destroy plans |
| Changing `name`, resource group or `location` in code | We infer that your plan replaces the identity, which is a delete and a create with a new principal ID (inferred, untested, see [Gaps and limits](#gaps-and-limits)). Moving an identity to another resource group is [not supported](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq) | Decide the name and region before the first apply. Reject a plan that replaces the identity |
| Moving the subscription to another tenant | The identity stops working and role assignments are [permanently deleted](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting) on transfer. Recreate the identity | Plan the transfer before it happens. See the [platform identity design](../../reference-architectures/security/platform-identity-access.md#recovering-a-deleted-or-recreated-identity) |
| Sharing one identity across workloads | Not data loss. The permissions of every workload join together and cannot be separated later without new identities and assignments | One identity for each workload and environment (MI-STD-001) |

The lock does not stop a delete by someone who can lift it. Anyone with
`Microsoft.Authorization/locks/*` rights, which Owner and User Access
Administrator hold, can lift it. Record who holds those rights in your tenancy and
limit them. The approval in MI-STD-015 is a procedure and no technical control
enforces it.

## Use this pattern?

You get the design for one [user-assigned managed identity](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
for one workload in one environment. It is a separate Azure resource that Azure
resources can be assigned to, so the workload signs in to other Azure services
without a stored secret. It follows the
[standard](../../standards/managed-identity.md). The pattern asks you to set:

- No secret, certificate or key for the identity (MI-STD-004).
- Role assignments at the narrowest scope, which are your input (MI-STD-002).
- Federated credentials, where used, with one exact issuer and subject
  (MI-STD-005, MI-STD-006).
- A `CanNotDelete` lock, a naming-convention name and the four required tags
  ([GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)).

You get a [module](../../../infra/terraform/modules/security/managed-identity/README.md)
and an [example root](../../../infra/terraform/examples/managed-identity/README.md)
for the identity, its lock and its federated credentials. You do not get role
assignments, the host resource, the target service, the alert rules or the Entra
sign-in log setting.
Platform context is in the
[platform identity reference architecture](../../reference-architectures/security/platform-identity-access.md#managed-identities).
That page also explains when a system-assigned identity is the better choice.

Use it when a workload on Azure compute needs to call a service that accepts
Microsoft Entra tokens, or must present a token from an outside issuer, such as a
pipeline, as the workload.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| One resource needs its own identity that ends with the resource | A user-assigned identity must be deleted on its own | A system-assigned identity on that resource |
| The target cannot accept Microsoft Entra tokens | There is nothing for the identity to sign in to | A recorded exception under MI-STD-004 |
| The workload runs outside Azure and has no federated issuer | The identity cannot be assigned to it | Another workload identity design (none here) |
| You need an app registration with its own credentials | A managed identity is a different object | The platform identity design |

The identity has no extra cost, according to the
[overview](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview).
The activity log alert rules and the sign-in log destination do cost money. That
cost is the adopter's and is not stated here. Other costs sit in the host and the
target service.

### What you supply

The example root takes the first five inputs in this table, plus a subscription
ID and an optional `lock` setting. The rest are inputs to your own code or process.

| Input | What to give | From |
| --- | --- | --- |
| Subscription, resource group | An existing resource group | Platform operator |
| `location` | The region is an input. Record why you chose it (MI-STD-008). Treat it as fixed | Platform operator |
| `name` | A name from your [naming convention](../../naming-convention.md), type abbreviation `id`. Azure allows 3 to 128 characters of letters, numbers, hyphens and underscores, starting with a letter or number. The limit is 24 characters if the identity is assigned to a virtual machine or scale set, and the example convention can exceed that | Platform operator |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| Federated credentials | For each, a name of 3 to 120 characters that cannot change later, an issuer, a subject and an owner. At most 20 for each identity, and each issuer and subject pair is unique. The audience is fixed, so it is not an input. Leave out if none are needed | Workload owner |
| Role assignments | For each, a role, a scope and the task it serves. This pattern chooses none | Identity and security owner |
| Assigner group | The Entra group that holds the right to assign the identity (MI-STD-003) | Identity and security owner |
| Approver group | The group that approves a delete or a recreate (MI-STD-015) | Identity and security owner |
| Alert responder, action group | A named responder for MI-STD-011 and MI-STD-012. Alert rule count, log volume and retention drive the cost and are yours to decide | Monitoring owner |
| Review and rehearsal intervals | MI-STD-007 and MI-STD-010. No default | Identity and security owner |
| Deployer identity | Rights to create the identity, a lock and role assignments. Other rights are not defined | Identity and security owner |
| State backend | An approved remote backend, with separate state for each workload and environment | Platform operator |

## Logical diagram

**User-assigned managed identity, logical view.** Maturity: buildable
(component-tested 2026-12-11, end-to-end token exchange untested). Version 0.3,
2026-12-10, owner as above.
[Source](../../diagrams/user-assigned-managed-identity-logical.mmd).

```mermaid
flowchart LR
  arm["External: Azure Resource Manager and infrastructure code"]
  host["External: Azure host resource, such as a container app or virtual machine"]
  issuer["External: federated issuer, such as a pipeline or Kubernetes cluster"]
  target["External: target Azure service that accepts Microsoft Entra tokens"]
  owner["External: monitoring owner and approver"]
  subgraph entra["Trust boundary: Microsoft Entra ID, outside any network"]
    token["External: token service and role assignments"]
  end
  subgraph rg["Trust boundary: resource group"]
    mi["In code (component test 2026-12-11): user-assigned managed identity<br/>delete lock, four tags, module creates no secret"]
    fic["In code (created in component test 2026-12-11, exchange untested): federated credentials<br/>exact issuer and subject"]
  end
  arm -->|"create, lock, tag"| mi
  arm -->|"create credential"| fic
  arm -->|"assign role (your code, not the module)"| token
  mi -->|"assigned to"| host
  host -->|"request token for the identity"| token
  issuer -.->|"present external token, only if a credential exists"| token
  fic -.->|"trusts"| issuer
  token -->|"issue token"| host
  host -->|"call with token"| target
  mi -.->|"activity log alerts, only if set"| owner
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class mi,fic incode
  class arm,host,issuer,target,owner,token external
```

Legend: "In code" marks what the module creates (verified by mock-provider tests
and the 11 December 2026 Azure component test for configuration, lock
enforcement and tag drift. Workload token exchange, role grants and recovery
remain untested). "External" comes from someone else. Role assignments are not
in the module. Subgraphs are trust boundaries. In words,
code creates the identity, its lock and its credentials. Your own code assigns roles. The identity is
assigned to a host. The host asks Microsoft Entra ID for a token as the identity
and calls the target with it.

## Assumptions, dependencies and constraints

This pattern assumes one region, one workload, one environment, and a target that
accepts Microsoft Entra authentication. The identity has no network endpoint, so
[GR-001](../../standards/all-resources/GR-001-network-isolation.md) and
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) have nothing
to check on it (inferred, untested, see [Gaps and limits](#gaps-and-limits)).

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| A resource group and a deployer who can create the identity, a lock and role assignments | Platform operator | Step 3 saves a plan that shows them |
| A host resource that can be assigned a user-assigned identity | Workload owner | The host lists the identity after step 6. Which hosts support it is checked per service |
| A target that accepts Microsoft Entra tokens | Workload owner | Step 6 passes |
| Rights to create role assignments | Identity and security owner | Step 5 lists the assignments |
| For a federated credential, an issuer with a stable subject | Issuer owner | The issuer's documented subject matches the credential's subject |
| Room in the tenant directory object quota | Identity and security owner | The [FAQ](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq) says identity creation is blocked at 98 percent of the quota, so check it before a rehearsal |
| Time for changes to take effect | None | Role assignment changes can take up to 10 minutes. Managed identity tokens are cached for about 24 hours for each resource, and group or role membership changes can take several hours ([RBAC troubleshooting](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting)). A new federated credential can take minutes to work ([considerations](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations)) |

## Build it

The example root and module have mock-provider tests and the linked Azure
component test. The manual integration and recovery steps below still require
separate rehearsal. On 2026-12-09 the verifier
confirmed on Learn the flags of the show command, the federated credential list
command, `az lock list` and `az role assignment list`, as written in the
commands below. It did not confirm the `--query` property names. No command was run.
Use the [example root](../../../infra/terraform/examples/managed-identity/README.md)
for the identity, its lock and its federated credentials. Write role assignments
yourself in your own code, because the module creates none. Save the plan, read
it, then apply that file once your change approval allows (MI-STD-018).

1. **Decide and record.** The platform operator and workload owner record the
   workload, environment, region, name, owner, tags and the targets the identity
   will call. It worked if each has a recorded value, the target accepts Microsoft
   Entra tokens (MI-STD-004) and the region decision is recorded (MI-STD-008).
2. **Choose the type.** Confirm a user-assigned identity is the right one against
   the [platform identity design](../../reference-architectures/security/platform-identity-access.md#managed-identities).
   It worked if the record says why this workload cannot use a system-assigned
   identity, and no other workload or environment will share this one (MI-STD-001).
3. **Plan and check.** Give the example root the identity, its tags, its lock
   setting and any federated credentials. The module creates the credentials one
   at a time, each depending on the one before it, because creating several under
   one identity at once fails with HTTP 409. Whether that order avoids the error
   in Azure is untested. Save the plan and read it.
   - Reject a plan that replaces or destroys the identity, or changes `name`,
     resource group or `location`. No policy rule checks this.
   - It worked if the plan creates the identity with a name that follows your
     convention (MI-STD-017), the four tags (MI-STD-019), a `CanNotDelete` lock
     (MI-STD-014) and one credential for each recorded issuer and subject
     (MI-STD-005, MI-STD-006).
4. **Apply the saved plan, then read the identity back** (not run):

   ```sh
   az identity show --resource-group <resource-group> --name <identity-name> \
     --query "{principalId:principalId, clientId:clientId, tenantId:tenantId, location:location, tags:tags}"
   az lock list --resource-group <resource-group> \
     --resource-name <identity-name> \
     --resource-type Microsoft.ManagedIdentity/userAssignedIdentities -o table
   az identity federated-credential list --resource-group <resource-group> \
     --identity-name <identity-name> -o table
   ```

   It worked if the identity returns a principal ID, the four tags have non-blank
   values, a lock with level `CanNotDelete` shows with the identity itself as its
   scope (the list also shows locks inherited from the group or subscription, so
   check the scope column) and each credential matches your record. Save the
   principal ID in your record outside the identity (MI-STD-009). The `--query`
   property names are unverified.
5. **Assign roles** at the narrowest scope for each recorded task
   (MI-STD-002), from your reviewed code (MI-STD-018). Then read them back (not run):

   ```sh
   az role assignment list --assignee <principal-id> --all -o table
   az role assignment list --scope <management-group-scope> --include-inherited \
     --assignee <principal-id> -o table
   ```

   The first command covers one subscription. Repeat the first command for each
   subscription in your record. It does not cover management group scope, so run
   the second for each management group in your record. It worked if
   the lists match the record, with no Owner, Contributor or User Access
   Administrator at subscription or management group scope that lacks an
   approval. Update the record (MI-STD-009). Then name the assigner group
   (MI-STD-003) and count every holder of the assign action, including Owner and
   Contributor at wider scopes. It worked if a test account outside that group
   cannot assign the identity to a resource.
6. **Assign the identity to the host and test** from the host. The workload owner
   does this with the host's own method, and needs write rights on the host. It
   worked if the workload calls the target with a token for the identity, with no
   secret in its settings, code or pipeline (MI-STD-004). Allow for the delay in
   the dependencies table.
7. **Test refusal.** No command is given. Use the workload's own call. Call a target the identity has no role on, or from a host the
   identity is not assigned to. It worked if both are refused. A refused call
   returns an authorisation error, not data. For a federated credential, also
   present a token with a different subject from the same issuer. A new
   credential can take minutes to work, so a first refusal can be a false result.
   Wait, retry and test the correct subject first. It worked if the correct
   subject is accepted and the different subject is refused after the wait
   (MI-STD-006). A wrong subject is created without error and fails only here.
8. **Create the alerts.** The monitoring owner creates an activity log alert rule
   for identity delete (MI-STD-011) and for role assignment and federated
   credential changes (MI-STD-012). The command is
   `az monitor activity-log alert create` (not run). Learn gives the RBAC
   operation strings `Microsoft.ManagedIdentity/userAssignedIdentities/delete`,
   `.../write`, `.../federatedIdentityCredentials/write` and `/delete`,
   `Microsoft.Authorization/roleAssignments/write` and `/delete`. Use them as the
   starting point. Learn does not state the activity log operation names, so the
   alert conditions stay unverified until a rehearsal shows each alert fires.
   The identity's role assignments sit at the target scopes in your record, not
   at the identity. Scope the role assignment rule to those target scopes. It
   fires for every principal in that scope and cannot filter by principal, so
   accept the noise or filter it downstream. It worked if each rule fires on a
   test change and the named responder acknowledges the notification. A delete
   blocked by the lock may leave no log entry, so also test a delete that is
   allowed. Alert rule count, log volume and retention drive the cost, and they
   are adopter inputs. Consider the tenant diagnostic setting in MI-STD-013.
9. **Run the first access review.** The identity and security owner runs the
   [access review](../../runbooks/managed-identity.md#access-review) and records
   it (MI-STD-007). It worked if a dated record lists each assignment and
   credential with who confirmed it, and the next review has an owner and a date.
10. **Rehearse recreation** outside production
    ([runbook](../../runbooks/managed-identity.md#recovery-rehearsal)). It worked
    if the runbook's expected result at every step was met, the call works again
    with a new principal ID, and the record is complete (MI-STD-010).

## Requirement inheritance

The [standard](../../standards/managed-identity.md) lines apply to this pattern.
"Inherited" means this pattern carries the line, not that it is met. No code sets
any line completely. The module sets parts of MI-STD-004, 005, 006, 014, 017,
018 and 019, and every line stays yours to do or check through the step named.
All are recommended, not accepted. A Checkov check, an OPA rule and an Azure
Policy definition cover only GR-003, the tag line. The coverage register credits
that as partial and nothing else. The [policy coverage note](../../../infra/policy-as-code/ManagedIdentity.md)
says what they do not check, and the Azure Policy definition has not been
evaluated in Azure. See the
[coverage register](../../standards/all-resources/coverage.yaml).

| ID | Disposition | Reason | Level |
| --- | --- | --- | --- |
| MI-STD-001 | Inherited | You do it (steps 1 and 2). | Must |
| MI-STD-002 | Inherited | You do it (step 5). The roles are your input. | Must |
| MI-STD-003 | Inherited | You do it (step 5). Count every holder of the assign action. | Must |
| MI-STD-004 | Inherited | You do it (steps 1, 6 and 7). | Must |
| MI-STD-005 | Inherited | You do it (steps 3 and 4), only when a credential exists. | Must |
| MI-STD-006 | Inherited | You do it (steps 3 and 7), only when a credential exists. | Must |
| MI-STD-007 | Inherited | You do it (step 9 and the [runbook](../../runbooks/managed-identity.md#access-review)). | Should |
| MI-STD-008 | Inherited | Applies only if the workload must keep running through a region failure. You do it (step 1). | Should |
| MI-STD-009 | Inherited | You do it (steps 4 and 5). | Must |
| MI-STD-010 | Inherited | You do it (step 10). | Should |
| MI-STD-011 | Inherited | You do it (step 8). | Must |
| MI-STD-012 | Inherited | You do it (step 8). | Should |
| MI-STD-013 | Inherited | Applies only if you use Entra diagnostic settings. This pattern has no step for it. The setting is tenant-wide, so the identity and security owner does it. | Should |
| MI-STD-014 | Inherited | You do it (steps 3 and 4). | Must |
| MI-STD-015 | Inherited | You do it ([Run it](#run-it) and the [runbook](../../runbooks/managed-identity.md#delete-the-identity)). | Must |
| MI-STD-016 | Inherited | You do it ([runbook](../../runbooks/managed-identity.md#delete-the-identity)). | Should |
| MI-STD-017 | Inherited | You do it (step 3). | Must |
| MI-STD-018 | Inherited | You do it (steps 3 and 5). The module creates credentials in order and no role assignments. No plan was reviewed in Azure. | Should |
| MI-STD-019 | Inherited | You do it (steps 3 and 4). The module rejects blank tags, and the Checkov and OPA GR-003 controls check them in a plan. They are partial and not run in Azure. | Must |

## Run it

The identity and security owner owns the identity, its assignments and its
credentials. Workload owners own the host and what it calls. Review cadence,
thresholds and recipients are your inputs.

| Alert | Signal | Note |
| --- | --- | --- |
| Identity deleted | Activity log alert rule on the identity's delete operation | The operation name is unverified. See the [runbook](../../runbooks/managed-identity.md#signals) |
| Role assignment or credential changed | Activity log alert rule scoped to the target scopes in your record | It fires for every principal in that scope and cannot filter by principal. Accept the noise or filter it downstream |
| Workload cannot sign in | No verified signal. See the [runbook](../../runbooks/managed-identity.md#signals) | A cached token can hide a removed assignment until it expires |

Make every change through a saved, checked plan. Portal changes can differ from
state.

| Change | How to do it safely |
| --- | --- |
| Add a role assignment | The owner approves the task and scope. Add it to the code and the record, then test (steps 5 to 7) |
| Remove a role assignment | Confirm no workload needs it, remove it through a plan, then test refusal. The change can take time to apply |
| Add or change a federated credential | Record the new issuer and subject first. Change one credential at a time, because concurrent changes fail with HTTP 409. Allow minutes before you test. Removing a credential while the lock is on was refused with `ScopeLocked`, and creating one succeeded (one Azure CLI run in East US, and the Terraform path was not tested). Lift the lock before a removal, as in the [delete runbook](../../runbooks/managed-identity.md#delete-the-identity) |
| Retire the identity | [Delete the identity](../../runbooks/managed-identity.md#delete-the-identity). The approver agrees first |
| Move to another region | Create a new identity, move the assignments and credentials, then retire the old one. This is untested |

For recovery use the [runbook](../../runbooks/managed-identity.md). It is
untested.

## Gaps and limits

- **Code and policy are partial.** The module and example root exist with
  mock-provider tests and the 11 December 2026 single-service Azure component
  test (workload token exchange, target authorisation and recovery remain
  untested). Only GR-003 has a Checkov check, an OPA rule and an Azure Policy
  definition, and the definition is not deployed or evaluated in Azure. Lock and
  scope checks are manual, and no role assignment is in code.
- **Data loss when you change credentials.** Removing or reordering a
  credential replaces every credential after it, and the workloads on them
  cannot sign in meanwhile. Append new credentials only. Remove from the end.
- **Inferred, untested:** a delete or replace gives a new principal ID, removing
  a federated credential stops sign-in, the issuer's side needs no change for a
  new principal ID, `--assignee-object-id` works for deleted principals, GR-001
  and GR-002 do not apply to the identity, and the standard's three
  `not_applicable` reasons (network, encryption and threat protection) hold.
  Inline marks point here.
- **Still unverified:** case sensitivity of issuer and subject matching, whether
  the client ID changes on recreation, the activity log operation names, the retention of
  managed identity sign-in logs, region behaviour of the federated exchange and
  the `--query` property names. No claims file exists.
- **Pages the verifier did not open:** the federated credential create trust
  page, the role assignment steps page and the tagging page.
- **No regional design (MI-STD-008).** Region failure behaviour is not designed.
- **Service support differs.** Which hosts accept the identity, and which targets
  accept its token, is checked for each integration.
- **Not designed:** system-assigned identities, app registrations, flexible
  federated credentials (a preview feature), conditional access for workload
  identities and cross-tenant use. The `az identity create` command has
  `--isolation-scope` and `--resource-restriction` options. They exist, and this
  pattern does not recommend them.
- **Questions for the owner:**
  - No alert covers removal of the lock, because MI-STD-012 does not include
    `Microsoft.Authorization/locks/write` and `/delete`. Do you want one?
  - Who approves a recreate during an incident, when the approver in MI-STD-015
    cannot be reached?
- No ADR records these choices. A choice between identity types or one that
  affects many workloads needs an ADR through the repository owner.

## Sources

Microsoft statements link to Microsoft Learn pages. New pages are candidates in
the [source register](../../../sources/README.md):
[user-assigned identity management](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/how-manage-user-assigned-managed-identities),
[managed identity FAQ](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq),
[federation considerations](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations),
[lock resources](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources),
[activity log](https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log),
[built-in identity roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/identity)
and [Entra log categories](https://learn.microsoft.com/entra/identity/monitoring-health/concept-diagnostic-settings-logs-options).
The [create a federated credential page](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
was not opened by the verifier. Our answers to Microsoft's recommendations are not
yet written. The [resource standard](../../standards/managed-identity.md) has no
Microsoft recommendations block.
