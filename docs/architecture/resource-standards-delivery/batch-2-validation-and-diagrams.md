# Batch 2: source retrieval and diagram publication

Scope: [issue 262](https://github.com/marmigrace/az-aac/issues/262), reviewed on 13 December 2026.
Prerequisite: [PR 261](https://github.com/marmigrace/az-aac/pull/261), merged by the owner during this batch.
Main base: `6c23d7c9dde8c18d3a65feaeb45b30fc2d8c4174`. Its tree matches the tested prerequisite head.
The unpublished follow-up branch was aligned with that main base. No PR was merged by this work.

## Reproduced failures and repairs

The claim checker opened HTTPS connections directly and ignored the configured proxy.
A direct request to the Microsoft health-probes page failed DNS resolution.
A standard-library request through the configured proxy returned HTTP 200 and HTML for the same page.
The proxy regression failed before the repair and passed afterward.

Retrieval now uses the standard-library opener and its configured proxy support.
A response handler exposes redirect responses to the existing manual loop.
Every destination is validated before a request, including every redirect hop.
The source allow-list, verified TLS, timeout, five-redirect limit, response closure and cache remain enforced.
The two-megabyte body limit, HTML-only rule, exact Content-Length check and UTF-8 handling remain enforced.
An HTTP error, missing redirect destination or unreadable body supplies no quotation evidence.
No proxy addresses or credentials are recorded.

The independent security reviewer read both changed Python files and ran the eleven retrieval tests successfully.
The tests exercise the real urllib handler chain with the network boundary replaced.
They cover configured proxy routing, rejected origins and redirects, closure, limits, HTTP failures, caching and default certificate verification.
The focused retrieval and claim suites passed 64 tests and 40 subtests.
A native regional traffic management quotation check returned `claims: OK` after the repair.
The combined networking and External ID check then reported twelve errors, all in External ID.
The four networking RAs had no quotation or claim-coverage errors.
Ten stored External ID quotations included Markdown table separators absent from the retrieved HTML text.
A separate verifier checked the values, row labels and columns before the existing full quotations were normalised to HTML text and given explicit applicability conditions.
Two cited token-validation pages lacked RA-owned claim records. Both now have reviewed supporting claims.
The published limits and authentication conditions remain unchanged. The matcher was not relaxed.
Quotation matching does not establish semantic completeness, source approval or deployment evidence.

## Diagram corrections and publication

The source reviewer found that the SQL figure combined backups and regional replication in one recovery target.
The figure now separates retained backups, a SQL Database secondary and a Managed Instance failover target.
The diagram does not imply that a replica is an independent backup or a backup is a serving secondary.

All three editable Mermaid sources and matching inline views now include accessible titles and descriptions.
Their standalone SVGs contain SVG text rather than HTML foreign objects.
Each exported view was rendered and visually inspected in Mermaid Live.
A separate reviewer inspected the complete rendered screenshots and compared the corrected source.
The reviewer found no clipping, unreadable labels or remaining required layout changes.
The reviewer did not independently rerender the saved SVGs or verify product facts from the images.

| View | Editable source | Published view | Source fingerprint |
| --- | --- | --- | --- |
| SQL variants and recovery boundaries | [Mermaid](../../../architecture/diagrams/azure-sql-platform-logical.mmd) | [SVG](../../../architecture/diagrams/azure-sql-platform-logical.svg) | `079b9ae674e07fd0bed569d9cda8ce1d223cfb7d59c1c0feb6b282a1fd5a1c20` |
| Database engines on VMs | [Mermaid](../../../architecture/diagrams/database-engines-on-azure-vms-platform-logical.mmd) | [SVG](../../../architecture/diagrams/database-engines-on-azure-vms-platform-logical.svg) | `9d415681319a84a7e4b6904fa943927386306eb62ec39d5f708c21e6a5d4d8f6` |
| Event Grid delivery and operators | [Mermaid](../../../architecture/diagrams/azure-event-grid-platform-trust.mmd) | [SVG](../../../architecture/diagrams/azure-event-grid-platform-trust.svg) | `0cd6399f1db6e74c8049bc48ffac39a86a9fe5556302909ace1d6fed6f941167` |

Fingerprints from the rendered browser URLs match the local editable source bytes.
The final reviewer found three Event Grid dashed paths exported as solid lines by the renderer's animation state.
All three SVGs now use static dash arrays matching their source edge types.
Geometry, labels, arrowheads and source fingerprints are unchanged.
All SVGs parse as XML and their accessible title and description references resolve.
Each SVG includes source provenance, owner role, maturity, version and review date in its metadata.
The related RAs link both editable and standalone views.
The SQL operational acceptance item stays open, with its completed diagram review distinguished from outstanding operational agreement.

## Validation and retained limits

The source inventory was compared with a separate clean checkout of the exact PR 261 head.
The initial diagram and transport edits produced no new or resolved findings.
The token evidence repair also resolves two inherited missing-claim entries. The final comparison result belongs in the PR.
Inherited evidence gaps remain. The inventory is a consistency check, not source approval.

The local full-suite result, remaining native quotation outcomes and exact GitHub head results are recorded in the PR.
No source-check dates, source approvals, requirement fingerprints, guardrails, exclusions or workflows were changed to suppress a failure.
No infrastructure or dependency declaration changed.

Product conflicts and tenant-specific evidence from Batch 1 remain open.
The External ID proxy variant stays blocked until its supported trust design and recovery conditions are established.
No Azure deployment, live configuration, risk acceptance or production readiness is claimed.

## Review and proposed cuts

The transport and diagram reviewers recommended no production cuts.
One optional test consolidation could save about eight lines by combining the missing-Location case with other response failures.
That would lose focused request, read and closure assertions unless reintroduced.
The cut was not applied.
