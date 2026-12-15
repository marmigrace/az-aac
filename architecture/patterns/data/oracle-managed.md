---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Connect a private Oracle workload across provider boundaries

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Removing a tenancy link or database resource can break management or access. Record both provider identifiers and the last verified restore point privately.**

## Use this pattern?

Use a linked Oracle tenancy and a dedicated private client path for one managed database service. Assign named Azure and Oracle incident owners.
[An OCI tenancy is required](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/oracle-database-at-azure-platform.md) to check fit.
Architecture review finds Oracle-specific needs such as RAC or Exadata, and region, contract and support are confirmed.

| Outside this profile | Decision |
| --- | --- |
| You buy through a Cloud Solution Provider or Outsourcer Channel Agreement, or Oracle on Azure VMs meets support and licensing needs. | Revisit the service choice with the workload owner before committing capacity. |

Estimate database infrastructure, Oracle licences and reserved capacity against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm commercial entitlement, tenancy link, address ownership, name resolution and independent database recovery arrangements. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Removing a tenancy link or database resource can break management or access. Record both provider identifiers and the last verified restore point privately.
[The service uses an Azure virtual network](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Connect a private Oracle workload across provider boundaries. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-oracle-managed-logical.drawio.svg)

[Editable logical view](../../diagrams/data-oracle-managed-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm commercial entitlement, tenancy link, address ownership, name resolution and independent database recovery arrangements.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm commercial entitlement, tenancy link, address ownership, name resolution and independent database recovery arrangements.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a linked Oracle tenancy and a dedicated private client path for one managed database service. Assign named Azure and Oracle incident owners.
4. Connect from an approved test host and deny access from a separate segment. Compare a restored transaction with the original commit record.

## Requirement inheritance

Apply the [resource standard](../../standards/oracle-database-at-azure.md) at the stated level. The [operating procedure](../../runbooks/oracle-database-at-azure-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ODA-STD-001 | Inherited | [Operator check 001](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect delegated network design, DNS, effective rules and denied access tests. |
| ODA-STD-002 | Inherited | [Operator check 002](../../runbooks/oracle-database-at-azure-operations.md) applies. Review both identity inventories and test approved administrator access. |
| ODA-STD-003 | Inherited | [Operator check 003](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect database grants and negative privilege tests. |
| ODA-STD-004 | Inherited | [Operator check 004](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect database listener configuration and verify encrypted connections. |
| ODA-STD-005 | Inherited | [Operator check 005](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect key owners, rotation, access and recovery evidence. |
| ODA-STD-006 | Inherited | [Operator check 006](../../runbooks/oracle-database-at-azure-operations.md) applies. Review database configuration, zone or site design and failover results. |
| ODA-STD-007 | Inherited | [Operator check 007](../../runbooks/oracle-database-at-azure-operations.md) applies. Restore to an isolated destination and verify data integrity against recovery targets. |
| ODA-STD-008 | Inherited | [Operator check 008](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect telemetry coverage, escalation routes and tested alerts. |
| ODA-STD-009 | Inherited | [Operator check 009](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect audit configuration, threat monitoring and investigation ownership. |
| ODA-STD-010 | Inherited | [Operator check 010](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect vendor support and commercial entitlement records. |
| ODA-STD-011 | Inherited | [Operator check 011](../../runbooks/oracle-database-at-azure-operations.md) applies. Inspect change ownership, rollback method and tested recovery plan. |
| ODA-STD-012 | Inherited | [Operator check 012](../../runbooks/oracle-database-at-azure-operations.md) applies. Reconcile approved pricing, billing data and consumption allocations. |

## Run it

When sessions fail, correlate private name resolution and routing with listener health and service incidents in both provider domains.
Use the [recovery procedure](../../runbooks/oracle-database-at-azure-operations.md). Use the agreed database recovery procedure to restore a separate target. Confirm transaction consistency with the database owner before switching the client alias.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/oracle-managed.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
