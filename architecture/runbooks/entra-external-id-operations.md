---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate customer sign-in from workforce administration

The security service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/security/externalid-standard.md) and [standard](../standards/entra-external-id.md) before changing the service.

## Irreversible actions

**A tenant or issuer change can disconnect existing customers. Preserve the customer identifier mapping and recovery method.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Security service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Customer app representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Confirm tenant location, recovery contacts, redirect addresses, issuer and API audience. Register only the approved callback.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. If sign-in succeeds but the API refuses access, compare issuer, audience, scopes and clock with the API configuration.
3. Use a synthetic customer to sign in. Submit a token intended for a different test API and expect rejection. Keep tokens out of evidence.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Restore the prior application registration settings and user flow association. Verify a returning customer maps to the same account before reopening enrolment.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm monthly active users and external identity extensions with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| EID-STD-001 | Always | Review hosted or custom routes, registered redirects and approved client flows. |
| EID-STD-002 | A custom-domain web application firewall is the chosen protection. | Test the protected and default domains and record supported blocking or an approved exception. |
| EID-STD-003 | Always | Inspect tenant type and app registration scope. |
| EID-STD-004 | Always | Review tenant boundaries, credentials, roles and release paths. |
| EID-STD-005 | Always | Test the actual authentication method and approach, including emergency access. |
| EID-STD-006 | Always | Review standing and activated roles, emergency access and denied privileged operations. |
| EID-STD-007 | Always | Test signature, issuer, expiry, audience, tenant and required scope or role. Reject ID tokens as API credentials. |
| EID-STD-008 | Always | Test allowed and denied requests across distinct customer accounts and inadequate permissions. |
| EID-STD-009 | Always | Inspect registrations and app artefacts for secrets or private keys. |
| EID-STD-010 | The client or federation uses confidential credentials. | Review access, credential type, rotation and expiry alerts. Prefer certificates where supported. |
| EID-STD-011 | Always | Test degraded dependency behaviour and timeouts without bypassing access checks. |
| EID-STD-012 | Always | Record configuration reconstruction, permitted recovery data, re-registration and account re-linking. |
| EID-STD-013 | Always | Test log availability, retention, alerts and access to customer records. |
| EID-STD-014 | Always | Test supported bot, rate and fraud controls and measure false positives. |
| EID-STD-015 | Always | Record API or SDK support for sign-in, MFA, passkeys and recovery where used. |
| EID-STD-016 | Always | Review the privacy and residency decision against the tenant creation setting. |
| EID-STD-017 | Always | Compare peak requests, SMS, tenant charges and dependency costs. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The selected country or region cannot be changed](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal).
