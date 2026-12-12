---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Flexible scale set operations and recovery

## Scope

Use the [Flexible pattern](../patterns/compute/compute-vmss-standard.md) for stateless Linux workers.
All Azure steps are untested. Terraform owns the model and desired count. Operators own batch progression, workload health and safe removal.

## Data loss and one-way choices

Treat every local disk as disposable. Changing mode requires a new group (VMSS-STD-001).
[Automatic repair defaults to replacement](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-instance-repairs).
Leave automation off. Obtain application owner approval before reducing capacity or retiring workers.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Compute operator | Checks model, patch status, quota and placement | Rollout window and capacity |
| Application owner | Drains jobs and validates results | Removal and traffic switch |
| Security and network owners | Test private paths and permissions | Identity, bootstrap and transport |

## Prerequisites

Keep the last good model, exact image, external checkpoint, safe minimum, approved maximum and rollback quota.
Check the operator can inspect each worker, change capacity, stop admission and read extension and application logs.
If any job cannot be retried safely, stop before reducing capacity.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Running worker fails jobs | Application Health extension, dependency checks, failed request IDs | Check serving capacity |
| Expansion stalls | Deployment events, regional quota, free addresses and zone availability | Check serving capacity |
| Failures after release | Model version, instance health and worker queue | Stage a change |

## Check serving capacity

1. Compare `az vmss show -g "$GROUP" -n "$SET"` with the approved Flexible model. Confirm manual upgrades and no automatic repair. Run `az monitor autoscale list -g "$GROUP"` for every monitoring group. Stop if an enabled setting targets this set.
2. Inventory actual VM instances, zones and image revisions. Compare minimum and maximum capacity with load tests, healthy worker counts, boot time, headroom, available quota and spare addresses (VMSS-STD-009).
3. Test a simulated zone loss in isolation. Withhold one zone from job intake. Confirm remaining capacity meets the target, then restore intake (VMSS-STD-007).
4. Verify private administration and denied public access on old and new workers. Test required outbound dependencies and a forbidden destination (VMSS-STD-003, VMSS-STD-004).
5. Compare effective identity grants, host encryption, disk export restrictions and Defender for Servers status on each supported worker. Record compensating monitoring for any unsupported feature. Quarantine mismatches (VMSS-STD-005, VMSS-STD-006, VMSS-STD-011).
6. Check the binary extension against `/health` on local port 8080. Expect HTTP 200 only with working dependencies. Fail a test dependency in isolation and confirm the unhealthy signal identifies the affected worker (VMSS-STD-010).

## Stage a change

1. Pause concurrent scaling and approve a saved plan for the model. Verify the new image and guest configuration, then inspect the [manual upgrade policy](https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-upgrade-policy).
2. Start one isolated replacement within the approved maximum. If quota or strict zone distribution prevents allocation, keep serving workers intact.
3. Install the application, check the probe and submit a unique test job. Stop on failed health, delay beyond target or any missing or duplicate result (VMSS-STD-012).
4. Repeat one approved batch at a time. Verify the image and external checkpoint after replacing a worker (VMSS-STD-002). Keep healthy capacity above the agreed floor.
5. Inject a failed batch in a separate exercise. Verify the rollout stops and the previous workers keep serving.

## Drain and remove

1. Pause new work on every possible removal candidate. Wait for active jobs to finish or record a durable checkpoint for safe replay.
2. Rehearse a reduction under test load. Confirm each accepted job has exactly one committed result before authorising routine scale-in (VMSS-STD-008).
3. Inspect the reviewed lower count and verify resulting placement. Inventory residual disks, interfaces and grants. Remove only approved test assets.
4. Compare capacity reversals, start time and charges. Check cost_centre, owner, environment and data_classification on the scale set, workers, interfaces and disks at creation. Allocate untaggable costs to the owner (VMSS-STD-014, VMSS-STD-015).

## Rollback

1. Stop the rollout and isolate the failing batch. Restore the previous model and image through a newly reviewed plan (VMSS-STD-013).
2. Replace affected workers in checked batches. Verify actual versions, health, queue recovery and committed results before reopening intake.
3. Reconcile Terraform state and desired capacity. Escalate missing records to the data owner. Image rollback cannot recover records.

## Not covered

The workload owner must design persistent storage recovery and configure application-level job draining. The platform owner must separately assess automated repairs and scaling.

## Evidence to keep

Retain sanitised model revisions, healthy capacity by zone, refusal tests, job counts, alert and rollback times, disk inventory, cost and owner acceptance.
