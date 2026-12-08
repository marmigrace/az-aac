---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Backup platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Management; data, identity, networking, security and governance dependencies |
| Owner | Platform service owner, unassigned |
| Last reviewed | Repository context, 2026-12-08; sources checked by the author on 2026-12-08; no independent design review recorded |

## Business need and platform outcome

The approved 30-topic programme and request (SRC-001) call for a reusable
backup platform architecture. The recommended outcome is a governed protection
and restore interface for platform consumers, not a workload recovery design.
The Microsoft guidance (SRC-003) identifies RPO, RTO, scope, retention and
vault ownership as backup strategy considerations. The author checked it on
2026-12-08; no independent design review is recorded.
The actual estate, sponsor, baseline and service outcomes are unverified.

## Applicability and boundaries

Use where consumers can identify protectable assets, owners, recovery needs
and retention obligations, and the recommended Azure service and vault choices
are verified for their asset types and regions. Other protection approaches
may be needed for unsupported or incompatible assets. Backup is not a
substitute for an independently designed and tested workload recovery plan,
replication or disaster recovery. Application consistency, restore sequencing,
legal requirements and workload acceptance belong to consumers.

Assume the landing zone, identity, network, incident service and cost
governance are externally provided. Consumers must supply asset inventory,
classification, change rate, recovery dependencies and authority to restore
or dispose. Platform and dependency owners must verify these inputs, service
support and operational capacity before selection; no existing protection
coverage or target state is evidenced.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Platform and workload owners request protection, review status and request authorised restores; operators manage vaults and policies. Interfaces, API versions and eligible assets TBD. | Platform and consumer owners; agreement missing. |
| Variants and prerequisites | Vault type, supported asset types, placement, isolation and policy variants require verification. Inventory, access, region, retention and recovery needs are consumer inputs. | Platform and workload owners; service support unverified. |
| Service expectations | Coverage, success rate, support hours, RPO, RTO, restore performance and retention are TBD; no SLO or support commitment. | Service and workload owners; agreement missing. |
| Ownership | Platform recommends vault and policy operations; consumers own protected assets and restore acceptance. Identity, network, governance and provider support boundaries remain external and unagreed. | All roles recommended, not assigned. |

## Requirements and traceability

SRC-001 supplies requested architecture scope, not approved enterprise
protection requirements. The following are design needs derived from the
request and SRC-003; criteria and authority need owner agreement. SRC-002 is
repository guidance, not evidence of enforcement.

| Source ID | Source | Verification |
| --- | --- | --- |
| SRC-001 | [Programme](../../../TODO.md) and public-safe task request | Programme agreed 2026-12-08; request is not a versioned requirements record. |
| SRC-002 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository source; scope and resource applicability need verification. |
| SRC-003 | [Azure Backup best practices](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices) | Checked by the author on 2026-12-08; no independent design review recorded. Covers RPO, RTO, scope, retention, vault ownership, storage replication default and lock-in, retention reduction and stopping protection. |
| SRC-004 | [Management domain register](../../capabilities/azure-domain-register.yaml) and [patterns](../../patterns/management/README.md) | Register v1; no Backup module or management pattern identified. |
| SRC-005 | [Secure by default in Azure Backup](https://learn.microsoft.com/en-us/azure/backup/secure-by-default) | Checked 2026-12-08. Covers enforced soft delete, its retention period and charges, in Azure public regions. |

| Requirement ID | Need and source | Acceptance criterion | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| BAK-REQ-001 | Define eligible assets, vault ownership and protection interfaces (SRC-001, SRC-003) | Inventory, interface versions and coverage TBD | Contract, BAK-DEC-001; no pattern | Onboarding and coverage tests missing; platform and consumer owners. |
| BAK-REQ-002 | Define and test recovery and retention (SRC-001, SRC-003) | RPO, RTO, restore scope and retention TBD | BAK-DEC-002; no pattern | Restore exercise and consumer acceptance missing; recovery owner. |
| BAK-REQ-003 | Protect backup data, management and restore paths (SRC-001, SRC-002) | Access, encryption and network criteria TBD; GR-001/002 apply by scope | BAK-DEC-003; no pattern | Access, path and encryption tests missing; security and network owners. |
| BAK-REQ-004 | Manage performance, capacity and cost (SRC-001, SRC-002) | Asset volume, change rate, restore throughput, budget and GR-003 values TBD | BAK-DEC-004; no pattern | Forecast, restore performance and cost reconciliation missing; finance and platform owners. |
| BAK-REQ-005 | Operate, monitor and trace protection and changes (SRC-001) | Alert routing, support, gates and evidence TBD | BAK-DEC-005; no pattern | Coverage, alert and change tests missing; operations and engineering owners. |

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| Requirements and BAK-DEC-001–005 | This design v0.1; request and sources above; enterprise source of truth unverified | BAK-REQ-001–005; platform owner to agree criteria and decision authority. |
| Pattern and component | SRC-004 register v1; no Backup pattern or component identified | BAK-REQ-001–005; engineering to define scope and revision. |
| Guardrails and controls | SRC-002 files, working-tree revision unverified; [control inventory](../../../infra/policy-as-code/README.md) | BAK-REQ-003–005; policy owner to establish applicable coverage. |
| Deployment, tests and evidence | No Backup root, test revision or results identified; [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold | BAK-REQ-001–005; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance,
revision and source of truth; links and IDs do not prove implementation.

## Platform architecture

### Topology and flows

**Diagram placeholder:** create a logical context view and, when
placement is agreed, a separate deployment view. Show recommended platform,
asset and trust boundaries, regions, vault and policy ownership, protection,
restore, management and alert flows, external dependencies and directions.
Editable source and render are pending; no diagram or deployment is evidenced.

Recommended logical flow, not an implementation:

1. A consumer supplies an asset inventory and approved objectives; the
   platform owner checks compatibility and configures the selected protection
   scope, vault and policy.
2. Protection transfers or captures data through a service-specific path into
   the protection boundary. Network, identity, region and consistency
   behaviour must be checked for each asset and vault type.
3. An authorised operator initiates a restore to an agreed destination;
   the consumer validates data, application consistency and recovery
   sequence. Source, destination and recovery authority are trust boundaries.
4. Operators manage protection and review status; alerts cross to an external
   incident service and responsible responders. Identity, governance,
   networking and cost management remain external dependencies.

No vault type, region, replication choice, immutable protection or restore
destination is assumed. Except where stated below, the selected service's
capabilities, limits and recovery behaviour remain unverified.

**Soft delete is enforced in Azure public regions** (SRC-005). You cannot
disable it for either vault type. Its retention period is 14 days by default and
can be extended to 180 days; you are charged for any period beyond 14 days.
Allow for this in offboarding, disposal dates and cost estimates. Behaviour in
other clouds is unverified.

**Choose vault storage redundancy before protecting anything.** Storage
replication defaults to geo-redundant (GRS), and the option cannot be changed
after you start protecting items (SRC-003). Accepting the default therefore
fixes both the cost and the redundancy of that vault. Applicability to each
vault type is unverified; assume it applies until checked.

**Two changes can destroy recovery points** (SRC-003):

- If retention is reduced, the affected recovery points are marked for pruning
  in the next clean-up job and then deleted.
- "Stop protection and delete backup data" removes the ability to restore the
  VM or to resume backup.

**Recommended:** keep backup data when stopping protection. Require explicit
authorisation from the data owner before reducing retention or deleting backup
data. Treat soft delete as a limited recovery window for deleted backup data,
not as a reason to relax that authorisation.

### Components, standards and interfaces

| Building block | Platform role and IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Protection scope and policies | Define eligible protection, BAK-REQ-001/002/005 | Inventory, policy inputs and management interface; supported combinations TBD | Platform and consumer; SRC-003, configuration unverified. |
| Vault and protected copies | Retention and recovery boundary, BAK-REQ-001–004 | Vault type, region, access, retention and restore interface require selection | Platform and recovery owners; SRC-003, capabilities unverified. |
| Restore destination and validation | Exercise recovery, BAK-REQ-002/003 | Authorised destination, workload dependencies and acceptance | Consumer and recovery owners; no restore evidence. |
| Identity, network, alerts and governance | Access, controls, incident routing and allocation, BAK-REQ-003–005 | External enterprise services and GR-001–003 | Dependency owners; configuration and tests missing. |

GR-001/002/003 are repository requirements where in scope. Separation of
privileged duties, tested restores and bounded policies are community design
recommendations, not Microsoft mandates. Service APIs, supported encryption,
access, endpoints and interoperability are unverified.

### Enterprise integration

| Area | Interface and responsibility boundary | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise owner provides placement and governance scopes; platform owner selects vault placement; consumers identify assets and regions. | [Landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is scaffold only. |
| Identity | Identity owner provides lifecycle and access process; platform scopes administration and restore; consumer authorises asset recovery. | Roles, separation and denied-access tests TBD. |
| Networking | Network owner supplies approved paths and DNS; platform and consumers validate service-specific connectivity. | GR-001 applies to relevant networks; [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended, not accepted. |
| Governance | Governance owner agrees scopes, tag values, policy and exceptions; platform maintains protection configuration. | Assignments, exception approval and coverage unverified. |
| Monitoring | Platform monitors protection and restore status; consumers own workload validation; incident service owner provides routing. | Alert integration, recipients, service hours and runbooks missing. |

## Technical design and decisions

All decisions are recommendations with no accountable decision-maker or acceptance
evidence. The [ADR catalogue](../../adrs/README.md) has relevant reliability,
data protection and cost candidates, not an accepted Backup ADR. Ask the
repository owner whether consequential choices need new ADRs.

| Decision ID | Requirements | Recommendation, rationale and trade-off | Status and owner |
| --- | --- | --- | --- |
| BAK-DEC-001 | BAK-REQ-001/004 | Group protection by agreed ownership, region, isolation and supported asset/vault combinations. Shared vaults can simplify operations but concentrate access and impact. | Recommended; platform owner TBD; support unverified. |
| BAK-DEC-002 | BAK-REQ-002/005 | Agree scope, RPO, RTO and retention per protection class and exercise restoration with consumers. More frequent protection or longer retention may increase cost. | Recommended; recovery owner TBD; SRC-003. |
| BAK-DEC-003 | BAK-REQ-003 | Separate privileged protection and restore duties, apply GR-001/002 to relevant paths and protect deletion or policy changes where supported. Soft delete is already enforced in Azure public regions (SRC-005); other controls and compatibility require verification. | Recommended; security owner TBD. |
| BAK-DEC-004 | BAK-REQ-004 | Forecast protected size, change rate, retention and recovery demand; attribute charges and review capacity. Estimates depend on service pricing and actual usage. | Recommended; finance and platform owners TBD. |
| BAK-DEC-005 | BAK-REQ-005 | Inventory coverage, monitor failures and route incidents; version changes and test recovery before handover. Operating effort increases. | Recommended; operations owner TBD. |

### Alternatives and variants

| Option | IDs | Fit and trade-off |
| --- | --- | --- |
| Shared vault boundary | BAK-REQ-001–004, BAK-DEC-001 | May simplify shared ownership; assess access, blast radius, cost and supported asset combinations. |
| Separate vault boundaries | BAK-REQ-001–004, BAK-DEC-001 | May fit isolation, region or ownership differences; adds configuration and operational overhead. |
| Other protection or replication service | BAK-REQ-001/002, BAK-DEC-001/002 | Assess for unsupported or different recovery needs; separate contract and design required. Replication alone is not assumed to meet retention needs. |

No exception is approved. Record scope, reason, residual risk, compensating
controls, accountable approver, review or expiry and evidence before reliance.

## Security and threat model

Assets include protected copies, policies, vault configuration, identities,
restore destinations and state. Flows cross workload, service, network,
operator and destination boundaries. This preliminary table is not a security
review; security owner must produce a threat model and risk acceptance. All
owners are unassigned.

| Risk ID and controls | Recommended mitigation and owner | Tests, residual risk and disposition |
| --- | --- | --- |
| BAK-RISK-001: unauthorised restore or disclosure, BAK-REQ-003, GR-001/002 | Scope access, encrypt approved paths and review destination authority; security and platform owners. | Denied restore, network and encryption tests missing; privileged misuse remains; acceptance unverified. |
| BAK-RISK-002: deletion or tampering of copies or policies, BAK-REQ-002/003/005 | Separate privileges, monitor changes and assess supported deletion safeguards; security and operations owners. | Capability and recovery tests missing; compromise may defeat controls; acceptance unverified. |
| BAK-RISK-003: incomplete, stale or unusable recovery, BAK-REQ-001/002/005 | Reconcile inventory, inspect failures and exercise restore with consumers; recovery owner. | Coverage, consistency and RPO/RTO evidence missing; undetected gaps remain; acceptance unverified. |
| BAK-RISK-004: retention or cost drift, BAK-REQ-002/004, GR-003 | Review retention, usage, effective tags and authorised disposal; finance and data owners. | Reconciliation and legal hold evidence missing; excess spend or data loss remains; acceptance unverified. |

## Pattern selection

| Requirements | Pattern and readiness | Platform fit and gap |
| --- | --- | --- |
| BAK-REQ-001–005 | [Management patterns](../../patterns/management/README.md): none documented or deployable | Vault, protection, restore and operational contract need patterns, constraints, tests and owners. |
| BAK-REQ-003 | [Network guidance](../../reference-architectures/networking/hub-spoke-landing-zone.md), design; ADR-0001 Recommended | Dependency only, not a selected or verified Backup endpoint pattern; service support and DNS need validation. |

## Well-Architected Framework and evidence

Platform-level assessment, not certification. SRC-003 provides strategy
context; the author checked it on 2026-12-08, with no independent design review
recorded. It is not evidence for all the recommendations below. The
other Microsoft Learn links were opened and checked 2026-12-08. Request an
evidence-verifier review of service behaviour, limits and regional support
before reliance.

| Pillar | IDs and design response | Trade-off and evidence gap | Guidance |
| --- | --- | --- | --- |
| Reliability | BAK-REQ-001/002, BAK-DEC-001/002: agree scope and exercise restore | RPO, RTO, regional recovery and consistency unverified | SRC-003 |
| Security | BAK-REQ-003, BAK-DEC-003: protect copies, access and restore paths | Control support and privileged recovery unverified | SRC-002, SRC-003 |
| Cost Optimization | BAK-REQ-004, BAK-DEC-004: estimate retention and usage | Rates, quantities and budget unverified | SRC-003 |
| Operational Excellence | BAK-REQ-005, BAK-DEC-005: monitor coverage and route failures | Runbook, support agreement and alert tests missing | SRC-003 |
| Performance Efficiency | BAK-REQ-002/004, BAK-DEC-002/004: measure backup and restore performance | Scale, throughput, concurrency and representative tests missing | SRC-003 |

## Operating model and consumer lifecycle

Roles and activities are recommended, not accepted.

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check service compatibility; set vault storage redundancy before first protection (default GRS, then fixed); agree vault, policy, access, alerting and allocation. | Supply asset inventory, classification, objectives, retention and restore authority. | Contract, coverage acceptance and runbook missing. |
| Operations | Review failed and missing protection, capacity, cost, changes and recovery exercises; coordinate incidents. | Validate recovered data and workload sequence; dependency owners maintain access and connectivity. | Support hours, escalation and exercise cadence TBD. |
| Change and transition | Assess impact on coverage, copies, interfaces and retention; version, communicate and test migration with rollback triggers. | Test recovery and approve workload change; dependency owners confirm compatibility. | Plan and approvals missing; reducing retention deletes recovery points at the next clean-up (SRC-003), so require data owner authorisation first. |
| Exceptions and deprecation | Record risk, approval and expiry; agree notice, support period and migration before retirement. | Authorised owner accepts risk and validates replacement recovery. | No exception, schedule or approval evidenced. |
| Offboarding | Remove access and protection only after authorised retention, hold, handover and disposal decisions. Stop protection with data retained unless deletion is authorised; deleting backup data prevents restore (SRC-003). Disposal is not immediate while soft delete retains the data (SRC-005). | Confirm legal obligations, restore or transfer needs and deletion authority. | Evidence and runbook missing. |

Recovery and retention assumptions: no numeric objective, schedule or period
is assumed. Owners must decide eligible assets, recovery point selection,
retention and disposal, restore destination and order, dependencies, exercise
frequency and success criteria. Confirm vault and policy configuration
recovery separately from restoring consumer data. Estimate costs from
protected size, change rate, retention, soft delete beyond 14 days, storage,
restore, network and operations as applicable; pricing, quantities, allocation and budget are
unverified. Validate the selected service's actual charging and recovery model.

## Deployment and guardrails

No Backup module, runnable root or Terragrunt entrypoint is identified. The
[register](../../capabilities/azure-domain-register.yaml) lists a planned
Monitor path, not a Backup component. The
[reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
is scaffolding only. Engineering must agree versions, inputs, region,
identity, backend/state ownership, access, recovery and transition; modules
must remain flat and independent, with cross-domain composition only in the
reference landing zone. Terragrunt must not bypass that boundary.

| Requirements | Pattern and component | Root, inputs and evidence |
| --- | --- | --- |
| BAK-REQ-001–005 | No management pattern or Backup component | Root and versions missing; inventory, vault type, region, access, retention, restore and cost inputs TBD. No test result or deployment; engineering owner. |

The [control inventory](../../../infra/policy-as-code/README.md) describes
ACR-scoped partial controls and VNet tag controls, not Backup coverage.
No relevant Backup-specific lifecycle controls were identified. File
existence does not demonstrate equivalent coverage or live enforcement.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| BAK-REQ-003, [GR-001](../../guardrails/GR-001-network-isolation.md): controlled network paths | Backup-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Flow, private support and DNS tests missing; network and policy owners. |
| BAK-REQ-003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption and transport | Backup-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Service encryption, endpoint and key evidence missing; security and policy owners. |
| BAK-REQ-004, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): taggable resources | Backup-specific check missing | Policy and tests missing | Definition and assignment for this design unverified | Tag support, values and attribution unverified; finance and policy owners. |

No local control test command, result, revision or live assignment evidence is
available for this design. Coordinate control implementation with the
repository owner and engineering; do not infer enforcement.

## Promotion gates and acceptance

Example gates only, subject to owner agreement:

| Gate | Evidence to obtain | Accountable reviewers and outcome |
| --- | --- | --- |
| Design | Scope, sources, traceability, contract and open risks reviewed. | Platform architecture owner; no acceptance recorded. |
| Architecture approval | Trade-offs, threat model, exceptions and ownership accepted separately. | Architecture, security, engineering and operations reviewers; all unverified. |
| Deployable | Versioned pattern, root, inputs, tests, guardrails and operational arrangements reviewed. | Engineering, security and operations reviewers; all unverified. |

Architecture approval is not deployability; deployability is not a live
deployment or control assignment. Environment-specific verification and
authorisation are separate, not prerequisites for general architecture
approval. No gate or reviewer acceptance has been agreed.

## Validation checklist

- [ ] Agree sourced requirements, criteria, provenance and traceability.
- [ ] Confirm contract, integrations, ownership and service expectations.
- [ ] Confirm each vault's storage redundancy before its first protected item.
- [ ] Confirm who can authorise retention reduction and backup data deletion.
- [ ] Review threat model, controls, tests and residual risk.
- [ ] Verify all five WAF assessments and product behaviour.
- [ ] Verify pattern, deployment root, lifecycle controls and evidence.
- [ ] Exercise onboarding, recovery, change and offboarding.
- [ ] Agree gates and collect separate dated reviewer acceptances.

## Open items

| ID | Related IDs | Gap and impact | Owner and action | Status |
| --- | --- | --- | --- | --- |
| BAK-OPEN-001 | BAK-REQ-001/002 | Inventory, contract, owners, RPO/RTO and retention missing; protection cannot be assessed. | Platform and consumer owners: agree scope and criteria; date TBD. | Open |
| BAK-OPEN-002 | BAK-DEC-001/002/003 | Vault, asset, region, deletion safeguards beyond enforced soft delete and restore capabilities unverified. | Architecture and evidence-verifier: check current Microsoft sources and document choices; date TBD. | Open |
| BAK-OPEN-003 | BAK-REQ-003/005 | Threat model, lifecycle controls and risk acceptance missing. | Security and policy owners: assess and test; date TBD. | Open |
| BAK-OPEN-004 | BAK-REQ-001–005 | Pattern, root, state, tests, runbooks and evidence absent. | Repository owner coordinate engineering and operations; date TBD. | Open |
| BAK-OPEN-005 | BAK-REQ-004 | Protected volume, pricing, budget and attribution unknown. | Platform and finance owners: estimate and reconcile; date TBD. | Open |
| BAK-OPEN-006 | BAK-REQ-005 | Diagram, shared traceability model, gate decisions and reviewer acceptance absent. | Repository owner: agree model and arrange views; reviewers record evidence; date TBD. | Open |

## Related artefacts and sources

- [Management pattern index](../../patterns/management/README.md);
  Backup service guide, selection guide and workload composition not identified.
- [ADR catalogue](../../adrs/README.md); no Backup-specific accepted ADR.
- [WAF pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars):
  opened and checked 2026-12-08.
- [Azure Backup best practices](https://learn.microsoft.com/en-us/azure/backup/guidance-best-practices):
  checked by the author on 2026-12-08; no independent design review recorded.
  The check covers the limited claims in SRC-003.
- [SRC-005] — [Secure by default in Azure Backup](https://learn.microsoft.com/en-us/azure/backup/secure-by-default):
  checked 2026-12-08.
