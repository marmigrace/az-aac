---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Site Recovery standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Site Recovery.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-001 | Must | Record source and recovery network topology before enabling replication. | Recovered machines may be unreachable or use unintended networks. | Review target subnets, IPs, DNS, dependencies and traffic redirection. | None | Approved exception only | Our choice |
| ASR-STD-002 | Must | Use an isolated non-production network for disaster recovery test failovers. | Test VMs may conflict with production or reach live dependencies. | Inspect test routes and security controls and verify isolation during the drill. | `non-production`<br>Input `test_failover_network_class`<br>Our choice: Separate test recovery from production. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-dr-drill) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-003 | Must | Restrict replication configuration and failover authority to approved recovery roles. | A privileged actor may disrupt production or expose replica workloads. | Review permissions for configuration, failover, commit, reprotection and VM creation. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-004 | Must | Require approved encryption across source, cache and replicated data paths. | Replication can expose data if transport or keys are misconfigured. | Inspect supported encryption and key access in both environments and test recovery. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-005 | Must | Choose a supported replication variant against [your: failure and residency requirements]. | Zone-only designs cannot recover from complete regional loss. | Record locations, VM and disk support and failure scenarios. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-how-to-enable-zone-to-zone-disaster-recovery) |
| ASR-STD-006 | Must | Plan recovery capacity against [your: peak compute and storage recovery demand]. | Replication does not reserve target VM capacity by itself. | Record quotas, VM SKUs, reservations or approved risk and exercise capacity. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-site-recovery) |
| ASR-STD-007 | Should | Use zone-redundant cache storage for supported Azure-to-Azure replication configurations.<br>Applies when: The selected configuration supports ZRS. | A zonal cache outage may interrupt replication. | Inspect source cache redundancy and compatibility. | `ZRS`<br>Input `replication_cache_redundancy`<br>Our choice: Prefer supported zone redundancy for source cache. | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-site-recovery) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-008 | Must | Configure replication policy against [your: recovery point objective]. | An outdated point may exceed acceptable data loss. | Inspect replication health, recovery point age, consistency and measured change rate. | None | Approved exception only | Our choice |
| ASR-STD-009 | Must | Rehearse test failover against [your: recovery time objective]. | Healthy replication does not demonstrate usable recovery. | Record recovery point, dependency order, application checks and recovery time in isolation. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/site-recovery/azure-to-azure-tutorial-dr-drill) |
| ASR-STD-010 | Must | Test reprotection and return procedures for the selected replication variant. | Failover can leave the workload without an agreed return path. | Record supported reprotection, reverse replication, failback and consumer acceptance steps and test results. | None | Approved exception only | Our choice |
| ASR-STD-011 | Must | Require independent backups where the data recovery requirement cannot be met by replication. | Replicated destructive changes can affect both environments. | Record applicable backup standard and demonstrate an independent recovery point. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-012 | Must | Alert on replication health and recovery point age against [your: alert thresholds]. | Replication failure may go unnoticed until a disaster. | Verify alerts and test escalation for degraded or stale replicated items. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-013 | Must | Review unexpected replication, recovery plan and target network changes. | Unauthorised changes can redirect copies or disrupt recovery. | Verify audit records, routing and investigation of a test change. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-014 | Must | Review current VM, operating system, disk and agent support before enabling replication. | Unsupported combinations can prevent failover or updates. | Record support-matrix results and required agent or appliance update method. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-015 | Must | Require recovery authority approval before production failover or commit. | Commit or traffic redirection can affect production and discard alternatives. | Inspect point choice, data-loss estimate, authority, traffic cutover and rollback decision. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR-STD-016 | Should | Review replication and recovery charges against [your: disaster recovery budget]. | Replica storage, reservations and test compute increase costs. | Compare assets, change rate, cache, target capacity and drill charges. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ASR-STD-001 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. Validate effective routes, addressing, redirection and DNS with the owners. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| ASR-STD-002 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. Distinct network IDs do not establish traffic isolation. Test access and cleanup. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ASR-STD-003 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ASR-STD-004 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. The disk mapping does not verify key permissions, cache encryption or transport security. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ASR-STD-005 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. Verify region, zones, residency and workload support. Regional loss is outside this profile. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ASR-STD-006 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| ASR-STD-007 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ASR-STD-008 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. Check observed recovery point age against the objective. Policy settings cannot prove it. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ASR-STD-009 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ASR-STD-010 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ASR-STD-011 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ASR-STD-012 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| ASR-STD-013 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| ASR-STD-014 | [site-recovery](../../infra/terraform/modules/management/site-recovery) | Not checked | [requirements.tftest.hcl](../../infra/terraform/modules/management/site-recovery/tests/requirements.tftest.hcl), [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | The mock checks the zonal VM configuration only. Check the VM, OS, disk inventory, agent health and update permissions before enabling replication. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ASR-STD-015 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ASR-STD-016 | You set it | Not checked | [management-siterecovery-standard.md](../../architecture/patterns/management/management-siterecovery-standard.md), [site-recovery-operations.md](../../architecture/runbooks/site-recovery-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 10 |
| Security | 5 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 4 |
