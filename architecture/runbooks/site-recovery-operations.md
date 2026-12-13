---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Zone-to-zone Site Recovery exercise and return

## Scope

This is a draft for the [single-region decision](../patterns/management/management-siterecovery-standard.md). **All Azure actions are blocked and untested.**
The [Terraform example](../../infra/terraform/examples/site-recovery/) configures replication against existing dependencies.
Use this runbook only for a future authorised exercise after topology, provider path and targets are approved.
A test failover does not authorise production failover, commit or failback.

## Data loss and one-way choices

Replication may copy damaged data. A [failover commit](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-failover-failback) removes the ability to choose another point.
Reprotection may discard divergent writes. Preserve them before changing direction.
The recovery authority must approve each irreversible step after the data owner confirms the loss estimate.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Recovery operator | Checks health and runs authorised jobs | No independent cutover authority |
| Network and security owners | Verify isolation, traffic, access and host encryption | Test boundary and release of connectivity |
| Application and data owners | Check dependencies, records and transactions | Data and service acceptance |
| Recovery authority | Reviews impact, return options and evidence | Exercise, failover, commit, reprotection and return separately |

## Prerequisites

1. Confirm the signed zone-only decision, supported region, distinct zones and resource groups, one source address and compatible disks (ASR-STD-005).
2. Inspect the kernel, Mobility service version, approved updates, change rate and disk limits. Stop if the configuration changed since assessment (ASR-STD-014).
3. Check source, test and target networks, private name resolution and traffic routing. Verify target quota, supported size and capacity reservation or accepted risk (ASR-STD-001, ASR-STD-006).
4. Verify separate delegated privileges for configuration, test creation, cleanup, failover, commit and return. Confirm ordinary operators cannot authorise production changes (ASR-STD-003).
5. Prove recovery of a known record using an independent supported method. Reject concurrent disk-level or VM-level backup on the zonal replication source (ASR-STD-011).

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Replica stale | Vault replicated item health, point age and jobs | Check replication readiness |
| Unexpected target | Activity log and network mappings | Stop and isolate |
| VM starts but service fails | Guest health, application logs and test transaction | Test failover |

## Check replication readiness

1. Verify the supported zone-redundant source cache, path permissions, encryption and key access. Resolve firewall conflicts before use (ASR-STD-004, ASR-STD-007).
2. Inspect initial synchronisation, current replication health, latest consistent point and measured lag against the approved data-loss limit (ASR-STD-008).
3. Exercise degraded-health and late-point notification paths. Confirm the responder receives and clears each incident (ASR-STD-012).
4. Trace one authorised test change through the audit record and escalation route. Compare replication, recovery plan and network changes with authorised activity. Stop on unexplained differences and refer them to security (ASR-STD-013).

## Test failover

1. Record the selected recovery point, consistency and start time. Confirm the separate non-production network blocks production access (ASR-STD-002).
2. Run only the approved [test failover](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-dr-drill). Verify the target zone, test address and isolated dependencies. Leave production routing unchanged.
3. In isolation, re-enable host encryption through the approved procedure. Verify encryption, boot security and identity before releasing the guest. Stop if exposure cannot be controlled.
4. Start dependencies in the agreed order. Compare the restored record, application response and client transaction with expected results (ASR-STD-009).
5. Record elapsed time to accepted service and data age. Mark the exercise failed on any mismatch, denied-path violation or missed target. Always move to cleanup.

## Clean up the exercise

1. Preserve sanitised results, then run **Cleanup test failover** for the tested item. Verify job completion even on a failed exercise.
2. Confirm the test VM, disks and interfaces have gone. Check source health, original replication direction, point freshness and unchanged production routes.
3. Reconcile remaining replicas, cache, storage, capacity reservations and drill charges (ASR-STD-016). Escalate any orphaned test assets without deleting shared infrastructure.

## Fail over and commit

1. Obtain explicit production authority for the chosen point, loss estimate, target and return path. Fence the source and verify it cannot accept writes (ASR-STD-015).
2. Initiate the approved failover. Check target controls, host encryption, boot, dependencies and data before redirecting traffic. Stop on divergence.
3. Validate the service from a client and obtain renewed authority before commit. If the point is wrong, keep writes fenced and review alternatives first.

## Reprotect and fail back

1. Preserve divergent records. Verify reverse network mappings, original resource health and capacity. Stop if the original disks are unavailable or corrupt.
2. Obtain approval to reprotect towards the original zone. Confirm initial sync, current points and healthy reverse replication before scheduling return (ASR-STD-010).
3. Fence the active writer under separate authority. Fail back and verify host encryption and data. Repeat the client transaction and obtain consumer acceptance before routing traffic to the recovered copy.
4. Obtain separate commit approval. Reprotect in the original direction after checking which temporary assets may be deleted. Confirm sustained health and current points.

## Stop and isolate

Hold traffic and isolate unexpected writers. Preserve logs and copies. Escalate routing differences to the network owner and data divergence to the recovery authority.

## Rollback

Before commit, investigate a different point under authority. After commit, the discarded points cannot be recovered through Site Recovery.
Use an approved independent restore if consistency fails. Returning traffic alone risks a second writer.

## Not covered

The recovery owner must separately design regional loss recovery, deployment automation, application-specific dependencies and any emergency recovery from damaged source disks.

## Evidence to keep

Keep sanitised approvals, direction, point age, alert results, denied paths, encryption readback, transaction result, elapsed time, cleanup inventory and residual costs.
