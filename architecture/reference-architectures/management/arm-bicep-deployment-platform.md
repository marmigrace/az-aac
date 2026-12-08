---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Template deployment with ARM templates and Bicep reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with identity and governance dependencies. Owner and review unverified.

**This repository uses Terraform with the `azurerm` provider** for its
infrastructure. This outline helps teams that meet or already run Azure
Resource Manager (ARM) templates or Bicep. It does not change the repository
choice and adds no templates.

The platform owner sets which tool may manage which scope. Deployment owners
review changes and own rollback. Tool choice, scopes and approvals are inputs
the adopting organisation supplies.

## Capabilities

- [ARM templates](https://learn.microsoft.com/azure/azure-resource-manager/templates/overview)
  are declarative JSON. Resource Manager orders and validates deployments.
  Template specs store templates as resources with role-based access.
- [Bicep](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview)
  is a more concise language that converts to ARM JSON during deployment. It
  has no state files to manage. Microsoft recommends looking at Bicep when
  considering template options.
- [What-if](https://learn.microsoft.com/azure/azure-resource-manager/templates/deploy-what-if)
  predicts changes without making them. It needs the same permissions as
  deployment by default, has expansion limits and can report false changes.
- [Deployment stacks](https://learn.microsoft.com/azure/azure-resource-manager/bicep/deployment-stacks)
  manage a group of resources as one unit. They can detach or delete resources
  removed from the template, and deny settings can block changes. Deny settings
  cover control plane operations only.

## Topology, flows and decisions

**Diagram placeholder:** repository, review, pipeline identity, Resource
Manager, deployment scope and stack. No figure exists. The pipeline identity
holds write access at the deployment scope.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| TD-D1 | Use Terraform for work following this repository; a Bicep-based organisation needs its own decision record. |
| TD-D2 | Give each resource one managing tool; importing or handing over resources takes planning. |
| TD-D3 | Review a what-if result before template deployment; it does not replace testing. |
| TD-D4 | Choose stack delete and deny behaviour explicitly; deletion tidies resources but can destroy data. |

TD-T1: two tools overwrite each other or one deletes another's resources
(TD-D2, TD-D4). Owners review the managed resource list.
TD-T2: secrets or excess permissions in templates and pipelines
([GR-002](../../guardrails/GR-002-encryption-and-tls.md)). Security reviews code,
parameters and role assignments.

Note that complete mode deployment and a stack `deleteAll` action can delete
resources. Preview and confirm the scope before using either.

## WAF and operations

Reliability: test redeployment and recovery of data separately. Security: use a
least-privileged pipeline identity. Cost Optimization: apply
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) tags in code.
Operational Excellence: version templates and keep reviews (TD-D3).
Performance Efficiency: split deployments by lifecycle.

Onboard by recording the tool and scope owner. When retiring, decide whether
resources are detached or deleted before removing a stack.

## Terraform and controls

Terraform modules live under `infra/terraform/modules/`. This repository
implements no ARM or Bicep modules. Its Checkov and OPA controls were not
assessed against templates, so do not assume they cover them. Azure Policy
applies according to its assignments; assignment evidence is unverified.

## Sources and open items

TD-SRC-001 to 004 are the Microsoft Learn pages linked under capabilities,
opened and checked 2026-12-08.

- TD-OPEN-001: platform owners record tool boundaries for non-Terraform scopes.
- TD-OPEN-002: policy owners assess control coverage for templates if used.
