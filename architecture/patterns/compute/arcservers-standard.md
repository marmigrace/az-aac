---
type: pattern
maturity: guidance
sources_checked: '2026-12-15'
review_by: 2027-03-13
---

# Onboard one existing server to Azure Arc

Guidance version 0.1, 15 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**Reusing a registered image can confuse two machines in inventory. Preserve the host identity and recovery access before reconnecting.**

## Use this pattern?

Register a single existing host through a dedicated onboarding identity. Keep the agent identity out of reusable machine images.
[Cloning a connected image duplicates the Azure machine identity](https://learn.microsoft.com/en-us/azure/azure-arc/servers/agent-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-arc-enabled-servers-platform.md) to check fit.
Long-lived servers stay outside Azure and need Azure-based inventory, governance or management.

| Outside this profile | Decision |
| --- | --- |
| The machines are Azure virtual machines, short-lived servers or virtual desktop virtual machines, or you need a migration design. | Revisit the service choice with the workload owner before committing capacity. |

Estimate optional extensions, security plans and ingested logs against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Verify host ownership, registration and agent mode. Configure Private Link and DNS for supported Arc traffic under ARCS-STD-003. List Entra ID, Resource Manager and extension routes separately. Public routes require a GR-001 exception. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Reusing a registered image can confuse two machines in inventory. Preserve the host identity and recovery access before reconnecting.
[A dedicated role limits onboarding privileges](https://learn.microsoft.com/en-us/azure/azure-arc/servers/security-onboarding).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Onboard one existing server to Azure Arc. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-arcservers-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-arcservers-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Configure the Private Link scope and DNS for supported Arc traffic under
ARCS-STD-003. This is a repository requirement, not a Microsoft-wide mandate.
Verify host ownership, registration and agent mode. Record separate Entra ID,
Resource Manager and extension routes. Approve any public Arc route under GR-001.
Approve extension permissions separately.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Verify host ownership, existing registration and the required agent mode. Configure the Private Link scope and DNS for supported Arc traffic. Record separate Entra ID, Resource Manager and extension routes. Approve any public Arc route under GR-001. Approve extension permissions separately.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Register a single existing host through a dedicated onboarding identity. Keep the agent identity out of reusable machine images.
4. Compare the agent heartbeat and inventory with the actual machine. Confirm the onboarding principal cannot administer unrelated machines.

## Requirement inheritance

Apply the [resource standard](../../standards/arc-enabled-servers.md) at the stated level. The [operating procedure](../../runbooks/arc-enabled-servers-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ARCS-STD-001 | Inherited | [Operator check 001](../../runbooks/arc-enabled-servers-operations.md) applies under the condition in the standard. Check two test deployments from the image receive distinct resource identities only after individual onboarding. |
| ARCS-STD-002 | Inherited | [Operator check 002](../../runbooks/arc-enabled-servers-operations.md) applies. Compare host support, target subscription, location and data flows with approved residency and service requirements. |
| ARCS-STD-003 | Inherited | [Operator check 003](../../runbooks/arc-enabled-servers-operations.md) applies. Test supported Arc traffic through the private endpoint from each connected site. Verify Entra ID and Resource Manager on separate routes. Allow public Arc traffic only under an approved GR-001 exception. |
| ARCS-STD-004 | Inherited | [Operator check 004](../../runbooks/arc-enabled-servers-operations.md) applies. Test registration, token renewal and approved extensions through the chosen routes. |
| ARCS-STD-005 | Inherited | [Operator check 005](../../runbooks/arc-enabled-servers-operations.md) applies. Compare effective rights with the Azure Connected Machine Onboarding role at the intended scope. |
| ARCS-STD-006 | Inherited | [Operator check 006](../../runbooks/arc-enabled-servers-operations.md) applies. Review token access groups and role assignments. |
| ARCS-STD-007 | Inherited | [Operator check 007](../../runbooks/arc-enabled-servers-operations.md) applies. Check certificate validation and negotiated transport protection from the host through its configured egress path. |
| ARCS-STD-008 | Inherited | [Operator check 008](../../runbooks/arc-enabled-servers-operations.md) applies under the condition in the standard. Compare installed extensions with the local list and verify a disallowed test extension is refused. |
| ARCS-STD-009 | Inherited | [Operator check 009](../../runbooks/arc-enabled-servers-operations.md) applies under the condition in the standard. Inspect the managed extension list and confirm remote connectivity is disabled. |
| ARCS-STD-010 | Inherited | [Operator check 010](../../runbooks/arc-enabled-servers-operations.md) applies under the condition in the standard. Compare covered machines with the Arc inventory and confirm protection status reaches the security operator. |
| ARCS-STD-011 | Inherited | [Operator check 011](../../runbooks/arc-enabled-servers-operations.md) applies. During a simulated disconnection, verify an authorised operator can still administer the machine through the approved local path. |
| ARCS-STD-012 | Inherited | [Operator check 012](../../runbooks/arc-enabled-servers-operations.md) applies. Restore a test server from its host backup. |
| ARCS-STD-013 | Inherited | [Operator check 013](../../runbooks/arc-enabled-servers-operations.md) applies. Confirm a controlled interruption produces an alert with the server, last contact and responsible operator. |
| ARCS-STD-014 | Inherited | [Operator check 014](../../runbooks/arc-enabled-servers-operations.md) applies. Check support dates and pilot results for connectivity, extension operation and recovery before rollout. |
| ARCS-STD-015 | Inherited | [Operator check 015](../../runbooks/arc-enabled-servers-operations.md) applies. Compare measured host overhead and projected charges with approved limits for the server group. |
| ARCS-STD-016 | Inherited | [Operator check 016](../../runbooks/arc-enabled-servers-operations.md) applies. Check cost_centre, owner, environment and data_classification against approved values. |

## Run it

When a heartbeat disappears, verify local service health, clock, outbound connectivity and duplicate machine identities. Check application health separately.
Use the [recovery procedure](../../runbooks/arc-enabled-servers-operations.md). Restore the supported agent configuration through the host operator. Reconcile the existing resource identity before authorising any new registration.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/arcservers-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
