---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# Private search service operations and recovery

## Scope

The module creates the dedicated service. Application owners manage indexes, writer permissions, source records and the query contract.
Use the [pattern](../patterns/ai/search-standard.md) and [standard](../standards/ai-search.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Deleting the service or an index can remove the only searchable copy. Keep versioned schemas and authoritative data outside Search. The data owner approves retirement.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Search operator | Runs the change and watches service health | Recovery steps and return to service |
| Data and application owners | Check dependencies and test service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Confirm the approved direct indexing and query API version. Exclude preview and knowledge features without approval (SEA-STD-011).
Inspect transport and encryption requirements, source classification, private access and key custody (SEA-STD-006).
Use only push ingestion. Stop if an indexer appears until its source identity, egress and denied destinations are checked (SEA-STD-002).
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on an unexpected resource, public route, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Missing or stale result | Per-document upload status and expected result counts | Rebuild an index |
| Unexpected data visible | Application access audit and denied-query test | Check access |
| Slow or throttled requests | Search latency, throttled queries and storage | Check capacity |

## Check access

Suspend affected access immediately on suspected disclosure. Preserve the audit trail and escalate to security operations.
Use these checks in isolation after containment or before publishing any index.

1. Verify public access, bypass and key authentication are off. Check private resolution and test denial over the public path. Confirm a key-only request fails on the private path (SEA-STD-001, SEA-STD-004).
2. Use separate Entra identities for schema management, writing and querying. Verify the reader cannot upload and an unassigned identity cannot query (SEA-STD-003).
3. Use a trusted application to restrict documents by entitlement. Verify that changing or omitting a caller filter cannot expose another group. Prevent direct end-user index access (SEA-STD-005).
4. Suspend affected access on any leak. Check privileged changes and unusual query volume with security operations (SEA-STD-010).

## Rebuild an index

Use for a schema release or a recovery rehearsal (SEA-STD-008, SEA-STD-012).

1. Create an isolated index with key `id`, searchable `text` and filterable `group`. Load three synthetic records. Give A two records and B one.
2. Include the unique term `orchid` in one A record and the B record. Verify three successful item results. Reject any partial upload.
3. Query `orchid` as A and B through the application. Each must see only its own matching key. An unauthorised user must see neither.
4. Rebuild under a second name from the same source. Compare key sets, counts, expected ranking and denials. Measure elapsed time and data loss. Keep the original available.

## Check capacity

Use when ingestion slows or queries are throttled.

1. Compare measured request and indexing load against the agreed objectives. Verify replica and partition counts, regional capacity and the cost of their product (SEA-STD-007, SEA-STD-013).
2. Reduce test ingestion before changing capacity. Trigger a controlled invalid item and verify indexing alerts. Simulate query errors, latency and sustained throttling separately. Confirm the operator receives each alert (SEA-STD-009).

## Rollback

1. Direct the isolated client back to its previous index configuration. Recheck all three identities. Preserve any writes since the rebuild and reconcile the source before retrying.
2. Delete only disposable indexes after approval. Confirm zero other consumers. Ask the network owner to retire dedicated test endpoints and their records before removing the service. Preserve source records and shared networking.

## Not covered

The application team owns entitlement enforcement. The data team must design source replay, indexers and regional recovery for its own workload.

## Evidence to keep

Keep schema digest, synthetic key sets, denial results, load measurements and timed rebuild comparison in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
