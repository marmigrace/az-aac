---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# API Center standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision API Center.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-002 | Must | Limit portal and publishing paths to approved audiences. | An exposed catalogue can disclose internal endpoints. | Test access from permitted and excluded networks and retain the GR-001 decision for any unsupported private path. | None | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-003 | Must | Require Entra sign-in for a restricted catalogue.<br>Applies when: The portal contains non-public metadata. | Anonymous discovery can disclose unpublished interfaces. | Check anonymous access is off and verify an unauthorised user cannot see a protected entry. | `false`<br>Input `anonymous_access`<br>Our choice: Protect internal discovery. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/api-center/set-up-api-center-portal) |
| APIC-STD-004 | Must | Assign readers only the permissions required to discover approved interfaces. | A reader with write access could substitute a false definition. | Use a reader account to view an authorised entry and verify a modification is denied. | None | Approved exception only | Our choice |
| APIC-STD-005 | Must | Require approval for runtime access separately from catalogue access.<br>Applies when: The catalogue lists protected interfaces. | An inventory listing alone cannot establish permission to invoke an interface. | Confirm a reader without runtime credentials cannot invoke a protected operation. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/api-center/overview) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-006 | Must | Require encrypted connections for inventory access and transfer. | Definitions can reveal internal interfaces and data structures. | Verify the approved transport baseline for both portal traffic and automated exports. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-007 | Must | Use the Standard plan for a production catalogue. | The Free plan lacks a service commitment for production discovery. | Confirm the deployed plan and supported service operations meet [your: availability target]. | `Standard`<br>Input `pricing_plan`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-center) |
| APIC-STD-008 | Must | Keep live request processing independent of catalogue availability. | A discovery outage could interrupt healthy runtime services. | Disable catalogue connectivity in a rehearsal and confirm existing clients can still call the gateway. | None | Approved exception only | Our choice |
| APIC-STD-014 | Must | Test discovery with the expected inventory size. | Growing catalogues can exceed plan limits or slow searches. | Check search latency and import capacity against [your: catalogue targets] with representative metadata. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-001 | Must | Retain synchronised definitions before removing an API Management source.<br>Applies when: A linked API Management source will be removed. | Removing the integration deletes its synchronised inventory. | Compare the export or upstream copy with every required version, environment and deployment before unlinking. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/api-center/synchronize-api-management-apis) |
| APIC-STD-009 | Must | Rehearse restoring the inventory into a separate service instance. | A content export alone omits service identity and access assignments. | Recreate service access, restore manual entries and compare synchronised entries with their original sources. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/api-center/backup-restore) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-010 | Must | Alert on stale synchronised records.<br>Applies when: A linked source populates the catalogue. | Developers may select an obsolete endpoint. | Update an upstream test definition and check that a missed refresh triggers an alert within [your: freshness limit]. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-011 | Must | Reject specifications containing credentials before publication. | Readers can copy secrets embedded in examples or request headers. | Submit a synthetic secret through each intake path and verify it never reaches the portal. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-012 | Must | Record an accountable publisher and lifecycle state for each version. | Unowned definitions can remain discoverable after retirement. | Sample both manual and synchronised entries for a current publisher, status and retirement decision. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-013 | Must | Review publication changes at the authoritative source. | Automatic synchronisation can publish unreviewed details. | Trace the displayed version to its approved upstream revision or manual publication record. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| APIC-STD-015 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| APIC-STD-016 | Should | Review the cost of each additional catalogue instance. | Duplicated inventories can add unnecessary service and support costs. | Compare the isolation requirement and usage with the cost of another instance. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| APIC-STD-001 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APIC-STD-002 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APIC-STD-003 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APIC-STD-004 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APIC-STD-005 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APIC-STD-006 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| APIC-STD-007 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center resilience test is recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| APIC-STD-008 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| APIC-STD-009 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| APIC-STD-010 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| APIC-STD-011 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center threat detection test is recorded. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| APIC-STD-012 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| APIC-STD-013 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| APIC-STD-014 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| APIC-STD-015 | [api-center](../../infra/terraform/modules/integration/api-center) | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/api-center/tests/requirements.tftest.hcl) | Verify deployed inventory tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| APIC-STD-016 | You set it | Not checked | [api-center-operations.md](../../architecture/runbooks/api-center-operations.md) | No API Center cost check is recorded. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 5 |
| Security | 6 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 2 |
