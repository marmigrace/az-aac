---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate an analytical cluster and replay its inputs

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Purging a table can defeat recovery. Keep a source copy and an ingestion watermark outside the cluster.**

## Use this pattern?

Choose a private zonal cluster with restricted egress, tenant scope and a ReadOnly management lock. Separate database creation, ingestion connections and query grants from cluster provisioning.
[Public access can be disabled separately](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-private-endpoint).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-analytics.md) and the [reference architecture](../../reference-architectures/data/azure-data-explorer-platform.md) to check fit.
The analytics selection guide confirms fit for time-stamped events and telemetry queried with KQL.

| Outside this profile | Decision |
| --- | --- |
| You need a complete ingestion pipeline, a workload schema or an enterprise monitoring platform. | Revisit the service choice with the workload owner before committing capacity. |

Estimate cluster hours, cache size, retained extents and ingestion load against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/data-explorer/README.md) through its [example](../../../infra/terraform/examples/data-explorer/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/data-explorer/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `private_endpoint_subnet_id`, `cluster_zone_id`, `blob_zone_id`, `queue_zone_id`, `table_zone_id`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm zone availability, ingestion identity, private endpoints and replay storage. Plan any required lock change and its restoration under separate authority. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Purging a table can defeat recovery. Keep a source copy and an ingestion watermark outside the cluster.
[A cluster must use one outbound restriction method at a time](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-restrict-outbound-access).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Isolate an analytical cluster and replay its inputs. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-explorer-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-explorer-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm zone availability, ingestion identity, private endpoints and replay storage. Plan any required lock change and its restoration under separate authority.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/data-explorer` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/data-explorer` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm all endpoint zones and arrange a separate custodian for the read-only lock. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Under separate approval lift the lock, configure database and ingestion access, then restore the read-only lock.
6. Ingest a synthetic batch, query it by batch ID and reconcile the count. Verify an unrelated principal cannot query the database.

## Requirement inheritance

Apply the [resource standard](../../standards/data-explorer.md) at the stated level. The [operating procedure](../../runbooks/data-explorer-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ADX-STD-001 | Inherited | [Operator check 001](../../runbooks/data-explorer-operations.md) applies. Compare the target database, affected record count and deletion predicate with the signed data owner request before execution. |
| ADX-STD-002 | Inherited | [`ADX_STD_002_bind_private_path`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| ADX-STD-003 | Inherited | [`ADX_STD_003_disable_public_access`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 003. |
| ADX-STD-004 | Inherited | [`ADX_STD_004_limit_outbound`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| ADX-STD-005 | Inherited | [`ADX_STD_005_single_tenant`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 005. |
| ADX-STD-006 | Inherited | [Operator check 006](../../runbooks/data-explorer-operations.md) applies. Compare effective grants with duties and confirm a reader cannot ingest or alter a table. |
| ADX-STD-007 | Inherited | [`ADX_STD_007_encrypt_cache`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 007. |
| ADX-STD-008 | Inherited | [`ADX_STD_008_zone_placement`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 008. |
| ADX-STD-009 | Inherited | [Operator check 009](../../runbooks/data-explorer-operations.md) applies. Restore definitions and replay from a protected source. |
| ADX-STD-010 | Inherited | [Operator check 010](../../runbooks/data-explorer-operations.md) applies. Delay a test event and verify the alert names the affected connection and destination. |
| ADX-STD-011 | Inherited | [Operator check 011](../../runbooks/data-explorer-operations.md) applies. Find a known command and query in the retained logs. |
| ADX-STD-012 | Inherited | [`ADX_STD_012_prevent_deletion`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 012. |
| ADX-STD-013 | Inherited | [Operator check 013](../../runbooks/data-explorer-operations.md) applies. Compare representative query latency and cost across candidate cache windows while keeping retention fixed. |
| ADX-STD-014 | Inherited | [`ADX_STD_014_require_cost_tags`](../../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl). Confirm the live result in check 014. |

## Run it

On stale results compare the source watermark, ingestion failures, queued batches and query latency before changing cluster size.
Use the [recovery procedure](../../runbooks/data-explorer-operations.md). Resume from the last confirmed watermark into a staging table. Deduplicate by event ID and reconcile aggregates before redirecting readers.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/explorer-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
