---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Roll out an application setting under a versioned label

Guidance version 0.1, 13 December 2026. Proposed owner is the integration service owner. Azure tests have not run for this profile.

**Disabling key authentication deletes access keys. Move consumers to identity access and test recovery before retiring the key path.**

## Use this pattern?

Use a private Standard store with key authentication disabled, protected retention and a read-only runtime identity. Publish each version under a new label. Restrict edits to released keys and change the selector through review.
[The soft-delete period cannot be changed after creation](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-integration.md) and the [reference architecture](../../reference-architectures/integration/azure-app-configuration-platform.md) to check fit.
Applications read settings and feature flags at run time.

| Outside this profile | Decision |
| --- | --- |
| You need a secrets store, a general data store or the application's configuration schema. | Revisit the service choice with the workload owner before committing capacity. |

Estimate request rate, store tier and retained revisions against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/integration/app-configuration/README.md) through its [example](../../../infra/terraform/examples/app-configuration/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/app-configuration/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `retention_days`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm the retention decision, endpoint resolution, identity grants and a last known good configuration. Keep secret values outside the store. | Integration service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Disabling key authentication deletes access keys. Move consumers to identity access and test recovery before retiring the key path.
[Disabling local credentials deletes the existing keys](https://learn.microsoft.com/en-us/azure/azure-app-configuration/howto-disable-access-key-authentication).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Roll out an application setting under a versioned label. The service owner checks the scope and operations checks the outcome.](../../diagrams/integration-appconfiguration-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/integration-appconfiguration-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm the retention decision, endpoint resolution, identity grants and a last known good configuration. Keep secret values outside the store.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/app-configuration` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/integration/app-configuration` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the retention window and preserve the example settings for recovery and purge. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply a private endpoint, DNS, application permissions and a canary client.
6. Publish a synthetic label to a canary. Confirm refresh, denial of runtime writes and safe client behaviour while the test store is unreachable.

## Requirement inheritance

Apply the [resource standard](../../standards/app-configuration.md) at the stated level. The [operating procedure](../../runbooks/app-configuration-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| APPCFG-STD-001 | Inherited | [`APPCFG_STD_001_retention`](../../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl). Confirm the live result in check 001. |
| APPCFG-STD-002 | Inherited | [`APPCFG_STD_002_purge_protection`](../../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl). Confirm the live result in check 002. |
| APPCFG-STD-003 | Inherited | [Operator check 003](../../runbooks/app-configuration-operations.md) applies under the condition in the standard. Confirm the store resolves privately and test both a runtime refresh and a release from approved networks. |
| APPCFG-STD-004 | Inherited | [`APPCFG_STD_004_no_public_access`](../../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl). Confirm the live result in check 004. |
| APPCFG-STD-005 | Inherited | [Operator check 005](../../runbooks/app-configuration-operations.md) applies under the condition in the standard. Verify refresh succeeds and an attempted write fails under the application identity. |
| APPCFG-STD-006 | Inherited | [`APPCFG_STD_006_disable_keys`](../../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl). Confirm the live result in check 006. |
| APPCFG-STD-007 | Inherited | [Operator check 007](../../runbooks/app-configuration-operations.md) applies under the condition in the standard. Check settings contain references only and verify the application identity resolves each authorised secret. |
| APPCFG-STD-008 | Inherited | [Operator check 008](../../runbooks/app-configuration-operations.md) applies. Verify both deployment and runtime clients reject invalid certificates and insecure transport. |
| APPCFG-STD-009 | Inherited | [Operator check 009](../../runbooks/app-configuration-operations.md) applies under the condition in the standard. Verify the store identity can use the next key and read a protected value after rotation. |
| APPCFG-STD-010 | Inherited | [Operator check 010](../../runbooks/app-configuration-operations.md) applies. Test startup and refresh during disconnection and verify the approved fallback or safe stop for each critical setting. |
| APPCFG-STD-011 | Inherited | [Operator check 011](../../runbooks/app-configuration-operations.md) applies. Rebuild roles, identities, private connectivity and subscriptions as applicable, then test a real client refresh. |
| APPCFG-STD-012 | Inherited | [Operator check 012](../../runbooks/app-configuration-operations.md) applies. Simulate a failed refresh and verify notification before [adopter input, maximum configuration age]. |
| APPCFG-STD-013 | Inherited | [Operator check 013](../../runbooks/app-configuration-operations.md) applies. Trace an unplanned test change to the affected key, actor and security responder without logging its value. |
| APPCFG-STD-014 | Inherited | [Operator check 014](../../runbooks/app-configuration-operations.md) applies. Compare each pinned interface with the published lifecycle and record a migration date for retiring versions. |
| APPCFG-STD-015 | Inherited | [Operator check 015](../../runbooks/app-configuration-operations.md) applies under the condition in the standard. Compare every existing key and label with the input file and obtain approval for each removal. |
| APPCFG-STD-016 | Inherited | [Operator check 016](../../runbooks/app-configuration-operations.md) applies. Revert to a known snapshot or controlled export in a rehearsal and verify the expected client behaviour. |
| APPCFG-STD-017 | Inherited | [Operator check 017](../../runbooks/app-configuration-operations.md) applies. Trigger a representative restart and confirm request volume and throttling stay within [adopter input, service limits]. |
| APPCFG-STD-018 | Inherited | [`APPCFG_STD_018_cost_tags`](../../../infra/terraform/modules/integration/app-configuration/tests/requirements.tftest.hcl). Confirm the live result in check 018. |
| APPCFG-STD-019 | Inherited | [Operator check 019](../../runbooks/app-configuration-operations.md) applies. Compare observed requests, replica usage and storage with the chosen tier and [adopter input, freshness target]. |

## Run it

For inconsistent values compare selected label, revision, refresh interval and cached value on one affected and one healthy instance.
Use the [recovery procedure](../../runbooks/app-configuration-operations.md). Select the previous labelled set and refresh a canary first. Compare the effective configuration and error rate before expanding rollback.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/appconfiguration-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
