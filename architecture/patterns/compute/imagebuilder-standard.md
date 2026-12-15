---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Produce a candidate image without promoting it

Guidance version 0.1, 13 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**Publishing over a trusted image can affect future machines. Preserve the last accepted version and restrict access to staging artefacts.**

## Use this pattern?

Register a versioned Ubuntu image template with automatic execution disabled. Keep the build path and candidate gallery separate from production promotion.
[The staging resource group requires narrowly scoped access](https://learn.microsoft.com/en-us/azure/virtual-machines/image-builder-best-practices).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-vm-image-builder-platform.md) to check fit.
Several teams need generalised images that can be rebuilt and released through a shared gallery.

| Outside this profile | Decision |
| --- | --- |
| The source image is specialised, or builds need an availability SLA or zone resilience. It is not a hardening baseline or a patching service. | Revisit the service choice with the workload owner before committing capacity. |

Estimate build VM time, staging disks and retained image versions against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/compute/vm-image-builder/README.md) through its [example](../../../infra/terraform/examples/vm-image-builder/README.md). Image template only.
The [input contract](../../../infra/terraform/examples/vm-image-builder/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `identity_id`, `build_subnet_id`, `container_subnet_id`, `candidate_image_id`, `image_version`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Verify the exact source version, staging permissions, two subnet roles, output definition and candidate naming. Exclude secrets from build steps. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Publishing over a trusted image can affect future machines. Preserve the last accepted version and restrict access to staging artefacts.
[A build virtual machine uses a subnet separate from the build container](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/image-builder-networking).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Produce a candidate image without promoting it. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-imagebuilder-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-imagebuilder-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Verify the exact source version, staging permissions, two subnet roles, output definition and candidate naming. Exclude secrets from build steps.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/vm-image-builder` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/compute/vm-image-builder` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Preserve the provider setting that retains nested resources. Check image provenance and write access to the candidate destination. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Inspect the nested template separately from its deployment record. Preserve staging and candidate inventory through cleanup.
6. Under separate build authority, boot a disposable VM from the candidate and compare package inventory, startup health and image provenance with the approved manifest.

## Requirement inheritance

Apply the [resource standard](../../standards/vm-image-builder.md) at the stated level. The [operating procedure](../../runbooks/vm-image-builder-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| VMIB-STD-001 | Inherited | [Operator check 001](../../runbooks/vm-image-builder-operations.md) applies. Review inherited and direct role assignments and verify an ordinary image consumer cannot change the staging group. |
| VMIB-STD-002 | Inherited | [Operator check 002](../../runbooks/vm-image-builder-operations.md) applies. Check the build can write only to the test gallery and cannot publish to the release gallery. |
| VMIB-STD-003 | Inherited | [Operator check 003](../../runbooks/vm-image-builder-operations.md) applies. Scan template inputs, artefact addresses, logs and the final image. |
| VMIB-STD-004 | Inherited | [`VMIB_STD_004_separate_build_subnets`](../../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl). Confirm the live result in check 004. |
| VMIB-STD-005 | Inherited | [Operator check 005](../../runbooks/vm-image-builder-operations.md) applies. Inspect download and publication endpoints and verify clients reject invalid certificates and unencrypted transfers. |
| VMIB-STD-006 | Inherited | [`VMIB_STD_006_pinned_inputs`](../../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl). Confirm the live result in check 006. |
| VMIB-STD-007 | Inherited | [Operator check 007](../../runbooks/vm-image-builder-operations.md) applies. Match the scan report to the candidate version and test that a failed result prevents release. |
| VMIB-STD-008 | Inherited | [Operator check 008](../../runbooks/vm-image-builder-operations.md) applies. Launch a disposable VM from the exact candidate. |
| VMIB-STD-009 | Inherited | [Operator check 009](../../runbooks/vm-image-builder-operations.md) applies. Check the release record links the tested source version to the exact gallery version consumers can read. |
| VMIB-STD-010 | Inherited | [Operator check 010](../../runbooks/vm-image-builder-operations.md) applies. Test a deployment from a healthy approved replica in each required location while the build pipeline is unavailable. |
| VMIB-STD-011 | Inherited | [Operator check 011](../../runbooks/vm-image-builder-operations.md) applies. Deploy the previous version in isolation and check compatibility with the supported consumer configuration. |
| VMIB-STD-012 | Inherited | [Operator check 012](../../runbooks/vm-image-builder-operations.md) applies. Check an injected failure reaches the owner with the template revision, stage and target. |
| VMIB-STD-013 | Inherited | [Operator check 013](../../runbooks/vm-image-builder-operations.md) applies. Compare release dates and patch evidence with the affected version inventory. |
| VMIB-STD-014 | Inherited | [Operator check 014](../../runbooks/vm-image-builder-operations.md) applies. Compare billed time, staging inventory and failed runs. |
| VMIB-STD-015 | Inherited | [`VMIB_STD_015_cost_tags`](../../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl). Confirm the live result in check 015. |

## Run it

For a failed build inspect the failed step, subnet reachability and gallery write permission. Retain sanitised logs before staging cleanup.
Use the [recovery procedure](../../runbooks/vm-image-builder-operations.md). Quarantine the candidate and point new deployments to the last approved image. Rebuild from the pinned source before proposing another promotion.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit. Image template only.

## Sources

The [evidence record](../../../sources/claims/imagebuilder-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
