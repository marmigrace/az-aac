---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# Foundry account and project operations and recovery

## Scope

The module creates an account and project. An explicit model object adds one deployment. The platform team controls grants, private endpoints and safety settings.
Use the [pattern](../patterns/ai/foundry-standard.md) and [standard](../standards/microsoft-foundry.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Deleting the account, project or deployment can lose configuration and break callers. Do not rely on soft deletion. Save an external definition and confirm purge is disabled.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| AI platform operator | Runs the change and watches service health | Recovery steps and return to service |
| Model and data owners | Check dependencies and test service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Check approved data geography, retention, encryption, private endpoint records and access scopes (FND-STD-005).
Confirm instant access is blocked. Check Auto separately and verify no inherited inference rights. A null model alone does not prevent all model use.
Reject agent, tool or unreviewed outbound dependencies. A future agent design needs a destination allow-list and denial tests (FND-STD-002).
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on an unexpected resource, public route, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Connection refused | Resolver, endpoint approval or authorisation failure | Check isolation |
| Throttling or model failure | Deployment state, provider response code and latency | Control inference |
| Unexpected content or use | Safety counters and usage by consumer | Control inference |

## Check isolation

Use after creation, a failed request or an access change.

1. Confirm AIServices, S0, project management enabled and default deny. Verify that public access, bypass and local authentication are disabled. Check each required endpoint from an approved and a disallowed network (FND-STD-001).
2. Check both system identities. Inspect inherited grants. Allow project access to the intended identity and refuse a second identity outside its project (FND-STD-003, FND-STD-004).
3. Verify that no explicit deployment exists in the default configuration. In a model-free test, stop before inference. Confirm the service owner can retrieve the versioned definitions (FND-STD-007).

## Control inference

Suspend the affected caller immediately on suspected disclosure or unsafe output. Escalate to security operations before investigation.
Use only an isolated, separately authorised and funded model after containment.

1. Compare the exact name, version, region, Standard capacity, retirement date, migration date and policy with the signed change record (FND-STD-010, FND-STD-011).
2. Confirm the quota owner and target throughput. Run bounded synthetic requests, then simulate a throttle in the client. Verify backoff, deadline and no unapproved fallback (FND-STD-006).
3. Exercise approved safety and access-denial fixtures. Stop on an unsafe result, tool access or unexpected processing location. Suspend the affected caller through its owner (FND-STD-009).
4. Verify latency, token counts, rejected requests and safety events without retaining payloads. For each consumer, compare use against quota and budget. Confirm alerts reach the named responder (FND-STD-008, FND-STD-012).

## Rollback

1. Stop new requests. Return to the previously tested deployment only if still supported and approved. Otherwise keep access blocked until a replacement passes the same evaluation.
2. Rehearse reconstruction from saved definitions in isolation. Compare grants, safety, telemetry and the test responses before resuming.
3. Remove the optional deployment. Ask the network owner to retire only dedicated test endpoints and their records before removing the project and account. Check retained resources and name reservation. Never purge automatically.

## Not covered

Model availability and deployment quota are tenant-specific. The AI owner must assess agents, tools and stateful operations separately.

## Evidence to keep

Keep deployment inventory, denial decisions, version comparisons, safety counts and recovery time in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
