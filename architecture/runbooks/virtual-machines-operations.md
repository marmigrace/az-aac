---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# Ubuntu virtual machine operations and recovery

## Scope

Use this draft for the [single zonal virtual machine](../patterns/compute/compute-vm-standard.md).
All Azure procedures are untested. Terraform manages the guest host, while the workload team installs the application and protects external records.

## Data loss and one-way choices

Treat replacement as loss of local changes. Check [delete options](https://learn.microsoft.com/en-us/azure/virtual-machines/delete) with the data owner first.
Stop if a disk requires retention, a legacy encrypted disk appears or the guest writes business records locally.
These conditions fall outside VM-STD-001, VM-STD-002 and VM-STD-010 handling in this profile.
One-zone downtime must be acceptable under VM-STD-008.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Compute operator | Inspects boot, rebuilds and patches | Image and change window |
| Security and network owners | Review key custody, routes and effective rights | Named private access and time-limited bootstrap |
| Workload and data owners | Validate application behaviour and records | Recovery target, cutover and disposal |

## Prerequisites

Keep the last approved image, configuration, separate test interface, public key fingerprint, patch deadline, dependency list and expected synthetic result in protected records.
Match the selected image and size to the approved catalogue and verify support dates (VM-STD-014).
Check that the operator can read boot diagnostics, guest heartbeat, activity and authentication logs before a change.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Host runs but cannot serve | Missing guest heartbeat in monitoring or failed client request | Check guest health |
| Unexpected access | Guest authentication log or identity audit | Verify access |
| Bad update or lost VM | Boot diagnostics or failed workload test | Recover in isolation |

## Check guest health

1. Read `az vm get-instance-view -g "$GROUP" -n "$VM"` privately. Compare power, provisioning and agent state with the last healthy boot.
2. Compare the last heartbeat with the monitoring pipeline and other hosts. If several disappear together, escalate the collector before changing guests.
3. Interrupt telemetry only on an authorised test guest. Confirm the responder receives the VM name and last healthy time. Restore collection and confirm clearance (VM-STD-011).
4. Verify Defender for Servers status and latest protection on supported guests. Escalate missing coverage to security (VM-STD-012).
5. Compare pending patches, applied updates, deferrals and reboot results with the deadline. Schedule repair or rollback before any breach (VM-STD-013).

## Verify access

1. Run `az network nic show --ids "$NIC_ID" --query 'ipConfigurations[].{nat:loadBalancerInboundNatRules,pools:loadBalancerBackendAddressPools}'` before deployment. Inspect frontend mappings, public listeners, effective rules and routes. Verify authorised private SSH succeeds and public access fails (VM-STD-004).
2. Test package updates and a denied outbound destination. Stop on any unexpected path (VM-STD-005).
3. Compare privileged users and key fingerprints with named roles. Confirm a normal user cannot elevate. Remove bootstrap access after handing over administration (VM-STD-006).
4. Use the supplied identity for one approved read and one forbidden test. On unexpected access, isolate the guest and escalate grants (VM-STD-007).

## Recover in isolation

1. Start a timer. Freeze changes and isolate the old VM from writes. Preserve logs and the external checkpoint.
2. Rebuild each distinct configuration in a separate test scope. Match image, size and zone to the release and read back host encryption (VM-STD-003, VM-STD-014).
3. Restore the approved application configuration. For protected guests, use the [restore exercise](backup-operations.md) under separate authority.
4. Check boot, guest heartbeat, private access and a synthetic transaction against the expected record. Stop on mismatch and preserve both copies (VM-STD-009).
5. Record elapsed time and data age. Switch traffic only after owner acceptance, then check the same result from a client.

## Rollback

Keep the old guest isolated until the data owner reconciles any writes. Restore the previous route only to a trusted, healthy copy.
If neither copy is safe, keep traffic suspended. Reverting Terraform cannot recover lost guest data.

## Retire and check costs

1. Check disks and snapshots have `NetworkAccessPolicy=DenyAll`. Verify a test export is refused. Compare peak processor, memory, disk and network use with price. Verify all four tag values on the VM, interface and disk at creation. Assign charges for untaggable resources to their owner (VM-STD-015, VM-STD-016).
2. Obtain disposal authority and check backup dependencies. Review a saved removal plan that leaves the interface and identity intact.
3. Remove only approved test assets. Check for detached disks, stale permissions, continuing backup charges and unexpected guest allocations.
4. Verify [power state and billing](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing) if pausing the test. An allocated stopped guest still costs money.

## Not covered

The recovery owner must design persistent disks, legacy encryption migration and multi-zone continuity separately.

## Evidence to keep

Keep sanitised boot and update results, access refusals, alert timestamps, image version, recovery duration, transaction check, owner decision and residual costs.
Keep resource IDs, plans, raw logs and key material private.
