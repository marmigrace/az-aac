---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# Pooled virtual desktop operations and recovery

## Scope

The module manages a host pool, desktop application group, workspace and association. The VM team registers and maintains the hosts.
Use the [pattern](../patterns/compute/virtualdesktop-standard.md) and [standard](../standards/virtual-desktop.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Forced logoff can lose unsaved work. Never overwrite the only profile copy. The user service owner approves disruption and the storage owner approves restoration.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Desktop operator | Runs the change and watches service health | Recovery steps and return to service |
| Identity, VM and storage owners | Check dependencies and test service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Confirm the shared discovery workspace, private feed and connection endpoints, name resolution, join method and approved access group.
Verify the documented GR-001 decision for the public discovery path before admitting users.
Check disk and profile encryption, endpoint protection health and a recent restorable profile copy.
Confirm the responder receives a simulated endpoint protection alert (AVD-STD-005, AVD-STD-009).
Check client, image and agent support dates, licence eligibility and the minimum healthy host schedule (AVD-STD-010, AVD-STD-012).
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on an unexpected resource, unapproved public route, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Missing desktop | Workspace feed, group assignment and sign-in logs | Verify login |
| Session disconnects | Host agent health, diagnostic logs and available slots | Drain a host |
| Empty profile | Profile mount log and marker file | Restore a profile |

## Verify login

Use before admitting users or after a failed sign-in.

1. Match each VM network interface to the approved subnet. Confirm no inbound internet remote desktop path. Verify required outbound destinations and one expected denial (AVD-STD-001, AVD-STD-002).
2. Check the pool and workspace block public access. Confirm the approved group alone receives the desktop. Test an unassigned user and inspect multifactor authentication evidence (AVD-STD-003, AVD-STD-004).
3. Start Windows App from the approved network, launch a session and write a unique synthetic marker in the profile. Sign out, then verify the marker from another host.
4. Correlate the connection with central diagnostics. Confirm the service desk receives a test alert (AVD-STD-008).

## Drain a host

Use before any disruptive maintenance.

1. Compare measured demand with healthy capacity after one host is removed. Stop if the remaining hosts cannot absorb the load (AVD-STD-006).
2. Disable new sessions on the chosen lab host. Verify a fresh user lands elsewhere. Notify connected users and wait for zero active and disconnected sessions (AVD-STD-011).
3. Replace the lab image through the VM owner. Check registration, protection and profile mounting with an isolated test account before allowing new sessions. Repeat the login test.

## Restore a profile

Use after missing profile data or for a recovery rehearsal.

1. Stop further writes and check for stale mounts. Have storage operations restore a separate test copy with its access controls (AVD-STD-007).
2. Attach it only to the isolated test user. Check the expected marker, denial to a second identity and restore duration against agreed recovery and loss targets.

## Rollback

1. Remove the affected host from rotation. Restore the approved image or prior isolated profile mapping and repeat login. Keep the failed copy for investigation.
2. Drain sessions and remove test grants and registrations. Ask the network owner to detach the dedicated lab feed and connection endpoints and retire their test DNS records.
3. Remove only the lab control plane. Preserve shared discovery, its endpoint, shared DNS, VMs and profile storage.

## Not covered

The VM team owns rebuild automation. Identity administrators handle sign-in policy failures. The storage owner handles profile backups.

## Evidence to keep

Keep redacted sign-in decisions, drain counts, host health and profile recovery timings in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
