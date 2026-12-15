---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Isolate a block storage group for trusted hosts

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Multiple uncoordinated writers can corrupt a volume. Fence stale sessions and validate the cluster manager before sharing any target.**

## Use this pattern?

Create a separate volume group on an existing private Elastic SAN. Use a dedicated private endpoint and leave volume allocation and host configuration with storage operations.
[Volume group networking applies to its member volumes](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-storage.md) and the [reference architecture](../../reference-architectures/data/azure-elastic-san-platform.md) to check fit.
You have many input and output intensive workloads or top-tier databases that could share storage.

| Outside this profile | Decision |
| --- | --- |
| You need mandatory encryption in transit with no exception, per-host authentication, a managed file share or built-in cross-region replication. | Revisit the service choice with the workload owner before committing capacity. |

Estimate base capacity, additional capacity and measured throughput against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/elastic-san/README.md) through its [example](../../../infra/terraform/examples/elastic-san/README.md). The steps below describe the original example.

For the optional `managed_san` input, follow the example README and review the resulting plan separately. Use an existing SAN or create a zone-redundant SAN with public access disabled and named volumes. Verify the private endpoint and DNS before connecting clients. The owner must resolve the GR-002 transport exception before use.
The [input contract](../../../infra/terraform/examples/elastic-san/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `elastic_san_id`, `transport_exception_ref`, `private_san_review_ref`, `private_endpoint_subnet_id`, `private_dns_zone_id`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Require the transport protection decision and an approved GR-002 exception wherever encryption cannot be demonstrated. Check initiator identities and private name resolution. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Multiple uncoordinated writers can corrupt a volume. Fence stale sessions and validate the cluster manager before sharing any target.
[Microsoft generally recommends private endpoints over service endpoints](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Isolate a block storage group for trusted hosts. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-elasticsan-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-elasticsan-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Require the transport protection decision and an approved GR-002 exception wherever encryption cannot be demonstrated. Check initiator identities and private name resolution.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/elastic-san` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/elastic-san` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm that public access on the existing SAN is disabled and the signed GR-002 exception covers unencrypted iSCSI for this scope and period. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Verify the private endpoint and supply a disposable volume and isolated client separately.
6. Connect one authorised test initiator and check an unrelated host cannot connect. Verify multipath status and a restored test file separately.

## Requirement inheritance

Apply the [resource standard](../../standards/elastic-san.md) at the stated level. The [operating procedure](../../runbooks/elastic-san-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ESAN-STD-001 | Inherited | [Operator check 001](../../runbooks/elastic-san-operations.md) applies under the condition in the standard. Check each group contains only volumes intended for the same set of authorised hosts. |
| ESAN-STD-002 | Inherited | [`ESAN_STD_002_bind_private_path`](../../../infra/terraform/modules/data/elastic-san/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| ESAN-STD-003 | Inherited | [Operator check 003](../../runbooks/elastic-san-operations.md) applies. Inspect the SAN access setting. |
| ESAN-STD-004 | Inherited | [Operator check 004](../../runbooks/elastic-san-operations.md) applies. Check role scope. |
| ESAN-STD-005 | Inherited | [Operator check 005](../../runbooks/elastic-san-operations.md) applies. Compare allowed network sources to the host inventory. |
| ESAN-STD-006 | Inherited | [Operator check 006](../../runbooks/elastic-san-operations.md) applies. Check the exception lists affected data, compensating controls, accountable approver and expiry before any mount. |
| ESAN-STD-007 | Inherited | [Operator check 007](../../runbooks/elastic-san-operations.md) applies. Check the effective key source and an owner for key recovery. |
| ESAN-STD-008 | Inherited | [Operator check 008](../../runbooks/elastic-san-operations.md) applies. Check the deployment plan and regional support before creating volumes. |
| ESAN-STD-009 | Inherited | [Operator check 009](../../runbooks/elastic-san-operations.md) applies under the condition in the standard. Check failover tests show exclusive write ownership or safe cluster coordination. |
| ESAN-STD-010 | Inherited | [Operator check 010](../../runbooks/elastic-san-operations.md) applies. Review an interruption test for the selected host and initiator against the recovery target. |
| ESAN-STD-011 | Inherited | [Operator check 011](../../runbooks/elastic-san-operations.md) applies. Restore an independent copy to a separate volume. |
| ESAN-STD-012 | Inherited | [Operator check 012](../../runbooks/elastic-san-operations.md) applies. Confirm the alert identifies aggregate demand and the busiest volumes under concurrent load. |
| ESAN-STD-013 | Inherited | [Operator check 013](../../runbooks/elastic-san-operations.md) applies. Trace a controlled rule change to a security notification with the affected group and actor. |
| ESAN-STD-014 | Inherited | [Operator check 014](../../runbooks/elastic-san-operations.md) applies. Check zero sessions, owner release and a valid independent recovery copy before deletion. |
| ESAN-STD-015 | Inherited | [Operator check 015](../../runbooks/elastic-san-operations.md) applies. Match every affected volume and recovery record to an approved disposition. |
| ESAN-STD-016 | Inherited | [Operator check 016](../../runbooks/elastic-san-operations.md) applies. Compare aggregate peak tests with both capacity options and their costs. |
| ESAN-STD-017 | Inherited | [Operator check 017](../../runbooks/elastic-san-operations.md) applies. Check cost_centre, owner, environment and data_classification against approved values. |

## Run it

If a target disappears, compare discovery, private DNS, session state and initiator allowlists. Stop writes on a path ownership conflict.
Use the [recovery procedure](../../runbooks/elastic-san-operations.md). Recover connectivity to the original target after fencing. For damaged data, present a restored copy to an isolated host before admitting a writer.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit: the base example adds a new volume group and endpoint on an existing SAN. See the example README for the optional `managed_san` input.

## Sources

The [evidence record](../../../sources/claims/elasticsan-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
