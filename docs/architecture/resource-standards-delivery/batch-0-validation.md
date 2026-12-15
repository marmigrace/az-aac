# Batch 0: restore post-merge validation

Scope: [issue 258](https://github.com/marmigrace/az-aac/issues/258), reviewed on 13 December 2026.
Base: `998dbaedab918406711bc9db0acc94a749f90dad`, after PRs 254, 256 and 257.
This is a scoped requirement comparison and offline repair. No source, risk or deployment approval is recorded.

## Failures reproduced

The clean base returned eight pattern wording errors, eight traceability wording errors and one failing secure-settings test.
The Key Vault example requested `CanNotDelete`. The reusable module defaulted to `null` for controlled removal.
The test incorrectly required both defaults to match.

Before the repair, the new mutation suite returned three failures and six passes.
It exposed the rejected secure example and two unsafe changes the old equality check accepted.

## Review dispositions

The architecture author read all six documents and compared their changed requirements.
A separate read-only security reviewer checked those corrections and the three module mappings below.
The reviewer raised a diagnostic-onboarding ordering concern. The author corrected it and the reviewer rechecked the result.
All 16 stale comparisons have a scoped disposition. The normal comparison commands recorded only those 16 changed fingerprints across eight paths.

| Artefact | Requirement | Correction or reviewed mapping | Evidence still needed |
| --- | --- | --- | --- |
| Hub-spoke pattern | HUB-STD-004 | Apply eligible-subnet scope, reserved-subnet exclusions and ordered effective-rule checks. | Allowed and denied client paths. |
| External ID pattern | EID-STD-002 | Test protected and default domains. Retain the proxy hold and require scoped owner, safeguards and expiry for unsupported blocking. | Supported proxy behaviour and dated bypass tests. |
| Central monitoring pattern | AZMON-STD-001 | Require approved trusted bypass for restricted Storage/Event Hubs destinations and a fresh event at the destination. | Separately implemented route and actual delivery. |
| Private Log Analytics pattern | LAW-STD-010 | Select Audit and correlate a uniquely marked user query with its destination record. | Query-audit delivery. |
| Private Log Analytics pattern | LAW-STD-017 | Separate approved workspace retention and pricing from table overrides. | Approved values and live readback. |
| Private Log Analytics pattern | LAW-STD-020 | Replace fixed table-deletion timings with table-specific approval, recovery and copy checks. | Current table-specific consequences and verified copies. |
| Private Log Analytics pattern | LAW-STD-022 | Use a supported parent budget scope with verified workspace filtering, charge reconciliation and recipient receipt. | Effective billing scope and notification. |
| Private Log Analytics pattern | LAW-STD-028 | Separate scope modes from Log Analytics ingestion settings and sender egress. | Independent private successes and public-path denials. |
| Key Vault module | KV-STD-009 | Integer input range 7 to 90, default 90 and AVM forwarding match the scoped requirement. Existing planned-vault tests assert 90 and 7. | Actual Azure retention and approved creation value. |
| Log Analytics module | LAW-STD-010 | Existing planned-setting test checks Audit and the selected destination. The optional configuration does not prove delivery. | A uniquely marked live query at that destination. |
| Log Analytics module | LAW-STD-017 | Existing planned-workspace test checks retentionInDays. Range validation does not establish the approved pricing or table configuration. | Approved value, pricing and live/table checks. |
| Azure Monitor runbook | AZMON-STD-001 | Separate approval and bypass prerequisites from event proof after the route is configured. | Destination event delivery. |
| Log Analytics runbook | LAW-STD-010 | Distinguish query audit from Activity Log evidence for deletion and configuration changes. | Each intended log path. |
| Log Analytics runbook | LAW-STD-017 | Check approved workspace retention and table-specific plans and values separately. | Actual settings for the intended deployment. |
| Log Analytics runbook | LAW-STD-020 | Match approval and verified copies to each table. Empty query results cannot establish deletion. | Service response and table-specific resulting state. |
| Log Analytics runbook | LAW-STD-022 | Verify parent scope, workspace filter, shared-charge treatment and notification receipt. | Cost attribution and delivery. |

The module mappings required no runtime changes. The document corrections grant no new service variant or policy exception.
Bounded Microsoft source reading supported the changed conditions. No full source refresh or authoring-workflow COMPLETE result is claimed.

## Key Vault regression contract

The module-input comparison still checks every forwarded argument and every existing optional input type, default and nullability field.
One explicit reviewed pair requires module lock default `null` and example default `{ kind = "CanNotDelete" }`.
Removing the module default, changing the example to null or ReadOnly, or bypassing the lock input fails the regression tests.
Unrelated retention, type and nullability changes also fail.
The example retains explicit null as an input for separately authorised removal. Its mock plan does not approve that operation or prove lock scope in Azure.
The module's existing ReadOnly rejection test remains in place.

## Validation

| Check | Local result and limit |
| --- | --- |
| Secure-settings, default-mutation and comparison suites | 49 tests passed. |
| Medium reconciliation plus secure-settings and mutation suites | 22 tests and 62 reconciliation subtests passed. Counts overlap the preceding suite. |
| Pattern and traceability commands | Both passed after independent comparison. |
| OPA policies | 268 of 268 passed. |
| Terraform formatting | Passed with Terraform 1.17.3. |
| Links, plain writing and document validation | Passed. |
| Markdown lint | Seven files, zero issues. |
| Source inventory against the clean base, dated 13 December 2026 | No new or resolved findings. Existing findings remain. |
| Native Key Vault validation | Provider startup failed because this workspace denies Unix sockets. No native test pass is claimed. |

Terraform 1.17.3 and OPA 1.23.0 matched their publishers' SHA-256 checksums.
The repository's existing Python pins were installed. No dependency declarations or provider locks were changed.
The full repository command was also invoked with both tools available. Its final outcome and the GitHub validation results belong in the PR record.

The provider trace reported `listen unix /tmp/plugin...: socket: operation not permitted` for AzAPI, AzureRM, Random and Time.
Initialisation downloaded the existing providers, but validation could not obtain their schemas. The remaining native suites were not established locally.
The draft PR must retain the existing native checks. Review their actual GitHub result before relying on the repair.

Only a wording comparison was accepted. This does not claim a full pattern-authoring workflow or an Azure test passed.

## Remaining boundaries

- [RS-01](https://github.com/marmigrace/az-aac/issues/194) and [RS-02 to RS-04](https://github.com/marmigrace/az-aac/issues/191) retain their wider acceptance scope.
- Source approvals, whole-document semantic verification and live Azure results remain separate.
- Historical Azure proof and the synthetic release's missing evidence are preserved. A passing repository check does not certify a deployment.
- No validators, pending exclusions, source dates or workflow files were changed to suppress failures.
- Independent reviewers proposed no optional cuts within the corrected scope. Broader cleanup is outside this batch.
