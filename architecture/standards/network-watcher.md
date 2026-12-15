---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Network Watcher standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Network Watcher.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-001 | Must | Enable Network Watcher in each region where monitored networks require it. | Without the regional instance diagnostic capabilities are unavailable. | Inventory regions and inspect instances and automatic enablement. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create) |
| NW-STD-002 | Must | Configure virtual network flow logs for supported networks as required by VNET-STD-004. | Missing records limit investigation. | Inspect scope and destination and verify representative allowed and denied traffic records. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |
| NW-STD-003 | Must | Record flow log coverage limitations for monitored traffic paths. | A flow log does not prove every protocol or endpoint is observed. | Compare supported traffic, precedence and records with the approved flow matrix. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-004 | Must | Restrict flow record access to approved network and security readers. | Network metadata exposes service relationships. | Review watcher, storage and analytics roles and test denied access. | Approved exception only | Our choice |
| NW-STD-005 | Must | Restrict packet capture to separately approved time-limited diagnostic roles.<br>Applies when: Packet capture is used. | Captures may include sensitive payloads. | Inspect approval, activation period, host scope and reader roles. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-006 | Must | Protect flow logs and captures with approved destination encryption. | Diagnostic data can reveal sensitive content. | Verify transport, storage encryption and access against the destination standard. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-007 | Must | Configure continuous monitoring for agreed critical network paths. | On-demand diagnostics cannot detect failures between investigations. | Test Connection Monitor or an approved equivalent from actual clients, including failure criteria. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-008 | Must | Rehearse reconstruction of regional diagnostic configuration from reviewed records. | Deleting the regional instance can remove resources and history. | Rebuild in isolation and verify replacement flow logs and monitoring. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-009 | Must | Test arrival of new flow records after storage or logging changes. | An enabled log may not deliver usable records. | Generate approved test traffic and inspect fresh destination records. | Approved exception only | Our choice |
| NW-STD-010 | Should | Alert on missing expected telemetry where the monitoring design supports it. | Silent collection failure leaves evidence gaps. | Test a missing-record alarm using an approved monitoring method. | Record why | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-011 | Must | Limit packet capture content and retention to the approved diagnostic purpose.<br>Applies when: Packet capture is used. | Captures may retain confidential data beyond an incident. | Review filter, scope, duration, handling and deletion record. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-012 | Must | Move legacy NSG flow logging to virtual network flow logs before retirement.<br>Applies when: Legacy NSG flow logs remain. | Azure will remove retired logging resources. | Inventory legacy logs, approve migration and verify replacement collection before retirement. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-migrate) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-013 | Must | Require explicit approval before deleting a regional Network Watcher instance. | Deleting the instance removes diagnostic resources and historical data without undo. | Inventory affected logs, captures, monitors and alerts. Preserve required records and obtain owner approval. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NW-STD-014 | Should | Review logging and analytics usage against [your: network monitoring budget]. | Duplicate collection and excess retention increase charges. | Compare network scope, volumes, retention, monitoring frequency and storage costs. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| NW-STD-001 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | Scope: Regional Network Watcher instances, VNet flow logs, connection monitoring and incident diagnostics. Destination controls belong to Azure Monitor and storage standards. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NW-STD-002 | [network-watcher](../../infra/terraform/modules/management/network-watcher) | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/management/network-watcher/tests/baseline.tftest.hcl) | Verify coverage for supported workloads and confirm test flows arrive in the dedicated storage account. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| NW-STD-003 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NW-STD-004 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| NW-STD-005 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| NW-STD-006 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| NW-STD-007 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| NW-STD-008 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| NW-STD-009 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| NW-STD-010 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| NW-STD-011 | You set it | Not checked | None | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NW-STD-012 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NW-STD-013 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| NW-STD-014 | You set it | Not checked | [network-watcher-operations.md](../../architecture/runbooks/network-watcher-operations.md) | No requirement-specific implementation or runtime evidence established. See the companion claims file for remaining checks. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 5 |
| Performance Efficiency | 2 |
