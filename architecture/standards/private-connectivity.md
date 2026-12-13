---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Private connectivity (Private Link, DNS) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Private connectivity (Private Link, DNS).

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-001 | Must | Choose a supported endpoint target subresource for each private service interface. | The wrong subresource does not provide the intended connection. | Record target, region, subscription, subnet and required service names. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview) |
| PSC-STD-002 | Must | Require explicit approval of each private endpoint connection. | An unintended connection cannot satisfy the access contract. | Inspect connection status and the service owner's approval record. | None | Approved exception only | Our choice |
| PSC-STD-003 | Must | Disable public access on the target service where a separate control supports it.<br>Applies when: The target has configurable public access. | A private endpoint does not eliminate the public service path. | Inspect service-specific public access settings and test access from an untrusted network. | `Disabled`<br>Input `target_public_access`<br>Our choice: Prefer private access when supported. | An approved GR-001 exception records necessary public flows, filtering and review. Record any applicable policy skip separately. | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview) |
| PSC-STD-004 | Must | Resolve each intended service name to the approved private endpoint from every client network. | Incorrect name resolution can select a public endpoint or fail access. | Record DNS answers from Azure, peered and on-premises clients as applicable. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration) |
| PSC-STD-005 | Should | Use a DNS zone group for supported endpoint records.<br>Applies when: The service supports zone groups and the DNS owner approves their lifecycle. | Manual records can diverge from endpoint changes. | Inspect the zone group and record ownership against the DNS design. | `true`<br>Input `use_dns_zone_group`<br>Our choice: Prefer lifecycle-managed records when supported. | Record why | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration) |
| PSC-STD-006 | Must | Enable applicable private endpoint subnet policies where network rules or routing controls are required.<br>Applies when: The path relies on NSG or route-table enforcement. | Disabled policies can leave intended controls ineffective. | Inspect policy mode and routes, then run positive and negative tests. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/disable-private-endpoint-network-policy) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-007 | Must | Restrict endpoint approval and DNS configuration changes to authorised roles. | Privileged changes can connect an unintended target or redirect clients. | Review endpoint, zone, link and resolver permissions at actual scopes. | None | Approved exception only | Our choice |
| PSC-STD-008 | Must | Require target-service authentication on private endpoint connections. | Network access does not authorise access to service data. | An authorised caller succeeds and an unauthorised identity is denied from the same network. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-009 | Must | Require the target service's approved encrypted transport over private connections. | Private routing is not proof of encryption. | Test the protocol against the target standard or documented GR-002 exception. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-010 | Must | Review endpoint, resolver and target failure domains against [your: availability target]. | A reachable endpoint does not prove DNS or target health. | Document redundancy, regional dependencies and failure scenarios. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-011 | Must | Rehearse restoration of private service connectivity with its DNS configuration. | Endpoint replacement can change addresses and records. | Restore reviewed configuration, resolve the name and test service access and public denial. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-012 | Must | Monitor endpoint connection state and representative client name resolution. | Connection or DNS changes can interrupt access. | Demonstrate alerting for connection-state change and failed resolution. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-013 | Must | Review unexpected private endpoint approvals and DNS record changes. | Unauthorised connections or redirected names can expose traffic. | Demonstrate detection and investigation of a test change. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-014 | Must | Review target support and resolver limits before a service or provider upgrade. | Changed capabilities or quotas can prevent onboarding. | Record current target, region, DNS and provider compatibility. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-015 | Must | Plan DNS record recovery before deleting or replacing an endpoint with a DNS zone group. | Endpoint deletion removes records managed by its zone group. | Review affected names, owners and restoration steps, then test resolution. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns-integration) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PSC-STD-016 | Should | Review endpoint and DNS charges against [your: private connectivity budget]. | Duplicated endpoints and resolvers increase shared costs. | Reconcile endpoint inventory, queries and allocation with the cost model. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| PSC-STD-001 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/private-endpoint/tests/baseline.tftest.hcl), [main.tf](../../infra/terraform/modules/networking/private-endpoint/main.tf) | The mock plan covers only the registry subresource for Azure Container Registry. Verify target support, tier, subscription and resource ownership. Target authorisation and encryption remain service-specific. Full source review and acceptance remain open. Match the connection target ID, group ID and private DNS zone against the selected service and tier. The supplied module only targets the registry group. Verify other groups separately, including both dfs and blob for Data Lake. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| PSC-STD-002 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/private-endpoint/tests/baseline.tftest.hcl) | The mock plan checks a manual connection request. Confirm the registry owner approved the exact connection and test pending and rejected requests separately. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PSC-STD-003 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PSC-STD-004 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/private-dns-zone/tests/baseline.tftest.hcl) | The mock plan checks explicit resolution links only. Check that the separate registry endpoint request has approval and the expected records. Verify each client lookup against the approved endpoint. Neither a planned link nor this test proves name resolution. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:02](https://learn.microsoft.com/en-us/azure/well-architected/reliability/identify-flows) |
| PSC-STD-005 | You set it | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/networking/private-endpoint/tests/baseline.tftest.hcl) | The mock plan checks a single registry zone group using a supplied zone ID. Verify actual record ownership, addresses, client lookups and safe cleanup with the DNS owner. | [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| PSC-STD-006 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PSC-STD-007 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| PSC-STD-008 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| PSC-STD-009 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| PSC-STD-010 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis), [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| PSC-STD-011 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| PSC-STD-012 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| PSC-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| PSC-STD-014 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| PSC-STD-015 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| PSC-STD-016 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 6 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 6 |
| Performance Efficiency | 2 |
