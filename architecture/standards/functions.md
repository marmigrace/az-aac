---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Functions standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Functions.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-002 | Must | Restrict inbound access to approved private endpoints.<br>Applies when: The hosting plan supports private endpoints. | An exposed function endpoint can bypass the intended gateway. | Verify private name resolution and confirm public access is disabled on the app. | `Disabled`<br>Input `public_network_access`<br>Our choice: Reduce exposure to unauthorised clients. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-functions/functions-networking-options) |
| FUNC-STD-003 | Must | Record the GR-001 exception for a plan without private ingress.<br>Applies when: The plan cannot provide a required private endpoint. | The platform may expose an unintended public path. | Inspect the approval, expiry and alternative caller restrictions, including a failed external request. | None | Approved exception only | Our choice |
| FUNC-STD-004 | Must | Test connectivity from the running app to each trigger source or storage dependency. | An unreachable dependency can stop executions without breaking the web endpoint. | Show a cold start reads host storage and processes a test input over approved paths. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-005 | Must | Use managed identity for supported trigger and binding connections.<br>Applies when: The extension and target support identity-based connections. | Leaked connection keys can expose the source system. | Confirm the app accesses only the assigned source or destination without a stored key. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-functions/security-concepts) |
| FUNC-STD-006 | Must | Authenticate callers before accepting protected web requests.<br>Applies when: An endpoint accepts requests for protected operations. | A leaked function key alone cannot identify the caller. | Reject missing, expired and wrong-audience credentials while accepting the authorised caller. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-007 | Must | Require Transport Layer Security (TLS) 1.2 or later for function traffic. | Unencrypted connections can expose trigger data. | Check encrypted web access and confirm connections below the approved minimum fail on each dependency. | `1.2`<br>Input `minimum_tls_version`<br>Our choice: Start at the GR-002 floor unless a stricter baseline applies. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-008 | Must | Limit retries for transient trigger failures.<br>Applies when: The trigger or upstream publisher retries failed events. | An unbounded retry loop can overload the downstream system. | Induce an outage and confirm the retry count or duration stays within [your: retry budget]. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-functions) |
| FUNC-STD-009 | Must | Test repeated delivery of the same event.<br>Applies when: A trigger can deliver the same event again. | Retries can repeat a payment or another irreversible action. | Verify the second execution recognises the completed operation and creates no duplicate outcome. | None | Approved exception only | Our choice |
| FUNC-STD-010 | Must | Test scale-out against downstream quotas. | Concurrent invocations can exhaust connections or throttle a dependency. | At [your: peak event rate], compare concurrency and backlog age with the destination limits. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-001 | Must | Protect trigger checkpoints before switching to a replacement function app.<br>Applies when: A stateful trigger moves to another host. | A new host can skip work or replay completed events. | Reconcile published and committed events across a test cutover, including any backlog. | None | Approved exception only | Our choice |
| FUNC-STD-011 | Must | Rehearse recovery of failed inputs.<br>Applies when: The source delivers asynchronous work. | Exhausted retries can leave business requests unfinished. | Recover a failed test input from its error channel and reconcile the final business outcome. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-012 | Must | Alert on stalled processing for each trigger. | Successful host checks can hide an idle listener. | Stop a test listener and verify an alert reaches the owner within [your: processing delay limit]. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-013 | Must | Enable Defender for App Service on covered function apps.<br>Applies when: The dedicated hosting plan is eligible for Defender for App Service. | Runtime attacks can escape execution error logs. | Check effective plan coverage and alert delivery for the selected app. | `true`<br>Input `defender_enabled`<br>Our choice: Detect suspicious activity on eligible hosts. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-functions/security-concepts) |
| FUNC-STD-014 | Must | Monitor unexpected changes to trigger destinations. | An altered binding can divert production data. | Trace a test destination change to the responsible identity and a security notification. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-015 | Must | Use a supported Functions runtime with compatible language and binding versions. | An unsupported combination can prevent the host from loading triggers. | Compare the deployed host, worker and extensions with their current support matrices. | `4.x`<br>Input `functions_runtime`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/azure-functions/functions-versions) | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-functions/functions-versions) |
| FUNC-STD-016 | Should | Choose Flex Consumption for new serverless apps that meet its constraints.<br>Applies when: The app is new and needs serverless hosting. | An incompatible plan can block deployment or limit scaling. | Check region, trigger, operating system and networking support against the app requirements. | `Flex Consumption`<br>Input `hosting_plan`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale) | Record why | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-017 | Must | Test release rollback without relying on deployment slots.<br>Applies when: The app uses Flex Consumption. | Flex Consumption lacks a staging slot for swapping back. | Restore the last known package and configuration in a rehearsal and verify trigger processing resumes. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FUNC-STD-018 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| FUNC-STD-019 | Should | Track execution cost per completed business request. | Retries can multiply charges while throughput stays flat. | Compare billed usage with completions, failures and retries for the same period. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| FUNC-STD-001 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| FUNC-STD-002 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FUNC-STD-003 | You set it | Not checked | None | No Functions network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FUNC-STD-004 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| FUNC-STD-005 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| FUNC-STD-006 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| FUNC-STD-007 | [functions](../../infra/terraform/modules/compute/functions) | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl) | Verify the deployed function endpoint rejects older TLS versions. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| FUNC-STD-008 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| FUNC-STD-009 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| FUNC-STD-010 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling) |
| FUNC-STD-011 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| FUNC-STD-012 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| FUNC-STD-013 | You set it | Not checked | None | No Functions threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| FUNC-STD-014 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| FUNC-STD-015 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| FUNC-STD-016 | [functions](../../infra/terraform/modules/compute/functions) | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl) | Check regional availability and workload compatibility with Flex Consumption. | [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |
| FUNC-STD-017 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| FUNC-STD-018 | [functions](../../infra/terraform/modules/compute/functions) | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/compute/functions/tests/requirements.tftest.hcl) | Verify deployed function and plan tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| FUNC-STD-019 | You set it | Not checked | [functions-operations.md](../../architecture/runbooks/functions-operations.md) | No Functions cost check is recorded. | [CO:12](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-scaling-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 9 |
| Cost Optimization | 3 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
