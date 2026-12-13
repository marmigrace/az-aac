---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate directory access from storage account access

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Do not rely on soft delete for overwritten content. Preserve an independent immutable input and a partition manifest before any rewrite.**

## Use this pattern?

Use a zone-redundant hierarchical namespace account with private Blob and DFS endpoints. Own each dataset as a separately governed directory.
[Blob versioning excludes storage accounts with a hierarchical namespace](https://learn.microsoft.com/en-us/azure/storage/blobs/versioning-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-data-lake-storage-gen2-platform.md) to check fit.
Analytics benefits from directories, including atomic directory rename and delete.

| Outside this profile | Decision |
| --- | --- |
| Only object storage is needed, or you need versioning, point-in-time restore or object replication. Also avoid it for workloads that depend on the WASB driver or page blob operations. | Revisit the service choice with the workload owner before committing capacity. |

Estimate retained datasets, small file operations and duplicate partitions against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/data-lake-storage/README.md) through its [example](../../../infra/terraform/examples/data-lake-storage/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/data-lake-storage/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `private_endpoint_subnet_id`, `blob_zone_id`, `dfs_zone_id`, `log_analytics_workspace_id`, `recovery_decision_ref`, `recovery_test_ref`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Check path traversal, role assignments and both DNS paths. Resolve the Blob versioning conflict in BLOB-STD-010 before admitting data. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Do not rely on soft delete for overwritten content. Preserve an independent immutable input and a partition manifest before any rewrite.
[An account upgrade cannot be reversed](https://learn.microsoft.com/en-us/azure/storage/blobs/upgrade-to-data-lake-storage-gen2).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Separate directory access from storage account access. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-datalake-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-datalake-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Check path traversal, role assignments and both DNS paths. Resolve the Blob versioning conflict in BLOB-STD-010 before admitting data.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/data-lake-storage` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/data-lake-storage` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Stop until the owner resolves the Blob versioning requirement and accepts the recovery test. Use a separate backend. Confirm that no direct or inherited grant gives the deployment identity `Microsoft.Storage/storageAccounts/listKeys/action`. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Confirm private Blob and DFS resolution and the diagnostic routes. Supply a test container and limited directory permissions separately.
6. Write a synthetic partition, test list and read separately, then deny access to a sibling directory. Verify an overwrite can be reconstructed. Confirm read, write and delete records at the approved destination after the authorised test operations.

## Requirement inheritance

Apply the [resource standard](../../standards/data-lake-storage.md) at the stated level. The [operating procedure](../../runbooks/data-lake-storage-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ADLS-STD-001 | Inherited | [`ADLS_STD_001_blob_and_dfs`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| ADLS-STD-002 | Inherited | [`ADLS_STD_002_deny_public_network`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| ADLS-STD-003 | Inherited | [Operator check 003](../../runbooks/data-lake-storage-operations.md) applies. Inspect inherited data roles and conditions. |
| ADLS-STD-004 | Inherited | [`ADLS_STD_004_disable_shared_key`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| ADLS-STD-005 | Inherited | [`ADLS_STD_005_deny_anonymous_reads`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 005. |
| ADLS-STD-006 | Inherited | [`ADLS_STD_006_secure_transfer`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 006. |
| ADLS-STD-007 | Inherited | [`ADLS_STD_007_tls_floor`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 007. |
| ADLS-STD-008 | Inherited | [`ADLS_STD_008_zone_redundancy`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 008. |
| ADLS-STD-009 | Inherited | [Operator check 009](../../runbooks/data-lake-storage-operations.md) applies. Check the approved standards decision and a successful overwrite recovery exercise. |
| ADLS-STD-010 | Inherited | [Operator check 010](../../runbooks/data-lake-storage-operations.md) applies. Restore an earlier file into an isolated path. |
| ADLS-STD-011 | Inherited | [`ADLS_STD_011_container_recovery`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 011. |
| ADLS-STD-012 | Inherited | [`ADLS_STD_012_blob_recovery`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 012. |
| ADLS-STD-013 | Inherited | [`ADLS_STD_013_lock_account`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 013. |
| ADLS-STD-014 | Inherited | [`ADLS_STD_014_operation_logs`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 014. |
| ADLS-STD-015 | Inherited | [`ADLS_STD_015_tenant_boundary`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 015. |
| ADLS-STD-016 | Inherited | [Operator check 016](../../runbooks/data-lake-storage-operations.md) applies under the condition in the standard. Check effective plan coverage on the resource. |
| ADLS-STD-017 | Inherited | [Operator check 017](../../runbooks/data-lake-storage-operations.md) applies. Check the pipeline inventory and a write test for every file type. |
| ADLS-STD-018 | Not applicable | The account starts with a hierarchical namespace. |
| ADLS-STD-019 | Inherited | [`ADLS_STD_019_directory_namespace`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 019. |
| ADLS-STD-020 | Inherited | [Operator check 020](../../runbooks/data-lake-storage-operations.md) applies. Compare query time, request count and cost before and after compaction. |
| ADLS-STD-021 | Inherited | [`ADLS_STD_021_require_cost_tags`](../../../infra/terraform/modules/data/data-lake-storage/tests/baseline.tftest.hcl). Confirm the live result in check 021. |

## Run it

When reads fail, compare DFS and Blob resolution, directory traversal permissions, role scope and the latest committed manifest.
Use the [recovery procedure](../../runbooks/data-lake-storage-operations.md). Replay trusted input into an isolated directory. Reconcile row counts, checksums and permissions before changing the published path.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/datalake-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
