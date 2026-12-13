---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Container Instances operations and recovery

## Scope

This draft covers the [private Linux job](../patterns/containers/containers-containerinstances-standard.md). Every Azure step is untested.
Stop until the provider support conflict and the registry exception have written resolutions.
Terraform owns one group. The application owns its result and retry logic.

## Data loss and one-way choices

Restarting the group discards local progress and may repeat a write.
The workload owner must confirm the external checkpoint and duplicate protection before retry, replacement or cleanup.
A single group accepts zone downtime (ACI-STD-009).

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Container operator | Inspects events, restarts and replaces test groups | Execution window and cleanup |
| Registry and security owners | Verify access, digest and time-limited exception | Release and registry path |
| Application owner | Supplies the test job and checks external results | Replay and final outcome |

## Prerequisites

Use a synthetic job that pauses after recording a checkpoint. Give every attempt the same work key in the external queue.
Prepare a harmless failure case and a result store that rejects duplicate keys.
Verify the approved registry, identity, private endpoint, event collection and expected finish time before starting.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| No start | Group events and registry audit | Check the pull |
| Exit without a result | Exit code, job logs and pending work key | Restart and replay |
| Too many attempts or overdue job | Attempt count, external result and runtime | Stop and reconcile |

## Check the pull

1. Match the approved Linux x64 image, target region and scan decision to the exact digest (ACI-STD-012, ACI-STD-013, ACI-STD-014).
2. Check exclusive subnet delegation and the NAT gateway. Compare the source address observed at an approved test destination with the expected outbound address. Inspect the deny rule for all callers on private TCP port 443 (ACI-STD-002, ACI-STD-003, ACI-STD-004).
3. Inspect private zone links for registry and data names. Check trusted services approval, expiry and pull permission. Stop on missing evidence (ACI-STD-006).
4. Use the fresh group started in the pattern. Confirm registry and data names resolve privately from the group. Verify both private and external callers cannot connect. Correlate `az container show -g "$GROUP" -n "$JOB"` events with registry logs for the expected identity and digest.
5. Verify a permitted operation and an unrelated denied read. Check negotiated encryption and certificate validation on outbound connections. Verify that the client rejects untrusted peers (ACI-STD-005, ACI-STD-007).
6. Escalate failed pulls with sanitised events. Never open the registry, widen access or substitute a password to finish the test.

## Restart and replay

1. Wait for the checkpoint while the group is running. Record the external work key, start time and current attempt number.
2. Perform an authorised [manual restart](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-stop-start) with `az container restart -g "$GROUP" -n "$JOB"`. Verify a new attempt resumes the checkpoint (ACI-STD-001).
3. Run separate success and nonzero exit cases. Check the successful task stops and each work key has at most one committed result despite retries (ACI-STD-008).
4. Recreate a fresh group using the prior definition and digest. Confirm a new pull, resumed progress and exactly one expected final result (ACI-STD-010).
5. Trigger a controlled failure. Confirm exit status, missed completion or missing start reaches the operator with the correct work key (ACI-STD-011).

## Stop and reconcile

1. Pause submissions on duplicate results or a missed deadline. Notify the owner of an overdue group and identify the work key. Inspect peak processor use, memory and execution time against the request and schedule (ACI-STD-015, ACI-STD-017).
2. Check cost_centre, owner, environment and data_classification at creation. Reconcile group and external network charges (ACI-STD-016).
3. Preserve the last committed result. Remove only approved test groups, then verify the registry, identity, network and retained checkpoints remain intact.
4. Ask the access owner to retire temporary grants and confirm the exception has closed or has an accountable expiry date.

## Rollback

Restore the previous digest and group definition through a reviewed plan. Replay only incomplete work.
If duplicate writes occurred, stop and ask the data owner to reconcile them before reopening the queue.

## Not covered

The application owner must design compensation for irreversible external actions. The registry owner must supply a compatible private registry variant.

## Evidence to keep

Record digest, masked work key, pull event, restart times, attempt and result counts, refusals, peaks, alerts and residual charges. Exclude raw logs and tokens.
