---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Evaluate one policy in audit mode before enforcement

Guidance version 0.1, 13 December 2026. Proposed owner is the governance service owner. Azure tests have not run for this profile.

**Changing an effect can affect every descendant. Keep the previous definition version and scope available for review.**

## Use this pattern?

Start with a versioned definition and one audit-only assignment at a pilot scope. Leave remediation and enforcement for separate approval.
[The policy rule determines resources evaluated within assignment scope](https://learn.microsoft.com/en-us/azure/governance/policy/overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/governance/azure-policy-governance-platform.md) to check fit.
Scope owners and control intent can be agreed for Azure resources.

| Outside this profile | Decision |
| --- | --- |
| You need identity authorisation, network controls, pre-deployment checks or security review, or are governing non-Azure assets. | Revisit the service choice with the workload owner before committing capacity. |

Estimate evaluation support and the cost of any proposed remediation against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Record inherited assignments, exclusions, parameters and the owner of each time-limited exemption. Inspect both in-scope and excluded resources. | Governance service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Changing an effect can affect every descendant. Keep the previous definition version and scope available for review.
[Azure Policy objects and data are encrypted at rest](https://learn.microsoft.com/en-us/azure/governance/policy/overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Evaluate one policy in audit mode before enforcement. The service owner checks the scope and operations checks the outcome.](../../diagrams/governance-policy-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/governance-policy-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Record inherited assignments, exclusions, parameters and the owner of each time-limited exemption. Inspect both in-scope and excluded resources.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Record inherited assignments, exclusions, parameters and the owner of each time-limited exemption. Inspect both in-scope and excluded resources.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Start with a versioned definition and one audit-only assignment at a pilot scope. Leave remediation and enforcement for separate approval.
4. Compare a known matching fixture with a non-matching fixture. Check the evaluated scope, reason and timestamp against the expected result.

## Requirement inheritance

Apply the [resource standard](../../standards/azure-policy.md) at the stated level. The [operating procedure](../../runbooks/azure-policy-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| POL-STD-001 | Inherited | [Operator check 001](../../runbooks/azure-policy-operations.md) applies. Inspect direct and inherited role assignments and denied operator tests. |
| POL-STD-002 | Not applicable | The audit assignment performs no remediation. |
| POL-STD-003 | Inherited | [Operator check 003](../../runbooks/azure-policy-operations.md) applies. Inspect parameter content, provider encryption assurance and export storage protection. |
| POL-STD-004 | Inherited | [Operator check 004](../../runbooks/azure-policy-operations.md) applies. Inspect representative deployment and recovery tests before enforcing at broader scopes. |
| POL-STD-005 | Inherited | [Operator check 005](../../runbooks/azure-policy-operations.md) applies. Inspect source versions, scope inventory and tested restoration of a prior configuration. |
| POL-STD-006 | Inherited | [Operator check 006](../../runbooks/azure-policy-operations.md) applies. Inspect evaluation timestamps, noncompliance reports and expiry alert delivery. |
| POL-STD-007 | Inherited | [Operator check 007](../../runbooks/azure-policy-operations.md) applies. Inspect exemption scope, justification, owner, expiry and review records. |
| POL-STD-008 | Inherited | [Operator check 008](../../runbooks/azure-policy-operations.md) applies. Inspect definition inventory and current alias or provider support. |
| POL-STD-009 | Inherited | [Operator check 009](../../runbooks/azure-policy-operations.md) applies. Inspect representative compliant and noncompliant tests, evaluation timing and scope review. |
| POL-STD-010 | Inherited | [Operator check 010](../../runbooks/azure-policy-operations.md) applies. Inspect tested remediation plan, affected inventory and rollback procedure. |
| POL-STD-011 | Inherited | [Operator check 011](../../runbooks/azure-policy-operations.md) applies. Inspect cost assessment, affected scopes and accountable budget owners. |

## Run it

For a surprising result inspect parameter overrides, overlapping assignments, exemption expiry and evaluation freshness.
Use the [recovery procedure](../../runbooks/azure-policy-operations.md). Submit the previous assignment version for review. Verify the next evaluation and separately reconcile any resources changed by earlier remediation.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/policy-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
