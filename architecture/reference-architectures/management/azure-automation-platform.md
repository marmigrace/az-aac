---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Automation platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Management; identity, networking, security and governance dependencies |
| Owner | Automation platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Operational tasks run from people's machines or unmanaged schedulers use shared
credentials, leave no record and fail without anyone noticing. A shared runbook
service concentrates privileged access, so it needs its own design, including a
plan for runtimes and features that retire.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable scheduled and event-driven operations | AA-SRC-005 | Authoring request; not an approved requirements record |
| Runtime and feature retirements | [NEW], [RT], AA-SRC-004 | Product lifecycle |
| Controlled network paths | AA-SRC-006, GR-001 | Repository guardrail |
| Managed identity and protected data | AA-SRC-006, GR-002 | Repository guardrail |
| Cost metadata | AA-SRC-006, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- tasks run with scoped identities and leave job and audit records;
- failed tasks reach an owner;
- runbook code is reviewed and can be redeployed.

## Scope

### Applicability

Azure Automation is a cloud service that helps you automate processes with
runbooks, schedules, webhooks, shared assets and hybrid workers [OV].

Use a hybrid worker, or another service, where a task is long-running or
resource-intensive, needs local services or third-party executables, or needs
elevation. Cloud sandboxes do not allow elevation or calling processes [EXE].

Microsoft lists infrastructure deployment as a use of Automation [OV]. This
repository uses Terraform for infrastructure; that is a repository choice, not
Microsoft guidance.

Task inventory, regions, schedules, support targets and owners are adopter
inputs.

### Inclusions

Automation accounts, runbooks and runtimes, triggers, cloud and hybrid
execution, identities, network access, logging, recovery and operating
boundaries.

### Exclusions

Infrastructure provisioning, patching (Azure Update Manager), machine
configuration (Azure Machine Configuration), business workflow orchestration
and the logic of each consumer's task.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component, deployment root and controls | AA-OPEN-003 | Engineering role, TBD |
| Requirements register entry | AA-OPEN-004 | Architecture role, TBD |
| Threat model | AA-REQ-002, AA-OPEN-005 | Security role, TBD |
| Runbook publishing pipeline for PowerShell 7 and Python | AA-REQ-004, AA-OPEN-006 | Engineering role, TBD |
| Disaster recovery exercise | AA-REQ-005, AA-OPEN-007 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Task owners publish runbooks and use schedules, webhooks and alert triggers. Eligible consumers TBD. | Platform and task owners; agreement unverified. |
| Variants and prerequisites | Cloud or hybrid execution; PowerShell 7.6 recommended for new runbooks, with a webhook payload caveat (see AA-D5). Consumers supply target scope, schedule, duration, trigger and data needs. | Platform owner; inputs unverified. |
| Service expectations | Start delay, support hours, RPO and RTO TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform operates accounts, workers, identities and logs. Task owners own code, permissions and failure handling. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for Automation; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| AA-SRC-001 | Automation overview, [OV] | Checked 2026-12-08 |
| AA-SRC-002 | Authentication overview, [AUTH] | Checked 2026-12-08 |
| AA-SRC-003 | Hybrid Runbook Worker, [HRW] | Checked 2026-12-08 |
| AA-SRC-004 | State Configuration overview, [DSC] | Checked 2026-12-08 |
| AA-SRC-005 | Request to author an Automation platform design | Not a versioned record; business requirements unverified |
| AA-SRC-006 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| AA-SRC-007 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |
| AA-SRC-008 | Python Developer's Guide version status, [PYV], **not Microsoft Learn** | Upstream source; checked 2026-12-08 |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| AA-REQ-001 | Run agreed tasks in a suitable place (AA-SRC-001, 003, 005) | Duration, resources and reach recorded per task | AA-D2, D5 | Test run missing |
| AA-REQ-002 | Limit what a job or trigger can do (AA-SRC-002, 006) | Denied actions tested; triggers reviewed | AA-D1, D6 | Access tests missing |
| AA-REQ-003 | Detect failed, stopped and missing jobs (AA-SRC-005) | Alert thresholds and response times TBD | AA-D4 | Alert test missing |
| AA-REQ-004 | Keep runbooks reviewed and on supported runtimes (AA-SRC-005, 007) | No runbook on an unsupported runtime without an exception | AA-D3, D5 | Runtime inventory missing |
| AA-REQ-005 | Recover tasks after account or region loss (AA-SRC-005, 007) | RPO and RTO TBD | AA-D7 | Exercise missing |
| AA-REQ-006 | Attribute and control cost (AA-SRC-006) | Run-time budget and GR-003 values TBD | AA-D2 | Cost evidence missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on need, "External"
is owned elsewhere; a solid arrow is initiation or flow and a dotted arrow is a
reference or signal. Related: [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Automation platform, context and logical view.** Status: recommended, not
deployed. [Source](../../diagrams/automation-platform-logical.mmd).

```mermaid
flowchart LR
  source["External: source control and pipeline"]
  triggers["External: schedules, alerts and webhook callers"]
  subgraph control["Trust boundary: privileged automation"]
    account["Recommended: Automation account and runbooks"]
    cloud["Recommended: cloud sandbox jobs"]
    worker["Optional: hybrid worker group"]
    identity["Recommended: managed identities"]
  end
  targets["External: Azure resources"]
  private["External: private and non-Azure resources"]
  logs["External: Log Analytics and alerts"]

  source -->|"publish reviewed runbooks"| account
  triggers -->|"start jobs"| account
  account -->|"run"| cloud
  worker -->|"collect jobs, TCP 443"| account
  cloud -->|"use"| identity
  worker -->|"use"| identity
  cloud -->|"act on"| targets
  worker -->|"act on"| private
  account -.->|"job and audit logs"| logs
```

Text description: reviewed runbooks are published to an Automation account.
Triggers start jobs that run in a cloud sandbox or on a hybrid worker. Jobs use
managed identities to act on targets. Anything that can start or change a job
crosses into the privileged boundary. Resources outside Azure need their own
credentials [AUTH].

### Deployment view

**Automation platform, deployment view.** Status: recommended, not deployed.
[Source](../../diagrams/automation-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph primary["Primary region (adopter input)"]
    account["Recommended: Automation account per environment or duty"]
    subgraph vnet["Virtual network (external)"]
      workers["Optional: hybrid worker VMs, two or more"]
      endpoint["Optional: private endpoints, hybrid-only accounts, no cloud jobs"]
    end
    workspace["External: Log Analytics workspace"]
  end
  subgraph secondary["Secondary region (adopter input)"]
    replica["Optional: replica Automation account"]
  end

  deploy -->|"deploys"| account
  deploy -->|"deploys"| workers
  deploy -.->|"redeploys content and settings"| replica
  endpoint -.->|"private link to"| account
  workers -->|"collect jobs, with private link"| endpoint
  workers -->|"collect jobs over 443, without private link"| account
  account -->|"diagnostic settings"| workspace
```

Text description: the account is a regional service outside the virtual
network. Optional hybrid workers and private endpoints sit in the network. A
replica account in a second region is something the adopter deploys and
maintains; the service does not create it. Private Link applies only to
accounts whose jobs all run on hybrid workers, because it does not support
cloud jobs [PL]. Without private link, workers reach the account over outbound
port 443.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| AA-D1 | AA-REQ-002 | Use managed identities with least privilege, and separate accounts for environments or delegated duties. More accounts, within quota. | Recommended, following [AUTH] | TBD |
| AA-D2 | AA-REQ-001, 006 | Run in the cloud sandbox by default. Use hybrid workers for private or local access, jobs over three hours, larger resources, elevation or executables. You then patch and secure those machines. Private Link does not support cloud jobs, so accounts that run them keep public access. | Recommended; [EXE], [HRW], [PL] | TBD |
| AA-D3 | AA-REQ-004 | Keep runbooks in source control with review. Publish by pipeline for PowerShell 7 and Python, because built-in sync supports PowerShell 5.1 only. Python 3.10 runbooks are currently supported only from the portal and REST API, so the pipeline publishes them through REST. A pipeline needs building. | Recommended; [SC], [TYP] | TBD |
| AA-D4 | AA-REQ-003 | Make runbooks safe to rerun; alert on failed, suspended and stopped jobs, error streams and expected jobs that did not run. Adds development and rule upkeep. The missing-job alert is a design choice with no documented feature behind it. | Recommended; [LOG], [EXE] | TBD |
| AA-D5 | AA-REQ-001, 004 | Write new runbooks for PowerShell 7.6 and inventory older runtimes. PowerShell 7.6 needs a runtime environment and has no source control sync. For webhook and alert-triggered runbooks, use 5.1 or first prove that payload parsing works, because PowerShell 7 receives invalid JSON from webhooks. | Recommended; [WH]; see [runtimes](#runtimes) | TBD |
| AA-D6 | AA-REQ-002 | Treat webhooks as credentials: set an explicit expiry, keep URLs out of template and Terraform outputs and validate requests in the runbook. Avoid them for highly sensitive actions. | Recommended, following [WH] | TBD |
| AA-D7 | AA-REQ-005 | Hold everything needed to rebuild an account in code and a secret store; add a second-region replica where objectives require it. Replicas add cost and drift. | Recommended; [REL], [DR] | TBD |

No ADR records an Automation decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Cloud sandbox only | AA-REQ-001, AA-D2 | Short tasks against public Azure endpoints | No machines to run; cannot reach private endpoints, and Private Link on the account does not support these jobs [PL]. |
| Hybrid worker group | AA-REQ-001, AA-D2 | Private, local, long or elevated tasks | Machines to patch; jobs run as a high-privilege local account. |
| Built-in source control sync | AA-REQ-004, AA-D3 | PowerShell 5.1 runbooks only | No pipeline needed; one-way sync. |
| Another compute service or pipeline | AA-REQ-001 | The task does not fit runbook limits or supported runtimes | Needs its own design; none is compared here. |
| State Configuration | AA-REQ-004 | Existing use only, until migrated | Retiring; see [retirements](#retirements). |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Capabilities and triggers

The service offers graphical, PowerShell and Python runbooks, schedules,
webhooks, shared assets, source control integration, Azure RBAC and audit logs.
Azure Monitor action groups can start a runbook from an alert [OV]. A webhook
cannot start a Python runbook [TYP].

### Accounts and isolation

Account resources are associated with a single region, but an account can
manage all resources in its subscription. **Microsoft recommends** separate
accounts for environments or delegated responsibility, for example one for
development and another for production [AUTH].

### Runtimes

The runbook types page lists PowerShell 7.6, 7.4 and 5.1 and Python 3.10 as
supported. PowerShell 7.x does not support workflows. PowerShell 7.4 is
available only in the runtime environment experience [TYP].

| Runtime | Position here | Reason |
| --- | --- | --- |
| PowerShell 7.6 | Use for new runbooks; test webhook payload parsing | The PowerShell lifecycle page gives support to 14 November 2028 [PSL]. Needs a runtime environment; no source control [TYP]. Webhook input caveat for PowerShell 7 [WH]. |
| PowerShell 7.4 | Migrate; upstream support ended 10 November 2026 | **Conflict:** [PSL] gives end of support as 10 November 2026, and Automation support ends at community end of support or the underlying base operating system's end of support, whichever is first [RT], but [TYP] still lists it as supported and recommends it. |
| PowerShell 5.1 | Existing, sync-dependent, webhook or alert-triggered runbooks | The only type source control sync supports [SC]. Microsoft recommends it for webhooks [WH]. |
| Python 3.10 | Plan migration | Upstream end of life was 1 October 2026 [PYV] (not Microsoft Learn). Automation support ends at community end of support or the underlying base operating system's end of support, whichever is first [RT]. **Conflict:** [TYP] still lists it as supported. Publish only from the portal or REST API [TYP]. No replacement Python version is assessed here. |
| Python 2.7 and 3.8, PowerShell 7.1 and 7.2 | Migrate | Unsupported by Automation after 30 September 2026 [NEW]. They may still run with reduced support, possibly limited to one instance [RT]. |

AzureRM runbooks were discontinued from 1 February 2025 [NEW].

### Execution and limits

New accounts use the Basic SKU, with the first 500 job run-time minutes free
per subscription [OV]. From [LIM]:

| Item | Limit |
| --- | --- |
| Accounts per subscription per region | 10 (Enterprise or CSP); 2 (pay-as-you-go, Sponsored, MSDN, MPN, Azure Pass); 1 (free trial or student) |
| Concurrent running jobs per account, public regions | 50, 10 and 5 for the same groups |
| New jobs per account | 100 per 30 seconds |
| Runbooks per account | 800 |
| Job data retention | 30 days |
| Job stream; webhook payload | 1 MiB; 512 KB |
| Azure sandbox only | 400 MB memory, 1 GB disk, 1,000 sockets, 3 hours per runbook |
| Hybrid workers per account | 4,000 user and 4,000 system workers |
| Concurrent jobs per hybrid worker | 50 |

- Fair share stops PowerShell and Python jobs that run longer than three hours.
  They are stopped and not restarted [EXE].
- A sandbox runs at most 10 jobs, and jobs that share one can affect each other
  [EXE].
- An interrupted runbook restarts from the beginning [EXE], possibly on
  different infrastructure [REL]. After a hybrid host reboot jobs restart, and
  are suspended after more than three restarts [HRW]. **Inference:** this does
  not contradict fair share, which stops without restart.
- **Microsoft recommends** retry logic, checkpoints and external state [REL].
  Checkpoints apply to PowerShell Workflow only, so PowerShell 7 and Python
  runbooks need their own progress records.
- Scale with child runbooks [EXE], more workers in a group [HRW] or a quota
  request [NEW].

### Hybrid Runbook Workers

- Workers run on Azure or Azure Arc-enabled machines. The extension-based
  worker is the supported platform. Several workers in a group give high
  availability, and one machine serves one account [HRW].
- The agent-based user worker was retired on 31 August 2024, and its jobs
  stopped from 1 April 2025 [HRW].
- Virtual Machine Scale Sets are not supported [HRW].
- Minimum two cores and 4 GB of memory, with a system-assigned identity on the
  machine [INST].
- A worker generally picks up 4 jobs every 30 seconds. If no worker has checked
  in for 30 minutes, jobs are suspended after three retries [HRW].
- Jobs run as the local System account on Windows or `nxautomation` on Linux
  [HRW].
- **Microsoft recommends** never installing the extension on a VM that hosts a
  domain controller, and unregistering unused workers [SEC].
- The What's New page lists a security update in Windows Hybrid Worker
  extension 1.3.74 (March 2026) [NEW]. **Recommended:** confirm Windows workers
  run that version or later.

### Network access

- Hybrid workers and State Configuration need only outbound port 443, to
  `*.azure-automation.net`, or `*.azure-automation.us` in US Government [NET].
- Cloud jobs cannot reach resources secured with private endpoints [PL].
  Storage, Key Vault and SQL firewalls block runbooks even with the trusted
  Microsoft services exception; use a hybrid worker with a service endpoint
  [EXE].
- The `GuestAndHybridManagement` service tag does not support runbook jobs in
  an Azure sandbox [HRW].
- Private Link has `Webhook` and `DSCAndHybridWorker` sub-resources and is
  available only in Azure Commercial and US Government [PL].
- **Private Link breaks cloud jobs.** The current implementation supports only
  jobs on a Hybrid Runbook Worker connected to an Azure virtual network, and
  does not support cloud jobs [PL].
- With public access disabled, Azure alerts cannot trigger a webhook [PL].
  Source control auto-sync does not work with Automation Private Link [SC].
- **Conflict:** the customer-managed key page says enabling Private Link on Key
  Vault removes Automation's access, even with a hybrid worker [CMK]. The
  hybrid worker and Private Link pages say workers reach private resources
  [HRW], [PL]. Test before promising Key Vault private endpoint access.
- **Recommended:** apply [GR-001](../../guardrails/GR-001-network-isolation.md)
  by use. Do not apply Private Link or disable public access on accounts that
  run cloud sandbox jobs; record a GR-001 exception for them. For hybrid-only
  accounts, use private link and disable public access where triggers and source
  control still work; record any exception.

### Identity and access

- **Microsoft recommends** managed identities for runbooks; they are the
  default method [AUTH].
- User-assigned identities are supported for cloud jobs only. Hybrid workers on
  Azure VMs can use managed identity; resources outside Azure need their own
  credentials [AUTH].
- Roles include Automation Contributor, Operator, Job Operator and Runbook
  Operator. Automation Contributor can be used to access any resource through
  the account's managed identity, where that identity has permission [RBAC].
- **Conflict:** the role page says assignment is only at account scope, then
  documents runbook scope for Runbook Operator [RBAC]. The security guidelines
  also recommend runbook-level access control [SEC]. Verify in the target
  tenant.
- Runbook scoping does not limit who can start runbooks. The role page's
  runbook-scope script also grants Automation Job Operator at account scope, so
  those users can start every runbook in the account [RBAC].
- **Microsoft recommends** least privilege, no wildcard actions and Privileged
  Identity Management [SEC].

### Data protection and webhooks

- Data is encrypted with Microsoft-managed keys by default. A customer-managed
  key is optional, RSA only, cannot be set at account creation and uses the
  system-assigned identity [CMK].
- With a customer-managed key [CMK]:
  - the vault needs "Soft Delete and Do Not Purge" enabled;
  - after rotating the key, you must update the Automation account to use the
    new key URI;
  - revoking access blocks access to all secure assets;
  - enabling Private Link on the vault removes Automation's access. Do not put
    this vault behind Private Link; record a GR-001 exception.
- **Microsoft recommends** not printing credentials in job output and rotating
  account keys [SEC].
- A webhook URL holds a token that starts the runbook with no further
  authentication. Input parameters, including the caller's payload, are logged
  with the job. **Microsoft recommends** not using webhooks for highly
  sensitive operations without another way to validate the request [WH].
- The URL cannot be retrieved again after creation. Azure Resource Manager
  template outputs are kept in deployment history and are readable by anyone
  with Reader on the resource group, so do not return webhook URLs or secrets
  as outputs [WH]. **Recommended:** keep them out of Terraform outputs too, and
  save the URL to an approved secret store when you create it.
- **A PowerShell 7 runbook started by webhook receives its input converted to
  invalid JSON. Microsoft recommends** using the webhook with a PowerShell 5
  runbook [WH]. **Inference:** alert action groups that start a runbook through
  a webhook are affected too. Test payload parsing or use 5.1.
- **Conflict:** the webhook page gives a one-year portal default and also
  mentions a ten-year validity period [WH]. Neither is stated here as the
  limit; require an explicit expiry.
- Since 1 March 2025, hybrid workers, webhooks and DSC nodes using TLS 1.0 or
  1.1 cannot connect [DATA].
- Data may be processed in other regions of the same geography. Brazil South,
  Southeast Asia and East Asia keep data in region [DATA].

### Reliability and recovery

- In supported regions, accounts and cloud jobs are zone-redundant at no extra
  charge, and this cannot be disabled. The statement does not cover hybrid
  workers [REL].
- Automation is a single-region service with no built-in backup of account
  configuration or runbook content [REL].
- For regional recovery you deploy a replica account. Job data and logs from
  the primary are not available there. The migration script does not move
  schedules or managed identities [DR].
- A deleted account can be recovered within 30 days. Certificates, connections,
  credentials, schedules and variables cannot be exported [DATA]. Integration
  modules cannot be exported either [DATA].
- The migration script does not move default modules or Python packages [DR].
- **Recommended:** declare those assets, modules and packages in code, with
  secret values from an approved store, so they can be recreated.

### Source control and release

- Sync is one-way, from GitHub or Azure DevOps (Git or TFVC) into the account.
  It needs a managed identity with Contributor on the account. The access token
  cannot be updated in the portal, and the auto-sync webhook expires after one
  year [SC].
- It supports PowerShell 5.1 runbooks only [SC]. PowerShell 7.4 and 7.6
  runbooks synced this way are created as 5.1, and Python is not supported
  [TYP]. The source control page's sample output shows other types, including
  Python 2; treat the sample as stale.
- Sync jobs are billed like other jobs [SC].

### Monitoring and alerts

- Diagnostic categories are `JobLogs`, `JobStreams`, `DSCNodeStatus`,
  `AuditEvent` and metrics. Records land in `AzureDiagnostics`, with up to 15
  minutes delay [LOG].
- Alert when `ResultType` is `Failed`, `Suspended` or `Stopped`; the logging
  page has a query for failed, suspended or stopped jobs [LOG]. **Inference:**
  including `Stopped` catches fair share stops.
- Non-terminating errors do not fail or suspend a job, so query error records
  in `JobStreams` too [LOG].
- Job data is kept for 30 days [LIM]; set workspace retention for longer
  evidence.

### Cost

Charges are for job run-time minutes and watcher hours [OV]. **Inference:**
hybrid worker machines and log ingestion are billed by their own services. The
price list was not checked.

### Retirements

| Item | Status |
| --- | --- |
| State Configuration | Retires 30 September 2027; Microsoft directs users to Azure Machine Configuration [DSC]. The announcement address names 16 September, but the page text says 30 |
| DSC for Linux | Retired 30 September 2023 [DSC] |
| Run As accounts | Retired 30 September 2023 [NEW] |
| Update Management and Change Tracking with Log Analytics | Retired 31 August 2024; use Azure Update Manager, and change tracking with the Azure Monitor Agent [NEW] |
| Agent-based hybrid worker | Retired 31 August 2024 [HRW] |
| AzureRM runbooks | Discontinued from 1 February 2025 [NEW] |
| Start/Stop VMs v1 | Deprecated [NEW] |

**Recommended:** do not onboard new machines to State Configuration.

Some pages still mention Run As accounts or say `AzureRM.Automation` is
installed by default. Treat that text as stale.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Automation account and runbooks | Task definition and jobs; AA-REQ-001, 004 | Management API, runtime environments | Platform and task owners; no component |
| Triggers | Start jobs; AA-REQ-001–002 | Schedules, webhooks, action groups | Task owner; unverified |
| Hybrid worker group | Private and local execution; AA-REQ-001 | VM or Arc extension, port 443 | Platform and host owners; unverified |
| Managed identities and roles | Access to targets; AA-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and task owners; unverified |
| Logs and alerts | Detection and audit; AA-REQ-003 | Diagnostic settings | Operations owner; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope; platform operates accounts | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Managed identities, operator roles, PIM | Identity team supplies; task owners justify scope | Untested |
| Networking | Private endpoints, DNS, worker egress | Network owner supplies; task owners state targets | Untested |
| Governance | Policy, tags, runtime exceptions | Governance and security owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies; task owners respond | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Automation alerts |

## Security and threat model

Assets are runbook code, managed identities and their role assignments, stored
credentials and variables, webhook URLs, worker machines and job output. Trust
boundaries are trigger to account, publisher to runbook, and job to target. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| AA-T1: a compromised runbook or webhook uses its identity to change resources | AA-REQ-002, GR-002 | AA-D1, D3, D6; security owner | Denied action and trigger review missing | Account contributors can use the identity; acceptance TBD |
| AA-T2: a job fails silently, stops part way or runs twice | AA-REQ-003 | AA-D4; task and operations owners | Failure and rerun tests missing | Acceptance TBD |
| AA-T3: a hybrid worker host is compromised | AA-REQ-002, GR-001 | Hardened, patched, dedicated hosts; host owner | Host review missing | Local high privilege; acceptance TBD |
| AA-T4: secrets appear in job inputs or output | AA-REQ-002, GR-002 | No secrets in payloads or output; scoped log readers; task owner | Output review missing | Acceptance TBD |
| AA-T5: a retired runtime or feature stops a critical task | AA-REQ-004 | Inventory and migration plan; platform owner | Inventory missing | Acceptance TBD |
| AA-T6: account or region loss removes automation needed for recovery | AA-REQ-005 | AA-D7 and manual fallback; operations owner | Exercise missing | Job history lost across regions; acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | AA-REQ-003 | Automation alerts not mapped |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network access](#network-access) | AA-REQ-001–002 | Network and subnets only |
| No Automation pattern exists | Account, runtimes, triggers, workers, recovery | AA-REQ-001–006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Azure
Automation
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | AA-REQ-003, 005, AA-D4, D7 | Rerunnable jobs, worker groups, rebuildable accounts, manual fallback | Single region; objectives missing |
| Security | AA-REQ-002, AA-D1, D6 | Managed identity, scoped roles, controlled triggers and paths | Conflicting access statements; no threat model |
| Cost Optimization | AA-REQ-006, AA-D2 | Cloud jobs by default; review schedules and worker hosts | Prices unchecked |
| Operational Excellence | AA-REQ-004, AA-D3, D5 | Reviewed code, pipeline, runtime inventory | No pipeline or runbook |
| Performance Efficiency | AA-REQ-001, AA-D2 | Match tasks to sandbox or worker limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check fit and limits; create identity, schedule and alerts | Name an owner, scope, fallback and test run | No runbook |
| Operations | Watch failed, stopped and missing jobs; patch workers; review roles and webhooks | Fix task failures; validate results | Thresholds TBD |
| Change and transition | Track runtime and feature retirements; version releases | Test on the new runtime before cutover | No migration plan |
| Exceptions and deprecation | Review unsupported runtimes and public access | Accept risk through the accountable authority | None approved |
| Offboarding | Remove schedules, webhooks, role assignments, assets and unused workers | Confirm replacement and log retention | Evidence TBD |

## Deployment and guardrails

This repository has no Automation module, pattern, deployment root or
Terragrunt unit. Azure Verified Modules lists a Terraform resource module,
`avm-res-automation-automationaccount`, at version 0.3.0 in its
[index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn; checked 2026-12-08). Its
contents were not inspected.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| AA-REQ-002, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for Automation | Public access and private endpoint checks, with an exception for cloud job accounts; network and policy owners |
| AA-REQ-002, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for Automation | Identity, local authentication and encrypted variable checks; security and policy owners |
| AA-REQ-006, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for Automation | Tag values and controls; governance owner |

Built-in policies cover managed identity (audit), encrypted variables, disabling
public network access, disabling local authentication, customer-managed keys,
private endpoints and diagnostic settings (`DeployIfNotExists`) [PREF]. This
repository implements or assigns none of them. **Recommended:** exclude
accounts that run cloud sandbox jobs from the public access and private endpoint
policies.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Execution model, identity scope, threat model and responsibilities | Architecture, security and operations; open |
| Deployable | Component, pipeline, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised job, denial, alert and recovery tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm tasks, owners, regions, targets and quotas.
- [ ] Recheck runtime support and retirement dates.
- [ ] Test denied actions, webhook expiry and private access.
- [ ] Test payload parsing for every webhook and alert-triggered runbook.
- [ ] Confirm no account that runs cloud jobs uses Private Link or has public
      access disabled.
- [ ] Trigger failure, stop and missing-job alerts; rerun a job safely.
- [ ] Rebuild an account from code and exercise manual fallback.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| AA-OPEN-001 | AA-REQ-001 | Tasks not listed or compared with other options | Operations owners | Open |
| AA-OPEN-002 | AA-REQ-004 | State Configuration use not found or planned for migration | Platform owner | Open |
| AA-OPEN-003 | AA-D1–D7 | No deployment component or policy coverage | Engineering owner | Open |
| AA-OPEN-004 | AA-REQ-001–006 | Targets, owners and register entry missing | Architecture and repository owners | Open |
| AA-OPEN-005 | AA-T1–T6 | No threat model or risk acceptance | Security owner | Open |
| AA-OPEN-006 | AA-REQ-004, AA-D3, D5 | Runtime inventory and pipeline missing; PowerShell 7.4 and Python 3.10 are past upstream end of support but still listed as supported | Platform and evidence-verifier roles | Open |
| AA-OPEN-007 | AA-REQ-005 | No recovery objectives or exercise | Operations owner | Open |
| AA-OPEN-008 | AA-REQ-002 | Key Vault private endpoint access and runbook-scope role assignment need testing | Engineering and security owners | Open |

SLA, prices, Azure security baseline, regional availability, Terraform resource
detail and the older release notes were not checked.

## Related artefacts and sources

- Reference architectures: [Azure Monitor](azure-monitor-platform.md),
  [Azure Chaos Studio](azure-chaos-studio-platform.md), whose scenarios can
  start runbooks.
- Patterns: [central monitoring](../../patterns/management/central-monitoring.md),
  [virtual network](../../patterns/networking/virtual-network.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and selection guide: none identified in this repository.

Sources, checked 2026-12-08. All are Microsoft Learn except [PYV]:

- [OV] — [Azure Automation overview](https://learn.microsoft.com/en-us/azure/automation/overview)
- [AUTH] — [Authentication overview](https://learn.microsoft.com/en-us/azure/automation/automation-security-overview)
- [SEC] — [Security guidelines](https://learn.microsoft.com/en-us/azure/automation/automation-security-guidelines)
- [RBAC] — [Role-based access control](https://learn.microsoft.com/en-us/azure/automation/automation-role-based-access-control)
- [EXE] — [Runbook execution](https://learn.microsoft.com/en-us/azure/automation/automation-runbook-execution)
- [TYP] — [Runbook types](https://learn.microsoft.com/en-us/azure/automation/automation-runbook-types)
- [HRW] — [Hybrid Runbook Worker](https://learn.microsoft.com/en-us/azure/automation/automation-hybrid-runbook-worker)
- [INST] — [Install extension-based workers](https://learn.microsoft.com/en-us/azure/automation/extension-based-hybrid-runbook-worker-install)
- [PL] — [Private Link](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security)
- [NET] — [Network configuration](https://learn.microsoft.com/en-us/azure/automation/automation-network-configuration)
- [WH] — [Webhooks](https://learn.microsoft.com/en-us/azure/automation/automation-webhooks)
- [SC] — [Source control integration](https://learn.microsoft.com/en-us/azure/automation/source-control-integration)
- [LOG] — [Send job logs to Log Analytics](https://learn.microsoft.com/en-us/azure/automation/automation-manage-send-joblogs-log-analytics)
- [DATA] — [Data management](https://learn.microsoft.com/en-us/azure/automation/automation-managing-data)
- [DR] — [Disaster recovery](https://learn.microsoft.com/en-us/azure/automation/automation-disaster-recovery)
- [REL] — [Reliability in Azure Automation](https://learn.microsoft.com/en-us/azure/reliability/reliability-automation)
- [LIM] — [Azure subscription and service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits), Automation section
- [NEW] — [What's new](https://learn.microsoft.com/en-us/azure/automation/whats-new)
- [RT] — [Runtime retirement policy](https://learn.microsoft.com/en-us/azure/automation/automation-runtime-retirement-policy)
- [DSC] — [State Configuration overview](https://learn.microsoft.com/en-us/azure/automation/automation-dsc-overview)
- [CMK] — [Secure asset encryption](https://learn.microsoft.com/en-us/azure/automation/automation-secure-asset-encryption)
- [PREF] — [Built-in policy reference](https://learn.microsoft.com/en-us/azure/automation/policy-reference)
- [PSL] — [PowerShell support lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle)
- [PYV] — **Not Microsoft Learn:** [Python Developer's Guide, status of Python versions](https://devguide.python.org/versions/)
