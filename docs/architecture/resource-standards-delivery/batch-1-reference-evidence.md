# Batch 1: reference architecture evidence

Scope: [issue 260](https://github.com/marmigrace/az-aac/issues/260), reviewed on 13 December 2026.
Base: `8c6fe1547133185bdbefcb60910800ec9b67bd7d`, after Batch 0 PR 259 was merged.
This is a product-source reconciliation and guidance correction. It records no source approval, risk acceptance or deployment acceptance.

## Corrections and remaining evidence

| Area | Review and correction | Remaining boundary |
| --- | --- | --- |
| Edge traffic | Opened 20 readable pages of 21 originally cited pages. Corrected origin connection reuse. Replaced the inaccessible, redundant reliability citation with the opened health-probes page supporting the affected claim. Added a separate RA-owned claim record. | Whole-document verification remains partial. Source approval, selected regions, capacity, origin controls and live tests remain separate. The unreadable retrieval attempt stays recorded. |
| Regional traffic | Opened all 19 original pages and four supplemental pages. Added cost and metrics citations and distinguished the WAF design from the Accelerated preview tier. Added 24 evidence rows covering 23 pages. | Product-source support was reviewed. Native quotation retrieval failed. Intended-region combinations, effective configuration and acceptance still need verification. |
| DDoS Protection | Opened all 32 cited pages. Added the email receiver verification prerequisite. Qualified the conflicting secured Virtual WAN hub guidance. Marked monitoring ingestion pricing as unchecked. Added a separate RA-owned record. | NAT and API Management scope, secured hub support, telemetry rollout, quotas, recipient delivery and actual cost remain qualified or unverified. |
| Bastion | Opened all 31 cited pages. Added native Entra RDP client and directory prerequisites. Bounded the Well-Architected catalogue claim and qualified private-only zone assumptions. Added a separate RA-owned record. | Private-only networking and zones, source conflicts, recording and SAS behaviour still require the recorded checks. |
| External ID | Compared custom-domain guidance, Front Door append semantics, reserved-header actions and support routing. Removed advice to overwrite XFF using ordinary rules. Added primary evidence rows and explicit forged, duplicate and chained header tests. | Keep the optional proxy variant and IP-based Conditional Access reliance blocked pending a supported trust design. Default-domain blocking needs a support-confirmed recovery process and tested escalation. A contact route does not establish reversibility. |
| Event Grid diagram | Separated Basic push from namespace queue pull, distinguished endpoint from identity and kept replay permissions separate. Updated editable source and inline copy together. | Export and visual inspection were not completed. The example does not exclude namespace push support. |
| SQL and database-on-VM diagrams | Existing editable sources retained. The SQL view was rendered in Mermaid Live and inspected for placement and flow direction. | No SVG export was recovered. Database-on-VM render and visual inspection remain open. No diagram completion or service acceptance is recorded. |

## Validation and recovery

The first offline source inventory ran against the clean Batch 0 tree on 13 December 2026.
It found 103 new missing associations, 13 unregistered citation occurrences and one obsolete association after the four claim records were introduced.
It found no new missing-claim finding.
The register update adds candidate associations for the reviewed RA records and removes obsolete associations only for the changed documents.
The recovered final update adds 139 associations to existing entries, removes one obsolete association and adds seven candidate pages with 13 associations.
Connector-side comparison found no missing association for any literal citation in the changed documents and claim records.
Existing source approvals remain unchanged.

The baseline inventory contained 282 uniquely mapped claim files, 150 unmatched documents and 32 unregistered pages.
These are inventory results, not a claim that all inherited evidence gaps were closed.
The final Python inventory could not be rerun after the execution environment disconnected.
Connector-side checks compare literal citations and register associations, but do not replace the Python command.

The full `python3 scripts/check.py` command was invoked through the repository's existing pinned virtual environment.
The environment disconnected before its result was collected. No successful local full-suite result is claimed.
The unchanged GitHub checks must validate the published head, with their actual results recorded in the PR.

The native quotation checker could not retrieve the regional and DDoS pages from the shell, despite successful primary-page opens through the web tool.
Quotation matching, semantic support, source approval and deployment evidence remain distinct.
Re-run quotation checks when retrieval is available. Do not convert retrieval errors into passes.

Local Mermaid CLI 12.2.0 could not launch Chrome or Edge in the sandbox.
Mermaid Live rendered the SQL view, but SVG export failed before the browser connection was lost.
No SVG links were added without a corresponding recovered file.
The three diagram review items remain open to the extent described above.

Reviewed content was recovered from primary evidence and the exact recorded replacements through the GitHub connection.
Four recovered claim files were preserved as Git tree objects before assembling the batch.
The unavailable local working directory and logs are not relied on as final validation evidence.

## Review and proposed cuts

The evidence specialists reviewed each networking source set independently of the architecture author.
The security reviewer supplied the External ID corrections without changing acceptance records.
A separate final reviewer inspected the recovered commit, spot-checked the new External ID claims and regional tier guidance against primary sources, and found no confirmed material defect.
The reviewer judged it suitable for a draft PR with validation and diagram work held as stated above.
GitHub validation results belong in the PR record.

1. A later cleanup could replace the Bastion record's long per-source disposition list with concise conditions on each claim. This would reduce repetition, but moving it now could lose review context.
2. A later diagram pass could replace duplicated inline Mermaid with a rendered view and source link. This would reduce synchronisation work, but needs a reliable renderer and accessibility review.

Neither optional cut was applied. No validator, exclusion, workflow, infrastructure or dependency declaration was changed.
