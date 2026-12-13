---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare capacity for an isolated file workload

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Reverting a volume can discard later writes. Preserve the current copy and obtain data owner approval before using any revert operation.**

## Use this pattern?

Create a NetApp account and a Premium pool with automatic quality of service. Provision volumes and protocol-specific access under a separate change.
[Reverting a volume discards newer data and snapshots](https://learn.microsoft.com/en-us/azure/azure-netapp-files/snapshots-revert-volume).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-netapp-files-platform.md) to check fit.
You need high throughput and low latency, are migrating from on-premises NetApp, or need SMB and NFS on the same data.

| Outside this profile | Decision |
| --- | --- |
| Azure Files meets the requirements, or you need internet access or IPv6. | Revisit the service choice with the workload owner before committing capacity. |

Estimate provisioned pool size, service level and backups against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/netapp-files/README.md) through its [example](../../../infra/terraform/examples/netapp-files/README.md). The steps below describe the original example.

For the optional `volume_profile` input, follow the example README and review the resulting plan separately. Create an account and pool first. After the directory owner prepares Kerberos, add NFSv4.1 volumes, restricted exports and daily vaulted backups. Check subnet delegation, mount permissions and a restore before use.
The [input contract](../../../infra/terraform/examples/netapp-files/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `pool_name`, `pool_size_tib`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm regional quota, volume size, throughput, delegated subnet and directory dependencies. Separate incompatible protocol and access requirements. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Reverting a volume can discard later writes. Preserve the current copy and obtain data owner approval before using any revert operation.
[A backup restore requires another volume](https://learn.microsoft.com/en-us/azure/azure-netapp-files/backup-restore-new-volume).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Prepare capacity for an isolated file workload. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-netappfiles-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-netappfiles-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm regional quota, volume size, throughput, delegated subnet and directory dependencies. Separate incompatible protocol and access requirements.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/netapp-files` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/netapp-files` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Verify capacity quota and the cost of the pool, including the period before any volume exists. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Obtain separate authority for the volume, export rules and recovery copy.
6. After separate volume approval, mount with a permitted client, deny an unrelated client and recover a known file to a different volume.

## Requirement inheritance

Apply the [resource standard](../../standards/netapp-files.md) at the stated level. The [operating procedure](../../runbooks/netapp-files-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ANF-STD-001 | Inherited | [Operator check 001](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Match the signed recovery request to the volume, snapshot time, affected clients and accepted loss. |
| ANF-STD-002 | Inherited | [Operator check 002](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Restore a backup, mount the new volume and compare file contents, permissions and elapsed time with the recovery criteria. |
| ANF-STD-003 | Inherited | [Operator check 003](../../runbooks/netapp-files-operations.md) applies. Confirm the copy survives loss of the original volume and meets [adopter input, recovery point target]. |
| ANF-STD-004 | Inherited | [Operator check 004](../../runbooks/netapp-files-operations.md) applies. Inspect effective rules and routes. |
| ANF-STD-005 | Inherited | [Operator check 005](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Check client ranges and export rule order. |
| ANF-STD-006 | Inherited | [Operator check 006](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Compare permitted and denied file operations for mapped accounts on each protocol against the selected security style. |
| ANF-STD-007 | Inherited | [Operator check 007](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Check each mount negotiates NFS version 4.1 with krb5p and a weaker mount fails. |
| ANF-STD-008 | Inherited | [Operator check 008](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Inspect negotiated session encryption on each supported client type and confirm cleartext access fails. |
| ANF-STD-009 | Inherited | [Operator check 009](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Check target capacity and demonstrate client access to a secondary copy during a simulated primary outage. |
| ANF-STD-010 | Inherited | [Operator check 010](../../runbooks/netapp-files-operations.md) applies. Check both thresholds against growth and response time. |
| ANF-STD-011 | Inherited | [Operator check 011](../../runbooks/netapp-files-operations.md) applies under the condition in the standard. Make a test file change and confirm the retained event identifies the actor and target. |
| ANF-STD-012 | Inherited | [Operator check 012](../../runbooks/netapp-files-operations.md) applies. Check the change plan for deletion or replacement and obtain a validated copy and cutover record before proceeding. |
| ANF-STD-013 | Inherited | [Operator check 013](../../runbooks/netapp-files-operations.md) applies. Compare peak throughput and latency with the agreed workload profile on the target tier. |
| ANF-STD-014 | Inherited | [`ANF_STD_014_require_cost_tags`](../../../infra/terraform/modules/data/netapp-files/tests/baseline.tftest.hcl). Confirm the live result in check 014. |

## Run it

When file access slows, compare pool headroom, volume throughput and client latency. Distinguish an export or directory failure from a capacity issue.
Use the [recovery procedure](../../runbooks/netapp-files-operations.md). Restore to an isolated volume, check permissions, owner and file hash, then switch a single test client before moving the remaining mounts.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit: the base example creates an account and capacity pool only. See the example README for the optional `volume_profile` input.

## Sources

The [evidence record](../../../sources/claims/netappfiles-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
