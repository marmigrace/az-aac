---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Elastic SAN standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

**Stop · ESAN-STD-006** Do not use this iSCSI profile without a scoped GR-002 decision. Private connectivity and encryption at rest do not protect the transport. Record compensating controls, expiry and a retest or choose another service.

What to meet if you provision Elastic SAN.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-001 | Must | Separate volume groups by trusted host population.<br>Applies when: This standard covers standard iSCSI volumes. Assess Elastic SAN Next Generation separately. | Every volume in a group inherits its network configuration. | Check each group contains only volumes intended for the same set of authorised hosts. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning) |
| ESAN-STD-002 | Must | Use a private endpoint for each volume group. | Unrestricted subnet access can expose block devices to unrelated hosts. | Check name resolution and a successful connection from an approved host. Verify denial from an unrelated host. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-networking) |
| ESAN-STD-003 | Must | Disable public network access on the storage area network (SAN). | A public route can bypass the intended private access boundary. | Inspect the SAN access setting. Test a connection outside the approved private endpoints. | `false`<br>Input `public_network_access`<br>Our choice: Keep volume access on private paths. | For essential public access, require a GR-001 exception with safeguards, approver and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-004 | Must | Restrict volume management roles to authorised storage operators. | An unnecessarily privileged host administrator could remove shared volumes. | Check role scope. Confirm a routine host identity cannot delete a volume group. | None | Approved exception only | Our choice |
| ESAN-STD-005 | Must | Restrict Internet Small Computer Systems Interface (iSCSI) connections to approved initiators through network controls. | The service does not provide password-based CHAP authorisation or initiator registration. | Compare allowed network sources to the host inventory. Test a denied mount from another host. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-planning) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-006 | Must | Stop adoption without an approved GR-002 exception for unencrypted iSCSI traffic. | A private endpoint cannot add encryption to the storage protocol. | Check the exception lists affected data, compensating controls, accountable approver and expiry before any mount. | None | Use another storage service if encrypted transport is mandatory. | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction) |
| ESAN-STD-007 | Must | Check the encryption key choice for each volume group. | Loss of access to a required external key can interrupt storage use. | Check the effective key source and an owner for key recovery. | `Platform-managed`<br>Input `key_source`<br>Our choice: Avoid an external key dependency unless the workload requires customer control. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-configure-customer-managed-keys) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-008 | Must | Choose zone-redundant storage at SAN creation where supported. | Changing redundancy later requires a replacement SAN. | Check the deployment plan and regional support before creating volumes. | `ZRS`<br>Input `redundancy`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-elastic-san) |
| ESAN-STD-009 | Must | Require a cluster manager to coordinate writers on shared volumes.<br>Applies when: Multiple hosts share a volume. | Uncoordinated writes from multiple hosts can corrupt the volume. | Check failover tests show exclusive write ownership or safe cluster coordination. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-shared-volumes) |
| ESAN-STD-010 | Must | Test host reconnection after loss of a storage path. | An interrupted session can stall application writes. | Review an interruption test for the selected host and initiator against the recovery target. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-011 | Must | Keep a recoverable copy outside the source SAN. | Deleting a volume can also delete its snapshots. | Restore an independent copy to a separate volume. Verify application consistency and elapsed recovery time. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-snapshots) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-012 | Must | Alert on shared SAN performance saturation. | One busy volume can slow unrelated workloads. | Confirm the alert identifies aggregate demand and the busiest volumes under concurrent load. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-013 | Must | Alert on changes to volume group network access. | One network change can expose all volumes in the group. | Trace a controlled rule change to a security notification with the affected group and actor. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-014 | Must | Require confirmation that all hosts have disconnected before deleting a volume. | Forced deletion can remove a device that still has active sessions. | Check zero sessions, owner release and a valid independent recovery copy before deletion. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-delete) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-015 | Must | Check the full child resource inventory before a group or SAN removal. | A parent deletion can destroy other workloads’ data. | Match every affected volume and recovery record to an approved disposition. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESAN-STD-016 | Should | Review base performance capacity separately from extra storage capacity. | Increasing capacity alone might leave the shared performance limit unchanged. | Compare aggregate peak tests with both capacity options and their costs. | None | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/storage/elastic-san/elastic-san-introduction) |
| ESAN-STD-017 | Must | Tag each taggable SAN resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ESAN-STD-001 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No end-to-end network test for this path. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| ESAN-STD-002 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/elastic-san/tests/baseline.tftest.hcl), [main.tf](../../infra/terraform/modules/data/elastic-san/main.tf) | The managed SAN profile disables public access and configures a volume group endpoint. Inspect an existing SAN independently. No client reachability or isolation test was performed. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ESAN-STD-003 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md), [main.tf](../../infra/terraform/modules/data/elastic-san/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/data/elastic-san/tests/baseline.tftest.hcl) | The managed SAN profile disables public access and configures a volume group endpoint. Inspect an existing SAN independently. No client reachability or isolation test was performed. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ESAN-STD-004 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ESAN-STD-005 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ESAN-STD-006 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No exception or compensating control is approved. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ESAN-STD-007 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ESAN-STD-008 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ESAN-STD-009 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No workload failure drill recorded. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| ESAN-STD-010 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No workload failure drill recorded. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| ESAN-STD-011 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ESAN-STD-012 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No test of the alert route for this signal. | [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| ESAN-STD-013 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ESAN-STD-014 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No automated lifecycle check for this resource. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ESAN-STD-015 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ESAN-STD-016 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No measured cost record for this deployment. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| ESAN-STD-017 | You set it | Not checked | [elastic-san-operations.md](../../architecture/runbooks/elastic-san-operations.md) | No check confirms approved values against the adopter’s catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
