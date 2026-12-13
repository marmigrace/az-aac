---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prove network protection and alert routing per public address

Guidance version 0.1, 13 December 2026. Proposed owner is the networking service owner. Azure tests have not run for this profile.

**Removing an association before another plan is effective can leave public addresses outside the agreed protection scope.**

## Use this pattern?

Use a network protection plan and per-address metric alerts. Keep the network association under the existing virtual network owner.
[Both paid tiers include layer 3/4 automatic mitigation](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and the [reference architecture](../../reference-architectures/networking/ddos-protection-platform.md) to check fit.
Supported public IPs in Azure virtual networks need protection, telemetry and alerting beyond free infrastructure protection.

| Outside this profile | Decision |
| --- | --- |
| Resources are unsupported, such as Virtual WAN hub IPs or multitenant PaaS. Layer 7 protection needs a web application firewall instead. | Revisit the service choice with the workload owner before committing capacity. |

Estimate plan charges, covered IP count and alert evaluations against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/networking/ddos-protection/README.md) through its [example](../../../infra/terraform/examples/ddos-protection/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/ddos-protection/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `action_group_id`, `public_ip_ids` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Reconcile the public IP inventory, supported resource types, existing plan associations and the action group recipient. | Networking service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Removing an association before another plan is effective can leave public addresses outside the agreed protection scope.
[Use the attack-status metric rather than traffic volume to identify reported attacks](https://learn.microsoft.com/en-us/azure/ddos-protection/alerts).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Prove network protection and alert routing per public address. The service owner checks the scope and operations checks the outcome.](../../diagrams/networking-ddos-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/networking-ddos-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Reconcile the public IP inventory, supported resource types, existing plan associations and the action group recipient.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/ddos-protection` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/networking/ddos-protection` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check the protected address inventory, budget and an existing notification group. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Have the network owner associate the plan with the test network.
6. Check the effective protection status for each address. Exercise the notification route with a test alert and confirm receipt. Do not generate attack traffic.

## Requirement inheritance

Apply the [resource standard](../../standards/ddos-protection.md) at the stated level. The [operating procedure](../../runbooks/ddos-protection-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| DDOS-STD-001 | Inherited | [Operator check 001](../../runbooks/ddos-protection-operations.md) applies. Inventory names owner, address, resource type, eligible tier and effective protection or residual risk. |
| DDOS-STD-002 | Inherited | [Operator check 002](../../runbooks/ddos-protection-operations.md) applies. Compare addresses with the approved traffic matrix and private alternatives. |
| DDOS-STD-003 | Inherited | [Operator check 003](../../runbooks/ddos-protection-operations.md) applies. Verify the actual IP Protection setting or network plan association and support per address. |
| DDOS-STD-004 | Inherited | [Operator check 004](../../runbooks/ddos-protection-operations.md) applies under the condition in the standard. Review eligibility and verify alternative ingress or accepted residual risk. |
| DDOS-STD-005 | Inherited | [Operator check 005](../../runbooks/ddos-protection-operations.md) applies. Review assignments and test denial for a reader. |
| DDOS-STD-006 | Inherited | [Operator check 006](../../runbooks/ddos-protection-operations.md) applies under the condition in the standard. Verify transport, encryption and reader access at the destination. |
| DDOS-STD-007 | Inherited | [Operator check 007](../../runbooks/ddos-protection-operations.md) applies. Record application bottlenecks, scaling criteria and tested capacity. |
| DDOS-STD-008 | Inherited | [Operator check 008](../../runbooks/ddos-protection-operations.md) applies. Record escalation, mitigation review, measured recovery and owner acceptance. |
| DDOS-STD-009 | Inherited | [`DDOS_STD_009_attack_alert`](../../../infra/terraform/modules/networking/ddos-protection/tests/baseline.tftest.hcl). Confirm the live result in check 009. |
| DDOS-STD-010 | Inherited | [Operator check 010](../../runbooks/ddos-protection-operations.md) applies. Verify diagnostic categories, retention and receipt of representative data. |
| DDOS-STD-011 | Inherited | [Operator check 011](../../runbooks/ddos-protection-operations.md) applies under the condition in the standard. Test selected web controls using approved safe fixtures. |
| DDOS-STD-012 | Inherited | [Operator check 012](../../runbooks/ddos-protection-operations.md) applies. Record resource support, region, SKU and effective protection after replacement. |
| DDOS-STD-013 | Inherited | [Operator check 013](../../runbooks/ddos-protection-operations.md) applies. Compare live protected IP status with approved inventory and owning configuration. |
| DDOS-STD-014 | Inherited | [Operator check 014](../../runbooks/ddos-protection-operations.md) applies. Compare protected IP count, required features and approved estimate. |
| DDOS-STD-015 | Inherited | [`DDOS_STD_015_required_tags`](../../../infra/terraform/modules/networking/ddos-protection/tests/baseline.tftest.hcl). Confirm the live result in check 015. |

## Run it

If a notification is missing, compare address scope, metric availability, alert state and action group delivery with the recipient log.
Use the [recovery procedure](../../runbooks/ddos-protection-operations.md). Reconcile the original association and alert rules. Ask the network owner to restore missing coverage before signing off the address list.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/ddos-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
