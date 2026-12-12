# RS-20 catalogue review, 13 December 2026

**Open for review.** All 74 resources have a standard, a generated page and a file of source quotations.
Three storage decisions, incomplete product reviews and gaps in the foundation pilot prevent final acceptance.
The [coverage report](../../../../COVERAGE.md) separates written guidance from the 11 modules, 10 runbooks and nine resources with recorded Azure tests.

The review combines [Set 4](../../resource-standards-set-04-review.md) at `a630c6e`, [Sets 5 to 7](../sets-05-07/checkpoint.md) at `ac5bec6` and the [foundation review](../rs-01/checkpoint.md) at `f5eacae`.
It also covers [Sets 8 to 10](../sets-08-10/checkpoint.md), already in the Set 4 base.
The pull request records the combined revision and its validation runs.

## Decisions before adoption

| Priority | Decision and owner | Evidence to close it |
| --- | --- | --- |
| 1 | The platform owner checks [TD-STD-008](../../../../architecture/standards/arm-bicep-deployment.md) wherever Azure Blueprints might be in use. | Inventory subscription assignments and unassigned management group definitions before updates stop on 31 December 2026. Verify the exports and test permissions under replacement controls before retirement on 31 January 2027. Record a negative inventory if there are no dependencies. |
| 2 | The storage owner resolves [ADLS-STD-009](../../../../architecture/standards/data-lake-storage.md) against [BLOB-STD-010](../../../../architecture/standards/blob-storage.md). Hold adoption where hierarchical namespace prevents versioning. | Agree which account types the rule covers. Document a protected migration path. Demonstrate recovery after overwrite, including permissions, before relying on the alternative. |
| 3 | The security and storage owners decide whether [Managed Lustre](../../../../architecture/standards/managed-lustre.md) needs Blob integration. | AMLFS-STD-005 requires a time-limited exception to BLOB-STD-002 for Shared Key. Keep integration off without that decision. Check the account type against the preceding recovery decision as well. |
| 4 | The security owner applies the same GR-002 decision to [ESAN-STD-006](../../../../architecture/standards/elastic-san.md) and [ACST-STD-007](../../../../architecture/standards/container-storage.md). | Choose a storage path with transport encryption or record the approved exception and test its compensating controls for each affected iSCSI client. |
| 5 | The monitoring owner checks existing [Database watcher](../../../../architecture/standards/database-watcher.md) dependencies. | Prove replacement collection and alert delivery before 30 April 2027. Account for retained data stores and old alert rules separately. |

These are conditional decisions for adopters. This review grants no exceptions and makes no claim about a live tenant.

## Checks on the combined catalogue

| Check | Result | Limit |
| --- | --- | --- |
| Registry and identities | Each registered name maps to one standard. The 1,150 requirements and 13 replacement aliases have no identifier collisions. There are 63 version 2 and 11 version 1 standards. | Stable identifiers alone cannot establish equivalent meaning after a migration. |
| Source matching | The repository checker matched 706 quotations across 441 distinct page addresses for 74 standards. It also checked the displayed Microsoft Learn citations in scope. | Each facts file still lists unresolved questions. Reviewers must check applicability, service guides, security baselines, tiers and exceptions. |
| Source register | Reconciled 445 missing file references, including 370 checklist references and 75 facts file references. Added the retirement FAQ separately. All 13 source approvals remain intact. | Twelve historical references need a decision before removal. No new source has been approved. |
| Generated guidance | Standards and coverage regenerated cleanly. Pattern and module checks passed for the entries they cover. | Four patterns and two modules remain on the pending lists. |
| Agent workflow | The [workflow review](../../resource-standards-preparation/review/workflow-evidence-review.md) covers 43 simulated cases and the file checks at each handover. | A run with the actual agents, tools and original transcripts remains outstanding. |
| Offline tests | All 362 Python script tests and 163 OPA tests passed. Terraform formatting passed. | Local Terraform providers could not open Unix sockets. Check the full GitHub result for the submitted revision. No new Azure tests ran. |

## Engineering work in order

1. Run the [Key Vault pilot](../rs-01/checkpoint.md) with registration disabled. Keep the command transcripts and compare the three file hashes at each handover. Resolve the new outcome mappings, module tests and runbook steps before migrating the standard.
2. Reconcile the pending Virtual Network, Container Apps, private Container Registry and Service Bus patterns. Check the Virtual Network and Container Registry module mappings independently. Record reviews only after reviewers have read the changes.
3. Test diagnostic delivery for Container Registry, Event Hubs and PostgreSQL. The prior attempts did not prove that rows arrived. Preserve their results in [Azure Monitor](../../../../architecture/standards/azure-monitor.md) and record fresh evidence for each category, destination and alert path.
4. Migrate the 11 version 1 standards in reviewed batches. Start with Key Vault and Virtual Network. Follow with Container Registry, AKS, Container Apps, API Management, Service Bus, Event Hubs, Blob Storage, PostgreSQL and Azure SQL. Preserve identifiers, aliases and existing intent unless the owner approves a change.
5. Review the current code against historical Azure results before reuse. For the 235 requirements in Sets 8 to 10, verify implementation individually. None of those rows establishes requirement-specific enforcement in this review.
6. Complete the independent source, service, security and engineering reviews in the [delivery plan](../../resource-standards-preparation/docs/architecture/resource-standards-delivery-plan.md). Record unresolved findings by resource and request owner acceptance only after the required checks pass.

The programme score remains unassessed. A successful quotation match, a merged document or an older Azure test cannot close these decisions.
