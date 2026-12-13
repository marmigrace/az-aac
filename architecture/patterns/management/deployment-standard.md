---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Review an incremental template change for one group

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**A template rollback can overwrite current settings. Resource removal and stack detachment need separate decisions.**

## Use this pattern?

Use a versioned Bicep source, pinned module inputs and a reviewed incremental group deployment. Give each managed resource a single deployment owner.
[DetachAll detaches managed resources and groups](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/arm-bicep-deployment-platform.md) to check fit.
Deployments are Azure-only and a team already uses Bicep or ARM templates, or its organisation chooses them.

| Outside this profile | Decision |
| --- | --- |
| You have multicloud or on-premises needs, where Terraform is likely better. The source repository itself uses Terraform. | Revisit the service choice with the workload owner before committing capacity. |

Estimate resources created, build time and retained artefacts against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Compile the exact source, verify dependency provenance and compare a separately authorised what-if result with the owned resource inventory. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A template rollback can overwrite current settings. Resource removal and stack detachment need separate decisions.
[Removing resources from a deployment stack template can detach or delete them. Review stack actions separately](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Review an incremental template change for one group. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-deployment-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-deployment-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Compile the exact source, verify dependency provenance and compare a separately authorised what-if result with the owned resource inventory.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Compile the exact source, verify dependency provenance and compare a separately authorised what-if result with the owned resource inventory.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a versioned Bicep source, pinned module inputs and a reviewed incremental group deployment. Give each managed resource a single deployment owner.
4. Compare compiled parameters and outputs with the approved change. Reject unexpected replacements, deletes and resources managed by another tool.

## Requirement inheritance

Apply the [resource standard](../../standards/arm-bicep-deployment.md) at the stated level. The [operating procedure](../../runbooks/arm-bicep-deployment-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| TD-STD-001 | Inherited | [Operator check 001](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect deployment role grants and test denied out-of-scope operations. |
| TD-STD-002 | Not applicable | The example uses an incremental deployment outside a deployment stack. |
| TD-STD-003 | Inherited | [Operator check 003](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect secure parameter references and scan source, outputs and deployment records. |
| TD-STD-004 | Inherited | [Operator check 004](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect source version, recoverable parameters and tested redeployment procedure. |
| TD-STD-005 | Inherited | [Operator check 005](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect activity and deployment logs and verify alert delivery. |
| TD-STD-006 | Inherited | [Operator check 006](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect source integrity checks and reviewed security findings. |
| TD-STD-007 | Inherited | [Operator check 007](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect ownership inventory and deployment state boundaries. |
| TD-STD-008 | Inherited | [Operator check 008](../../runbooks/arm-bicep-deployment-operations.md) applies. Check subscription assignments and unassigned management group definitions. |
| TD-STD-009 | Not applicable | The example uses an incremental deployment outside a deployment stack. |
| TD-STD-010 | Inherited | [Operator check 010](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect reviewed preview, known limitations and explicit deletion approvals. |
| TD-STD-011 | Inherited | [Operator check 011](../../runbooks/arm-bicep-deployment-operations.md) applies under the condition in the standard. Inspect deployment mode in approved pipeline configuration. |
| TD-STD-012 | Inherited | [Operator check 012](../../runbooks/arm-bicep-deployment-operations.md) applies. Inspect deployed resource tags, approved estimates and billing allocation. |

## Run it

If deployment fails, inspect deployment operations by correlation ID and compare each completed write with the baseline. Do not replay blindly.
Use the [recovery procedure](../../runbooks/arm-bicep-deployment-operations.md). Prepare a corrective change for only the affected resources. Review the new difference and verify dependent services before closing the deployment.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/deployment-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
