---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Recover a stalled queue without losing messages

The integration service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/integration/servicebus-standard.md) and [standard](../standards/service-bus.md) before changing the service.

## Irreversible actions

**Purging a queue or completing a failed message can destroy the only copy. Preserve message identifiers and isolate the failing consumer.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Integration service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Sender representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm private resolution, listener health, expiry policy and the consumer's transaction journal before replaying any message.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. When backlog grows, compare incoming and completed messages, dead-letter reasons, lock loss, throttling and downstream timeouts.
3. Send a synthetic message, confirm a receiver can settle it once and verify a sender cannot receive it. Test the alert route for a dead letter.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Fix the consumer or destination first. Replay a bounded sample with the original business key. Complete the dead letter only after confirming the downstream effect.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm messaging units, peak backlog and diagnostic retention with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| SB-STD-001 | Always | Confirm Premium capacity before requesting a private endpoint. |
| SB-STD-002 | Always | Read back public network access. Require it off. |
| SB-STD-003 | Always | Resolve the service name privately and correlate the endpoint with the namespace. |
| SB-STD-004 | Always | Reject a local credential and authenticate with an approved identity. |
| SB-STD-005 | Always | Prove sender and receiver separation at the smallest scope. Reject Data Owner for applications. |
| SB-STD-006 | Always | Check the minimum version and reject a client below TLS 1.2. |
| SB-STD-007 | Always | Verify zone support in the selected region and document the failure exercise. |
| SB-STD-008 | Always | Locate OperationalLogs at the approved destination. |
| SB-STD-009 | Always | Verify the action group receives test notifications for active and dead-letter messages, size, server errors and throttling. |
| SB-STD-010 | Always | Compare the CanNotDelete lock scope with the production namespace ID. Stop if either is unknown or they differ. A null lock or an exception reference cannot prove protection. |
| SB-STD-011 | Always | Read the four mandatory tag values on the namespace. |
| SB-STD-012 | Always | Inspect each queue, topic and subscription for idle deletion. Reject an active idle expiry. |
| SB-STD-013 | Always | Network owner: `trustedServiceAccessEnabled` is `false`, or an approved bypass is recorded. |
| SB-STD-014 | Always | Network owner: a client resolves the namespace to a private IP through `privatelink.servicebus.windows.net`. |
| SB-STD-015 | An approved exception keeps local authentication on | Security owner: each shared access policy sits on one queue or topic and grants only Send or Listen. |
| SB-STD-016 | Always | Identity owner: no data role is assigned at resource group, subscription or management group scope. |
| SB-STD-017 | Always | Identity owner: each application role sits on the queue, topic or subscription it uses, where possible. |
| SB-STD-018 | Always | Operations owner: the diagnostic setting includes `RuntimeAuditLogs`. |
| SB-STD-019 | Always | Operations owner: alerts on `NamespaceCpuUsage` and `NamespaceMemoryUsage` use your thresholds. |
| SB-STD-020 | Geo-Replication is on | Operations owner: an alert on `ReplicationLagDuration` uses a static threshold, Greater than and Minimum, split by `EntityName`. |
| SB-STD-021 | Always | Operations owner: every alert rule names an action group. |
| SB-STD-022 | Always | Platform owner: the private endpoint holds the four tag keys with values. |
| SB-STD-023 | An approved GR-001 exception opens a public path | Network owner: the network rule set default action is `Deny`. |
| SB-STD-024 | An approved GR-001 exception opens a public path | Network owner: the rule set holds at least one IP or virtual network rule. |
| SB-STD-025 | An obligation requires customer control of the key | Security owner: the key source is Key Vault, the tier is Premium and the key ID pins no version. |
| SB-STD-026 | The namespace uses a customer-managed key | Security owner: the vault has soft delete and purge protection on. |
| SB-STD-027 | Message data must survive a region failure | Platform owner: a secondary region is configured, with a replication mode that fits your recovery point. |
| SB-STD-028 | A regional recovery requirement | Service owner: a runbook names who promotes, the evidence needed and when forced promotion is acceptable. It covers reconnection, dependencies and restoring a secondary. |
| SB-STD-029 | A regional recovery requirement | Operations owner: a dated promotion rehearsal inside your interval records the time and result. |
| SB-STD-030 | Always | Operations owner: a Service Health alert covers Service Bus in the namespace region. |
| SB-STD-031 | Always | Operations owner: the diagnostic setting includes `DiagnosticErrorLogs`. |
| SB-STD-032 | The organisation runs a SIEM | Security owner: the log workspace feeds it, with a rule for authentication and authorisation failures. |
| SB-STD-033 | An approved SB-STD-012 exception allows auto-delete | Operations owner: a log alert on AutoDelete operations notifies an owner. |
| SB-STD-034 | Always | Service owner: each dead-letter queue has a named owner and removal period. |
| SB-STD-035 | A lost expired message has a business cost | Service owner: dead-lettering on message expiration is on for that queue or subscription. |
| SB-STD-036 | Always | Service owner: each entity has a named owner and recorded use. Remove unused ones. |
| SB-STD-037 | Always | Service owner: the namespace, entities, filters and access are defined in code in a repository. |
| SB-STD-038 | Always | Platform owner: built-in definitions for customer-managed keys, Entra ID authentication, private endpoints and resource logs are assigned. |
| SB-STD-039 | Always | Cost owner: a budget with alerts at 50, 75 and 90 per cent covers the namespace. |
| SB-STD-040 | An approved exception keeps local authentication on | Security owner: each primary and secondary key was rotated within your interval. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[Private endpoints need the Premium tier](https://learn.microsoft.com/en-us/azure/service-bus-messaging/secure-service-bus).
