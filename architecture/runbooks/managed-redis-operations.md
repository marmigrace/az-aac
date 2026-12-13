---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Rebuild a private Redis cache from its source

The data service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/data/redis-managed.md) and [standard](../standards/managed-redis.md) before changing the service.

## Irreversible actions

**Cache replacement or flushing can overload the source. Limit concurrent refills and retain a bypass switch owned by the application.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Data service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Application client representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Recovery uses the source system. This deployment joins no replication group. If the design changes, reassess AMR-STD-010, AMR-STD-014 before proceeding.

Confirm client clustering support, private endpoint resolution, target data permissions and the fallback budget for a cold cache.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When writes fail, compare memory use, key cardinality and client errors. Distinguish a full cache from a failed authentication attempt.
3. Read a known record, invalidate its test key and refill it through the application. Deny a client without data access.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Throttle refills, switch reads to the authoritative store within agreed limits and rebuild hot keys gradually. Compare sample values before resuming normal traffic.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm cache capacity, replicas and source load during refill with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| AMR-STD-001 | Always | Resolve the cache name from the application network. Confirm the connection uses the approved endpoint. |
| AMR-STD-002 | Always | Inspect the access setting. Confirm that an external connection fails while a private client succeeds. |
| AMR-STD-003 | Always | Inspect data access assignments. Test access with an authorised identity and a denied identity. For fallback credentials, record GR-004 approval and expiry, GR-006 storage and rotation, and GR-002 transport controls. Test authorised access and denial after revocation. |
| AMR-STD-004 | All clients can authenticate with Entra ID. | Inspect the setting. Check client reconnection after the change disconnects active sessions. |
| AMR-STD-005 | The client authenticates with Entra ID. | Run a client across token expiry. Confirm successful commands on the renewed session. |
| AMR-STD-006 | Always | Check encrypted mode, certificate validation and rejection of an unencrypted client. |
| AMR-STD-007 | Always | Inspect the instance setting and the failover test for client reconnection. |
| AMR-STD-008 | The application reads through to a source system. | Simulate an empty cache. Confirm the source stays within its tested load limit. |
| AMR-STD-009 | Always | Check a rebuild from authoritative data or a separate export against the agreed recovery targets. |
| AMR-STD-011 | Always | Inject representative traffic. Confirm the alert reaches the operator at the agreed threshold. |
| AMR-STD-012 | Always | Trace a test configuration change to a named responder. |
| AMR-STD-013 | Always | Inspect the policy and expiry rules. Exercise both eviction and write rejection under load. |
| AMR-STD-015 | Always | Replay the application commands against a test instance with the proposed policy. |
| AMR-STD-016 | Always | Compare a peak-load sample and measured memory headroom with the proposed tier price. |
| AMR-STD-017 | Always | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Persistence alone cannot provide point-in-time recovery](https://learn.microsoft.com/en-us/azure/redis/how-to-persistence).
