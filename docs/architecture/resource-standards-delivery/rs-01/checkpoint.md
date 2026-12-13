# Foundation and existing standards review

The four foundation standards and the next eleven standards now have source files for their published guidance.
The review identified changes that still need decisions before version 2 migration.
It preserves the requirements, review dates and exceptions on main at `4405161`.
The [workflow review](../../resource-standards-preparation/review/workflow-evidence-review.md) describes separate checks on how the agents handle evidence.

## Coverage on 13 December 2026

| Batch | Existing requirements | New facts files | New quotations | Remaining work |
| --- | ---: | ---: | ---: | --- |
| RS-01 | 95 | 4 | 75 | Review the Virtual Network and Key Vault conversions. Reconcile the remaining identity and hub control gaps. |
| RS-02 | 88 | 4 | 75 | Review verification wording for private ingestion, purge and diagnostic destinations. Check the registry and cluster migrations. |
| RS-03 | 47 | 1 | 16 | Separate gateway and backend tests, image pull permissions, message retention and consumer lag evidence. |
| RS-04 | 34 | 2 | 20 | Check recovery by storage account type and database service. Rehearse application recovery. |
| Total | 264 | 11 | 186 | Four other standards already had facts files. |

The new quotations cover 131 distinct pages after normalising locale, query and fragment.
A matching quotation confirms the cited words. Reviewers still need to assess the product version, conditions and complete requirement.
The eleven new facts files added three candidate pages to the source register. The [combined review](../rs-20/readiness.md) records the subsequent reconciliation. No product review date was advanced.

## Evidence corrections

| Subject | What the evidence supports | What remains open |
| --- | --- | --- |
| [Hub and spoke](../../../../architecture/standards/hub-spoke-platform.md) | The recorded deployment checked peering flags and corrected a changed setting. | HUB-STD-004 still needs a fresh-session path test. Reconcile the forwarding and remote gateway exceptions with the policy checks under HUB-STD-007 and HUB-STD-008. |
| [Managed identity](../../../../architecture/standards/managed-identity.md) | The kit read credentials and recorded refusal to delete a locked identity. | Test both successful and rejected token exchange. Check revocation, credential deletion and partial tag enforcement separately. |
| [Key Vault](../../../../architecture/standards/key-vault.md) | The wrapper supplies private endpoint and DNS inputs. A lock and diagnostic settings depend on configuration. | Rebuild role assignments and event subscriptions in a recovery exercise. Verify the actual management API used by the provider. |
| [Log Analytics](../../../../architecture/standards/log-analytics.md) | The kit read settings and detected authentication drift. | Review LAW-STD-017 and LAW-STD-028. Require separate evidence for query and ingestion paths. Monitor data freshness independently of a cap. |
| [Azure Monitor](../../../../architecture/standards/azure-monitor.md) | Existing tests found 14 Key Vault audit rows and 908 AKS admin audit rows. | Each remaining log category and the alert delivery path need their own test. Confirm the destination firewall requirements for AZMON-STD-001. |
| [Container Registry](../../../../architecture/standards/container-registry.md) | No registry login row reached the workspace in the recorded test. | Check the permission mode, denied pulls and rejected runtime pushes. Prove the release decision uses the exact scanned digest. |
| [Event Hubs](../../../../architecture/standards/event-hubs.md) | The Standard kit could not perform the runtime audit test. There was no Azure run for that test. | Distinguish committed offsets from delivery lag. Correlate missing lag with expected activity. |
| [PostgreSQL](../../../../architecture/standards/postgresql.md) | The diagnostics attempt found no server log row after 923 seconds. | Confirm both streams. Reconnect clients after restoring to a new server and measure the recovery time. |
| [Blob Storage](../../../../architecture/standards/blob-storage.md) | The versioning source excludes hierarchical namespaces and Data Lake API uploads. | Review the scope of BLOB-STD-010 before applying the standard to these variants. Test container and account recovery separately. |

## Migration decisions

The isolated migration trial retained 42 identifiers and eight replacement aliases across Virtual Network and Key Vault.
It proposed six additional outcomes. Two cover flow log storage and retention. Four cover the private endpoint, deletion alerts, rotation tests and caching.
The draft conversions passed generation and source matching. They exposed 27 Key Vault pattern findings and 30 module and runbook findings.
They are excluded from this change.

1. Reconcile the four new Key Vault outcomes with the pattern. Check the existing IDs against the proposed meanings.
2. Add test coverage for KV-STD-009, KV-STD-012 and KV-REQ-007 if the proposed mapping is accepted.
3. Link runbook steps to KV-STD-013 through KV-STD-015 and have independent reviewers read the affected pattern, module and runbook.
4. Review the Virtual Network exceptions and coverage before changing its wording. Its existing pattern and module checks remain pending.
5. Run the actual project workflow with registration disabled, then compare its full transcripts and the three file hashes at each stage.

## Validation boundary

The comparison covered all 264 active IDs, requirement wording fingerprints, replacement aliases and original review dates.
The native generators, pattern and traceability checks passed with four existing pending patterns and two pending modules.
The first test run exposed stale synthetic evidence after the hub evidence changed.
Regenerating the synthetic output changed only the evidence page and effective design. The subsequent run passed all 362 Python script tests.
The 43 workflow cases use simulated replies. They do not demonstrate agent execution in the project runtime.

Local Terraform providers could not open their Unix sockets. Use the GitHub validation run on the proposed revision for those tests.
No Azure deployment, source approval or acceptance decision was made.
[Issue #194](https://github.com/marmigrace/az-aac/issues/194), [issue #191](https://github.com/marmigrace/az-aac/issues/191) and final programme assurance remain open.
