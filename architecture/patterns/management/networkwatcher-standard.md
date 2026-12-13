---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Record traffic decisions for one virtual network

Guidance version 0.1, 13 December 2026. Proposed owner is the management service owner. Azure tests have not run for this profile.

**Deleting the shared watcher can remove diagnostic history. Retain earlier evidence before changing log targets.**

## Use this pattern?

Use the existing regional watcher to capture virtual network flow records in dedicated storage. Exclude packet capture and shared watcher management.
[Deleting an instance removes its operations, history and alerts](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/management/network-watcher-platform.md) to check fit.
Teams running virtual networks need to diagnose connectivity, watch important paths and keep traffic records.

| Outside this profile | Decision |
| --- | --- |
| You need platform as a service monitoring or web analytics. Use the Azure Monitor platform for wider telemetry. | Revisit the service choice with the workload owner before committing capacity. |

Estimate record volume, storage retention and analytics ingestion against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/management/network-watcher/README.md) through its [example](../../../infra/terraform/examples/network-watcher/README.md). Flow logging only.
The [input contract](../../../infra/terraform/examples/network-watcher/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `network_watcher_name`, `virtual_network_id`, `storage_account_id`, `dedicated_storage_confirmed`, `retention_days` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Review privacy scope, storage access, retention, regional alignment and overlapping log configurations before enabling collection. | Management service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Deleting the shared watcher can remove diagnostic history. Retain earlier evidence before changing log targets.
[VNet flow logs capture supported workloads](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Record traffic decisions for one virtual network. The service owner checks the scope and operations checks the outcome.](../../diagrams/management-networkwatcher-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/management-networkwatcher-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Review privacy scope, storage access, retention, regional alignment and overlapping log configurations before enabling collection.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/network-watcher` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/management/network-watcher` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Verify the dedicated destination is empty and has no existing lifecycle rules. Stop if either condition fails. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Check log delivery and that retention respects the approved window.
6. Generate one permitted and one denied synthetic flow on a supported path. Locate records by time and endpoints in protected storage.

## Requirement inheritance

Apply the [resource standard](../../standards/network-watcher.md) at the stated level. The [operating procedure](../../runbooks/network-watcher-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| NW-STD-001 | Inherited | [Operator check 001](../../runbooks/network-watcher-operations.md) applies. Inventory regions and inspect instances and automatic enablement. |
| NW-STD-002 | Inherited | [`NW_STD_002_vnet_logging`](../../../infra/terraform/modules/management/network-watcher/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| NW-STD-003 | Inherited | [Operator check 003](../../runbooks/network-watcher-operations.md) applies. Compare supported traffic, precedence and records with the approved flow matrix. |
| NW-STD-004 | Inherited | [Operator check 004](../../runbooks/network-watcher-operations.md) applies. Review watcher, storage and analytics roles and test denied access. |
| NW-STD-005 | Not applicable | The approved scope excludes packet capture. |
| NW-STD-006 | Inherited | [Operator check 006](../../runbooks/network-watcher-operations.md) applies. Verify transport, storage encryption and access against the destination standard. |
| NW-STD-007 | Inherited | [Operator check 007](../../runbooks/network-watcher-operations.md) applies. Test Connection Monitor or an approved equivalent from actual clients, including failure criteria. |
| NW-STD-008 | Inherited | [Operator check 008](../../runbooks/network-watcher-operations.md) applies. Rebuild in isolation and verify replacement flow logs and monitoring. |
| NW-STD-009 | Inherited | [Operator check 009](../../runbooks/network-watcher-operations.md) applies. Generate approved test traffic and inspect fresh destination records. |
| NW-STD-010 | Inherited | [Operator check 010](../../runbooks/network-watcher-operations.md) applies. Test a missing-record alarm using an approved monitoring method. |
| NW-STD-011 | Not applicable | The approved scope excludes packet capture. |
| NW-STD-012 | Inherited | [Operator check 012](../../runbooks/network-watcher-operations.md) applies under the condition in the standard. Inventory legacy logs, approve migration and verify replacement collection before retirement. |
| NW-STD-013 | Inherited | [Operator check 013](../../runbooks/network-watcher-operations.md) applies. Inventory affected logs, captures, monitors and alerts. |
| NW-STD-014 | Inherited | [Operator check 014](../../runbooks/network-watcher-operations.md) applies. Compare network scope, volumes, retention, monitoring frequency and storage costs. |

## Run it

For missing records compare workload support, target network, log state and storage writes before treating silence as absence of traffic.
Use the [recovery procedure](../../runbooks/network-watcher-operations.md). Restore the previous collection target, verify fresh records and preserve the displaced interval as a documented evidence gap.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit. Flow logging only.

## Sources

The [evidence record](../../../sources/claims/networkwatcher-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
