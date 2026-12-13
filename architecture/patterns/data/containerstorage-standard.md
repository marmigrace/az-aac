---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Use node-local scratch space for restartable pods

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**A stopped or replaced node can lose local data. Reject workloads whose only durable copy is on that node.**

## Use this pattern?

Prepare the Azure Container Storage installer on an existing AKS cluster. Limit the consuming design to disposable local NVMe data and an external checkpoint.
[Local NVMe data is lost on virtual machine stop or deallocation](https://learn.microsoft.com/en-us/azure/storage/container-storage/use-container-storage-with-local-disk).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-container-storage-platform.md) to check fit.
Stateful AKS workloads can use Elastic SAN, or local NVMe where the application tolerates data loss or replicates its own data.

| Outside this profile | Decision |
| --- | --- |
| You need read-write-many volumes, Windows nodes, non-x86-64 volume node pools or Azure Disks backing. | Revisit the service choice with the workload owner before committing capacity. |

Estimate NVMe-capable nodes, warm spare capacity and checkpoint storage against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/container-storage/README.md) through its [example](../../../infra/terraform/examples/container-storage/README.md). The steps below describe the original example.

For the optional `nvme_pool` input, follow the example README and review the resulting plan separately. Install the extension on an existing AKS cluster and optionally add a dedicated NVMe node pool. Terraform renders a storage class and a disposable workload. The cluster owner applies them separately and checks recovery from an external checkpoint.
The [input contract](../../../infra/terraform/examples/container-storage/variables.tf) defines types and constraints.
Supply `cluster_id`, `upgrade_rehearsal_ref`, `workload_class`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm cluster support, approved update behaviour, node storage and a separately reviewed storage class. Installing the extension alone creates no workload volume. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

A stopped or replaced node can lose local data. Reject workloads whose only durable copy is on that node.
[AKS Backup excludes Azure Container Storage persistent volumes](https://learn.microsoft.com/en-us/azure/backup/azure-kubernetes-service-cluster-backup-support-matrix).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Use node-local scratch space for restartable pods. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-containerstorage-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-containerstorage-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm cluster support, approved update behaviour, node storage and a separately reviewed storage class. Installing the extension alone creates no workload volume.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/container-storage` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/container-storage` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check the extension is absent and review the upgrade rehearsal and disposable workload classification. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Verify extension health and separately supply a disposable storage class and pod.
6. Run a disposable job with a checkpoint outside the node. Recreate a test pod on another node and verify it resumes from that checkpoint.

## Requirement inheritance

Apply the [resource standard](../../standards/container-storage.md) at the stated level. The [operating procedure](../../runbooks/container-storage-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ACST-STD-001 | Inherited | [Operator check 001](../../runbooks/container-storage-operations.md) applies under the condition in the standard. Restore a separate copy to a clean cluster. |
| ACST-STD-002 | Inherited | [Operator check 002](../../runbooks/container-storage-operations.md) applies under the condition in the standard. In a test pool, replace the node and demonstrate reconstruction or failover from an independent replica. |
| ACST-STD-003 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-004 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-005 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-006 | Inherited | [Operator check 006](../../runbooks/container-storage-operations.md) applies. Submit allowed and disallowed test claims in each tenant namespace. |
| ACST-STD-007 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-008 | Inherited | [Operator check 008](../../runbooks/container-storage-operations.md) applies. Match node disk or SAN encryption evidence to the data classification. |
| ACST-STD-009 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-010 | Not applicable | The target is disposable local storage, without a SAN or retained claim. |
| ACST-STD-011 | Inherited | [Operator check 011](../../runbooks/container-storage-operations.md) applies. Keep the tested version pair, mount results, data comparison and recovery procedure with the change. |
| ACST-STD-012 | Inherited | [Operator check 012](../../runbooks/container-storage-operations.md) applies. Use a test claim with no matching capacity and confirm the alert identifies its namespace and storage class. |
| ACST-STD-013 | Inherited | [Operator check 013](../../runbooks/container-storage-operations.md) applies under the condition in the standard. Confirm plan coverage and healthy runtime protection for the relevant node pools under AKS-STD-011. |
| ACST-STD-014 | Inherited | [Operator check 014](../../runbooks/container-storage-operations.md) applies. Compare measured throughput, latency and cost at peak load with the agreed target. |
| ACST-STD-015 | Inherited | [Operator check 015](../../runbooks/container-storage-operations.md) applies. Check cost_centre, owner, environment and data_classification against approved values. |

## Run it

For a pending claim inspect storage class, driver readiness, scheduling constraints and available node devices. Keep failed job identifiers.
Use the [recovery procedure](../../runbooks/container-storage-operations.md). Reschedule on a healthy node, recreate the scratch volume and replay from the external checkpoint. Compare final output with the original job manifest.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit: the base example installs the AKS extension only. See the example README for the optional `nvme_pool` input.

## Sources

The [evidence record](../../../sources/claims/containerstorage-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
