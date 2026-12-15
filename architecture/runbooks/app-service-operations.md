---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Serve a private Python web application

The compute service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/compute/appservice-standard.md) and [standard](../standards/app-service.md) before changing the service.

## Irreversible actions

**A rollout can remove access to the deployment endpoint. Keep the previous package and a separate deployment route available.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Compute service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Private browser representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

The plan is dedicated to this app. If the design changes, reassess APP-STD-010 before proceeding.

Confirm inbound endpoint ownership, deployment endpoint resolution, delegated outbound subnet capacity and the signed application package. Exclude local durable state.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a failed deployment test the deployment hostname separately from the application hostname. Correlate startup logs, health probes and outbound dependencies.
3. From a private client request a versioned health page and a backend read. Confirm the same request from a public client fails.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Redeploy the previous signed package and configuration, then compare the version, backend access and request error rate before restoring traffic.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm plan instances, spare capacity and diagnostic volume with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| APP-STD-001 | The web app writes data it must keep. | Restart a test container and confirm files needed for recovery survive. |
| APP-STD-002 | The app supports private endpoints. | Resolve the application and deployment hostnames from the approved networks and confirm they use that slot's private address. |
| APP-STD-003 | The origin offers a public access switch. | Confirm public access is disabled on the app and each slot, then verify external requests fail. |
| APP-STD-004 | Always | From the running app, confirm each required dependency resolves and connects through the agreed route. |
| APP-STD-005 | Always | Check both publishing credentials switches are off and the release identity can still deploy. |
| APP-STD-006 | The destination supports managed identity. | Inspect the identity and test access to its assigned resource and denial elsewhere. |
| APP-STD-007 | Always | Check each endpoint rejects protocols below the approved minimum. |
| APP-STD-008 | Always | Verify the HTTPS Only setting is on and plain requests cannot serve application content. |
| APP-STD-009 | The service must survive a zone outage and the plan supports zones. | Check regional and plan eligibility, the enabled setting and surviving worker capacity under load. |
| APP-STD-011 | Always | Verify the rebuilt app can serve a test request with restored configuration and independently recovered data. |
| APP-STD-012 | Always | Trace an induced dependency failure through application logs to the responder within [adopter input, alert window]. |
| APP-STD-013 | The selected hosting plan supports this protection. | Confirm the plan covers the app and a sample alert reaches the security responder. |
| APP-STD-014 | The app uses a platform runtime. | Match the deployed runtime to the support schedule and check the owner has a dated upgrade plan. |
| APP-STD-015 | Always | Redeploy the previous build in a test environment and confirm the expected version responds. |
| APP-STD-016 | The resource supports tags. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| APP-STD-017 | Always | Compare allocated workers, peak demand and resilience headroom with the last capacity decision. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[The service guide recommends threat protection for App Service](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/app-service-web-apps).
