---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Route security alerts for a scoped subscription

Guidance version 0.1, 13 December 2026. Proposed owner is the security service owner. Azure tests have not run for this profile.

**A plan change can alter costs and collection coverage. Retain the original selections and alert routing evidence.**

## Use this pattern?

Begin with a subscription inventory and a named plan owner. Pilot one approved workload plan with a monitored alert route.
[Defender for Cloud includes foundational CSPM capabilities](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/security/cloud-security-posture-threat-protection-platform.md) to check fit.
Security, governance and consumer teams can agree assessment coverage and response ownership.

| Outside this profile | Decision |
| --- | --- |
| You need a replacement for workload security controls, policy enforcement, identity governance or incident response. | Revisit the service choice with the workload owner before committing capacity. |

Estimate eligible resource count, chargeable plans and event ingestion against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Check inherited settings, eligible resources, agent prerequisites, collection region and forecast charges. Keep unrelated plans unchanged. | Security service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A plan change can alter costs and collection coverage. Retain the original selections and alert routing evidence.
[Charges begin according to plans enabled when trial or usage limits are reached](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Route security alerts for a scoped subscription. The service owner checks the scope and operations checks the outcome.](../../diagrams/security-defender-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/security-defender-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Check inherited settings, eligible resources, agent prerequisites, collection region and forecast charges. Keep unrelated plans unchanged.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Check inherited settings, eligible resources, agent prerequisites, collection region and forecast charges. Keep unrelated plans unchanged.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Begin with a subscription inventory and a named plan owner. Pilot one approved workload plan with a monitored alert route.
4. Use an authorised sample alert and follow its identifier to the incident queue. Confirm the duty analyst can acknowledge it.

## Requirement inheritance

Apply the [resource standard](../../standards/defender-for-cloud.md) at the stated level. The [operating procedure](../../runbooks/defender-for-cloud-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| CSP-STD-001 | Inherited | [Operator check 001](../../runbooks/defender-for-cloud-operations.md) applies. Inspect collector and destination connectivity, exceptions and representative path tests. |
| CSP-STD-002 | Inherited | [Operator check 002](../../runbooks/defender-for-cloud-operations.md) applies. Review direct and inherited administration, security reader and remediation roles. |
| CSP-STD-003 | Inherited | [Operator check 003](../../runbooks/defender-for-cloud-operations.md) applies. Review actions and scope and test a denied out-of-scope operation. |
| CSP-STD-004 | Inherited | [Operator check 004](../../runbooks/defender-for-cloud-operations.md) applies under the condition in the standard. Verify transport, storage encryption and scoped destination access. |
| CSP-STD-005 | Inherited | [Operator check 005](../../runbooks/defender-for-cloud-operations.md) applies. Record delivery failure detection, alternative routing and measured recovery. |
| CSP-STD-006 | Inherited | [Operator check 006](../../runbooks/defender-for-cloud-operations.md) applies. Recover reviewed configuration and verify coverage and sample alert delivery. |
| CSP-STD-007 | Inherited | [Operator check 007](../../runbooks/defender-for-cloud-operations.md) applies. Compare subscriptions, resource types, assessment freshness and exclusions. |
| CSP-STD-008 | Inherited | [Operator check 008](../../runbooks/defender-for-cloud-operations.md) applies. Record sample alert arrival at the accountable incident queue. |
| CSP-STD-009 | Inherited | [Operator check 009](../../runbooks/defender-for-cloud-operations.md) applies. Inspect effective assessment and approved exclusions. |
| CSP-STD-010 | Inherited | [Operator check 010](../../runbooks/defender-for-cloud-operations.md) applies. Review each workload and plan capability against effective coverage or approved exceptions. |
| CSP-STD-011 | Inherited | [Operator check 011](../../runbooks/defender-for-cloud-operations.md) applies. Inspect severity, target response, remediation and approved risk disposition. |
| CSP-STD-012 | Inherited | [Operator check 012](../../runbooks/defender-for-cloud-operations.md) applies. Record supported workload, region, feature and affected coverage. |
| CSP-STD-013 | Inherited | [Operator check 013](../../runbooks/defender-for-cloud-operations.md) applies. Inspect approval, expiry and post-change coverage checks. |
| CSP-STD-014 | Inherited | [Operator check 014](../../runbooks/defender-for-cloud-operations.md) applies. Review plan, usage limits, charge triggers including Storage malware scanning and budget owner. |
| CSP-STD-015 | Inherited | [Operator check 015](../../runbooks/defender-for-cloud-operations.md) applies. Compare billed usage, asset inventory and selected plans. |

## Run it

For missing alerts compare resource scope, plan state, connector filters and queue ingestion. Keep an analyst watching the source during repair.
Use the [recovery procedure](../../runbooks/defender-for-cloud-operations.md). Reinstate the last approved routing configuration and replay a sample. Ask the security owner to reconcile uncovered resources before changing plan state.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/defender-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
