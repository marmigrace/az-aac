---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# Traffic Manager priority routing operations and recovery

## Scope

The module manages DNS selection and two external endpoint registrations. Each application site accepts the client connection and owns its certificate.
Use the [pattern](../patterns/networking/edge-global.md) and [standard](../standards/edge-traffic-management.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Deleting a referenced profile can strand aliases. Cached responses can continue to direct writes to an old site. The data owner approves the write strategy before failover.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Edge operator | Runs the change and watches service health | Recovery steps and return to service |
| DNS and application owners | Check dependencies and test service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Confirm direct access is intentional. Obtain consent for automatic probes on both test names, plus a separate approval for public exposure.
Record the GR-001 reason for public access, compensating controls, approver and review or expiry date.
Limit deployment writes to the lab profile and its endpoints. Verify the site and certificate owners separately. Do not grant the lab identity DNS zone write access (EDGE-STD-001, EDGE-STD-005).
Record the old targets, probe settings and client cache behaviour (EDGE-STD-014).
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on an unexpected resource, unapproved public exposure, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Healthy monitor, client error | Application HTTPS probe and certificate expiry monitor | Check each site |
| Wrong site selected | Profile endpoint status, DNS answers and resolver cache | Diagnose selection |
| Both sites down | Independent client requests fail on both sites | Restore one site |

## Check each site

Use when a client fails despite a healthy probe.

1. Resolve both targets. Check for loops. Validate the application hostname, TLS chain, expiry and renewal alert independently at each site (EDGE-STD-007).
2. Confirm the common probe path returns 200 only when ready. Compare with a real synthetic request, including rejection of invalid credentials (EDGE-STD-008).
3. Test isolation between two synthetic users and prevent caching of personal responses. Verify prevention at each required web application firewall (EDGE-STD-011).
4. Exclude Front Door controls from this DNS-only variant. Reassess EDGE-STD-002, EDGE-STD-003, EDGE-STD-004, EDGE-STD-006, EDGE-STD-012 and EDGE-STD-013 if a proxy is added.

## Diagnose selection

Use when the wrong site receives traffic. Do not change readiness during diagnosis.

1. Compare a fresh lookup with the affected resolver, the profile status and both configured priorities.
2. Check the full alias chain, cached lifetime and application host. If a change caused the fault, follow the rollback procedure with the DNS owner.
3. Escalate unexpected destinations immediately. Rehearse failover only after normal service returns.

## Restore one site

Use when both sites are unhealthy. Do not inject another failure.

1. Ask site owners to stop unsafe writes and restore the last known good readiness path and application configuration on one site.
2. Verify a client can complete a synthetic transaction there. Monitor both fresh and cached clients. Escalate if neither site recovers within the agreed time.
3. Restore the second site only after reconciling its data. Repeat both certificate and readiness checks before resuming normal routing.

## Rehearse failover

Use an unused lab profile and two healthy, approved synthetic sites. Stop if either site is unhealthy before the test.

1. Record fresh answers and a warm resolver result. Confirm priority 1 and the 30-second profile lifetime. Correlate site requests, DNS volume and health alerts (EDGE-STD-010).
2. Ask the primary site owner to return an unhealthy readiness response. Check selection of priority 2 and time new and cached clients separately (EDGE-STD-009).
3. Keep existing sessions under observation. If both sites degrade, restore a safe site first. A DNS answer alone cannot prove availability.
4. Restore readiness, repeat lookups and compare both directions with the target. Reconcile probe, DNS, standby site and egress charges (EDGE-STD-015).

## Rollback

1. Restore the saved endpoint priorities and health settings. Confirm certificate, content and write consistency before resuming traffic.
2. Confirm no customer alias references this profile. Wait out observed caches before removing only the test registrations and profile. Leave the sites and shared DNS untouched.

## Not covered

Application owners must provide data replication and write fencing. This procedure does not move existing sessions.

## Evidence to keep

Keep resolver samples, site identity, failover timings and certificate test outcomes in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
