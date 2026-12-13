---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Extract fields from a document over private access

Guidance version 0.1, 13 December 2026. Proposed owner is the AI service owner. Azure tests have not run for this profile.

**A model change can alter extracted values. Retain a labelled synthetic evaluation set and prevent unreviewed writes to business records.**

## Use this pattern?

Use one Document Intelligence account with local authentication disabled and a private client path. The application owns redaction and human review of uncertain fields.
[A Document Intelligence resource and its operations stay in one region](https://learn.microsoft.com/azure/ai-services/document-intelligence/how-to-guides/disaster-recovery).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/ai/azure-ai-services-platform.md) to check fit.
Applications call a prebuilt or customisable AI API and use no generative model deployments.

| Outside this profile | Decision |
| --- | --- |
| The account has or will have a model deployment, agent or project (use the Foundry entry), or the need is search or a shared model gateway. | Revisit the service choice with the workload owner before committing capacity. |

Estimate analysed pages, retries and model selection against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/ai/ai-services/README.md) through its [example](../../../infra/terraform/examples/ai-services/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/ai-services/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm the approved document class, model version, outbound access, input retention and the review threshold for each critical field. | AI service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

A model change can alter extracted values. Retain a labelled synthetic evaluation set and prevent unreviewed writes to business records.
[Foundry Tools are prebuilt and customisable APIs and models](https://learn.microsoft.com/azure/ai-services/what-are-ai-services).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Extract fields from a document over private access. The service owner checks the scope and operations checks the outcome.](../../diagrams/ai-services-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/ai-services-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm the approved document class, model version, outbound access, input retention and the review threshold for each critical field.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/ai-services` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/ai/ai-services` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check region, service availability, subdomain ownership and the approved input classification. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply the private endpoint, DNS and limited client permissions separately.
6. Submit a synthetic form and compare required fields with labelled values. Confirm an unassigned identity is denied and uncertain fields reach review.

## Requirement inheritance

Apply the [resource standard](../../standards/ai-services.md) at the stated level. The [operating procedure](../../runbooks/ai-services-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| AIS-STD-001 | Inherited | [`AIS_STD_001_no_public_access`](../../../infra/terraform/modules/ai/ai-services/tests/requirements.tftest.hcl). Confirm the live result in check 001. |
| AIS-STD-002 | Inherited | [Operator check 002](../../runbooks/ai-services-operations.md) applies. Inspect service-specific outbound capabilities and tested dependency paths. |
| AIS-STD-003 | Inherited | [Operator check 003](../../runbooks/ai-services-operations.md) applies. Inspect API authentication capability and approved identity request tests. |
| AIS-STD-004 | Inherited | [`AIS_STD_004_disable_keys`](../../../infra/terraform/modules/ai/ai-services/tests/requirements.tftest.hcl). Confirm the live result in check 004. |
| AIS-STD-005 | Inherited | [Operator check 005](../../runbooks/ai-services-operations.md) applies. Inspect processing, retention, transport and key custody evidence. |
| AIS-STD-006 | Inherited | [Operator check 006](../../runbooks/ai-services-operations.md) applies. Inspect quota and load tests and approved failover design. |
| AIS-STD-007 | Inherited | [Operator check 007](../../runbooks/ai-services-operations.md) applies under the condition in the standard. Inspect supported export or retraining method and measured recovery. |
| AIS-STD-008 | Inherited | [Operator check 008](../../runbooks/ai-services-operations.md) applies. Inspect metrics, logs and alert delivery without exposing sensitive payloads. |
| AIS-STD-009 | Inherited | [Operator check 009](../../runbooks/ai-services-operations.md) applies. Inspect detection rules and tested alert ownership. |
| AIS-STD-010 | Inherited | [Operator check 010](../../runbooks/ai-services-operations.md) applies. Inspect inventory, support dates and migration plan. |
| AIS-STD-011 | Inherited | [Operator check 011](../../runbooks/ai-services-operations.md) applies. Inspect evaluation results and rollback or retraining evidence. |
| AIS-STD-012 | Inherited | [Operator check 012](../../runbooks/ai-services-operations.md) applies. Inspect account or API-level usage, allocation and budget reviews. |

## Run it

For a quality drop compare the model identifier, input format and per-field accuracy. Separate throttling from incorrect extraction.
Use the [recovery procedure](../../runbooks/ai-services-operations.md). Hold automated writes and route affected forms to review. Restore the prior tested configuration where supported and reconcile documents by intake ID.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

The [guardrail register](../../standards/all-resources/coverage.yaml) records partial GR-010 coverage for approved account locations via the [Checkov check](../../../infra/policy-as-code/checkov/ai-services/checks/GR_010_location.py), [OPA rule](../../../infra/policy-as-code/opa/ai-services/GR_010.rego) and [Azure Policy candidate](../../../infra/policy-as-code/azure-policy/ai-services/GR-010-location.json). Apply the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the platform guardrails, and review the register for network access, encryption and tags.
No live policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/services-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
