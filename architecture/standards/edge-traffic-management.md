---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Edge traffic management standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Edge traffic management.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-001 | Must | Choose the edge service according to the required protocol and inspection path. | DNS routing does not provide proxy inspection. | Record protocol, proxy or DNS selection and origin controls. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works) |
| EDGE-STD-002 | Must | Restrict public Front Door origin access to documented backend ranges plus required platform traffic.<br>Applies when: Front Door reaches the origin over a public path. | Unrestricted origin access can bypass the edge. | Inspect origin filtering against documented Front Door backend and required platform traffic. Test denial of unapproved direct traffic. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/frontdoor/origin-security) |
| EDGE-STD-003 | Must | Reject public origin requests without the authorised Front Door profile identifier.<br>Applies when: The public origin uses Front Door source filtering. | Shared Front Door addresses do not identify a particular profile. | Test authorised and different profile requests through origin restrictions. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/frontdoor/origin-security) |
| EDGE-STD-004 | Must | Check each origin's private connectivity support before choosing a private origin path.<br>Applies when: Private Front Door origins are required. | Unsupported combinations cannot provide intended access. | Record tier, origin type, region, approval and reachability tests. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-005 | Must | Restrict edge, domain, certificate and origin configuration changes to authorised roles. | A privileged change can redirect traffic or weaken inspection. | Review profile, DNS, certificate and origin permissions. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-006 | Must | Require approved TLS on applicable client and origin legs.<br>Applies when: The deployed service is an HTTP proxy carrying protected application traffic. | A protected client connection can leave the origin leg exposed. | Check protocol, certificate trust and origin identity on each leg. | None | Approved exception only | Our choice |
| EDGE-STD-007 | Must | Check certificate renewal before expiry of each edge certificate.<br>Applies when: The edge path uses TLS certificates. | Expired certificates interrupt connections. | Record ownership, renewal and a tested expiry alert. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-008 | Must | Configure health checks that represent service availability criteria. | Shallow probes can mark failed applications healthy. | Record normal, degraded and unavailable probe outcomes. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-009 | Must | Rehearse traffic failover against [your: edge recovery target]. | DNS caching or shared edge dependencies can delay recovery. | Record client recovery, cached DNS behaviour and healthy endpoint selection. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-010 | Must | Collect edge health, request and inspection telemetry where applicable. | Missing records obstruct incident diagnosis. | Verify supported logs and alerts at the monitored destination. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-011 | Must | Use prevention mode for production edge web application firewall policies required to block threats.<br>Applies when: A web application firewall is required. | Detection alone does not satisfy blocking. | Test safe malicious-pattern fixtures and valid requests. | `Prevention`<br>Input `edge_waf_mode`<br>Our choice: Use blocking after controlled tuning. | Time-bound tuning in detection mode requires a risk owner, monitoring and an agreed return to prevention. | Our choice |
| EDGE-STD-012 | Must | Disable edge caching on personalised or authenticated responses.<br>Applies when: Front Door serves personalised or authenticated content. | Cached responses can disclose data to other users. | Confirm caching is disabled and separate test identities cannot retrieve each other's data. | `false`<br>Input `personalised_route_caching`<br>Our choice: Prevent cross-user response reuse. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-caching) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-013 | Must | Use a supported Front Door tier for new deployments.<br>Applies when: Front Door is selected. | A retiring tier cannot be a new production baseline. | Inspect selected tier and migration plans for legacy profiles. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/frontdoor/origin-security) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-014 | Must | Review domain, routing and cache policy changes before release. | Incorrect changes can redirect traffic or disclose cached data. | Record reviewed diff, rollback plan and fresh origin and client tests. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDGE-STD-015 | Should | Review profile and traffic charges against [your: edge budget]. | Higher tiers or poor caching can increase cost. | Reconcile measured traffic, origin load and required features with the estimate. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| EDGE-STD-001 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | Scope: Front Door Standard/Premium and Traffic Manager. DNS routing does not provide proxy inspection. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| EDGE-STD-002 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EDGE-STD-003 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EDGE-STD-004 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| EDGE-STD-005 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EDGE-STD-006 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| EDGE-STD-007 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| EDGE-STD-008 | [edge-traffic-management](../../infra/terraform/modules/networking/edge-traffic-management) | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/edge-traffic-management/tests/baseline.tftest.hcl) | The plan checks the HTTPS probe and response range. Validate the site readiness contract and observe DNS during a failure. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| EDGE-STD-009 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| EDGE-STD-010 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| EDGE-STD-011 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| EDGE-STD-012 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| EDGE-STD-013 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| EDGE-STD-014 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| EDGE-STD-015 | You set it | Not checked | [edge-global.md](../../architecture/patterns/networking/edge-global.md), [edge-traffic-management.md](../../architecture/runbooks/edge-traffic-management.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 11 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 4 |
