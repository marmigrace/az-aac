---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate a workspace for classic analytics compute

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Recreating a workspace can break job references and access bindings. Preserve job definitions and external data locations independently.**

## Use this pattern?

Use a Premium workspace with dedicated virtual network subnets, secure cluster connectivity and no public workspace access. Exclude serverless networking from this design.
[Private workspace user access is documented](https://learn.microsoft.com/en-us/azure/databricks/security/).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-analytics.md) and the [reference architecture](../../reference-architectures/data/azure-databricks-platform.md) to check fit.
The analytics selection guide confirms fit.

| Outside this profile | Decision |
| --- | --- |
| You need a workload pipeline, data model or machine learning design. Serverless compute is not offered by this design yet. | Revisit the service choice with the workload owner before committing capacity. |

Estimate compute units, worker uptime, idle clusters and data movement against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/databricks/README.md) through its [example](../../../infra/terraform/examples/databricks/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/databricks/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `virtual_network_id`, `host_subnet_name`, `container_subnet_name`, `access_connector_id`, `private_endpoint_subnet_id`, `private_dns_zone_id`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Validate delegated subnet capacity, private browser sign-in, client DNS, controlled egress and the separate catalogue owner. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Recreating a workspace can break job references and access bindings. Preserve job definitions and external data locations independently.
[The Azure Databricks account is the top-level construct across the organisation](https://learn.microsoft.com/azure/databricks/getting-started/high-level-architecture).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Isolate a workspace for classic analytics compute. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-databricks-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-databricks-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Validate delegated subnet capacity, private browser sign-in, client DNS, controlled egress and the separate catalogue owner.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/databricks` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/databricks` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check subnet delegations, endpoint DNS and ownership of the existing access connector. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Check the private workspace route and arrange separate compute and catalogue permissions.
6. Run a small governed query from approved classic compute. Verify an unassigned user cannot read the dataset and compute terminates as intended.

## Requirement inheritance

Apply the [resource standard](../../standards/databricks.md) at the stated level. The [operating procedure](../../runbooks/databricks-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DBX-STD-001 | Inherited | [`DBX_STD_001_private_api`](../../../infra/terraform/modules/data/databricks/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| DBX-STD-002 | Inherited | [Operator check 002](../../runbooks/databricks-operations.md) applies. Inspect compute network design, effective rules and denied egress tests. |
| DBX-STD-003 | Inherited | [Operator check 003](../../runbooks/databricks-operations.md) applies. Inspect serverless connectivity, egress policy and negative tests. |
| DBX-STD-004 | Inherited | [Operator check 004](../../runbooks/databricks-operations.md) applies. Export catalog, schema and object permissions and test denied access. |
| DBX-STD-005 | Inherited | [Operator check 005](../../runbooks/databricks-operations.md) applies. Inspect access connectors, storage grants and authentication logs. |
| DBX-STD-006 | Inherited | [Operator check 006](../../runbooks/databricks-operations.md) applies. Inspect data locations, encryption settings and key recovery obligations. |
| DBX-STD-007 | Inherited | [Operator check 007](../../runbooks/databricks-operations.md) applies. Review region and zone design, capacity and failure tests. |
| DBX-STD-008 | Inherited | [Operator check 008](../../runbooks/databricks-operations.md) applies. Recreate a representative workload and verify data access and results. |
| DBX-STD-009 | Inherited | [Operator check 009](../../runbooks/databricks-operations.md) applies. Verify audit events, job metrics and tested alert delivery. |
| DBX-STD-010 | Inherited | [Operator check 010](../../runbooks/databricks-operations.md) applies. Inspect detection rules, tested alerts and investigation ownership. |
| DBX-STD-011 | Inherited | [Operator check 011](../../runbooks/databricks-operations.md) applies. Inspect compute policies, runtime inventory and lifecycle review. |
| DBX-STD-012 | Inherited | [Operator check 012](../../runbooks/databricks-operations.md) applies. Inspect code review, release evidence and rollback or restore test. |
| DBX-STD-013 | Inherited | [Operator check 013](../../runbooks/databricks-operations.md) applies. Inspect cluster and warehouse policies, usage attribution and performance metrics. |

## Run it

When jobs stall, compare workspace access, cluster start events, network egress and catalogue grants. Isolate storage denial from compute failure.
Use the [recovery procedure](../../runbooks/databricks-operations.md). Recreate the last approved job on isolated compute and replay a bounded input. Reconcile output partitions before resuming the schedule.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/databricks-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
