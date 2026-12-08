---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Template deployment with ARM templates and Bicep reference architecture

**This repository uses Terraform** for its infrastructure. It prefers an Azure
Verified Module, which may require the `azapi` provider, and uses `azurerm` for
resources written in the repository. This design is for teams that meet or
already run Azure Resource Manager (ARM) templates or Bicep. It does not change
the repository choice and adds no templates.

**Time-critical:** Azure Blueprints (Preview) retires on 31 January 2027,
phased from 31 July 2026 [TD-SRC-021]. **Export before then: unexported
definitions, versions and assignments are deleted on that date and cannot be
recovered, and blueprint locks stop working** [TD-SRC-023]. See
[Azure Blueprints migration](#azure-blueprints-migration).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.2 |
| Domain | Management; identity, governance, security and networking dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | 2026-12-08; sources checked in a separate evidence pass on that date; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. **Inference**
marks a reading of the sources that no source states. Other cited statements
describe documented behaviour, which has not been tested in Azure. Keys such as
`TD-SRC-001` are listed under [Related artefacts and sources](#related-artefacts-and-sources).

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

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Decision record for infrastructure tool boundaries | TD-OPEN-001 | Platform owner, TBD |
| Template control coverage | TD-OPEN-002 | Policy owner, TBD |
| Deployment scripts, Bicep module registry and pipeline identity federation | TD-OPEN-004 | Engineering, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Deployment owners submit reviewed templates to a pipeline that calls Resource Manager. | Platform and consumer owners; agreement unverified. |
| Variants and prerequisites | Deployment stack, direct deployment or template spec. Consumers supply scope, parameters and role requests. | Platform and identity owners. |
| Service expectations | Support hours, change windows and recovery objectives TBD. Resource Manager has no SLA of its own [TD-SRC-013]. | Platform owner; no commitment. |
| Ownership and boundaries | Platform sets which tool manages which scope. Deployment owners review changes and own rollback. | Hand-offs unverified. |

## Requirements and traceability

Design-scoped requirements, not approved enterprise obligations. No
requirements register exists for template deployment.

| Source ID | Source | Verification status |
| --- | --- | --- |
| TD-SRC-000 | Request to author a template deployment design | Not a versioned record; business requirements unverified |
| TD-SRC-001 to 023 | Microsoft Learn pages listed at the end | Checked 2026-12-08; not tested in Azure. The limits page was read in part. |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| TD-REQ-001 | One managing tool per resource (TD-SRC-000) | Scope ownership recorded | TD-D1, TD-D2 | Inventory missing |
| TD-REQ-002 | Preview and review changes (TD-SRC-003, 018) | Reviewed preview per release | TD-D3 | Pipeline evidence missing |
| TD-REQ-003 | Control removal and protection (TD-SRC-004, 005) | Delete and deny behaviour recorded per stack | TD-D4 | Delete, move and deny tests missing |
| TD-REQ-004 | Least-privileged deployment and no exposed secrets (GR-002, TD-SRC-016) | Roles TBD; secret scan clean | TD-D6 | Review and scan missing |
| TD-REQ-005 | Recover and redeploy (TD-SRC-013, 018) | Recovery objective TBD | TD-D7 | Redeployment test missing |
| TD-REQ-006 | Move off Azure Blueprints before retirement (TD-SRC-021, 023) | Everything exported, lock protection replaced and no dependency on Blueprints before 31 January 2027 | TD-D5 | Inventory missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. They have not been rendered or visually reviewed and use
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
  reviewer -->|"approve change and preview"| repo
  repo -->|"release"| pipeline
  pipeline -->|"validate, what-if, deploy over HTTPS"| arm
  arm -->|"create or update"| stack
  stack -.->|"manage, delete or detach, deny"| resources
  arm -->|"read secret"| vault
  arm -.->|"record operations"| activity
```

Text description: a reviewed change is released by a pipeline whose identity
can write at the target scope. Resource Manager previews and deploys a stack
that manages the resources and, if configured, denies changes to them.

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
  substack -.->|"manages group and resources"| res
  rgstack -.->|"manages"| res
  spec -.->|"supplies template"| pipeline
```

Text description: the pipeline calls the global management endpoint. Stacks can
sit at management group, subscription or resource group scope. Where deny
protection must survive resource group deletion, deploy at subscription scope
and include the resource group in the Bicep file [TD-SRC-005]. Direct
deployments can also target the tenant, which is not shown. Deployment history
and stack records are held by Azure; there is no state file.

## Variants and key decisions

No decision is accepted. The [ADR catalogue](../../adrs/README.md) has no
infrastructure tool record.

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| TD-D1 | TD-REQ-001 | Use Terraform for work that follows this repository. A Bicep-based organisation records its own decision. | Recommended; repository rules | TBD |
| TD-D2 | TD-REQ-001 | Give each resource one managing tool. Import or handover takes planning. | Recommended | TBD |
| TD-D3 | TD-REQ-002 | Review a what-if result before deployment; for stacks, use stack what-if. What-if does not replace testing. | Recommended; TD-SRC-003, 006, 022 | TBD |
| TD-D4 | TD-REQ-003 | Deploy templates as stacks, as Microsoft recommends, and set delete and deny behaviour explicitly. Where deny protection matters, use a subscription-scoped stack that includes the resource group. Deletion tidies resources but can destroy data. | Recommended; TD-SRC-004, 005, 018 | TBD |
| TD-D5 | TD-REQ-006 | Export all Blueprints content, then replace it with deployment stacks and template specs now, as Microsoft recommends. Replace blueprint lock protection before 31 January 2027. | Recommended; TD-SRC-021, 023 | TBD |
| TD-D6 | TD-REQ-004 | Deploy only through pipelines, with a scoped identity, secure parameters and secret scanning. | Recommended; TD-SRC-016, 018 | TBD |
| TD-D7 | TD-REQ-005 | Use incremental mode and redeploy from source. Do not use complete mode, or rollback on error that relies on it. | Recommended; TD-SRC-007, 008 | TBD |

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
- Complete mode is not recommended and will be gradually deprecated; no date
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
  2.76.0 or later, PowerShell 13.4.0 or later); the default is `Provider`
  [TD-SRC-022].
- It expands at most 500 nested templates and 800 resource groups, within five
  minutes; the rest are reported as `Ignore` [TD-SRC-003].
- Short-circuiting can exclude resources, `templateLink` and template spec
  references are not expanded, and properties can be wrongly reported as
  deleted [TD-SRC-022].
- Stack what-if is a resource,
  `Microsoft.Resources/deploymentStacksWhatIfResults`, kept for one to three
  hours, with up to 800 per scope. It is point-in-time, not continuous drift
  monitoring. Its noise baseline applies only to stacks deployed on or after
  13 August 2026 [TD-SRC-006].

### Deployment stacks

Delete behaviour [TD-SRC-004]:

- `actionOnUnmanage` is `detachAll`, `deleteResources` or `deleteAll`. Stacks
  detach by default.
- `deleteAll` deletes managed resource groups and everything in them. The same
  page says unmanaged resources in the stack's own resource group stop that
  group being deleted. These may be in tension: test before relying on either.

Do not use `DeleteResourcesAndResourceGroups`; it detaches and is being removed
[TD-SRC-005].

Protection and its limits:

- Deny modes are `none`, `denyDelete` and `denyWriteAndDelete`. They cover
  control plane operations on explicitly created resources only [TD-SRC-004].
- Unmanaged child resources are excluded unless deny settings are applied to
  child scopes. A managed resource group's deny settings never apply to its
  child scopes, but the stack still applies the setting to every other resource
  it manages. Only unmanaged resources in the group are left unprotected
  [TD-SRC-004].
- Up to five excluded principals; adding more returns no error. Up to 200
  excluded actions [TD-SRC-004].
- For resource-group-scoped stacks, deleting the resource group bypasses deny
  assignments. To avoid this, deploy to the subscription scope and include the
  resource group in the Bicep file [TD-SRC-005]. The same page gives an
  alternative: if a lock is active on any resource in the group, the group
  delete operation fails.
- Moving a managed resource removes its stack protection. The documented
  mitigation is to apply a read-only lock on the resource group [TD-SRC-005].
  Stack operations continue to work with the lock in place, but to update the
  stack you temporarily remove the lock for the change and reapply it
  afterwards [TD-SRC-005]. **Recommended:** make both steps part of the release
  runbook, reapply the lock even when a release fails, and restrict move rights
  because resources are unprotected against moves while the lock is off.
- Deny assignments are not available at management group scope (they are when
  the stack targets a subscription). Stacks cannot delete Key Vault secrets and
  do not support the Microsoft Graph provider [TD-SRC-005].
- Up to 800 stacks and 2,000 deny assignments per scope [TD-SRC-005].

The portal does not create or update stacks. Viewing and deleting exist at
resource group and subscription scope, although the same page also says there
is no portal interface yet [TD-SRC-004]. **Conflict:** the page introduction
also says you can create and update stacks with the Azure CLI, Azure
PowerShell or the Azure portal, while its portal tabs say "not implemented".
Plan on CLI or PowerShell.

When a stack reports it is out of sync, review the resource list before using
the bypass option. Do not use it by default [TD-SRC-004].

### Identity and secrets

- Deploying needs write access on the resources and all
  `Microsoft.Resources/deployments` operations [TD-SRC-003].
- Stack roles are Azure Deployment Stack Contributor, which cannot manage deny
  assignments, and Azure Deployment Stack Owner. Enforcement of
  `manageDenySetting/action` is rolling out across regions [TD-SRC-004].
- Template specs use Template Spec Reader and Contributor; deployers also need
  deployment permissions [TD-SRC-009].
- A Key Vault parameter needs `enabledForTemplateDeployment` on the vault and
  `Microsoft.KeyVault/vaults/deploy/action`, which Owner and Contributor include
  [TD-SRC-015].
- **Microsoft recommends** managed identities and service-managed certificates
  wherever possible, `@secure()` parameters, no secure data in Bicep outputs
  and no secrets in the repository [TD-SRC-016].
- **Microsoft recommends** scanning repositories for secrets and deploying only
  through pipelines [TD-SRC-018].
- Unchecked: pipeline workload identity federation.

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
  code in source control; exported templates are not a complete recovery
  artefact.

The resource group location stores metadata. **Microsoft recommends** the same
region as the resources [TD-SRC-012]. **Microsoft recommends** testing
deployment, rollback and recovery, and handling orphaned resources
[TD-SRC-018].

### Monitoring

- Resource Manager offers traffic and latency metrics per subscription, kept
  93 days, for synchronous requests only. It has no resource logs; use the
  activity log and activity log alerts [TD-SRC-017].
- You can set up Service Health alerts [TD-SRC-013]. **Recommended:** set them
  up.

### Cost

Bicep tooling is free [TD-SRC-002]. Costs come from the deployed resources.
Deployment script compute and Bicep module registry charges are unchecked.

### Azure Blueprints migration

Azure Blueprints (Preview) retires on 31 January 2027, phased from 31 July
2026. **Microsoft recommends** moving to deployment stacks and template specs
[TD-SRC-021]. Some template and Bicep overview text still mentions Blueprints;
treat it as stale.

Retirement phases [TD-SRC-023]:

| When | Effect |
| --- | --- |
| Since 31 October 2026 | Definitions cannot be modified and no new assignments can be made |
| From 31 December 2026 | Existing assignments cannot be modified |
| 31 January 2027 | Unexported definitions, versions and assignments are deleted and cannot be recovered. Blueprint locks ("Do Not Delete" and "Read Only") stop functioning. Resources created through blueprints remain. |

**Recommended**, in order, all completed before 31 January 2027:

1. List blueprint definitions, versions and assignments at every scope, using
   the Blueprints portal and each management group. Do not rely on the impacted
   view alone: it lists impact by subscription, so definitions saved at a
   management group and not assigned to any subscription do not appear
   [TD-SRC-023].
2. Export every definition, version and assignment to source control, then
   rewrite the definitions as templates. Do not delay the export for the
   rewrite.
3. Check each blueprint lock against stack deny settings and their limits.
4. Deploy replacement stacks in a test scope, using what-if first.
5. Put replacement protection in place before blueprint locks stop working.
6. Hand each resource to its new managing tool, then remove the blueprint
   assignment after confirming what its removal affects.

**Inference:** make any change that needs an assignment edit, such as its lock
mode, before 31 December 2026. The exact conversion and unassignment behaviour
was not checked (TD-OPEN-003).

### Enterprise integration

| Integration area | Interface and scope | Responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Management groups, subscriptions and resource groups | Enterprise owner provides scopes | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a Terraform scaffold |
| Identity | Pipeline identity and role assignments | Identity owner grants and reviews | See [platform identity and access](../security/platform-identity-access.md); untested |
| Networking | Management endpoint access | Network owner decides on private link | Not decided |
| Governance | Azure Policy assignments apply to deployments according to scope | Policy owner assigns and handles exceptions | No assignment evidence |
| Monitoring | Activity log and Service Health | Operations routes alerts | See [Azure Monitor platform](azure-monitor-platform.md) |

## Security and threat model

Assets are templates, parameters, secrets, the pipeline identity and managed
resources. The pipeline identity holds write access at the deployment scope. No
threat model exists; this table is preliminary.

| Threat or risk ID | Requirement and control IDs | Mitigation and owner | Tests and evidence | Residual risk and disposition |
| --- | --- | --- | --- | --- |
| TD-T1: two tools overwrite each other, or one deletes another's resources | TD-REQ-001, 003; TD-D2, TD-D4 | One owner per resource; review managed list; platform | Delete and drift tests; missing | Portal or manual changes remain; not accepted |
| TD-T2: secrets exposed in templates, outputs or pipelines | TD-REQ-004; TD-D6; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Secure parameters, secret scan; security | Scan result; missing | Logs may still expose values; not accepted |
| TD-T3: over-privileged or compromised pipeline identity | TD-REQ-004; TD-D6 | Least-privileged scoped roles and protected approvals; identity. GR-002 does not cover this. | Denied action tests; missing | Write access at scope remains; not accepted |
| TD-T4: deny protection bypassed by group deletion, move or child resource | TD-REQ-003; TD-D4 | Restrict delete and move rights; subscription-scoped stack that includes the resource group; read-only lock on the group against moves, removed only for stack updates and reapplied; platform | Bypass tests; missing | Deny settings are not a full lock; not accepted |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Gap |
| --- | --- | --- | --- |
| [Management patterns](../../patterns/management/README.md): none for template deployment | None | TD-REQ-001 to 006 | Stack, pipeline and migration patterns missing |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. No Well-Architected service guide
was listed for ARM or Bicep on 2026-12-08. TD-SRC-018 is a design guide and
TD-SRC-013 is a reliability guide.

| Pillar | Requirement and decision IDs | Trade-off or gap | Related guidance |
| --- | --- | --- | --- |
| Reliability | TD-REQ-005; TD-D7 | No selectable failover; data recovery separate | TD-SRC-013 |
| Security | TD-REQ-004; TD-D6 | Pipeline federation unchecked; controls not assessed | TD-SRC-016, 018 |
| Cost Optimization | TD-REQ-001; GR-003 tags in code | Orphaned resources can keep charging | TD-SRC-018 |
| Operational Excellence | TD-REQ-001 to 003, 006; TD-D3 to TD-D5 | What-if noise and omissions | TD-SRC-018, 022 |
| Performance Efficiency | TD-REQ-002; split deployments by lifecycle | Throttling and size limits not load tested | TD-SRC-010, 011 |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Record tool and scope owner; grant roles | Supply templates, parameters and delete behaviour | Runbook missing |
| Operations | Watch failed deployments, history and limits | Review previews and own rollback | Support model TBD |
| Change and transition | Review tool versions, API versions and Blueprints migration | Test in a non-production scope | Redeploying earlier source does not restore data |
| Exceptions and deprecation | Track complete mode use and remove it | Owners accept risk with expiry | None recorded |
| Offboarding | Decide detach or delete before removing a stack; remove roles | Authorise deletion and keep required data | Evidence missing |

## Deployment and guardrails

Terraform modules live under `infra/terraform/modules/`. This repository
implements no ARM or Bicep modules, roots or patterns.

| Requirement ID | Pattern and component | Deployment root | Inputs and version | Status and owner |
| --- | --- | --- | --- | --- |
| TD-REQ-001 to 006 | None | None | Tool decision, scopes, identity, delete and deny behaviour | Not built; platform owner |

The repository's Checkov and OPA controls were not assessed against templates,
so do not assume they cover them. Azure Policy applies according to its
assignments; assignment evidence is unverified.

| Requirement and guardrail | Checkov | OPA and tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| TD-REQ-004, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): no secrets, prefer managed identity | Not assessed for templates | Not assessed for templates | Unverified | Secret scan and review; security owner |
| TD-REQ-001, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): tags | Not assessed for templates | Not assessed for templates | Unverified | Tag review; policy owner |

## Promotion gates and acceptance

Example gates, subject to owner agreement.

| Gate | Evidence to obtain | Reviewers and outcome |
| --- | --- | --- |
| Review readiness | Scope, sources, traceability and open items | Platform architecture; not recorded |
| Architecture approval | Tool boundaries, threat model and delete behaviour | Architecture, security and operations; not recorded |
| Deployable | Templates, pipeline, tests and controls | Engineering, security and operations; not recorded |

## Validation checklist

- [ ] Inventory Blueprints use and set a migration date before 31 January 2027.
- [ ] Export every blueprint definition, version and assignment, and replace
      lock protection, before 31 January 2027.
- [ ] Record the managing tool for each scope.
- [ ] Review what-if output in the pipeline.
- [ ] Test delete, detach, move and deny behaviour in a test scope.
- [ ] Where a read-only lock is used, rehearse removing and reapplying it around
      a stack update.
- [ ] Scan for secrets and review pipeline roles.
- [ ] Redeploy from source and recover data separately.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Validation and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| TD-OPEN-001 | TD-REQ-001; TD-D1 | Tool boundaries for non-Terraform scopes not recorded; no ADR | Platform owners | Decision record | Open |
| TD-OPEN-002 | TD-REQ-004 | Control coverage for templates not assessed | Policy owners | Assessment and tests | Open |
| TD-OPEN-003 | TD-REQ-006; TD-D5 | Blueprints use and conversion behaviour unknown; assignments frozen from 31 December 2026; unexported content deleted 31 January 2027 | Platform owner | Inventory, export and migration test | Open |
| TD-OPEN-004 | TD-REQ-004 | Deployment scripts, registry, federation, private networking and stack regional availability unchecked | Engineering and evidence-verifier | Source review | Open |
| TD-OPEN-005 | TD-REQ-001 to 006 | Diagrams not rendered; threat model absent; no requirements register | Architecture and security owners | Review record | Open |

## Related artefacts and sources

- Service guides, selection guides and ADRs for template deployment: none.
- Guardrails: GR-001, GR-002 and GR-003.

Microsoft Learn pages, checked 2026-12-08 in a separate evidence pass; date in
brackets is the page's last update:

- [TD-SRC-001] — [ARM templates overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/overview) (2026-06-26)
- [TD-SRC-002] — [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) (2026-01-08)
- [TD-SRC-003] — [Template what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deploy-what-if) (2026-06-26)
- [TD-SRC-004] — [Deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) (2026-11-25)
- [TD-SRC-005] — [Deployment stacks known issues](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-known-issues) (2026-11-25)
- [TD-SRC-006] — [Deployment stacks what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) (2026-11-04)
- [TD-SRC-007] — [Deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes) (2026-06-26)
- [TD-SRC-008] — [Rollback on error](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/rollback-on-error) (2026-06-26)
- [TD-SRC-009] — [Template specs](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/template-specs) (2026-06-26)
- [TD-SRC-010] — [Subscription and service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits) (2026-09-29)
- [TD-SRC-011] — [Request limits and throttling](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/request-limits-and-throttling) (2026-04-03)
- [TD-SRC-012] — [Resource Manager overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview) (2026-11-20)
- [TD-SRC-013] — [Reliability in Resource Manager](https://learn.microsoft.com/en-us/azure/reliability/reliability-resource-manager) (2026-11-20)
- [TD-SRC-014] — [Resource management private link](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/create-private-link-access-portal) (2026-02-27)
- [TD-SRC-015] — [Key Vault parameters](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/key-vault-parameter) (2026-06-26)
- [TD-SRC-016] — [Bicep secrets scenarios](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/scenarios-secrets) (2025-12-23)
- [TD-SRC-017] — [Monitor Resource Manager](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/monitor-resource-manager) (2026-02-27)
- [TD-SRC-018] — [Infrastructure as code design (WAF)](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) (2026-11-04)
- [TD-SRC-019] — [Landing zone implementation options](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/implementation-options) (2026-12-01)
- [TD-SRC-020] — [Comparing Terraform and Bicep](https://learn.microsoft.com/en-us/azure/developer/terraform/comparing-terraform-and-bicep) (2025-06-17)
- [TD-SRC-021] — [Azure Blueprints overview](https://learn.microsoft.com/en-us/azure/governance/blueprints/overview) (2026-10-31)
- [TD-SRC-022] — [Bicep what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if) (2026-11-11)
- [TD-SRC-023] — [Azure Blueprints retirement](https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement) (2026-10-31)
