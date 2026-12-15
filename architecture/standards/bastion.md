---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Bastion standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Bastion.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-001 | Must | Use a dedicated subnet named AzureBastionSubnet for a dedicated Bastion host. | Incorrect subnet placement prevents deployment. | Inspect subnet name, network, resource group and dedicated use. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings) |
| BAS-STD-002 | Must | Use an AzureBastionSubnet of /26 or larger for a new dedicated host. | A smaller subnet cannot meet current deployment requirements. | Inspect the prefix before deployment. | `/26`<br>Input `bastion_subnet_prefix_size`<br>Our choice: Starting size for a new dedicated host. Reserve more space for required scale. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings) |
| BAS-STD-003 | Must | Configure the complete required Bastion NSG rule set when an NSG is attached. | Omitted platform rules can prevent connections or updates. | Compare effective rules with current service requirements and exercise a fresh session. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/bastion-nsg) |
| BAS-STD-004 | Must | Restrict target management ports to approved administration paths. | An unrestricted management port bypasses Bastion. | Test Bastion access and confirm unauthorised direct SSH or RDP connections fail. | None | Approved emergency access has restricted sources, an owner, expiry and monitoring. | Our choice |
| BAS-STD-005 | Should | Use private-only Bastion where the administration workflow supports it.<br>Applies when: Private-only supports the required workflow. | A public host increases external exposure. | Record private client routing, Premium SKU, supported client method and session test. | None | A public host requires justification and the applicable GR-001 exception. | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/private-only-deployment) |
| BAS-STD-006 | Must | Use a static Standard public IP for a dedicated publicly accessible Bastion deployment.<br>Applies when: The selected dedicated configuration requires a public IP. | An incompatible IP prevents deployment. | Inspect public IP SKU and allocation before deployment. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-007 | Must | Restrict Bastion access and target sign-in rights to approved administrator roles. | Host access must not grant unrestricted guest privileges. | Review direct and inherited host, VM and guest roles and test denied access. | None | Approved exception only | Our choice |
| BAS-STD-008 | Should | Use time-limited administrator access instead of standing privileged assignments. | Standing access extends the period of credential misuse. | Inspect activation, expiry and inherited assignments. | None | A documented emergency identity has controlled access and monitoring. | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-009 | Must | Require approved encrypted administration protocols. | Unprotected traffic can disclose credentials and session data. | Test selected client and target transport, certificate trust and permitted protocol. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-010 | Must | Choose host SKU, zone placement and capacity against [your: concurrent session and availability targets]. | An undersized host can block shared administration. | Record feature support, regional zone options and session load tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-011 | Must | Rehearse an approved administrative access recovery path. | A failed host can prevent operators recovering workloads. | Record a host outage exercise and evidence of restricted alternative or restored access. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-012 | Must | Collect Bastion audit logs at an approved destination. | Unrecorded sessions and configuration changes obstruct investigation. | Verify a session and host configuration change produce usable records. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-013 | Must | Check recording compatibility before relying on Bastion session recording.<br>Applies when: Recording is required. | Unsupported clients or storage can leave privileged activity unrecorded. | Retrieve a recording using the exact client, authentication and storage configuration or record an approved alternative. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/session-recording) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-014 | Must | Review SKU and client feature support before changing Bastion. | A tier or client change can remove required access features. | Record feature compatibility, regional support and migration conditions. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-015 | Must | Plan a replacement outage before converting regular Bastion to private-only.<br>Applies when: An existing regular host must become private-only. | The deployment cannot be converted in place. | Approve replacement and test alternative access before removing the existing host. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/bastion/private-only-deployment) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BAS-STD-016 | Should | Review host sharing and session capacity against [your: administration budget]. | Unnecessary hosts increase cost while excessive sharing increases the failure scope. | Compare SKU, host hours, recording storage and shared failure domains. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| BAS-STD-001 | [bastion](../../infra/terraform/modules/networking/bastion) | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl) | Scope: Dedicated Azure Bastion hosts for production administration. Developer is outside this proposed production baseline. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. Verify the existing named subnet remains dedicated to Bastion. | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| BAS-STD-002 | [bastion](../../infra/terraform/modules/networking/bastion) | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl) | Check the actual subnet prefix and available addresses before rollout. | [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning), [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| BAS-STD-003 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| BAS-STD-004 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| BAS-STD-005 | [bastion](../../infra/terraform/modules/networking/bastion) | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl) | Verify private connectivity and the supported administration workflow on the target network. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| BAS-STD-006 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| BAS-STD-007 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| BAS-STD-008 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| BAS-STD-009 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| BAS-STD-010 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| BAS-STD-011 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| BAS-STD-012 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| BAS-STD-013 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| BAS-STD-014 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| BAS-STD-015 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BAS-STD-016 | You set it | Not checked | [bastion-operations.md](../../architecture/runbooks/bastion-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:14](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/consolidation), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 11 |
| Cost Optimization | 1 |
| Operational Excellence | 4 |
| Performance Efficiency | 3 |
