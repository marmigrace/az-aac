---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Host a private MySQL writer with a zonal standby

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**The initial connectivity mode constrains later changes. Keep the source server available until a separately restored target passes client checks.**

## Use this pattern?

Choose a General Purpose flexible server with delegated networking, private DNS and a standby in a different zone. Require encrypted connections.
[The initial network mode constrains later changes](https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-networking).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/azure-database-for-mysql-platform.md) to check fit.
A workload needs a managed MySQL Community Edition engine and architecture review accepts it as an exception.

| Outside this profile | Decision |
| --- | --- |
| You need a schema, application or migration design. The database selection guide has no MySQL option, so do not use it without review. | Revisit the service choice with the workload owner before committing capacity. |

Estimate primary and standby compute, provisioned storage and backup retention against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/mysql/README.md) through its [example](../../../infra/terraform/examples/mysql/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/mysql/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `delegated_subnet_id`, `private_dns_zone_id`, `bootstrap_login`, `bootstrap_password`, `password_revision`, `retention_days`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm supported engine version, zone pair, delegated subnet, DNS link and bootstrap handoff. Decide the restore window from business recovery needs. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

The initial connectivity mode constrains later changes. Keep the source server available until a separately restored target passes client checks.
[Microsoft recommends secure transport](https://learn.microsoft.com/en-us/azure/mysql/security/security-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Host a private MySQL writer with a zonal standby. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-mysql-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/data-mysql-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm supported engine version, zone pair, delegated subnet, DNS link and bootstrap handoff. Decide the restore window from business recovery needs.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/mysql` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/mysql` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check regional zone support. Inject the same ephemeral bootstrap secret through a protected environment for both plan and apply. Exclude it from the inputs file. Increase the password revision for a rotation. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Have the database owner create the application identity and scoped grants separately.
6. Write a synthetic transaction over TLS and verify the application role cannot alter another schema. Restore to an earlier point and compare records.

## Requirement inheritance

Apply the [resource standard](../../standards/mysql.md) at the stated level. The [operating procedure](../../runbooks/mysql-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| MYSQL-STD-001 | Inherited | [`MYSQL_STD_001_delegated_access`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| MYSQL-STD-002 | Not applicable | The chosen server requires delegated access and a supported zone pair. |
| MYSQL-STD-003 | Inherited | [Operator check 003](../../runbooks/mysql-operations.md) applies. Check the mapped database principal and successful token-based login from the application. |
| MYSQL-STD-004 | Inherited | [Operator check 004](../../runbooks/mysql-operations.md) applies. Inspect database grants. |
| MYSQL-STD-005 | Inherited | [`MYSQL_STD_005_require_tls`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 005. |
| MYSQL-STD-006 | Inherited | [`MYSQL_STD_006_redundant_standby`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 006. |
| MYSQL-STD-007 | Not applicable | The chosen server requires delegated access and a supported zone pair. |
| MYSQL-STD-008 | Inherited | [Operator check 008](../../runbooks/mysql-operations.md) applies. Check separate access controls and a successful import into an isolated server. |
| MYSQL-STD-009 | Inherited | [`MYSQL_STD_009_retention_window`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 009. |
| MYSQL-STD-010 | Inherited | [Operator check 010](../../runbooks/mysql-operations.md) applies. Check recovered transactions, connection settings and application cutover against the recovery targets. |
| MYSQL-STD-011 | Inherited | [Operator check 011](../../runbooks/mysql-operations.md) applies. Check `audit_log_enabled` is `ON`. |
| MYSQL-STD-012 | Inherited | [Operator check 012](../../runbooks/mysql-operations.md) applies. Check a test alert reaches the database operator at the agreed threshold. |
| MYSQL-STD-013 | Inherited | [Operator check 013](../../runbooks/mysql-operations.md) applies under the condition in the standard. Check effective plan coverage on the resource. |
| MYSQL-STD-014 | Inherited | [Operator check 014](../../runbooks/mysql-operations.md) applies. Check the version against the current support schedule and the planned upgrade date. |
| MYSQL-STD-015 | Inherited | [`MYSQL_STD_015_delete_lock`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 015. |
| MYSQL-STD-016 | Inherited | [Operator check 016](../../runbooks/mysql-operations.md) applies. Compare a representative load test with utilisation, latency and the quoted tier cost. |
| MYSQL-STD-017 | Inherited | [`MYSQL_STD_017_require_cost_tags`](../../../infra/terraform/modules/data/mysql/tests/baseline.tftest.hcl). Confirm the live result in check 017. |

## Run it

If connections fail after a role change, compare DNS, connection pool retries and server state. Check transaction outcome before retrying a write.
Use the [recovery procedure](../../runbooks/mysql-operations.md). Reconnect to the active writer for a transient failure. For corruption, restore to a new server and reconcile missing commits before switching clients.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/mysql-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
