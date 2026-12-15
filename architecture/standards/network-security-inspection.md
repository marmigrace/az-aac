---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Network security and inspection (incl. NSG) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Network security and inspection (incl. NSG).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.

## Network

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-001 | Must | Record each permitted flow in a reviewed traffic matrix. | Broad rules expose unintended paths. | The matrix records source, destination, protocol, port, direction and owner. | Approved exception only | Our choice |
| NSI-STD-002 | Must | Restrict NSG rules to the approved traffic matrix. | Default rules can permit unintended lateral movement. | Compare effective subnet and interface rules with the matrix, including required platform flows. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) |
| NSI-STD-003 | Must | Deny unapproved new connections through the effective network security rules. | Permissive defaults can defeat segmentation. | Fresh connections from unapproved sources fail while required traffic succeeds. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) |
| NSI-STD-004 | Must | Route flows requiring inspection through the selected firewall or appliance.<br>Applies when: Inspection is required. | A direct route bypasses inspection. | Effective routes and firewall records match an approved test flow. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-firewall) |
| NSI-STD-005 | Must | Test return-path symmetry through the stateful inspection point.<br>Applies when: Stateful inspection is required. | Asymmetric routing can break connections or bypass inspection. | Correlate a connection with forward and return routes and appliance records. | Approved exception only | Our choice |
| NSI-STD-006 | Must | Check private endpoint subnet policies before relying on inspection.<br>Applies when: An endpoint path requires inspection. | Disabled policies can bypass intended controls. | Review endpoint-specific routes and policies, then correlate a denied flow with firewall logs. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/inspect-traffic-with-azure-firewall) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-007 | Must | Restrict security rule changes to authorised roles at the required scope. | Excessive write permissions can remove controls. | Review direct and inherited assignments against approved roles. | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-008 | Must | Require approved transport encryption on traffic paths. | Network isolation does not establish confidentiality. | Test negotiated encryption or document an approved GR-002 exception. | Approved exception only | Our choice |
| NSI-STD-009 | Must | Record an approved certificate trust design before enabling TLS inspection.<br>Applies when: TLS inspection is required. | Intercepted TLS can expose data or break clients. | Review trust distribution, exclusions, certificate rotation and compatibility tests. | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-010 | Must | Choose inspection redundancy and capacity from the required failure scenarios.<br>Applies when: Traffic uses shared inspection. | A saturated or unavailable inspection point interrupts shared traffic. | Record SKU limits, zone support, peak flows and measured failover behaviour. | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-011 | Must | Rehearse restoration of network security rules from reviewed configuration. | An incorrect restoration can reopen denied paths. | Record restoration and fresh allowed and denied connection results. | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-012 | Must | Collect network security telemetry at an approved destination. | Operators need evidence to investigate denied traffic and bypass. | Verify applicable flow and firewall logs arrive with approved retention. | Approved exception only | Our choice |
| NSI-STD-013 | Should | Alert on inspection health and capacity breaches.<br>Applies when: A firewall or appliance is deployed. | Capacity loss can make a correct path unavailable. | Test alert delivery for the agreed thresholds. | Record why | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-014 | Must | Enable threat protection features selected by the security risk assessment.<br>Applies when: The inspection service offers applicable threat protection. | Network rules alone do not detect every attack. | Record supported features and test detection or blocking. | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-015 | Must | Move existing NSG flow logging to virtual network flow logs before retirement.<br>Applies when: Existing NSG flow logs are present. | Retirement removes the logging resource and future collection. | Show replacement collection before removing legacy flow logs. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-016 | Must | Test a new connection after each security rule change. | Existing NSG connections can remain active after a rule is removed. | Record fresh positive and negative tests and the disposition of existing sessions. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| NSI-STD-017 | Should | Review firewall and telemetry charges against [your: network budget]. | Unmeasured inspection can create unexpected costs. | Compare actual charges, capacity and allocation with the approved cost model. | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| NSI-STD-001 | You set it | Not checked | None | Scope: NSGs and Azure Firewall or network virtual appliances when inspection is required. Private endpoint policy and managed hub routing belong to companion standards. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NSI-STD-002 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/network-security-group/tests/baseline.tftest.hcl) | The mock plan checks the rule scope and its flow reference. The owner still needs to reconcile each rule with the approved matrix and check effective subnet and interface rules. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| NSI-STD-003 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/network-security-group/tests/baseline.tftest.hcl) | The mock plan checks explicit denials for the named peer ranges. Verify subnet association, wider network rules, required platform flows and fresh connections in Azure. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| NSI-STD-004 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/route-table/tests/baseline.tftest.hcl) | The mock plan checks the destination prefix and appliance next hop. The subnet owner must attach both tables and verify effective routes, peering and actual traversal. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NSI-STD-005 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/route-table/tests/baseline.tftest.hcl) | The paired tables model a return path to the same appliance address. Verify both effective paths and correlate a fresh session with firewall logs before claiming symmetry. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| NSI-STD-006 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| NSI-STD-007 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| NSI-STD-008 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| NSI-STD-009 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| NSI-STD-010 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/azure-firewall/tests/baseline.tftest.hcl) | The mock plan checks only a Standard virtual network firewall in the chosen region. The owner must verify zone support, address compatibility, capacity and failover against agreed scenarios. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| NSI-STD-011 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| NSI-STD-012 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NSI-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| NSI-STD-014 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/firewall-policy/tests/baseline.tftest.hcl) | The mock plan checks the Standard policy threat intelligence mode. The security owner still needs a risk decision, an attached policy, observed logs and a controlled test. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NSI-STD-015 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:10](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/enable-automation), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| NSI-STD-016 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| NSI-STD-017 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 13 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
