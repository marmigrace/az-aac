---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Register an internal API before publishing its contract

Guidance version 0.1, 13 December 2026. Proposed owner is the integration service owner. Azure tests have not run for this profile.

**Removing a source can remove synchronised definitions. Export the authoritative contract and version history before disconnecting it.**

## Use this pattern?

Use a separate evaluation service for a private API inventory. Keep runtime gateways, portal access and publication under distinct approvals.
[Removing the integration deletes synchronised APIs](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-integration.md) and the [reference architecture](../../reference-architectures/integration/azure-api-center-platform.md) to check fit.
Consider as an architecture review candidate for API inventory, including MCP servers.

| Outside this profile | Decision |
| --- | --- |
| It is not a runtime gateway or API implementation. Keep an existing inventory or manual process if it meets the same checks. | Revisit the service choice with the workload owner before committing capacity. |

Estimate service tier, additional inventories and automation against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/integration/api-center/README.md) through its [example](../../../infra/terraform/examples/api-center/README.md). Evaluation service only.
The [input contract](../../../infra/terraform/examples/api-center/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm the service tier and upgrade path, schema ownership and redaction rules. Retain the original definition before linking a synchronisation source. | Integration service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Removing a source can remove synchronised definitions. Export the authoritative contract and version history before disconnecting it.
[A restore requires separate service and permission provisioning](https://learn.microsoft.com/en-us/azure/api-center/backup-restore).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Register an internal API before publishing its contract. The service owner checks the scope and operations checks the outcome.](../../diagrams/integration-apicenter-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/integration-apicenter-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm the service tier and upgrade path, schema ownership and redaction rules. Retain the original definition before linking a synchronisation source.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/api-center` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/integration/api-center` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Obtain a network decision and check anonymous visibility before creation. Preserve the provider setting that retains nested resources. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Read back the retained service independently of its deployment record and check cleanup separately.
6. Verify the selected tier and restrict inventory access. Register one sanitised definition, find it by version as a reader and verify an unauthorised user cannot publish a replacement.

## Requirement inheritance

Apply the [resource standard](../../standards/api-center.md) at the stated level. The [operating procedure](../../runbooks/api-center-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| APIC-STD-001 | Inherited | [Operator check 001](../../runbooks/api-center-operations.md) applies under the condition in the standard. Compare the export or upstream copy with every required version, environment and deployment before unlinking. |
| APIC-STD-002 | Inherited | [Operator check 002](../../runbooks/api-center-operations.md) applies. Test access from permitted and excluded networks and retain the GR-001 decision for any unsupported private path. |
| APIC-STD-003 | Inherited | [Operator check 003](../../runbooks/api-center-operations.md) applies under the condition in the standard. Check anonymous access is off and verify an unauthorised user cannot see a protected entry. |
| APIC-STD-004 | Inherited | [Operator check 004](../../runbooks/api-center-operations.md) applies. Use a reader account to view an authorised entry and verify a modification is denied. |
| APIC-STD-005 | Inherited | [Operator check 005](../../runbooks/api-center-operations.md) applies under the condition in the standard. Confirm a reader without runtime credentials cannot invoke a protected operation. |
| APIC-STD-006 | Inherited | [Operator check 006](../../runbooks/api-center-operations.md) applies. Verify the approved transport baseline for both portal traffic and automated exports. |
| APIC-STD-007 | Inherited | [Operator check 007](../../runbooks/api-center-operations.md) applies. Confirm the deployed plan and supported service operations meet [adopter input, availability target]. |
| APIC-STD-008 | Inherited | [Operator check 008](../../runbooks/api-center-operations.md) applies. Disable catalogue connectivity in a rehearsal and confirm existing clients can still call the gateway. |
| APIC-STD-009 | Inherited | [Operator check 009](../../runbooks/api-center-operations.md) applies. Recreate service access, restore manual entries and compare synchronised entries with their original sources. |
| APIC-STD-010 | Inherited | [Operator check 010](../../runbooks/api-center-operations.md) applies under the condition in the standard. Update an upstream test definition and check that a missed refresh triggers an alert within [adopter input, freshness limit]. |
| APIC-STD-011 | Inherited | [Operator check 011](../../runbooks/api-center-operations.md) applies. Submit a synthetic secret through each intake path and verify it never reaches the portal. |
| APIC-STD-012 | Inherited | [Operator check 012](../../runbooks/api-center-operations.md) applies. Sample both manual and synchronised entries for a current publisher, status and retirement decision. |
| APIC-STD-013 | Inherited | [Operator check 013](../../runbooks/api-center-operations.md) applies. Trace the displayed version to its approved upstream revision or manual publication record. |
| APIC-STD-014 | Inherited | [Operator check 014](../../runbooks/api-center-operations.md) applies. Check search latency and import capacity against [adopter input, catalogue targets] with representative metadata. |
| APIC-STD-015 | Inherited | [`APIC_STD_015_cost_tags`](../../../infra/terraform/modules/integration/api-center/tests/requirements.tftest.hcl). Confirm the live result in check 015. |
| APIC-STD-016 | Inherited | [Operator check 016](../../runbooks/api-center-operations.md) applies. Compare the isolation requirement and usage with the cost of another instance. |

## Run it

For a missing version compare the source definition, synchronisation status, catalogue scope and reader permissions with the last export.
Use the [recovery procedure](../../runbooks/api-center-operations.md). Restore the approved definition to a separate test inventory. Compare the contract hash and metadata before correcting the active catalogue.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.
Scope limit. Evaluation service only.

## Sources

The [evidence record](../../../sources/claims/apicenter-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
