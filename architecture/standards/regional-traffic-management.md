---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-03-13
---

# Regional traffic management standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Regional traffic management.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-001 | Must | Choose regional ingress according to protocol and required inspection. | A transport load balancer cannot replace application inspection. | Record listener protocol, routing and web inspection requirements. | None | Approved exception only | Our choice |
| RT-STD-002 | Should | Use an internal frontend where approved clients can reach it privately. | An unnecessary public listener exposes the service. | Review frontend addressing and permitted client paths. | `Internal`<br>Input `regional_frontend_type`<br>Our choice: Prefer private ingress where compatible. | A documented public ingress requirement has GR-001 approval, network filtering and a DDoS assessment. | Our choice |
| RT-STD-003 | Must | Restrict backend access to the approved frontend or client path. | Direct backend connections can bypass inspection. | Test denied direct access for proxy ingress and permitted source paths for transport load balancers. | None | Approved exception only | Our choice |
| RT-STD-004 | Must | Restrict health probe and listener access to documented service-required traffic. | Blocked probes can make healthy backends unavailable. | Review required probe sources, listener ports and separate platform management rules. Test healthy probe and permitted client connectivity. | None | Approved exception only | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-005 | Must | Restrict frontend, backend and web application firewall configuration changes to authorised roles. | A privileged change can expose traffic or remove blocking. | Review assignments and separation of security policy ownership. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-006 | Must | Require approved encrypted transport on applicable regional ingress legs. | TLS termination alone does not secure onward traffic. | Test client and backend legs for proxies or endpoint encryption for pass-through traffic. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-007 | Must | Configure Application Gateway health probes that reflect intended backend service health.<br>Applies when: Application Gateway is deployed. | A false healthy result can send clients to failed servers. | Inject backend failure and observe routing and recovery. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-probe-overview) |
| RT-STD-008 | Must | Test flow behaviour during backend failure on Standard Load Balancer.<br>Applies when: Standard Load Balancer is deployed. | Established flows and new connections respond differently to probe failure. | Observe new and existing TCP and UDP behaviour as applicable. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview) |
| RT-STD-009 | Must | Choose zone placement with backend capacity against [your: availability and throughput targets]. | A resilient frontend cannot compensate for unavailable backends. | Record zone support, backend placement, failure scenarios and load tests. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-010 | Must | Rehearse frontend and backend recovery against [your: regional recovery target]. | A valid configuration does not establish recovery time. | Record failure injection, drain or reconnection behaviour and measured recovery. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-011 | Must | Collect regional frontend health and applicable request telemetry. | Incomplete telemetry prevents timely diagnosis. | Verify backend health, logs, metrics and tested alerts reach the approved destination. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-012 | Must | Use prevention mode for production Application Gateway web application firewall policies required to block threats.<br>Applies when: Application Gateway WAF is the required inspection control. | Detection mode logs threats without blocking requests. | Run safe fixtures to verify blocking and valid traffic acceptance. | `Prevention`<br>Input `regional_waf_mode`<br>Our choice: Use blocking after controlled tuning. | Time-bound detection tuning has approved risk, monitoring and an exit date. | [Our choice](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/ag-overview) |
| RT-STD-013 | Must | Review DDoS protection for each publicly exposed frontend.<br>Applies when: A public frontend is deployed. | Internet-facing services can be affected by denial of service. | Record eligibility, selected protection and residual risk for each public address. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-014 | Must | Review supported gateway, load balancer and ruleset versions before changes. | Unsupported tiers or rulesets can prevent deployment or weaken protection. | Record current support, provider compatibility and migration path. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-015 | Must | Review listener, certificate and backend changes against the approved traffic contract. | Incorrect changes can interrupt existing client connections. | Record reviewed diff, rollback steps, probes and allowed and denied tests. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RT-STD-016 | Should | Review frontend capacity and traffic processing against [your: regional traffic budget]. | Excess capacity costs more while undersizing causes failures. | Reconcile actual charges and load tests with the tier and scaling configuration. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| RT-STD-001 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | Scope: Application Gateway WAF v2 for applicable HTTP(S) inspection and Standard Load Balancer for transport-layer distribution. Sampled source review only. Full factual review, independent acceptance and implementation verification remain open. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| RT-STD-002 | [regional-traffic-management](../../infra/terraform/modules/networking/regional-traffic-management) | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/networking/regional-traffic-management/tests/baseline.tftest.hcl) | Verify private routes and authorised client reachability to the internal frontend. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| RT-STD-003 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| RT-STD-004 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| RT-STD-005 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| RT-STD-006 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| RT-STD-007 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| RT-STD-008 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| RT-STD-009 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| RT-STD-010 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| RT-STD-011 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| RT-STD-012 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources), [SE:11](https://learn.microsoft.com/en-us/azure/well-architected/security/test) |
| RT-STD-013 | You set it | Not checked | None | No requirement-specific implementation or runtime verification established in this candidate review. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| RT-STD-014 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| RT-STD-015 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| RT-STD-016 | You set it | Not checked | [regional-traffic-management-operations.md](../../architecture/runbooks/regional-traffic-management-operations.md) | No requirement-specific implementation or runtime verification established in this candidate review. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 9 |
| Cost Optimization | 1 |
| Operational Excellence | 3 |
| Performance Efficiency | 3 |
