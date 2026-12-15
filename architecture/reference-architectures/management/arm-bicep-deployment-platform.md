---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Template deployment with ARM templates and Bicep reference architecture

This design shows how a platform team can deploy Azure resources safely with
Azure Resource Manager (ARM) templates or Bicep. It is for teams that meet or
already run these tools.

**This repository uses Terraform** for its infrastructure. It prefers an Azure
Verified Module, which may require the `azapi` provider, and uses `azurerm` for
resources written in the repository. This design does not change that choice and
adds no templates. If you follow this repository, you do not need it, except to
migrate Azure Blueprints.

**Time-critical:** Azure Blueprints (Preview) retires on 31 January 2027,
phased from 31 July 2026 [TD-SRC-021].

- **From 31 December 2026, existing blueprint assignments cannot be modified**,
  including their lock mode. They can still be deleted [TD-SRC-023].
- **Export before 31 January 2027: unexported definitions, versions and
  assignments are deleted on that date and cannot be recovered, and blueprint
  locks stop working** [TD-SRC-023].

See [Azure Blueprints migration](#azure-blueprints-migration).

You decide which tool manages each scope, which stack scope to use, what happens
to removed resources and who may bypass protection. Start with
[Variants and key decisions](#variants-and-key-decisions), then follow
[First stack deployment](#first-stack-deployment).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.3 |
| Domain | Management; identity, governance, security and networking dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | 2026-12-08. TD-SRC-001 to 023 checked in a separate evidence pass. TD-SRC-024 to 031 read during revision. No design review. |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. **Inference**
marks a reading of the sources that no source states. Other cited statements
describe documented behaviour, which has not been tested in Azure. Keys such as
`TD-SRC-001` are listed under [Related artefacts and sources](#related-artefacts-and-sources).

## Terms

| Term | Meaning here |
| --- | --- |
| Bicep | A language for describing Azure resources. It converts to ARM JSON templates. |
| Deployment stack | An Azure resource that manages a group of resources as one unit [TD-SRC-004]. |
| Managed resource | A resource the stack tracks because its template defines it. Detaching stops the tracking but keeps the resource. |
| Deny settings, deny assignment | Stack settings that block changes or deletion. Azure enforces them with a deny assignment, which overrides role permissions. |
| Template spec | A versioned template stored as an Azure resource and shared with role-based access [TD-SRC-009]. |
| What-if | A preview of the changes a deployment would make. |
| Incremental mode | The default. It keeps resources that the template does not mention. |
| Complete mode | Deletes resources in the resource group that the template does not mention. |
| Blueprint lock | The deny assignment an Azure Blueprints assignment adds in "Read Only" or "Do Not Delete" mode [TD-SRC-026]. |
| Short-circuiting | What-if skipping resources it cannot evaluate before deployment. |
| `ProviderNoRbac` | A what-if validation level that checks read permissions only. |

## Problem

Teams deploy Azure resources through templates with write and sometimes delete
authority. Without agreed tool boundaries, review and delete behaviour, one
deployment can overwrite or remove another team's resources.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Standardised, preferably declarative infrastructure as code | TD-SRC-018 | Microsoft advice |
| Predictable change and removal | TD-SRC-003, 004, 007 | Documented behaviour |
| Azure Blueprints retirement | TD-SRC-021, 023 | Documented |
| No secrets in templates or parameters | GR-002, TD-SRC-016 | Repository guardrail |
| Cost tags in code | GR-003 | Repository guardrail |

## Benefits

Expected, not measured: one managing tool per resource, previewed changes,
explicit delete behaviour and repeatable redeployment.

## Scope

### Applicability

Bicep and ARM templates fit Azure-only deployments where a team already uses
them or its organisation chooses them.

- **Microsoft recommends** looking at Bicep when considering infrastructure as
  code options [TD-SRC-001].
- Bicep is Azure-specific. Microsoft says Terraform is likely the better option
  for multicloud, virtualisation or on-premises needs [TD-SRC-020].
- Terraform is fully supported on Azure [TD-SRC-018], and the platform landing
  zone accelerator offers Terraform or Bicep [TD-SRC-019].

Tool choice, scopes, approvals and risk acceptance are inputs the adopting
organisation supplies.

### Inclusions

Tool boundaries, deployment scopes, deployment stacks, template specs,
what-if, identity, secrets, limits, monitoring and lifecycle.

### Exclusions

Terraform design and state, the resources being deployed (their own
architectures), data recovery, Azure Policy design and pipeline product choice.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Decision record for infrastructure tool boundaries | TD-OPEN-001 | Platform owner, TBD |
| Template control coverage | TD-OPEN-002 | Policy owner, TBD |
| Deployment scripts, Bicep module registry, and identity federation for pipelines other than Azure Pipelines | TD-OPEN-004 | Engineering, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Deployment owners submit reviewed templates to a pipeline that calls Resource Manager. | Platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Deployment stack, direct deployment or template spec. Consumers supply scope, parameters and role requests. | Platform and identity owners. |
| Service expectations | Support hours, change windows and recovery objectives TBD. Resource Manager has no SLA of its own [TD-SRC-013]. | Platform owner; no commitment. |
| Ownership and boundaries | Platform sets which tool manages which scope. Deployment owners review changes and own rollback. | Hand-offs unverified. |

## Requirements and traceability

Design-scoped requirements, not approved enterprise obligations. Provisioning
requirements are recorded in the
[template deployment resource standard](../../standards/arm-bicep-deployment.md).

| Source ID | Source | Verification status |
| --- | --- | --- |
| TD-SRC-000 | Request to author a template deployment design | Not a versioned record; business requirements unverified |
| TD-SRC-001 to 031 | Microsoft Learn pages listed at the end | Checked 2026-12-08, not tested in Azure. The limits page was read in part. |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| TD-REQ-001 | One managing tool per resource (TD-SRC-000) | Scope ownership recorded | TD-D1, TD-D2 | Inventory missing |
| TD-REQ-002 | Preview and review changes (TD-SRC-003, 018) | Reviewed preview per release | TD-D3 | Pipeline evidence missing |
| TD-REQ-003 | Control removal and protection (TD-SRC-004, 005) | Delete and deny behaviour recorded per stack | TD-D4, TD-D8 | Delete, move and deny tests missing |
| TD-REQ-004 | Least-privileged deployment and no exposed secrets (GR-002, TD-SRC-016) | Roles TBD; secret scan clean | TD-D6 | Review and scan missing |
| TD-REQ-005 | Recover and redeploy (TD-SRC-013, 018) | Recovery objective TBD | TD-D7 | Redeployment test missing |
| TD-REQ-006 | Move off Azure Blueprints before retirement (TD-SRC-021, 023) | Everything exported, lock protection replaced and no dependency on Blueprints before 31 January 2027 | TD-D5 | Inventory missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.3,
2026-12-08, owner TBD. They have not been rendered or visually reviewed and use
generic shapes. Dotted arrows are management or protection relationships.

### Context and logical view

**Template deployment platform, context and logical view.** Status:
recommended, not deployed.
[Source](../../diagrams/arm-bicep-deployment-platform-logical.mmd).

```mermaid
flowchart LR
  author["External: deployment owner"]
  repo["Recommended: template repository"]
  reviewer["External: reviewer"]
  gate["Preview completeness and destructive-change gate"]
  subgraph pipe["Trust boundary: pipeline"]
    pipeline["Recommended: pipeline with deployment identity"]
  end
  subgraph azure["Trust boundary: Azure control plane"]
    arm["External: Azure Resource Manager"]
    stack["Recommended: deployment stack"]
    resources["External: managed resources"]
  end
  vault["Optional: Key Vault parameter"]
  activity["External: activity log and alerts"]

  author -->|"commit"| repo
  reviewer -->|"approve change"| repo
  repo -->|"release"| pipeline
  pipeline -->|"1. validate and what-if over HTTPS"| arm
  arm -->|"preview and diagnostics"| gate
  reviewer -->|"2. approve complete, reviewed result"| gate
  gate -->|"allow approved revision only"| pipeline
  pipeline -->|"3. deploy approved change over HTTPS"| arm
  arm -->|"create or update"| stack
  stack -.->|"manage, delete or detach, deny"| resources
  arm -->|"read secret"| vault
  arm -.->|"record operations"| activity
```

Text description: a reviewed change is released by a pipeline whose identity
can write at the target scope. The pipeline runs what-if first. A reviewer
approves that result only after checking completeness, diagnostics and any
destructive change. The pipeline deploys only the approved revision.
Resource Manager deploys a stack that manages the resources and, if configured,
denies changes to them.

### Deployment view

**Template deployment platform, deployment view.** Status: recommended, not
deployed.
[Source](../../diagrams/arm-bicep-deployment-platform-deployment.mmd).

```mermaid
flowchart TB
  pipeline["Recommended: deployment pipeline"]
  endpoint["External: management.azure.com, global endpoint"]
  subgraph mg["Management group (adopter input)"]
    mgstack["Optional: management group stack"]
    subgraph sub["Subscription"]
      substack["Recommended: subscription stack, includes the resource group"]
      spec["Optional: template spec"]
      subgraph rg["Resource group, location holds metadata"]
        rgstack["Optional: resource group stack, group deletion bypasses deny"]
        res["External: workload resources"]
      end
    end
  end

  pipeline -->|"deploy"| endpoint
  endpoint -->|"apply at chosen scope"| mg
  substack -.->|"option A: manages group and resources"| res
  rgstack -.->|"option B, instead of A: manages resources"| res
  spec -.->|"supplies template"| pipeline
```

Text description: the pipeline calls the global management endpoint. Stacks can
sit at management group, subscription or resource group scope. Use one stack to
manage a given resource, not both options. Where deny
protection must survive resource group deletion, deploy at subscription scope
and include the resource group in the Bicep file [TD-SRC-005]. Direct
deployments can also target the tenant, which is not shown. Deployment history
and stack records are held by Azure. There
is no state file.

## Variants and key decisions

No decision is accepted. The [ADR catalogue](../../standards/decisions/README.md) has no
infrastructure tool record. The adopting organisation makes these choices.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| TD-D1 | TD-REQ-001 | Use Terraform for work that follows this repository. A Bicep-based organisation records its own decision. | Recommended; repository rules | TBD |
| TD-D2 | TD-REQ-001 | Give each resource one managing tool. Import or handover takes planning. | Recommended | TBD |
| TD-D3 | TD-REQ-002 | Review and approve a what-if result before deployment. For stacks, use stack what-if. What-if does not replace testing. | Recommended; TD-SRC-003, 006, 022 | TBD |
| TD-D4 | TD-REQ-003 | Deploy templates as stacks, as Microsoft recommends, and set delete and deny behaviour explicitly. Start with `detachAll` and `denyDelete`. Use `detachAll` for data-bearing resources. Any delete setting needs a reviewed stack what-if and explicit authorisation. Where deny protection matters, use a subscription-scoped stack that includes the resource group. Deletion tidies resources but can destroy data. | Recommended; TD-SRC-004, 005, 006, 018 | TBD |
| TD-D5 | TD-REQ-006 | Export all Blueprints content, then replace it with deployment stacks and template specs now, as Microsoft recommends. Replace blueprint lock protection before 31 January 2027. | Recommended; TD-SRC-021, 023, 026 | TBD |
| TD-D6 | TD-REQ-004 | Deploy only through pipelines, with a scoped identity, secure parameters and secret scanning. The pipeline identity follows [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): prefer a managed identity or workload identity federation over a stored secret. | Recommended; TD-SRC-016, 018, 027 | TBD |
| TD-D7 | TD-REQ-005 | Use incremental mode and redeploy from source. Do not use complete mode, or rollback on error that relies on it. Redeploying earlier source through a stack set to `deleteResources` or `deleteAll` deletes managed resources added since, including data stores. Redeploy with `detachAll` unless a reviewed stack what-if and explicit authorisation allow deletion. | Recommended; TD-SRC-004, 006, 007, 008 | TBD |
| TD-D8 | TD-REQ-003 | Name who is excluded from deny settings and how an emergency change is made. Exclude a break-glass administrator group and the pipeline identity only where needed. Group membership, approvers and expiry are adopter inputs. | Recommended; TD-SRC-004 | TBD |

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact |
| --- | --- | --- | --- |
| Terraform | TD-D1 | This repository; multicloud or on-premises needs | State management needed |
| Direct incremental deployment | TD-D4 | Simple additive changes, or tenant scope | Does not remove resources dropped from the template |
| Deployment stack | TD-D4 | Managed lifecycle at management group, subscription or resource group scope | Not listed for tenant scope |
| Template spec | TD-D5 | Sharing versioned templates with role-based access | About 2 MB per template spec |
| Complete mode | TD-D7 | Not recommended | Being deprecated |

No exception is approved.

## Platform design

### Building blocks and interfaces

| Building block | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Bicep or ARM JSON | Declarative definition; TD-REQ-001 | Bicep converts to ARM JSON during deployment; no state files | Deployment owner; TD-SRC-001, 002 |
| Resource Manager | Validate, order and apply; TD-REQ-002 | `https://management.azure.com` | Provider; TD-SRC-001, 013 |
| What-if | Preview; TD-REQ-002 | Azure CLI, PowerShell or API | Deployment owner; TD-SRC-003, 022 |
| Deployment stack | Group lifecycle; TD-REQ-003 | Azure CLI 2.61.0 or later, or Azure PowerShell 12.0.0 or later | Platform; TD-SRC-004 |
| Template spec | Shared template; TD-REQ-006 | Azure resource with role-based access | Platform; TD-SRC-009 |

Bicep is free, open source and covered by Microsoft Support. Experimental
features are not supported [TD-SRC-002].

### Deployment behaviour

- Incremental is the default mode [TD-SRC-007]. It still reapplies all
  properties: unspecified ones are reset to default values.
- Complete mode is not recommended and will be gradually deprecated. No date
  was seen. Only root-level templates support it. It has no subscription-level
  support and is not supported in the portal [TD-SRC-007].
- Rollback on error redeploys an earlier deployment in complete mode, so
  resources not included in that earlier deployment are deleted. You can use it
  only with root-level deployments. It applies to resource group deployments,
  reuses the same parameters, needs unique deployment names and does not affect
  data [TD-SRC-008]. **Inference:** it depends on a mode being deprecated.

### Preview with what-if

- What-if needs the same permissions as deployment [TD-SRC-003]. The
  `ProviderNoRbac` validation level checks read permissions only (Azure CLI
  2.76.0 or later, PowerShell 13.4.0 or later). The default is `Provider`
  [TD-SRC-022].
- It expands at most 500 nested templates and 800 resource groups, within five
  minutes. The rest are reported as `Ignore` [TD-SRC-003].
- Short-circuiting can exclude resources, `templateLink` and template spec
  references are not expanded, and properties can be wrongly reported as
  deleted [TD-SRC-022].
- **Fail closed on incomplete previews.** Microsoft states that a successful
  what-if or empty change list does not establish deployment safety (TD-SRC-022).
  Pin a CLI or PowerShell version that exposes diagnostics. Stop on unresolved
  short-circuiting, Ignore results, missing linked templates or unreviewed
  deletes and detachments. Reconcile the expected resource inventory against
  the preview. Inspect linked templates separately. Capture the reviewed source
  revision, parameters, scope and result, and rerun if any changes before apply.
  A read-only preview is not proof that the deployment identity has write
  permissions. Check the actual deployment identity and policy separately.
- Stack what-if is a resource,
  `Microsoft.Resources/deploymentStacksWhatIfResults`, kept for one to three
  hours, with up to 800 per scope. It is point-in-time, not continuous drift
  monitoring. Its noise baseline applies only to stacks deployed on or after
  13 August 2026 [TD-SRC-006].

### Deployment stacks

`actionOnUnmanage` sets what happens to a resource the stack stops managing,
after an update or stack deletion [TD-SRC-004]. Stacks detach by default.

| Value | Effect | When to pick it |
| --- | --- | --- |
| `detachAll` | Detaches resources and resource groups. Nothing is deleted. | **Recommended** start, and for anything holding data |
| `deleteResources` | Deletes managed resources, but not resource groups | Disposable resources, after a reviewed what-if and authorisation |
| `deleteAll` | Deletes managed resources and resource groups, and everything in those groups | A whole disposable environment, after a reviewed what-if and authorisation |

The warning about deleting all resources applies when a stack deletes managed
resource groups. The narrower exception concerns unmanaged resources in the
group where the stack itself is located [TD-SRC-004]. Do not extrapolate that
exception to every managed resource group. Inventory every resource in a group
before authorising deletion, including resources outside the template. Use
`detachAll` for a shared or data-bearing group. Never bypass an out-of-sync
stack warning in automation. Reconcile the actual managed inventory first.

Do not use `DeleteResourcesAndResourceGroups`. It detaches and is being removed
[TD-SRC-005].

Deny modes are `none`, `denyDelete` and `denyWriteAndDelete`. **Recommended:**
start with `denyDelete`. Use `denyWriteAndDelete` where every change must go
through the stack, after you have rehearsed an emergency change.

Protection and its limits:

- Deny settings cover control plane operations on explicitly created resources
  only [TD-SRC-004].
- Unmanaged child resources are excluded unless deny settings are applied to
  child scopes. A managed resource group's deny settings never apply to its
  child scopes, but the stack still applies the setting to every other resource
  it manages. Only unmanaged resources in the group are left unprotected
  [TD-SRC-004].
- Up to five excluded principals. Adding more returns no error. Up to 200
  excluded actions. **Microsoft recommends** managing exclusions through group
  membership [TD-SRC-004].
- For resource-group-scoped stacks, deleting the resource group bypasses deny
  assignments. To avoid this, deploy to the subscription scope and include the
  resource group in the Bicep file [TD-SRC-005]. The same page gives an
  alternative: if a lock is active on any resource in the group, the group
  delete operation fails.
- Deny assignments are not available at management group scope (they are when
  the stack targets a subscription). Stacks cannot delete Key Vault secrets and
  do not support the Microsoft Graph provider [TD-SRC-005].
- Up to 800 stacks and 2,000 deny assignments per scope [TD-SRC-005].

#### Moving a managed resource

Moving a managed resource removes its stack protection. The documented interim
mitigation is a read-only lock on the resource group [TD-SRC-005].

**Warning: a read-only lock blocks much more than moves.** It blocks updates,
deletion and many actions on everything in the group. Documented examples
[TD-SRC-024]:

- Nobody can start or restart a virtual machine in the group.
- App Service plans in the group cannot be scaled up or out.
- Runbooks in an automation account in the group cannot start.

These can stop incident response. **Recommended:** use the lock only where the
blocked operations are acceptable, and test it outside production first.
Otherwise restrict move rights.

You can still read the stack. Existing deny assignments continue to protect managed resources [TD-SRC-005].
The lock blocks redeployment, updates, deletion and creation of a stack what-if result resource in the locked group.
This also affects excluded principals and subscription-scoped stacks that deploy to the group [TD-SRC-005].
The release owner must authorise temporary removal before a required preview, update or deletion.
Restrict move rights while the lock is absent. Review the resulting what-if before any destructive operation.
Reapply and verify the lock after success or failure. Rehearse the full sequence in an isolated test scope.
These are recommended operating steps, not a performed lock or recovery test.

#### Emergency change

**Recommended**, to be written into a runbook before deny settings reach
production:

1. Name the break-glass group excluded from deny settings, who approves its use
   and who may update the stack. These are adopter inputs.
2. If the pipeline is unavailable, a member makes the change or updates the
   stack with Azure CLI or PowerShell. Updating a stack that has deny settings
   needs permission to manage them [TD-SRC-004].
3. Record the change from the activity log.
4. Put the change into source, redeploy and remove temporary membership. Check
   that stack what-if reports no unexpected difference.

Rehearse this. No rehearsal is recorded.

#### Tools and out-of-sync errors

**Use Azure CLI or PowerShell.** Microsoft's page is inconsistent about portal
support [TD-SRC-004]. Its introduction says you can create and update stacks in
the portal. Its portal tabs for those tasks say "This feature isn't implemented
at this time." It also documents viewing and deleting stacks in the portal at
resource group and subscription scope, and says there is no portal interface
yet.

When a stack reports it is out of sync, review the resource list before using
the bypass option. Do not use it by default [TD-SRC-004].

### First stack deployment

**Recommended** order for a subscription-scoped stack. It has not been run in
Azure.

1. Record the managing tool and owner for the scope. Check: no other tool
   manages the same resources.
2. Get roles. The identity needs write access on the resources and the
   deployment operations. It also needs Azure Deployment Stack Owner to set deny
   settings [TD-SRC-003, 004]. Check: role assignments exist at the intended
   scope only.
3. Write the Bicep file, including the resource group, required tags and
   `@secure()` parameters. Check: the secret scan is clean.
4. Preview with `az stack-whatif sub create`. It works before the stack exists
   [TD-SRC-006]. Check: you expect every listed change, with no unexpected
   `Delete`, `Detach` or resource moving from `notManaged` to `managed`.
5. Have a reviewer approve that result. Stored results last one to three hours
   [TD-SRC-006].
6. Create the stack. Placeholders are adopter inputs. Check: the command
   succeeds.

   ```azurecli
   az stack sub create \
     --name '<deployment-stack-name>' \
     --location '<location>' \
     --template-file '<bicep-file-name>' \
     --action-on-unmanage 'detachAll' \
     --deny-settings-mode 'denyDelete'
   ```

7. Run `az stack sub show --name '<deployment-stack-name>' --output 'json'`.
   Check: every expected resource is listed with status `managed` and the
   expected `denyStatus` [TD-SRC-004].

Stack what-if needs the `Microsoft.Resources/deploymentStacksWhatIfResults/write`
action. With deny settings it also needs
`Microsoft.Resources/deploymentStacks/manageDenySetting/action` [TD-SRC-006].

### Identity and secrets

- Deploying needs write access on the resources and all
  `Microsoft.Resources/deployments` operations [TD-SRC-003].
- Stack roles are Azure Deployment Stack Contributor, which cannot manage deny
  assignments, and Azure Deployment Stack Owner. Enforcement of
  `manageDenySetting/action` is rolling out across regions [TD-SRC-004].
- Template specs use Template Spec Reader and Contributor. Deployers also need
  deployment permissions [TD-SRC-009].
- A Key Vault parameter needs `enabledForTemplateDeployment` on the vault and
  `Microsoft.KeyVault/vaults/deploy/action` [TD-SRC-015].
- **Microsoft recommends** managed identities and service-managed certificates
  wherever possible, `@secure()` parameters, no secure data in Bicep outputs
  and no secrets in the repository [TD-SRC-016].
- **Microsoft recommends** scanning repositories for secrets and deploying only
  through pipelines [TD-SRC-018].

**Warning:** Owner and Contributor include
`Microsoft.KeyVault/vaults/deploy/action` [TD-SRC-015]. **Inference:** anyone
holding either role over an enabled vault can pass its secrets into a template
deployment. **Recommended:**

- Use dedicated vaults for deployment secrets, following the
  [Key Vault standard](../../standards/key-vault.md).
- Grant deployers a custom role with only that action, at the narrowest scope
  that works [TD-SRC-015].
- Review who holds Owner and Contributor over those vaults.

**Private or firewalled vaults:** the trusted services list includes the Resource
Manager template deployment service, for passing secure values during deployment
[TD-SRC-030]. The bypass still applies when public network access is `Disabled`,
but not when a network security perimeter overrides it [TD-SRC-029].
**Inference:** a vault with the firewall on and the bypass off blocks a Key Vault
parameter. The Key Vault standard turns the bypass off (KV-STD-003), so this path
needs an approved exception. Not tested.

**Pipeline identity:** GR-002 applies to it. **Recommended:** prefer a managed
identity or workload identity federation. For Azure Pipelines, Microsoft
recommends workload identity federation and does not recommend a secret
[TD-SRC-027]. Other pipeline products are unverified. If neither is possible,
record an exception. Use least privilege, keep the secret in an approved managed
secret store, restrict access, rotate it and monitor it.

### Network path

- Clients use the global endpoint `https://management.azure.com`
  [TD-SRC-013]. TLS versions older than 1.2 have been unsupported since
  1 March 2025 [TD-SRC-012].
- Resource management private link is applied only at the root management
  group, so it affects the whole tenant. Azure Kubernetes Service and
  multi-tenant use are not supported, and its private DNS zone breaks
  [Azure Bastion](../networking/azure-bastion-platform.md) [TD-SRC-014].
  **Recommended:** treat it as a tenant-wide network decision, and record a
  GR-001 exception if it is not used.
- Unchecked: private deployment scripts and private Bicep registry networking.

### Limits and throttling

| Item | Limit | Source |
| --- | --- | --- |
| Template contents | 256 parameters, 256 variables, 64 outputs, 800 resources including copy count | TD-SRC-010 |
| Sizes | 4 MB template, 4 MB parameter file, 1 MB resource definition | TD-SRC-010 |
| Deployment history | 800 per resource group and subscription, deleted automatically near the limit; 800 per management group, deletion behaviour conflicting (below) | TD-SRC-010 |
| Locations | 10 for subscription and management group deployments | TD-SRC-010 |

**Conflict:** the management group footnote says both to delete history you no
longer need and that "Deployments are automatically deleted from the history as
you near the limit." [TD-SRC-010]. **Recommended:** monitor management group
history and do not rely on automatic deletion until tested.

- Throttling uses a token bucket per region, per subscription and per service
  principal: reads 250 (refill 25 per second), writes 200 (10 per second),
  deletes 200 (10 per second). The global limit is 15 times larger. Resource
  providers throttle separately. A `429` response carries `Retry-After`
  [TD-SRC-011].
- Conflicting concurrent updates return `409` [TD-SRC-012].
- **Microsoft recommends** layering pipelines by lifecycle, and not taking the
  latest tool or API versions without checking [TD-SRC-018].

### Resilience and recovery

These statements cover Resource Manager only, not the resources deployed
[TD-SRC-013]:

- It uses availability zones in many regions automatically.
- Many regions have a backup region. You cannot select it or start failover.
- Some backing stores have no cross-region replication, so some operations
  might stay unavailable.
- There is no native backup. **Microsoft recommends** keeping infrastructure as
  code in source control. Exported templates are not a complete recovery
  artefact.

The resource group location stores metadata. **Microsoft recommends** the same
region as the resources [TD-SRC-012]. **Microsoft recommends** testing
deployment, rollback and recovery, and handling orphaned resources
[TD-SRC-018].

### Monitoring

- Resource Manager offers traffic and latency metrics per subscription, kept
  93 days, for synchronous requests only. It has no resource logs. Use the
  activity log and activity log alerts [TD-SRC-017].
- Azure keeps activity log events for 90 days. A diagnostic setting can send
  them to a Log Analytics workspace for longer [TD-SRC-028].
- Requests rejected at authentication or authorisation, before an operation
  starts, create no activity log entry and trigger no activity log alert
  [TD-SRC-028].
- You can set up Service Health alerts [TD-SRC-013].

**Recommended:**

- Set up Service Health alerts.
- Alert on stack changes and deletion (including deny setting changes), lock
  removal, role assignment changes and bulk deletes. Test that each alert fires.
- Export the activity log to a workspace with agreed retention.
- Name who responds. Retention and responder are adopter inputs.

### Cost

Bicep tooling is free [TD-SRC-002]. Costs come from the deployed resources.
Deployment script compute and Bicep module registry charges are unchecked.

### Azure Blueprints migration

Azure Blueprints (Preview) retires on 31 January 2027, phased from 31 July
2026. **Microsoft recommends** moving to deployment stacks and template specs
[TD-SRC-021]. Some template and Bicep overview text still mentions Blueprints. Treat it as
stale.

Retirement phases [TD-SRC-023]:

| When | Effect |
| --- | --- |
| Since 31 October 2026 | Definitions cannot be modified and no new assignments can be made |
| From 31 December 2026 | Existing assignments cannot be modified |
| 31 January 2027 | Unexported definitions, versions and assignments are deleted and cannot be recovered. Blueprint locks ("Do Not Delete" and "Read Only") stop functioning. Resources created through blueprints remain. |

#### What blueprint locks do

| Lock mode | What the deny assignment blocks [TD-SRC-026] | Effect on migration (**Inference**) |
| --- | --- | --- |
| Don't Lock | Nothing | A stack can take over the resources |
| Do Not Delete | Delete operations | A stack can deploy while the assignment stays, if it deletes nothing |
| Read Only | All operations except reads and a few actions | A stack deployment that writes to these resources is blocked. Release the lock first. |

Blueprint locks apply to everyone except the assignment's identity and principals
excluded when the assignment was set. To release one, update the assignment to
"Don't Lock" or delete the assignment. Deleting it removes its locks and leaves
the resources [TD-SRC-026].

#### Migration steps

**Recommended**, in order, all completed before 31 January 2027:

1. List blueprint definitions, versions and assignments at every scope, with
   each assignment's lock mode. Use the Blueprints portal and each management
   group. Do not rely on the impacted view alone: it lists impact by
   subscription, so definitions saved at a management group and not assigned to
   any subscription do not appear [TD-SRC-023]. Count assignments stored in
   subscriptions and in management groups separately. Check: counts are recorded.
2. Export now. Do not delay the export for the rewrite.
   - Definitions: get each with `Get-AzBlueprint`, then run
     `Export-AzBlueprintWithArtifact` with `-OutputPath`. Use `-Version` to
     export each version [TD-SRC-025].
   - Assignments stored in a subscription: in each subscription, read each with
     `Get-AzBlueprintAssignment` and save the result. The cmdlet takes a
     subscription ID, or uses the current subscription [TD-SRC-031].
   - Assignments stored in a management group: list and save these separately
     [TD-SRC-026]. **Inference, untested:** send a REST `GET` for each one to
     `https://management.azure.com/providers/Microsoft.Management/managementGroups/{assignmentMG}/providers/Microsoft.Blueprint/blueprintAssignments/{assignmentName}?api-version=2018-11-01-preview`.
   - No assignment export command was found. Confirm that the saved data holds
     parameters, lock mode and excluded principals.
   - Check: exported definition, version and assignment counts match step 1,
     and the reviewed non-sensitive files are in protected source control. Keep
   raw exports in an approved restricted location, not in a public repository.
   Review parameters and identity references for secrets and sensitive values.
   Do not assume secure parameters can be exported or recovered. Record a
   separate approved source for values that the replacement deployment needs.
   The platform owner confirms the inventory and recovery access.
3. Rewrite the definitions as templates. Compare each blueprint lock with stack
   deny settings and their limits.
4. Deploy the replacement stacks in a test scope, using stack what-if first.
   Check: resources and protection match what you expect.
5. **Before 31 December 2026**, decide each "Read Only" assignment: change it to
   "Don't Lock", or record that deleting it will be the only way to release it.
   Changing it removes the protection, so do it only when you are ready to
   continue with step 6. **Inference:** the change may take up to about 30
   minutes to apply, because Azure Resource Manager caches role assignment
   details for that long [TD-SRC-026].
6. In the real scope, release "Read Only" locks. Azure Resource Manager caches
   role assignment details for up to 30 minutes [TD-SRC-026]. **Inference:**
   allow up to about 30 minutes in the change window for the release to apply.
   **Recommended:** check on the **Deny assignments** tab of
   **Access control (IAM)** that the blueprint deny assignment is gone. This may
   not prove that blocking has stopped while the cache lasts. To confirm the
   release, check that a test write or the stack deployment below succeeds. Do
   not use a tag change as the test, because "Read Only" allows it
   [TD-SRC-026]. Then deploy each stack with
   `detachAll` and deny settings to take over the resources. Review stack what-if
   first. It shows resources moving from `notManaged` to `managed`
   [TD-SRC-006]. Between release and deployment the resources are unprotected.
   Agree an interim control, such as a short change window with restricted write
   and delete roles.
7. Verify the new protection. Check: each resource shows `managed` and the
   expected `denyStatus`, and a blocked operation is refused on a test resource.
8. Only then delete the remaining blueprint assignments. Check: the resources
   remain and stack protection still applies.

If another tool, such as Terraform, will manage a resource, import it there
instead of using a stack. Put another protection control in place before you
release the blueprint lock. Conversion and takeover behaviour has not been tested
(TD-OPEN-003).

### Enterprise integration

| Integration area | Interface and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Management groups, subscriptions and resource groups | Enterprise owner provides scopes | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification |
| Identity | Pipeline identity and role assignments | Identity owner grants and reviews | See [platform identity and access](../security/platform-identity-access.md); untested |
| Networking | Management endpoint access | Network owner decides on private link | Not decided |
| Governance | Azure Policy assignments apply to deployments according to scope | Policy owner assigns and handles exceptions | No assignment evidence |
| Monitoring | Activity log and Service Health | Operations routes alerts and names a responder | See [Azure Monitor platform](azure-monitor-platform.md) |

## Security and threat model

Assets are templates, parameters, secrets, the pipeline identity and managed
resources. The pipeline identity holds write access at the deployment scope. No
threat model exists. This table is preliminary.

| Threat or risk ID | Requirement and control IDs | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| TD-T1: two tools overwrite each other, or one deletes another's resources | TD-REQ-001, 003; TD-D2, TD-D4 | One owner per resource; review managed list; platform | Delete and drift tests; missing | Portal or manual changes remain; not accepted |
| TD-T2: secrets exposed in templates, outputs or pipelines | TD-REQ-004; TD-D6; [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Secure parameters, secret scan; security | Scan result; missing | Logs may still expose values; not accepted |
| TD-T3: over-privileged or compromised pipeline identity | TD-REQ-004; TD-D6; [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Least-privileged scoped roles, protected approvals, managed identity or federation preferred; identity | Denied action tests; missing | Write access at scope remains; not accepted |
| TD-T4: deny protection bypassed by group deletion, move or child resource | TD-REQ-003; TD-D4 | Restrict delete and move rights; subscription-scoped stack that includes the resource group; restricted move rights, or a read-only lock on the group only where its [blocked operations](#moving-a-managed-resource) are acceptable, removed under an authorised preview, update or deletion change and verified afterwards; platform | Bypass tests; missing | Deny settings are not a full lock; not accepted |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Gap |
| --- | --- | --- | --- |
| [Template deployment operating pattern](../../patterns/management/deployment-standard.md), guidance | Preview, controlled change and rollback | TD-REQ-001 to 006 | Scoped operating pattern exists. Pipeline, migration and live rehearsal remain open |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. No Well-Architected service guide
was listed for ARM or Bicep on 2026-12-08. TD-SRC-018 is a design guide and
TD-SRC-013 is a reliability guide.

| Pillar | Requirement and decision IDs | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | TD-REQ-005; TD-D7 | No selectable failover; data recovery separate | TD-SRC-013 |
| Security | TD-REQ-004; TD-D6 | Federation checked for Azure Pipelines only; no template control | TD-SRC-016, 018, 027 |
| Cost Optimization | TD-REQ-001; GR-003 tags in code | Orphaned resources can keep charging | TD-SRC-018 |
| Operational Excellence | TD-REQ-001 to 003, 006; TD-D3 to TD-D5 | What-if noise and omissions | TD-SRC-018, 022 |
| Performance Efficiency | TD-REQ-002; split deployments by lifecycle | Throttling and size limits not load tested | TD-SRC-010, 011 |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Record tool and scope owner; grant roles | Supply templates, parameters and delete behaviour; follow [First stack deployment](#first-stack-deployment) | [Procedure](../../runbooks/arm-bicep-deployment-operations.md) exists. Rehearsal missing |
| Operations | Watch failed deployments, history and limits; run [emergency changes](#emergency-change) | Review previews and own rollback | Support model TBD; rehearsal missing |
| Change and transition | Review tool versions, API versions and Blueprints migration | Test in a non-production scope | Redeploying earlier source does not restore data |
| Exceptions and deprecation | Track complete mode use and remove it | Owners accept risk with expiry | None recorded |
| Offboarding | Decide detach or delete before removing a stack; remove roles | Authorise deletion and keep required data | Evidence missing |

## Deployment and guardrails

Terraform modules live under `infra/terraform/modules/`. This repository
implements no ARM or Bicep deployment module or root. The [operating pattern](../../patterns/management/deployment-standard.md) and [procedure](../../runbooks/arm-bicep-deployment-operations.md) guide reviewed changes.
Apply the [standard](../../standards/arm-bicep-deployment.md) to TD-REQ-001–006. An authored procedure is not execution evidence.

| Requirement ID | Pattern and component | Deployment root | Inputs and version | Status and owner |
| --- | --- | --- | --- | --- |
| TD-REQ-001 to 006 | [Operating pattern](../../patterns/management/deployment-standard.md), no module | None | Tool decision, scopes, identity, delete and deny behaviour | Not built; platform owner |

**No template control exists in this repository.** Its Checkov and OPA controls
read Terraform plans, so they do not check ARM templates or Bicep. Azure Policy
applies according to its assignments. Assignment evidence is unverified.

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| No requirement ID, [GR-001](../../standards/all-resources/GR-001-network-isolation.md): network paths, including management private link | None for templates | None for templates | Unverified | Design review and exception record; network owner |
| TD-REQ-004, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): no secrets, prefer managed identity | None for templates | None for templates | Unverified | Secret scan and review; security owner |
| TD-REQ-001, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): tags | None for templates | None for templates | Unverified | Tag review; policy owner |

## Current guardrail applicability

TD-REQ-004 and TD-D6 inherit TD-STD-001–003 and TD-STD-006 for deployment authority, exemptions, secrets and scanning. TD-REQ-003 inherits TD-STD-004–005 for retained definitions and privileged-change evidence. The procedure supplies manual checks, not execution results.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace TD-REQ-001–006 through the [arm-bicep-deployment standard](../../standards/arm-bicep-deployment.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify the deployment identity and authentication path. TD-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate deny-setting, lock-removal, move and resource-write authority. TD-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect secure parameters, template outputs and deployment logs. TD-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Record preview, deployment, lock and privileged change events. TD-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Redeploy configuration and test independent data recovery. TD-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Pin supported tools, API versions and template dependencies. TD-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve deployment regions and locations of scripts, logs and data. TD-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review exact templates, parameters, what-if and delete behaviour before execution. TD-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Reconcile stack ownership, detached resources, locks and manual changes. TD-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Example gates, subject to owner agreement.

| Gate | Evidence to obtain | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Scope, sources, traceability and open items | Platform architecture; not recorded |
| Architecture approval | Tool boundaries, threat model and delete behaviour | Architecture, security and operations; not recorded |
| Deployable | Templates, pipeline, tests and controls | Engineering, security and operations; not recorded |

## Validation checklist

- [ ] Inventory Blueprints use and set a migration date before 31 January 2027.
- [ ] Before 31 December 2026, decide how each "Read Only" blueprint assignment
      will be released.
- [ ] Export every blueprint definition, version and assignment, check the
      counts, and replace lock protection, before 31 January 2027.
- [ ] Record the managing tool for each scope.
- [ ] Review and approve what-if output in the pipeline.
- [ ] Test delete, detach, move and deny behaviour in a test scope.
- [ ] Where a read-only lock is used, confirm its blocked operations are
      acceptable and rehearse removal before what-if, update or deletion, then verify restoration after success and failure.
- [ ] Name excluded principals and rehearse an emergency change.
- [ ] Scan for secrets and review pipeline roles.
- [ ] Set activity log alerts, retention and a responder.
- [ ] Redeploy from source and recover data separately.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| TD-OPEN-001 | TD-REQ-001; TD-D1 | Tool boundaries for non-Terraform scopes not recorded; no ADR | Platform owners | Decision record | Open |
| TD-OPEN-002 | TD-REQ-004 | No control checks templates | Policy owners | Assessment and tests | Open |
| TD-OPEN-003 | TD-REQ-006; TD-D5 | Blueprints use unknown; conversion, takeover and assignment export not tested; assignments frozen from 31 December 2026; unexported content deleted 31 January 2027 | Platform owner | Inventory, export and migration test | Open |
| TD-OPEN-004 | TD-REQ-004 | Deployment scripts, registry, federation outside Azure Pipelines, private networking and stack regional availability unchecked | Engineering and evidence-verifier | Source review | Open |
| TD-OPEN-005 | TD-REQ-001 to 006 | Diagrams not rendered; threat model absent; acceptance of the [template deployment standard](../../standards/arm-bicep-deployment.md) missing | Architecture and security owners | Review record | Open |

## Related artefacts and sources

- Service guides, selection guides and ADRs for template deployment: none.
- Guardrails: GR-001, GR-002 and GR-003.
- Apply the [template deployment standard](../../standards/arm-bicep-deployment.md). The
  [Key Vault standard](../../standards/key-vault.md) applies to Key Vault
  parameters.

Microsoft Learn pages, checked 2026-12-08. TD-SRC-001 to 023 were checked in a
separate evidence pass, TD-SRC-024 to 031 during revision. The date in brackets
is the page's last update:

- TD-SRC-001: [ARM templates overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/overview) (2026-06-26)
- TD-SRC-002: [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) (2026-01-08)
- TD-SRC-003: [Template what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deploy-what-if) (2026-06-26)
- TD-SRC-004: [Deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) (2026-11-25)
- TD-SRC-005: [Deployment stacks known issues](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-known-issues) (2026-11-25)
- TD-SRC-006: [Deployment stacks what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) (2026-11-04)
- TD-SRC-007: [Deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes) (2026-06-26)
- TD-SRC-008: [Rollback on error](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/rollback-on-error) (2026-06-26)
- TD-SRC-009: [Template specs](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/template-specs) (2026-06-26)
- TD-SRC-010: [Subscription and service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits) (2026-09-29)
- TD-SRC-011: [Request limits and throttling](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/request-limits-and-throttling) (2026-04-03)
- TD-SRC-012: [Resource Manager overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview) (2026-11-20)
- TD-SRC-013: [Reliability in Resource Manager](https://learn.microsoft.com/en-us/azure/reliability/reliability-resource-manager) (2026-11-20)
- TD-SRC-014: [Resource management private link](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/create-private-link-access-portal) (2026-02-27)
- TD-SRC-015: [Key Vault parameters](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/key-vault-parameter) (2026-06-26)
- TD-SRC-016: [Bicep secrets scenarios](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/scenarios-secrets) (2025-12-23)
- TD-SRC-017: [Monitor Resource Manager](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/monitor-resource-manager) (2026-02-27)
- TD-SRC-018: [Infrastructure as code design (WAF)](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) (2026-11-04)
- TD-SRC-019: [Landing zone implementation options](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/implementation-options) (2026-12-01)
- TD-SRC-020: [Comparing Terraform and Bicep](https://learn.microsoft.com/en-us/azure/developer/terraform/comparing-terraform-and-bicep) (2025-06-17)
- TD-SRC-021: [Azure Blueprints overview](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview) (2026-10-31)
- TD-SRC-022: [Bicep what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if) (2026-11-11)
- TD-SRC-023: [Azure Blueprints retirement](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement) (2026-10-31)
- TD-SRC-024: [Lock resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) (2026-04-10)
- TD-SRC-025: [Export blueprint definitions](https://learn.microsoft.com/en-us/azure/governance/blueprints/how-to/import-export-ps) (2023-09-15)
- TD-SRC-026: [Blueprint resource locking](https://learn.microsoft.com/en-us/azure/governance/blueprints/concepts/resource-locking) (2026-02-21)
- TD-SRC-027: [Resource Manager service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/azure-resource-manager-alternate-approaches) (2026-12-03)
- TD-SRC-028: [Activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log) (2026-11-11)
- TD-SRC-029: [Key Vault network security](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security) (2026-10-06)
- TD-SRC-030: [Key Vault trusted services](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-vnet-service-endpoints) (2026-12-05)
- TD-SRC-031: [Manage blueprint assignments](https://learn.microsoft.com/en-us/azure/governance/blueprints/how-to/manage-assignments-ps) (2023-09-15)
