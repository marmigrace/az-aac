---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Defender for Cloud standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Defender for Cloud.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-001 | Must | Record approved paths for security data collection and export. | Blocked or overbroad paths can break collection or expose evidence. | Inspect collector and destination connectivity, exceptions and representative path tests. | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-002 | Must | Restrict security plan and assessment configuration to authorised roles. | Excess permissions can disable protection. | Review direct and inherited administration, security reader and remediation roles. | Approved exception only | Our choice |
| CSP-STD-003 | Must | Give automated remediation only the permissions required for approved actions. | An overprivileged identity may change unrelated resources. | Review actions and scope and test a denied out-of-scope operation. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-004 | Must | Protect exported security records under the destination encryption baseline.<br>Applies when: Findings or alerts are exported. | Findings may contain sensitive resource details. | Verify transport, storage encryption and scoped destination access. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-005 | Must | Test alert delivery against [your: security response availability target]. | A disrupted export can conceal active incidents. | Record delivery failure detection, alternative routing and measured recovery. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-006 | Must | Rehearse recovery of security plan and notification configuration. | Accidental configuration changes can leave resources unprotected. | Recover reviewed configuration and verify coverage and sample alert delivery. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-007 | Must | Review the assessed resource inventory against the approved scope. | An enabled subscription does not prove every resource is assessed. | Compare subscriptions, resource types, assessment freshness and exclusions. | Approved exception only | Our choice |
| CSP-STD-008 | Must | Test alert routing with representative sample alerts. | An enabled plan does not demonstrate responder receipt. | Record sample alert arrival at the accountable incident queue. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/alert-validation) |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-009 | Must | Enable foundational posture assessment across approved Azure subscriptions. | Unassessed assets may retain unknown weaknesses. | Inspect effective assessment and approved exclusions. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription) |
| CSP-STD-010 | Must | Enable applicable workload protection plans required by the resource security baseline. | Foundational posture assessment alone does not provide runtime threat detection. | Review each workload and plan capability against effective coverage or approved exceptions. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription) |
| CSP-STD-011 | Must | Assign an accountable owner to every material security finding. | Detected weaknesses can remain unresolved. | Inspect severity, target response, remediation and approved risk disposition. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-012 | Must | Review plan coverage and agent compatibility before changing protection. | A plan change may remove capabilities or introduce dependencies. | Record supported workload, region, feature and affected coverage. | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-013 | Must | Require security approval before disabling protection or suppressing findings. | Unreviewed suppression can hide threats. | Inspect approval, expiry and post-change coverage checks. | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| CSP-STD-014 | Must | Record cost approval before enabling a paid protection plan. | Trial limits and immediate charges can start billing. | Review plan, usage limits, charge triggers including Storage malware scanning and budget owner. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/connect-azure-subscription) |
| CSP-STD-015 | Should | Review protection charges against [your: security budget]. | Duplicate or unintended coverage increases cost. | Compare billed usage, asset inventory and selected plans. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| CSP-STD-001 | You set it | Not checked | None | Scope: Azure subscription and resource-level posture assessment and workload threat protection. Multicloud connectors are outside scope. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| CSP-STD-002 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| CSP-STD-003 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:10](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/enable-automation) |
| CSP-STD-004 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| CSP-STD-005 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| CSP-STD-006 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| CSP-STD-007 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CSP-STD-008 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CSP-STD-009 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CSP-STD-010 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CSP-STD-011 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:12](https://learn.microsoft.com/en-us/azure/well-architected/security/incident-response), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| CSP-STD-012 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| CSP-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| CSP-STD-014 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails) |
| CSP-STD-015 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 10 |
| Cost Optimization | 2 |
| Operational Excellence | 7 |
| Performance Efficiency | 2 |
