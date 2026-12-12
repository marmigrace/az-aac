---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Arc-enabled servers standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Arc-enabled servers.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-003 | Must | Use an Arc private link scope for supported management traffic. | A public management path may bypass approved routing. | Check name resolution from each connected site. Test Arc traffic separately from Entra ID and Azure Resource Manager access. | `true`<br>Input `private_link_enabled`<br>Our choice: Keep supported management traffic on approved private paths. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/private-link-security) |
| ARCS-STD-004 | Must | Restrict outbound agent traffic to required service destinations. | An Arc private link scope leaves some dependencies on separate routes. | Test registration, token renewal and approved extensions through the chosen routes. Verify unrelated destinations fail. | None | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/private-link-security) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-005 | Must | Use dedicated onboarding credentials with only registration permissions. | An overprivileged enrolment credential can change existing servers. | Compare effective rights with the Azure Connected Machine Onboarding role at the intended scope. Check expiry and revocation. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/security-onboarding) |
| ARCS-STD-006 | Must | Grant machine identities only the Azure permissions needed by authorised host accounts. | A local process could misuse broad cloud permissions. | Review token access groups and role assignments. Verify an unapproved local account cannot retrieve a token. | Empty list<br>Input `machine_role_assignments`<br>Our choice: Require a separate decision for every grant. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/managed-identity-authentication) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-007 | Must | Require trusted encrypted connections for agent traffic. | An untrusted proxy could expose management traffic. | Check certificate validation and negotiated transport protection from the host through its configured egress path. | None | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/network-requirements) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-011 | Must | Keep a local administration path independent of Arc. | A network outage can otherwise prevent incident response. | During a simulated disconnection, verify an authorised operator can still administer the machine through the approved local path. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-012 | Must | Rehearse recovery of host management after a server rebuild. | A restored host can inherit invalid credentials or duplicate a live identity. | Restore a test server from its host backup. Verify unique registration, intended grants, extension state and monitoring. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-013 | Must | Alert on disconnection beyond [your: management outage limit]. | A disconnected machine can miss management actions. | Confirm a controlled interruption produces an alert with the server, last contact and responsible operator. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-008 | Must | Limit extensions to a local list of approved publishers and types.<br>Applies when: The server uses full agent mode. | An unrestricted extension can perform privileged actions on the host. | Compare installed extensions with the local list and verify a disallowed test extension is refused. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/azure-arc/servers/security-extensions) |
| ARCS-STD-009 | Should | Use Monitor mode on hosts that only need monitoring.<br>Applies when: The server needs monitoring only and the managed extension list covers its requirements. | Full control exposes capabilities the monitoring team does not need. | Inspect the managed extension list and confirm remote connectivity is disabled. | `Monitor`<br>Input `monitor_only_agent_mode`<br>Our choice: Limit unnecessary host management features. | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/security-machine-configuration) |
| ARCS-STD-010 | Must | Enable Defender for Servers on eligible Arc machines.<br>Applies when: The server configuration supports Defender for Servers. | An unmanaged protection gap can leave a compromised host undetected. | Compare covered machines with the Arc inventory and confirm protection status reaches the security operator. | `true`<br>Input `defender_for_servers`<br>Our choice: Cover supported servers outside Azure. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/defender-for-cloud/plan-defender-for-servers-select-plan) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-001 | Must | Keep Arc registration out of reusable machine images.<br>Applies when: The organisation creates reusable images. | Cloned agents can report under the same Azure resource identity. | Check two test deployments from the image receive distinct resource identities only after individual onboarding. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/azure-arc/servers/agent-overview) |
| ARCS-STD-002 | Must | Check host eligibility and data location before onboarding. | A registration can route management data outside the agreed boundary. | Compare host support, target subscription, location and data flows with approved residency and service requirements. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-014 | Must | Test agent and extension updates on a pilot group before wider deployment. | An incompatible update can disrupt management across sites. | Check support dates and pilot results for connectivity, extension operation and recovery before rollout. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCS-STD-015 | Must | Check resource and spending limits before activating paid management services. | An additional agent can consume host capacity and raise recurring charges. | Compare measured host overhead and projected charges with approved limits for the server group. | None | Approved exception only | Our choice |
| ARCS-STD-016 | Must | Tag each eligible Arc machine at creation under GR-003. | Missing ownership obscures connected server costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ARCS-STD-001 | You set it | Not checked | None | No clone identity test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| ARCS-STD-002 | You set it | Not checked | None | No host onboarding record exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| ARCS-STD-003 | You set it | Not checked | None | No private routing test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ARCS-STD-004 | You set it | Not checked | None | No route inventory has been tested. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| ARCS-STD-005 | You set it | Not checked | None | No onboarding permission test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ARCS-STD-006 | You set it | Not checked | None | No local token access test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ARCS-STD-007 | You set it | Not checked | None | No host certificate check exists. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ARCS-STD-008 | You set it | Not checked | None | No extension restriction test exists. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ARCS-STD-009 | You set it | Not checked | None | No mode test exists. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ARCS-STD-010 | You set it | Not checked | None | No coverage report exists. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ARCS-STD-011 | You set it | Not checked | None | No disconnected administration exercise exists. | [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| ARCS-STD-012 | You set it | Not checked | None | No recovery exercise covers host and registration. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ARCS-STD-013 | You set it | Not checked | None | No disconnected state alert has been tested. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ARCS-STD-014 | You set it | Not checked | None | No pilot update evidence exists. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ARCS-STD-015 | You set it | Not checked | None | No cost and capacity assessment exists. | [CO:04](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/set-spending-guardrails), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| ARCS-STD-016 | You set it | Not checked | None | No cost report ties connected server charges to approved tag values. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 11 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 1 |
