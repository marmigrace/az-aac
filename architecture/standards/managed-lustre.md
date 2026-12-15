---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Managed Lustre standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

**Stop · AMLFS-STD-005** Keep Blob integration off without the time-limited BLOB-STD-002 exception. Confirm dedicated account scope, expiry, key rotation and disabled anonymous access. Do not enable account keys for unrelated clients.

What to meet if you provision Managed Lustre.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-003 | Must | Place the file system in a dedicated subnet with access limited to approved flows. | The file system cannot move to another subnet in place. | Check address headroom, permitted clients and required service traffic. Verify a client outside the approved networks cannot mount the file system. | None | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-prerequisites) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-004 | Must | Enable root squash for untrusted clients. | Client administrators could otherwise alter files as root. | Inspect the trusted client list and verify a test write from an untrusted root account uses an unprivileged identity. | `RootOnly`<br>Input `root_squash_mode`<br>Our choice: Remove elevated privileges from remote root accounts. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/root-squash-configure-settings) |
| AMLFS-STD-005 | Must | Block Blob integration until the time-limited Shared Key exception under BLOB-STD-002 is approved.<br>Applies when: The file system integrates with Blob Storage. | Integration requires storage account key access, which broadens the risk of credential misuse. | Check dedicated account scope, anonymous access disabled, key rotation, alerting, owner and expiry. Require a matching skip for any blocking policy check. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/amlfs-prerequisites) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-006 | Must | Check transport encryption from every approved client type. | Virtual network encryption can still allow unencrypted traffic. | Confirm each client size supports encryption. Capture negotiated protection during a mount and reject unprotected paths. | None | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/vnet-encryption) |
| AMLFS-STD-007 | Must | Choose the encryption key owner before creation. | Changing key management type requires replacement. | Check the creation plan. For customer keys, require tested key recovery and a GR-001 exception for any required public vault access. | `Platform-managed`<br>Input `key_management`<br>Our choice: Avoid a separate vault dependency unless a key custody requirement applies. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/customer-managed-encryption-keys) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-008 | Must | Test job restart from an external checkpoint.<br>Applies when: Restarting from original inputs would miss the processing deadline. | An interrupted job can exhaust the remaining processing window. | Interrupt a representative job and measure time to finish from the latest checkpoint against the agreed deadline. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-001 | Must | Keep authoritative inputs and required results outside the file system. | A lost file system can erase the only copy of a completed job. | Rebuild a test job from external inputs and compare the restored outputs with the recorded checksums. | None | Approved exception only | Our choice |
| AMLFS-STD-002 | Must | Check exported file permissions against the source before retiring a file system.<br>Applies when: Recovery relies on Blob export. | Blob export skips changes limited to metadata. | Quiesce writers and check for failed exports. Compare restored ownership and permissions with a source manifest and reconcile differences. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/export-data) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-009 | Must | Alert on storage exhaustion before a job can no longer write results. | A job can consume its allocation before operators respond. | Compare byte and file count thresholds with peak job growth and confirm the response team receives both alerts. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-010 | Must | Alert on changes that grant trusted client privileges. | A new trusted client can bypass root restrictions. | Verify an authorised test change produces an event with the actor, affected file system and time. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-011 | Must | Record the Blob integration decision before creation. | A missing export path can delay retirement. | Check the chosen container and access tests or a tested alternative for preserving required results. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/blob-integration) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-012 | Must | Test mounts on a supported client kernel before rolling out an image. | A kernel change can prevent workers from mounting storage. | Match the image to the support matrix and attach a successful mount, read and write test. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/client-install-plan) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMLFS-STD-013 | Must | Test the job before approving expansion. | Capacity cannot shrink again after expansion. | Compare current bottlenecks, measured throughput and the revised cost with [your: job targets]. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-managed-lustre/expand-file-system-portal) |
| AMLFS-STD-014 | Should | Review idle file systems after each job campaign. | Unused capacity continues consuming the project budget. | Record the next scheduled use or a retirement decision with a verified external copy. | None | Record why | Our choice |
| AMLFS-STD-015 | Must | Tag each eligible file system at creation under GR-003. | Missing ownership obscures parallel storage costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AMLFS-STD-001 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No job recovery exercise exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AMLFS-STD-002 | You set it | Not checked | None | No export and restore comparison exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing) |
| AMLFS-STD-003 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No subnet isolation test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AMLFS-STD-004 | [managed-lustre](../../infra/terraform/modules/data/managed-lustre) | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-lustre/tests/baseline.tftest.hcl) | No client privilege test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AMLFS-STD-005 | You set it | Not checked | None | No key exception or approved skip is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AMLFS-STD-006 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No client path has verified encryption. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| AMLFS-STD-007 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No customer key recovery test exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| AMLFS-STD-008 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No interruption test exists. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| AMLFS-STD-009 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No alert evidence covers file system limits. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| AMLFS-STD-010 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No trusted client change alert has been tested. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AMLFS-STD-011 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No integration sign-off exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AMLFS-STD-012 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No client compatibility test exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AMLFS-STD-013 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No expansion benchmark exists. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| AMLFS-STD-014 | You set it | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md) | No idle capacity review exists. | [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| AMLFS-STD-015 | [managed-lustre](../../infra/terraform/modules/data/managed-lustre) | Not checked | [managed-lustre-operations.md](../../architecture/runbooks/managed-lustre-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-lustre/tests/baseline.tftest.hcl) | No cost report ties parallel storage charges to approved tag values. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 6 |
| Cost Optimization | 3 |
| Operational Excellence | 4 |
| Performance Efficiency | 2 |
