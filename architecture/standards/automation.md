---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Automation standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Automation.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-001 | Must | Use a reachable hybrid worker for runbooks that access private-only targets.<br>Applies when: A runbook needs private endpoint access. | Cloud jobs cannot reach resources secured using private endpoints. | Run a representative job from the selected worker and verify DNS and target connectivity. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security) |
| AA-STD-002 | Must | Disable public network access for a compatible private-only Automation account.<br>Applies when: All required execution and trigger paths support private-only access. | Unnecessary public endpoints increase exposure. | Read actual public access and test the private job, trigger and DNS paths. | `Disabled`<br>Input `automation_public_network_access`<br>Our choice: Prefer private access where the entire job design supports it. | Cloud jobs or an incompatible required trigger need a documented GR-001 exception and a tested alternative. | [Our choice](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-003 | Must | Disable local authentication when required Automation capabilities support Entra authentication.<br>Applies when: No required feature depends on local authentication. | Local credentials weaken the identity baseline. | Read disableLocalAuth as true and test every required trigger and job path. | `true`<br>Input `disable_local_auth`<br>Our choice: Prefer Entra authentication. | An approved time-bound exception identifies the incompatible feature, restrictions and migration plan. | [Our choice](https://learn.microsoft.com/en-us/azure/automation/disable-local-authentication) |
| AA-STD-004 | Must | Use a scoped managed identity for runbook access to supported Azure targets. | Shared credentials or broad privileges expose target resources. | Inspect identity and actual target roles and test denial of out-of-scope actions. | None | Approved exception only | Our choice |
| AA-STD-005 | Must | Separate automation accounts by environment and materially different privilege boundaries. | A shared account may expose privileged runbooks to unrelated operators. | Review account access, execution roles and identity assignments. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-006 | Must | Protect webhook URLs as secrets with an explicit expiry.<br>Applies when: An approved webhook is used. | A webhook URL can invoke its runbook without further authentication. | Inspect approved storage, expiry and secret-free deployment outputs and logs. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/automation/automation-webhooks) |
| AA-STD-007 | Must | Keep sensitive job input and output out of logs and deployment state. | Records may retain credentials or sensitive data. | Inspect a representative job and state handling for secrets. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-008 | Must | Plan execution capacity against [your: job concurrency and duration targets]. | Insufficient workers or sandbox limits delay jobs. | Measure queue, execution time and worker failure under representative demand. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-009 | Must | Rehearse rebuilding Automation accounts from versioned configuration and protected secrets. | Lost accounts can remove automation needed for recovery. | Rebuild in isolation, restore triggers disabled and test a representative job. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-010 | Must | Collect job status and relevant error streams at an approved destination. | Failures can go unnoticed. | Run an approved failing test and verify job status, diagnostics and alerts. | None | Approved exception only | Our choice |
| AA-STD-011 | Must | Test detection of missed critical scheduled jobs. | Absence of a job may not trigger a normal failure alert. | Compare expected schedules with observed runs and exercise a missing-job alarm. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-012 | Must | Apply the host security standard to hybrid worker machines.<br>Applies when: Hybrid workers are deployed. | Compromised hosts may execute privileged local actions or reach job identities. | Inspect patching, access, protection and effective runbook privileges. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-013 | Must | Use extension-based Hybrid Runbook Workers for new hybrid execution. | Agent-based workers have retired. | Inspect the installed worker platform and host support. | `extension-based`<br>Input `hybrid_worker_platform`<br>Our choice: Use the supported installation platform. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/automation/automation-hybrid-runbook-worker) |
| AA-STD-014 | Must | Review supported runtime and dependency versions before releasing runbooks. | Retired or incompatible runtimes may stop tasks. | Record runtime support and test imports, execution and trigger payloads. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-015 | Must | Release runbooks from reviewed version-controlled configuration. | Unreviewed changes can execute unintended privileged actions. | Match deployed version to a reviewed change and tested release record. | None | Approved exception only | Our choice |
| AA-STD-016 | Must | Test safe rerun behaviour for jobs that modify resources. | Interrupted or repeated jobs may cause duplicate or partial changes. | Exercise interruption, retry and repeated runs against isolated test resources. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AA-STD-017 | Should | Review job execution and worker charges against [your: automation budget]. | Long jobs and oversized workers increase costs. | Compare job minutes, worker utilisation and monitoring charges with the estimate. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AA-STD-001 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | Scope: Automation accounts, cloud jobs, extension-based Hybrid Runbook Workers, schedules and approved triggers. Host standards govern worker machines. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| AA-STD-002 | [automation](../../infra/terraform/modules/management/automation) | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/management/automation/tests/requirements.tftest.hcl) | Verify private worker connectivity and public denial for each required trigger path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AA-STD-003 | [automation](../../infra/terraform/modules/management/automation) | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/management/automation/tests/requirements.tftest.hcl) | Verify job execution and rejection of local authentication after migrating dependent features. The baseline disables local authentication. Inventory webhooks and synchronisation dependencies before migration. Test each replacement trigger. Do not enable local authentication to make a failed test pass. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| AA-STD-004 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AA-STD-005 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AA-STD-006 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | The supplied profile cannot establish a compatible webhook path. Require a separate design under AA-STD-003 before use. Treat the webhook URL as a secret. Check expiry, rotation and absence from logs. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AA-STD-007 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| AA-STD-008 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AA-STD-009 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| AA-STD-010 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| AA-STD-011 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| AA-STD-012 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| AA-STD-013 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| AA-STD-014 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AA-STD-015 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| AA-STD-016 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:09](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/testing), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| AA-STD-017 | You set it | Not checked | [automation-operations.md](../../architecture/runbooks/automation-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 7 |
| Performance Efficiency | 3 |
