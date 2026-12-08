---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure cost management and allocation platform

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; not deployable |
| Version | 0.1 |
| Domain | Governance; finance, identity, management and security dependencies |
| Owner | Cost platform owner, unassigned |
| Last reviewed | Repository context 2026-12-08; no independent review |

## Business need and platform outcome

The approved programme requests a reusable Azure cost management and allocation
capability (COST-SRC-001). The recommended service gives platform and finance
teams a basis to review spending, budgets and allocation evidence. It does not
define a workload, invoice, chargeback agreement or actual cost. Existing
estate, finance sponsor, billing agreements, cost model and business outcomes
are unverified.

## Applicability and boundaries

Use where billing and resource owners can agree access, scope, allocation rules
and operational response. Billing hierarchy and resource governance hierarchy
are separate dependencies: their relationship and access must be established
locally, not assumed. Azure billing, identity, landing-zone, network, storage,
monitoring and finance systems are external dependencies. Workload owners
provide metadata and respond to their spending; finance owns financial rules
and reconciliation. General ledger integration, taxation and workload
optimisation designs are outside scope. Baseline, deployment topology, service
limits, billing agreement compatibility and regional availability are
unverified.

### Platform service contract

| Element | Recommended interface or gap | Owner and evidence |
| --- | --- | --- |
| Consumers | Finance, platform and workload owners review authorised cost data and alerts; operators manage configuration. Portal/API/export interfaces and versions, access and eligibility are TBD. | Finance and platform owners; agreement missing. |
| Variants and prerequisites | Central reporting with delegated views or separate reporting are candidates. Consumers supply scope, ownership, classification, allocation and response contacts; billing access and data destinations are external. | Finance, billing and consumer owners; scope and capability unverified. |
| Expectations | Data freshness, reconciliation tolerance, reporting cadence, support, availability, recovery and alert response are TBD. No service target or budget is agreed. | Service and finance owners; evidence missing. |
| Responsibilities | Platform recommends shared configuration and protected reporting; finance agrees allocation and reconciliation; consumers maintain metadata and respond. Provider support boundary TBD. | Roles recommended, not assigned. |

## Requirements and traceability

Requirements are design needs derived from the programme, not approved
enterprise requirements. Acceptance criteria and authority require agreement.

| Source ID | Source and provenance | Status |
| --- | --- | --- |
| COST-SRC-001 | [Programme](../../../TODO.md) and task request | Programme agreed for delivery 2026-12-08; request is not a versioned requirements record. |
| COST-SRC-002 | [Domain register](../../capabilities/azure-domain-register.yaml) v1 and [governance patterns](../../patterns/governance/README.md) | Planned module paths; no governance pattern. |
| COST-SRC-003 | [Guardrails GR-001, GR-002 and GR-003](../../guardrails/) | Repository requirements; applicability depends on selected resources and paths. |
| COST-SRC-004 | [Cost Management and Billing overview](https://learn.microsoft.com/en-us/azure/cost-management-billing/cost-management-billing-overview) | Checked during authoring on 2026-12-08; billing scopes, budgets, alerts, exports, and the effect of moving a subscription. No independent verifier review. |
| COST-SRC-005 | [Allocate costs](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/allocate-costs) | Checked 2026-12-08 for allocation rule eligibility and limits. |
| COST-SRC-006 | [Understand Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data) | Checked 2026-12-08 for tags and historical data. |
| COST-SRC-007 | [Create and manage budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) | Checked 2026-12-08 for budget behaviour and timing. |

| Requirement | Source and design response | Acceptance and validation gap |
| --- | --- | --- |
| COST-REQ-001 | Offer scoped cost review, budgets, alerts and export interfaces (001, 004); COST-DEC-001. | Eligible scopes, interface versions and response criteria TBD; billing and platform owners test access and delivery. |
| COST-REQ-002 | Support transparent allocation and reconciliation (001, 003); COST-DEC-002 and GR-003. | Rules, value catalogue, treatment of unallocated and shared costs, and tolerances TBD; finance signs off and reconciles. |
| COST-REQ-003 | Protect financial data and management paths (001, 003); COST-DEC-003, GR-001/002 conditionally. | Classification and permitted access TBD; security and network owners test paths and data access. |
| COST-REQ-004 | Operate and recover reporting (001); COST-DEC-004. | Freshness, availability, retention, recovery and response targets TBD; operations to exercise failure and recovery. |
| COST-REQ-005 | Manage scale, platform cost and evidence (001–003); COST-DEC-005. | Volume, limits, cost, controls and versioned test criteria TBD; engineering and finance to assess. |

Source numbers in the table abbreviate the `COST-SRC-` IDs. All requirements
map to the pattern and deployment gaps below.

| Record | Version, provenance and source of truth | Related IDs and owner action |
| --- | --- | --- |
| COST-REQ-001–005 and COST-DEC-001–005 | This design v0.1; enterprise authority and canonical record unverified. | Platform and finance owners to agree criteria and decision rights. |
| Pattern and component | COST-SRC-002 register v1; planned cost-management-export path, no pattern. | All requirements; engineering to identify implementation and version. |
| GR-001–003 and controls | COST-SRC-003 and [control inventory](../../../infra/policy-as-code/README.md); working-tree revision unverified. | COST-REQ-002/003/005; policy owner to assess coverage. |
| Deployment, tests and evidence | No cost platform deployment root, tested revision or results identified. | All requirements; engineering and operations to supply evidence. |

No shared machine-readable traceability model or agreed canonical
cross-artefact record was identified. Repository owner to confirm provenance
and revisions; links and IDs do not prove enforcement or approval.

## Platform architecture

### Topology and flows

**Diagram placeholders:** a context and allocation-flow view for platform and
finance architects, followed by a deployment view when scopes and placement
are agreed. Show billing and resource-scope boundaries, authorised users,
recommended reporting and export, data destination, downstream finance system,
identities and trust transitions. Editable source and rendered figure are
missing; no visual inspection has occurred.

Recommended flow: authorised reviewers access cost information at agreed billing
or other supported scopes. Operators configure budgets, alerts and exports
where supported (COST-SRC-004); alerts go to agreed responders and exports to
an operator-provided protected destination. A separately governed allocation
process combines cost records with approved ownership metadata and rules,
then supplies reports to finance and consumers for reconciliation. Access,
scope support, delivery, data completeness and integration are unverified.
The allocation process is a design recommendation, not a claim that Azure
automatically allocates every charge.

### Components, standards and interfaces

| Building block | Role and requirement | Interface, dependency and owner gap |
| --- | --- | --- |
| Cost and billing scope | Cost review, COST-REQ-001/002. | Billing agreement, scope and authorised access supplied by billing owner; coverage and version TBD. |
| Budgets and alerts | Spending visibility and response, COST-REQ-001/004. | Thresholds, recipients, delivery and response agreed locally. **Budgets do not cap spend:** resources are not affected and consumption is not stopped. Alerts lag: cost data arrives within 8 to 24 hours and budgets are evaluated every 24 hours (COST-SRC-007). |
| Export and destination | Reporting input, COST-REQ-001/003/004. | Format, cadence, retention, storage, network and encryption selected by operator; service support unverified. |
| Allocation catalogue and reconciliation | Map charges to agreed owners, COST-REQ-002/005. | Finance supplies rules, approved values, treatment of shared and unattributed costs and reconciliation evidence. |
| Identity and operations | Access, change and monitoring, COST-REQ-003–005. | External enterprise services, access reviews, recovery and incident tooling TBD. |

### Enterprise integration

| Area | Boundary and responsibility | Evidence or gap |
| --- | --- | --- |
| Landing zone | Resource hierarchy and inventory supplied by landing-zone owners; finance maps to billing scope. | Hierarchy correspondence and coverage unverified. |
| Identity | Identity and billing owners grant appropriate access; platform and finance define access needs. | Role support, least privilege and reviews unverified. |
| Networking | Network owner supplies paths to selected destinations and consumers. | Apply GR-001 where relevant and supported; endpoint capabilities and DNS unverified. |
| Governance | Policy and resource owners maintain tag quality; finance agrees catalogue, shared-cost rules and exceptions. | No tag value catalogue, enforcement or allocation approval evidenced. |
| Monitoring | Operations and finance define alert recipients, failure detection and escalation. | Delivery, retention, routing and response evidence missing. |

## Technical design and decisions

All decisions below are community recommendations, not Microsoft requirements or
accepted ADRs. The [ADR catalogue](../../adrs/README.md) lists cost allocation,
hierarchy and identity as candidates; no governance ADR is recorded.
[ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md) is Recommended
and applies only where a relevant network dependency is selected.

| Decision | Requirements | Recommendation, rationale and trade-off | Owner and status |
| --- | --- | --- | --- |
| COST-DEC-001 | 001/004 | Scope reporting and budgets to agreed accountable owners; test alert delivery. Fine granularity improves accountability but increases administration. | Billing and platform owners; recommended. |
| COST-DEC-002 | 002 | Maintain versioned allocation rules and explicit unallocated and shared-cost treatment; reconcile to an agreed source. Detailed allocation adds effort and can mislead if data is incomplete. | Finance owner; recommended, values and methodology unapproved. |
| COST-DEC-003 | 003 | Classify reports and restrict readers, export destinations and paths; test access and protection. Isolation adds operational overhead. | Security and data owners; recommended. |
| COST-DEC-004 | 004 | Monitor exports and alerts, retain recoverable configuration and exercise recovery and reconciliation. Recovery of missed data depends on source availability and is unverified. | Operations and finance owners; recommended. |
| COST-DEC-005 | 005 | Assess data volumes, service limits, destination costs and guardrail evidence before expanding scope; no assumed capacity target. | Engineering and finance owners; recommended. |

Requirement numbers abbreviate `COST-REQ-` IDs. Record exceptions with
scope, rationale, risk, compensating controls, owner, approval and review or
expiry. No exception or allocation rule is approved here.

### Alternatives and variants

| Option | Requirement and decision | Fit and trade-off |
| --- | --- | --- |
| Central reporting with delegated access | COST-REQ-001/002/003, COST-DEC-001/003 | Recommended option for common reconciliation; increases central access and dependency risk. |
| Separate scope-specific reporting | COST-REQ-001/002, COST-DEC-001/002 | Suits different ownership or isolation; duplicates configuration and reconciliation. |
| Tag-led allocation with explicit mappings | COST-REQ-002, COST-DEC-002 | Useful where metadata is reliable; unsupported or untagged charges and shared costs need agreed mappings. |
| Native Cost Management allocation rules and tag inheritance | COST-REQ-002, COST-DEC-002 | Assess before building separate allocation processing (COST-SRC-005). Allocation rules need an Enterprise Agreement or Microsoft Customer Agreement and do not support purchases, including reservations and savings plans. |
| Manual finance reconciliation | COST-REQ-002/004, COST-DEC-002/004 | Useful as a fallback or for small scope; labour-intensive and requires independent review. |

## Security and threat model

No threat model or risk acceptance is evidenced. Security and finance owners
must assess cost records, allocation rules, exports, alerts and identities,
including billing-to-reporting and reporting-to-finance trust boundaries.

| Risk | Requirement and control | Recommended mitigation and owner | Evidence and residual risk |
| --- | --- | --- | --- |
| COST-RISK-001: unauthorised cost data disclosure | COST-REQ-003; GR-001/002 where applicable | Restrict access and destinations; protect transport and stored exports. Security, network and data owners. | Access and path tests missing; residual risk and acceptance TBD. |
| COST-RISK-002: incorrect or manipulated allocation | COST-REQ-002/005; GR-003 | Review rule changes, metadata and reconciliation, including unattributed charges. Finance and resource owners. | Rule approval and reconciliation evidence missing; inaccurate data may remain. |
| COST-RISK-003: missing export or alert | COST-REQ-001/004 | Monitor delivery, escalate failures and reconcile gaps; operations and finance. | Failure and recovery tests missing; response and residual risk ownership TBD. |

## Pattern selection

The [governance pattern catalogue](../../patterns/governance/README.md) has no
documented or deployable patterns. COST-REQ-001–005 have no selected golden
component. The cost-management-export module is planned in COST-SRC-002;
engineering must define scope, inputs, tests and compatibility before use.

## Well-Architected Framework and evidence

Platform lens only, not certification. COST-SRC-004 supports the core
capabilities described, not the allocation methodology or recommendations.
Other product behaviour, limits and availability require primary-source
verification. The
[Microsoft WAF pillar overview](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
is a framework reference; it was opened and checked 2026-12-08.

| Pillar | Requirement and decision | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | COST-REQ-004, COST-DEC-004 | Recovery and reconciliation reduce reporting gaps; export replay and recovery objectives unverified. |
| Security | COST-REQ-003, COST-DEC-003 | Restricted cost access improves confidentiality but can impede consumer reporting; access tests missing. |
| Cost Optimization | COST-REQ-002/005, COST-DEC-002/005 | Allocation and budgets aid review but add processing and operating costs; no estimate or allocation agreement. |
| Operational Excellence | COST-REQ-001/004, COST-DEC-001/004 | Clear alert and reconciliation ownership reduces ambiguity; runbooks and responders missing. |
| Performance Efficiency | COST-REQ-005, COST-DEC-005 | Reporting cadence and volume affect freshness and processing; limits and measurements missing. |

No cost-specific service guide is identified in the [service guide index](../../service-guides/README.md).

## Operating model and consumer lifecycle

| Activity | Recommended platform responsibility | Consumer or dependency responsibility; gap |
| --- | --- | --- |
| Onboarding | Establish eligible scopes, access, reporting and alert interfaces; test delivery. | Billing and finance owners approve access and rules; consumers provide metadata and responders. Agreement missing. |
| Operations | Monitor export and alert failures, capacity, access and costs; escalate incidents. | Finance reconciles, consumers investigate spend and maintain tags. Cadence, tolerances and runbooks missing. |
| Change and recovery | Version configuration and rules, assess historical and downstream impact, test staged change and rollback, preserve prior rules and configuration. | Finance validates reporting periods and reconciliation; operations exercises recovery. Reversing reports already consumed may require correction, not simple rollback. Moving a subscription moves all its historical cost, so save management group reports before a move (COST-SRC-004). |
| Exceptions and deprecation | Track missing metadata, compensating allocation and expiry; communicate retirement and replacement. | Finance/risk owner approves exceptions; consumers migrate. Authority and notice period missing. |
| Offboarding | Revoke authorised access, retire configuration and retain or dispose of records only as agreed. | Finance and records owners authorise final reconciliation, retention and handover; evidence missing. |

## Deployment and guardrails

No runnable governance root or Terragrunt unit was identified. The
[landing-zone root](../../../infra/terraform/environments/reference-landing-zone/README.md)
is a scaffold, not deployable. COST-SRC-002 lists a planned flat
`cost-management-export` module; it is not an entrypoint. Cross-domain
composition belongs in the landing zone. Provider versions, inputs,
state/backend ownership, dependency ordering and migration are unverified;
engineering owner to define and test them. All COST-REQ-001–005 depend on
this gap.

GR-001/002 apply to selected networks, data stores and paths where relevant;
GR-003 applies to taggable resources. The table shows ACR and VNet examples
only. The [coverage register](../../guardrails/coverage.yaml) also records AKS,
PostgreSQL flexible server and Event Hubs controls. None covers the recommended
cost platform or its financial data.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy definition and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| COST-REQ-003; [GR-001](../../guardrails/GR-001-network-isolation.md) network paths | [ACR public-access check](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py) | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); assignment unverified. | ACR public access only; no end-to-end network, DNS or export destination coverage. Network and policy owners to assess. |
| COST-REQ-003; [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | [ACR admin check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) | [ACR policy](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [ACR definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); assignment unverified. | Admin-account aspect only; not a TLS or encryption check. Security and policy owners to assess actual paths. |
| COST-REQ-002/005; [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | [ACR](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [VNet](../../../infra/policy-as-code/checkov/vnet/checks/GR_003_vnet_tags.py) | [ACR](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego); [VNet](../../../infra/policy-as-code/opa/vnet/GR_003.rego), [tests](../../../infra/policy-as-code/opa/vnet/GR_003_test.rego) | [ACR](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json), [VNet](../../../infra/policy-as-code/azure-policy/vnet/GR-003-vnet-tags.json); assignments unverified. | Presence checks only; neither approved values nor cost attribution is assured. Finance, engineering and policy owners to assess all applicable resources. |

GR-003 specifies `cost_centre`, `owner`, `environment` and
`data_classification`; values, shared-resource treatment and allocation
methods need local agreement. Tags alone do not guarantee charge attribution,
and tags are not applied to historical cost data, so fixing a tag does not fix
past records (COST-SRC-006).
See [ACR limitations](../../../infra/policy-as-code/ACR.md) and
[VNet limitations](../../../infra/policy-as-code/VNet.md): casing, whitespace,
unknown inputs and Azure evaluation differ. Definitions are not assignments;
custom evaluation is unverified in Azure. This ran no control tests;
revision, command, date and result evidence are missing. Engineering owns
shift-left controls and tests; policy owner owns definition and assignment
evidence.

## Promotion gates and acceptance

Recommended gates, subject to repository owner agreement; no acceptance recorded.

| Gate | Evidence sought | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, traceability, contract and risks complete enough for review. | Platform architect and finance owner; pending. |
| Architecture approval | Threat model, allocation rules, alternatives, exceptions, responsibilities and criteria. | Architecture, finance, security, engineering and operations each accept separately; pending. |
| Deployable | Versioned entrypoint, test results, guardrail coverage, runbooks and support arrangements. | Engineering, security, finance and operations; pending. |
| Environment verification | Separately authorise deployment and verify actual scope, access, alert delivery, exports, reconciliation and handover. | Billing, finance, environment and operations owners; pending. |

Architecture approval is not deployability; deployability is not live
assignment or operational acceptance.

## Validation checklist

- [ ] Agree requirements, allocation source of truth, service targets and owners.
- [ ] Review boundaries, threats, residual risks, WAF trade-offs and sources.
- [ ] Verify patterns, entrypoints, controls, test revision and live scope.
- [ ] Exercise onboarding, reconciliation, change, recovery and offboarding.
- [ ] Record separate promotion decisions and environment evidence.

On 2026-12-08 relative links were extracted with repository search
and manually matched their destinations against file and directory listings;
no missing destination was found. All five pillar headings were checked by
search. No automated link checker, control tests, Azure operation or
independent review was run; tested revision is unverified.

## Open items

| ID | Related IDs | Gap and action | Recommended owner | Status |
| --- | --- | --- | --- | --- |
| COST-OPEN-001 | COST-REQ-001–005 | Agree billing scopes, service contract, targets and decision rights; supply dated agreement. | Repository, billing and platform owners | Open |
| COST-OPEN-002 | COST-REQ-002, GR-003 | Agree values, data completeness, shared and unallocated costs, effective dates and reconciliation tolerance; provide approval evidence. | Finance and resource owners | Open |
| COST-OPEN-003 | COST-DEC-001/004/005 | Verify scope eligibility, export, alert, recovery, limits and region/offer support against current primary sources; request evidence-verifier review. | Cost platform owner and evidence verifier | Open |
| COST-OPEN-004 | COST-REQ-003/005; GR-001–003 | Complete threat model, control lifecycle coverage and tests; obtain security and engineering acceptance. | Security, engineering and policy owners | Open |
| COST-OPEN-005 | COST-REQ-004/005 | Define integration, state, runbooks, capacity, costs and diagrams; validate with dependency owners. | Operations and engineering owners | Open |

## Related artefacts and sources

Sources and traceability are listed above. [Pattern index](../../patterns/README.md);
[technology selection guides](../../tech-select-guide/README.md) contain no
identified cost-specific guide. Workload compositions and a cost service guide
are not identified. No Azure operations or independent review are claimed.
