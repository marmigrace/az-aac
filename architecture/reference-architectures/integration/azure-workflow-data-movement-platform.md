---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure workflow and data movement platform

This is design guidance for running Azure Logic Apps Standard and Azure Data
Factory as shared platform services. Logic Apps Standard runs workflows that
call other systems. Data Factory runs pipelines that move data between data
stores. It is for platform teams, and for workload teams that build on them.

It is not deployable. Nothing in it has been tested in Azure. To use it, go to
[Start here](#start-here).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Not deployable or verified in Azure |
| Version | 0.1 |
| Domain | Integration, with data, networking, security, management and governance dependencies |
| Owner | An integration platform service owner is recommended. Appointment unverified |
| Last reviewed | 2026-12-08, against repository content and the Microsoft Learn statements quoted in the [facts file](../../../sources/claims/azure-workflow-data-movement-platform.yaml). Not tested in Azure |

## Business need and boundaries

Choose by the job. The
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md)
covers the other integration services.

| Service | Use it when | Do not use it for | Example |
| --- | --- | --- | --- |
| Logic Apps Standard | A workflow calls several systems | High-volume data loads or streaming | A process calls several SaaS (software as a service) and on-premises systems in order |
| Data Factory | Data moves on a schedule or in bulk | Real-time, per-transaction integration | A nightly load into the analytics platform |

These are two separate capabilities. You do not have to deploy both.

- Workload teams own their Logic Apps workflow logic and Data Factory pipelines.
- The platform team is recommended to supply hosting, access, operations and
  lifecycle interfaces.
- Integration code hosted on compute, and the data platform's transformation
  design, are out of scope.
- The current state, target state, region, owner and existing estate are unknown.

### Platform service contract

| Element | Logic Apps Standard | Data Factory | Owner and evidence |
| --- | --- | --- | --- |
| What consumers provide | Workflow definitions, triggers, connector configuration and endpoint contracts | Pipelines, datasets, linked service connection details, and schedules or triggers | Platform and workload owners. API and definition versions not yet set |
| Variants and prerequisites | A hosting option, storage, connector identity and network paths. Support for your connectors and runtime is unverified | An integration runtime, connectivity to source and destination, and permissions on data stores. Support for your runtime placement and connectivity is unverified | Platform, network, identity and external system owners. Support unverified |
| Expectations | Availability, latency, throughput, retries, recovery and support hours not yet set | Load window, throughput, recovery, data freshness and support hours not yet set | Service and consumer owners. No agreed service level objective (SLO), recovery time objective (RTO) or recovery point objective (RPO) |
| Ownership | Platform team: hosting and shared operations. Workflow owner: business steps, error handling and connector contracts | Platform team: service administration. Data owner: mappings, data correctness, sources, destinations and recovery | Recommended only. Provider escalation and hand-offs not accepted |

## Start here

Some choices cannot be changed later. Know these before you create anything:

- A Logic Apps Standard workflow is stateful or stateless from creation.
  Changing the type causes runtime errors (WD-D03).
- You cannot turn zone redundancy on or off after you create a Workflow Service
  Plan. You must create a new plan and delete the old one (WD-D05).
- You cannot change the size of the virtual network integration subnet after
  assignment (WD-D02).

Then work through these steps. The roles are recommendations.

1. The workload owner picks Logic Apps Standard, Data Factory or both, using the
   table above. Done when the choice and the reason are recorded.
2. The adopting organisation appoints the platform, workflow, data, network,
   identity, security and operations owners. Done when each role has a named
   owner.
3. The workload owner collects classifications, endpoints, permissions, test
   data, volumes and recovery needs. Done when WD-O01 has no blank inputs.
4. For data movement, platform and data owners choose Data Factory in Microsoft
   Fabric or Azure Data Factory (WD-O05). Done when the rationale is recorded.
5. The platform owner confirms that each connector, runtime and region supports
   the need (WD-O02). Done when each has dated evidence.
6. Network, identity and security owners design access (WD-D02). Done when each
   inbound and outbound flow is listed with the identity it uses, and is approved
   or has an approved exception.
7. The platform and workload teams build in an authorised test environment.
   This repository has no Terraform for these services. Done when the
   definitions deploy from source control.
8. The workload and operations owners run the
   [acceptance checks](#acceptance-checks). Done when every check that applies
   has dated evidence.

## Requirements and traceability

| Source | What it is and how far it is verified |
| --- | --- |
| WD-S01 | The integration selection guide above, working tree. Gives use cases and validation checks, not approved service targets |
| WD-S02 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md) network isolation, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) encryption and TLS (Transport Layer Security), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) cost tags. Repository guardrails that apply where the service supports them |
| WD-S03 | Microsoft Learn: [Logic Apps hosting comparison](https://learn.microsoft.com/en-us/azure/logic-apps/single-tenant-overview-compare), [Data Factory introduction](https://learn.microsoft.com/en-us/azure/data-factory/introduction), [integration runtime](https://learn.microsoft.com/en-us/azure/data-factory/concepts-integration-runtime) and the pages linked below. Statements attributed to Microsoft are quoted in the facts file. Behaviour, prerequisites and feature support for your configuration remain **unverified** |
| WD-S04 | [Integration patterns](../../patterns/integration/README.md) and the [pattern catalogue](../../pattern-catalogue.md). The [workflow operating pattern](../../patterns/integration/workflow-standard.md) and [procedure](../../runbooks/workflow-data-movement-operations.md) cover one stateful built-in Logic Apps connector. No Terraform component exists. Data Factory is excluded from that procedure. Working-tree revisions not recorded |

| ID | Need and source | Response, and what is still missing |
| --- | --- | --- |
| WD-R01 | Provide workflow and data movement interfaces (WD-S01) | WD-D01. Eligible connectors, runtimes and interface versions not yet set. Interoperability tests missing |
| WD-R02 | Protect paths, data and credentials (WD-S02) | WD-D02. Classification, approved flows and access criteria not yet set. Denied-access and TLS tests missing |
| WD-R03 | Recover workflows and data movement (WD-S01) | WD-D03 and WD-D05. RTO, RPO, retry and recovery criteria not yet set. Failure exercises missing |
| WD-R04 | Manage throughput, cost and cost allocation (WD-S01, WD-S02) | WD-D04. Execution volumes, load windows and budgets not yet set. Load and cost tests missing |
| WD-R05 | Govern deployment, controls and operation (WD-S02, WD-S04) | [Operations, deployment and guardrails](#operations-deployment-and-guardrails). Versioned implementation and operating evidence missing |

These needs are derived for this design. They are not approved enterprise
obligations. Which revisions are canonical, detailed acceptance criteria, and
who owns traceability across documents are unverified.

## Platform architecture and decisions

Terms used below:

- **Built-in connector:** a Logic Apps operation that runs in the same process
  as your workflows. Some are called **service provider** connectors.
- **Managed connector:** a connector that Azure hosts and runs on shared
  resources.
- **Integration runtime (IR):** the compute that Data Factory uses to move data
  and start activities.
- **Pipeline:** a group of activities. An **activity** is one step.
- **Linked service:** the connection details for a data store or compute service.
- **Compensation:** a step that undoes or offsets an earlier action.
- **Checkpoint:** a record of how far a load got, used to restart it.

Workflow flow (recommended):

1. A trigger starts a workflow.
2. Actions call external systems through the chosen connectors.
3. Operators deploy the workflow and watch for failures, separately from this
   flow.

Data flow (recommended):

1. A trigger starts a pipeline.
2. The pipeline uses an integration runtime to move data between stores that
   have separate owners.
3. Operators deploy the pipeline and watch runs and data freshness.

Compatibility of runtime, connector, trigger, identity and network is
**unverified** for your configuration.

The two examples below show how to choose a service for a workload. Each
lane stands on its own, as described in [WD-D01](#decisions).

![A Logic Apps workflow calls an external API. A Data Factory pipeline directs an integration runtime to copy data between two stores.](../../diagrams/workflow-and-data-movement.drawio.svg)

The horizontal arrows in the lower lane show where data moves. The pipeline
directs the copy. Check that the integration runtime can reach both stores
and that the connections have the required permissions. The [access design](#access-and-network-design-wd-d02)
covers identity, network and DNS decisions for each path.
[Editable draw.io source](../../diagrams/workflow-and-data-movement.drawio).

### Hosting and runtime options

| Logic Apps Standard hosting | Pick it when |
| --- | --- |
| Workflow Service Plan | You want Azure to run the hosts. This is the recommended starting point in this design |
| App Service Environment v3 (Windows plans only) | You need full isolation |
| Hybrid, on your own infrastructure | You need to control the infrastructure, or process locally in partly connected sites |

| Data Factory runtime | Pick it when | Who runs the compute |
| --- | --- | --- |
| Azure IR | Source and destination are reachable publicly, or through Private Link with a managed virtual network. Mapping data flows run here | Microsoft |
| Self-hosted IR | A store is on a private network, needs your own driver, or you need to control egress | You: patching, hardening, capacity, availability and monitoring |
| Azure-SSIS IR | You are moving existing SQL Server Integration Services (SSIS) packages | Microsoft. You choose node size and count |

The self-hosted IR runs only on Windows and needs a Java Runtime Environment
(JRE) on the same host. Use several machines for high availability. This design
recommends that the platform owner owns these hosts, unless another owner is
recorded.

On-premises access from Logic Apps may use an on-premises data gateway. If you
use one, give its hosts an owner too, and assess a multi-computer setup. See
[reliability in Logic Apps](https://learn.microsoft.com/en-us/azure/reliability/reliability-logic-apps).

### Decisions

| Decision | Requirements | Recommendation, reason and trade-off |
| --- | --- | --- |
| WD-D01 | WD-R01 | Offer workflow orchestration and bulk data movement separately. This reduces misplaced workloads but creates two support paths. Logic Apps: choose a built-in or managed connector only after checking how it authenticates and where it runs. Data Factory: choose the runtime by what can reach the source and destination. Feature behaviour unverified |
| WD-D02 | WD-R02 | Inventory every inbound and outbound flow and the identity it uses, then approve, authenticate and restrict it. See [Access and network design](#access-and-network-design-wd-d02). Isolation may block some third-party integrations |
| WD-D03 | WD-R03 | Use stateful workflows where recovery matters. Workflow owners define timeouts, retries, compensation and duplicate-safe actions. Data owners define restart and checkpoint strategy, validation and partial-load handling. Recovery depends on the endpoints and may need manual reconciliation. No automatic end-to-end recovery is promised |
| WD-D04 | WD-R04, WD-R05 | Forecast workflow executions, connector use, data volumes and runtime capacity separately. Test load windows and alert on failures. Shared capacity avoids duplication but increases contention. Limits and prices unverified |
| WD-D05 | WD-R03 | Choose zone and region recovery for each service from the RTO and RPO. See [Platform recovery](#platform-recovery-wd-d05) |

**Stateful or stateless (WD-D03).** A stateful workflow saves inputs, outputs
and state to external storage. Interrupted runs can be rebuilt and rerun. A
stateless workflow keeps them in memory by default. After an outage, its
interrupted runs are not restored automatically, so the caller must resubmit.

Make pipeline activities safe to rerun. Data Factory might rerun an activity
after a transient fault, which can create duplicate records
([reliability in Data Factory](https://learn.microsoft.com/en-us/azure/reliability/reliability-data-factory)).

**Decide where a failed copy restarts.** Data Factory can resume a
[Copy activity](https://learn.microsoft.com/azure/data-factory/copy-activity-overview#resume-from-last-failed-run)
at file level when supported connectors copy binary files unchanged and
preserve the folder hierarchy. Keep the activity settings unchanged between
runs. An interrupted file is copied again. Some source connectors can also
recopy earlier files once their tracking limit is reached.

For a table load, a rerun starts from the beginning of the activity. Define
the source range and how the destination handles records already written.
Test by interrupting a load after a partial write, rerunning it and comparing
the resulting keys and totals with the source.

**Warning:** a failed service provider-based trigger in Logic Apps Standard
might cause unnecessary scaling and dramatically increase billing (WD-S03,
hosting comparison). Test each trigger's permissions before release. Monitor
triggers at all times and alert on failures.

**Fabric or Azure Data Factory.** Microsoft advises: "If you're new to data
integration, start with Fabric Data Factory" (WD-S03, Data Factory
introduction). The advice is for newcomers, not for all new work, and does not
retire Azure Data Factory. Assess Fabric Data Factory as an alternative. An
organisation new to data integration that chooses Azure Data Factory departs
from this advice. Record the rationale and trade-offs (WD-O05). None is recorded
yet.

Other alternatives are workload compute for custom integration, or a separately
assessed data processing system for transformation. Review the choice with
system owners. Do not assume one product can replace another. No
service-specific architecture decision record (ADR) exists. The [operating pattern](../../patterns/integration/workflow-standard.md) has narrower Logic Apps scope.
Assess an ADR for major runtime, isolation and recovery choices.

### Platform recovery (WD-D05)

| Failure | Logic Apps Standard | Data Factory |
| --- | --- | --- |
| Availability zone | Workflow Service Plan and App Service Environment v3 only: optional zone redundancy in regions with availability zones. Japan West does not support zone-redundant logic apps. Hybrid zone redundancy is unverified. Zone redundancy needs at least two plan instances, which can raise the bill. Configure the storage account for zone redundancy too | In regions with availability zones, the core service and Azure IR are zone redundant. Azure-SSIS IR needs at least two nodes. Spread self-hosted IR nodes across zones yourself |
| Region | A logic app is in one region and is unavailable if that region is. Deploy a standby in a second region, reconnect it, and plan failover | A factory is in one region. Redeploy from source control, or rely on Microsoft-managed failover within its limits |

Data Factory limits to plan for:

- After a zone failure, tumbling window trigger state is not guaranteed. Restart
  or rerun triggers that were running.
- Microsoft-managed failover covers paired regions, except Brazil South and
  Southeast Asia. It is best effort, likely to come after a significant delay,
  and might lose some factory metadata.
- Microsoft-managed failover does not apply to self-hosted IRs.
- Azure-SSIS IR failover is managed separately from a Microsoft-managed failover
  of the data factory. Plan it separately.

For both services, this design recommends:

- Keep definitions in source control and test a redeployment.
- Decide how to reconcile runs in progress. Whether run state and history can be
  recovered in a second region is unverified.
- Stop both regions processing the same trigger or schedule during failover and
  failback.
- Check that data stores and other dependencies meet the same RTO and RPO.

### Enterprise integration and security

| Owner | Supplies |
| --- | --- |
| Landing zone | Placement and policy scopes |
| Identity | Access lifecycle |
| Network | DNS and approved paths |
| Monitoring | Log collection and incident routing |

Logic Apps depends on the workflow host, storage, connectors and external APIs.
Data Factory depends on runtime placement, source and destination stores, and
any runtime hosts you supply. Their ownership, availability and supported
configurations are unverified.

- **Assets:** workflow definitions, trigger URLs, connection credentials,
  pipeline metadata, transferred data, run history, logs and workflow storage.
- **Trust boundaries:** triggers, connectors, runtimes, external systems and
  management.
- **Risks:** an unauthorised caller starting a workflow, credential or trigger
  URL leakage, unauthorised source access, data exfiltration, secrets in run
  history or logs, repeated side effects and partial loads.

Apply WD-D02 and WD-D03. Security and workload owners must complete a threat
model, test access and recovery, and record who accepts the remaining risk. No
evidence exists yet.

### Access and network design (WD-D02)

**Inbound triggers.** A Request trigger has a callable URL. By default the URL
carries a shared access signature (SAS) key that authorises the caller
([secure access and data](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-securing-a-logic-app)).

- Require an authenticated, approved caller for every inbound trigger.
- Treat trigger URLs as secrets. Regenerate keys on a schedule and after any
  exposure. Regeneration invalidates all URLs that use the old key.
- Microsoft pages differ on Microsoft Entra ID sign-in for the Standard Request
  trigger. The comparison says it currently does not support Entra ID OAuth.
  The security page describes "Easy Auth" using a managed identity. Test the
  option before you rely on it (WD-O06).
- Standard logic apps do not accept incoming client certificates.
- Consider API Management in front of a workflow, and restrict inbound IP
  addresses.

**Identity.** Prefer a managed identity where supported. Otherwise use approved
secret storage and rotation. Support varies by connector. For example, the
built-in SFTP connector does not support managed identity.

**Warning:** anyone who can edit workflows can use the logic app's managed
identity to send tokens to any destination. Limit edit rights, and give the
identity only the access it needs.

**Network default (GR-001).** Use private endpoints and disable public network
access wherever the service supports it. This covers the logic app, its storage
account, the data factory and the data stores. Anything else needs an exception
with reason, compensating controls, approver and review or expiry date. Verify
private DNS resolution, connector paths and runtime network requirements for
each flow.

Logic Apps Standard uses a private endpoint for inbound traffic and virtual
network integration for outbound traffic. Each covers only its own direction.
See [private endpoints for Standard logic apps](https://learn.microsoft.com/en-us/azure/logic-apps/secure-single-tenant-workflow-virtual-network-private-endpoint).

- With a private endpoint, managed API webhook triggers and actions do not work.
- From outside the virtual network, the monitoring view cannot show inputs and
  outputs.
- Keep an uninterrupted path to the storage account. With a private endpoint,
  Microsoft lists ports 443 and 445 to storage, and 20000-30000 between nodes.
- Size the integration subnet for peak scale. Microsoft suggests `/26`.

Data Factory has limits that affect GR-001:

- **Warning:** with the Azure IR, including in a managed virtual network,
  outbound traffic is not restricted. All ports are open. Where you need egress
  control, assess a self-hosted IR in a controlled network, and record any
  remaining exfiltration risk.
- Disabling public network access applies only to the self-hosted IR, not to the
  Azure IR or Azure-SSIS IR. A private endpoint for the portal does not stop
  public access to the portal
  ([Private Link for Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/data-factory-private-link)).

**Run history and logs.** They can hold transferred data and secrets.

- Turn on secure inputs and outputs for sensitive steps. Some built-in Logic Apps
  operations do not support it.
- In Data Factory, set `secureInput` and `secureOutput` on sensitive activities
  so they are
  [not logged to monitoring](https://learn.microsoft.com/en-us/javascript/api/@azure/arm-datafactory/activitypolicy).
- Restrict who can read run history and logs. Secure the workflow storage
  account.
- Collect diagnostic and audit logs. Name an owner for log access and retention.

## Well-Architected assessment

This is a platform view against the Well-Architected pillars. It is not a
certification. No test below has been run.

| Pillar | Logic Apps Standard | Data Factory |
| --- | --- | --- |
| Reliability (WD-R03, WD-D03, WD-D05) | Exercise a connector outage, retry and compensation. Endpoint failures can outlast a workflow | Exercise source or destination failure and partial-load reconciliation. The runtime is a dependency |
| Security (WD-R02, WD-D02) | Test denied callers, trigger and connector access, secret rotation and outbound paths | Test runtime and store permissions, network paths and data protection. Service support unverified |
| Cost Optimization (WD-R04, WD-D04) | Forecast the costs below. Isolation can raise cost, and failing triggers can drive scaling charges | Forecast the costs below against pipeline demand and load windows |
| Operational Excellence (WD-R05, WD-D03) | Alert on failed runs and triggers, and coordinate connector owners. Rehearse the linked Logic Apps procedure. Data Factory procedures remain open | Monitor pipeline failures, freshness and runtime health. Escalation and retention not yet set |
| Performance Efficiency (WD-R04, WD-D04) | Load-test action concurrency and downstream throttling | Test throughput, runtime placement and store limits against the load window |

Cost drivers to estimate. Prices are **unverified**.

| Type | Logic Apps Standard | Data Factory |
| --- | --- | --- |
| Fixed or provisioned | Hosting plan tier and instance count | Self-hosted IR hosts. Azure-SSIS IR nodes while running |
| Usage | Storage transactions for stateful workflows. Managed connector calls (billing unverified) | Orchestration activity runs, data integration unit (DIU) hours for copy, vCore hours for data flows, pipeline and external activity execution |
| Shared (billing unverified) | Private endpoints and log ingestion | Private endpoints and log ingestion |

Sources:
[Data Factory cost planning](https://learn.microsoft.com/en-us/azure/data-factory/plan-manage-costs)
and the Logic Apps comparison. Run a sample load to measure Data Factory usage
before you forecast.

## Operations, deployment and guardrails

**Onboarding.** Collect the workload owner, classifications, endpoints,
permissions, test data and recovery needs.

**Monitoring.** The platform team watches shared service health. Workflow owners
fix business actions and connector failures. Data owners validate loads and
coordinate store recovery.

| Signal | Source | Recommended owner |
| --- | --- | --- |
| Failed workflow runs and triggers | [Logic Apps diagnostic settings](https://learn.microsoft.com/en-us/azure/logic-apps/monitor-workflows-collect-diagnostic-data) to Log Analytics, and Application Insights if used | Workflow owner |
| Failed pipeline runs | [Data Factory metrics and diagnostic logs](https://learn.microsoft.com/en-us/azure/data-factory/monitor-data-factory) | Data owner |
| Integration runtime health | Azure Monitor metrics and logs | Platform owner |
| Load freshness | Unknown. The data owner defines the measure | Data owner |
| Logic Apps host and storage health | Unknown. Confirm metrics and alerts | Platform owner |
| Zone or region incidents | Azure Service Health alerts | Platform owner |

Run history is not a long-term record:

- Data Factory keeps pipeline run data for only 45 days. Route diagnostic logs
  elsewhere to keep it longer.
- Logic Apps Standard keeps run history for
  [90 days by default](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-limits-and-config).
  You can change this.

**Changes and promotion.**

- Version definitions and interfaces in source control, and promote them between
  environments through a delivery pipeline.
- Logic Apps Standard lets you deploy the app separately from its
  infrastructure. With a private endpoint, deployment from Visual Studio Code or
  Azure CLI works only from inside the virtual network.
- Data Factory needs integration runtimes with the same name and type in every
  stage.
- Test dependencies, notify consumers, and document rollback. Document a
  forward fix where side effects cannot be undone.

**Exceptions** need scope, risk, compensating controls, approver and review date.

**Offboarding.** Remove schedules, access, connections and retained records only
after the owner authorises it. Export records you must keep first.

The [Logic Apps procedure](../../runbooks/workflow-data-movement-operations.md) covers duplicate submission and backend reconciliation.
Data Factory procedures, support hours, hand-offs and performed recovery remain open.

### Acceptance checks

Run these for each service in a test environment and keep dated evidence. Pass
values are for the adopting organisation to set.

| Check | Logic Apps Standard passes when | Data Factory passes when |
| --- | --- | --- |
| Successful run | An approved caller or schedule produces the expected result | The destination data matches the source checks |
| Denied access | An unauthenticated or unapproved caller is rejected | An unapproved identity or network cannot reach the factory or stores, other than recorded exceptions |
| Forced failure and recovery | The run recovers or is resubmitted without duplicate side effects | The load restarts without duplicate or missing records |
| Alert | The owner receives the failure alert | The owner receives the failure alert |
| Redeployment | The app and workflows deploy again from source control | The factory deploys again from source control |

### Guardrail coverage

No Checkov check, OPA (Open Policy Agent) policy, unit test or Azure Policy
definition in this repository covers Logic Apps or Data Factory. The [workflow and data movement standard](../../standards/workflow-data-movement.md) defines requirements for both service families.

| Trace | Pattern, implementation and validation |
| --- | --- |
| WD-R01 to WD-R05 | WD-S04: an operating pattern exists for a stateful built-in Logic Apps connector, with no standalone deployment. No Logic Apps Standard or Data Factory deployment root, component version, state or backend owner, or test result identified. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification. Engineering to confirm implementation and evidence |
| WD-R02, GR-001 | Apply the network default in WD-D02. No automated control exists. Network and policy owners test the paths and DNS |
| WD-R02, GR-002 | Encryption, TLS, and identity or an approved fallback for each connector and store. No automated control exists. Security and policy owners test each path |
| WD-R04, WD-R05, GR-003 | Tag where supported, and record another cost attribution method where not. No automated control exists. FinOps and policy owners verify |

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace WD-R01–R05 through the [workflow-data-movement standard](../../standards/workflow-data-movement.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify each trigger, connector and runtime identity. WD-R01–R05. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate definition edits from source and destination privileges. WD-R01–R05. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect trigger URLs, connection secrets and sensitive run history. WD-R01–R05. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify failed-run, trigger, runtime and freshness alerts. WD-R01–R05. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Reconcile partial loads and duplicate effects before restarting. WD-R01–R05. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review connector support and runtime host patching. WD-R01–R05. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve workflow state, runtime, transferred data and log locations. WD-R01–R05. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review exact definitions, trigger state and operation-specific retries. WD-R01–R05. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect changed connections, stalled loads and unsupported runtimes. WD-R01–R05. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and open items

These gates are recommended, subject to the repository owner's agreement:

1. The platform owner reviews scope and contracts.
2. Architecture, security and operations each approve the architecture and
   remaining risks.
3. Engineering, security and operations review deployability, tests, controls
   and handover.

All decisions and dated evidence are missing. Permission to use an environment
and live verification are separate steps. Approval is not deployment.

| Item | Gap and action | Owner and status |
| --- | --- | --- |
| WD-O01 | Agree separate contracts, owners, regions, recovery and capacity targets. Missing inputs block platform design | Platform, workflow and data owners. Open |
| WD-O02 | Verify connector and runtime support, limits and regional availability against WD-S03. Request evidence verification | Evidence verifier, through the repository owner. Open |
| WD-O03 | Complete the threat model, implementation, control coverage, tests and operational acceptance | Security, engineering and operations. Open |
| WD-O04 | Review the logical view against the chosen connectors, runtime placement and network paths. Confirm decisions, exceptions and source revisions. | Repository and platform owners. Open |
| WD-O05 | Choose Data Factory in Microsoft Fabric or Azure Data Factory. Record rationale and trade-offs, including any departure from Microsoft's advice to newcomers | Platform and data owners. Open |
| WD-O06 | Confirm how callers authenticate to Standard Request triggers, given the differing Microsoft pages | Identity and security owners. Open |
