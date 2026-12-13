---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# VM Image Builder standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision VM Image Builder.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-004 | Must | Use separate controlled subnets for the build container and build VM. | An unrestricted build network can expose package sources or staging resources. | Inspect both subnet assignments. Confirm required build traffic passes and unapproved outbound destinations fail. | Keep the two subnets separate. Record any route exception under GR-001 with compensating controls, an approver, expiry and any required check skip. | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/image-builder-networking) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-001 | Must | Restrict staging resource group access to required principals. | A staging contributor can tamper with the virtual machine (VM) image build. | Review inherited and direct role assignments and verify an ordinary image consumer cannot change the staging group. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/virtual-machines/image-builder-best-practices) |
| VMIB-STD-002 | Must | Separate the build identity from the production release identity. | A compromised build could publish its own unreviewed output. | Check the build can write only to the test gallery and cannot publish to the release gallery. | Approved exception only | Our choice |
| VMIB-STD-003 | Must | Keep credentials out of templates, scripts and build logs. | A shared build log can expose a reusable secret. | Scan template inputs, artefact addresses, logs and the final image. Verify runtime retrieval uses a scoped identity. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-machines/image-builder-best-practices) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-005 | Must | Protect build artefact transfers with authenticated encryption. | A substituted installer can compromise an entire image family. | Inspect download and publication endpoints and verify clients reject invalid certificates and unencrypted transfers. | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-010 | Must | Keep approved images available without running a new build. | A zone failure can interrupt image creation when a consumer needs to scale. | Test a deployment from a healthy approved replica in each required location while the build pipeline is unavailable. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-vm-image-builder) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-011 | Must | Retain a deployable rollback image until consumers complete migration. | Deleting the previous version may strand a failing deployment. | Deploy the previous version in isolation and check compatibility with the supported consumer configuration. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-012 | Must | Alert the image owner when a scheduled build or distribution fails. | Consumers can keep using an obsolete image without seeing the failure. | Check an injected failure reaches the owner with the template revision, stage and target. | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-007 | Must | Block promotion if the candidate fails the approved vulnerability policy. | An unpatched image can spread a known weakness across workloads. | Match the scan report to the candidate version and test that a failed result prevents release. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-009 | Must | Use Azure Compute Gallery for production releases. | An untracked image copy makes withdrawal and rollback unreliable. | Check the release record links the tested source version to the exact gallery version consumers can read. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-vm-image-builder) |
| VMIB-STD-013 | Must | Create patched replacements for affected images within [your: patch deadline]. | New instances can reintroduce a vulnerability fixed on running guests. | Compare release dates and patch evidence with the affected version inventory. Confirm consumers moved to the patched release. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-006 | Must | Pin source image versions and customisation inputs for each build. | An upstream change can silently alter the result of a rebuild. | Match the build record to an exact image version, template revision, script hashes and package manifest. | Approved exception only | Our choice |
| VMIB-STD-008 | Must | Test each candidate in an isolated deployment before release. | A successful build can still produce an image that fails to boot. | Launch a disposable VM from the exact candidate. Verify boot, required agents and workload checks pass. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| VMIB-STD-014 | Should | Review build duration and temporary resource costs after failed builds. | Orphaned resources and repeated retries can exhaust the build budget. | Compare billed time, staging inventory and failed runs. Confirm cleanup excludes live builds and retained outputs. | Record why | Our choice |
| VMIB-STD-015 | Must | Tag each eligible template or gallery resource at creation under GR-003. | Missing ownership obscures image distribution costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| VMIB-STD-001 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No staging access test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| VMIB-STD-002 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No denied publication test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| VMIB-STD-003 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No credential scan evidence exists. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| VMIB-STD-004 | [vm-image-builder](../../infra/terraform/modules/compute/vm-image-builder) | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl) | No build connectivity test exists. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| VMIB-STD-005 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No transfer protection test exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| VMIB-STD-006 | [vm-image-builder](../../infra/terraform/modules/compute/vm-image-builder) | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl) | No provenance record exists. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain), [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle) |
| VMIB-STD-007 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No release gate test exists. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| VMIB-STD-008 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No test deployment evidence exists. | [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| VMIB-STD-009 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No release record exists. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| VMIB-STD-010 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No replica availability test exists. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| VMIB-STD-011 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No rollback drill exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| VMIB-STD-012 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No failure alert test exists. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| VMIB-STD-013 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No remediation cycle has been tested. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| VMIB-STD-014 | You set it | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md) | No build cost reconciliation exists. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:10](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/optimize-operational-tasks) |
| VMIB-STD-015 | [vm-image-builder](../../infra/terraform/modules/compute/vm-image-builder) | Not checked | [vm-image-builder-operations.md](../../architecture/runbooks/vm-image-builder-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/vm-image-builder/tests/requirements.tftest.hcl) | No cost report ties image distribution charges to approved tag values. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 2 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 7 |
| Performance Efficiency | 1 |
