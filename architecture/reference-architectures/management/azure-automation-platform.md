---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure Automation platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.2, replaces outline 0.1 |
| Domain | Management, with identity, networking, security and governance dependencies |
| Owner | Automation platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Sources checked on that date during research for this document. No design review |

This design is for a team that runs a shared Azure Automation service for
operational tasks. Such tasks are scripts, called runbooks, that start on a
schedule or an event. Read it to decide where jobs run, which identity they use
and how you detect failure. Then follow [Start here](#start-here). It is
guidance only: nothing here has been deployed.

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Start here

1. Confirm the task fits Automation ([applicability](#applicability)). It worked
   when the task has a named owner, target, duration and fallback.
2. Choose cloud or hybrid execution ([AA-D2](#variants-and-key-decisions) and
   [limits](#execution-and-limits)). A hybrid job runs on a machine you manage,
   called a Hybrid Runbook Worker. It worked when the choice and reason are
   recorded.
3. Choose the runtime ([runtimes](#runtimes)). It worked when the trigger type
   and the runtime are compatible.
4. Create the account and identity
   ([accounts](#accounts-and-isolation),
   [identity](#identity-and-access)). For hybrid tasks, also prepare the
   [workers](#hybrid-runbook-workers). It worked when the identity has only the
   roles the task needs.
5. Publish the reviewed runbook ([release](#source-control-and-release)). It
   worked when the published content matches the reviewed revision.
6. Send diagnostic logs to a workspace and create the
   [alerts](#monitoring-and-alerts). It worked when a test failure reaches the
   owner.
7. Run the [validation checklist](#validation-checklist). It worked when a normal
   job and the denial, alert and recovery tests give the expected results.

## Problem

Some operational tasks run from people's machines or unmanaged schedulers. They
use shared credentials, leave no record and fail without anyone noticing. A
shared runbook service concentrates privileged access, so it needs its own
design. That design includes a plan for runtimes and features that retire.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable scheduled and event-driven operations | AA-SRC-005 | Authoring request, not an approved requirements record |
| Runtime and feature retirements | [NEW], [RT], AA-SRC-004 | Product lifecycle |
| Controlled network paths | AA-SRC-006, GR-001 | Repository guardrail |
| Managed identity and protected data | AA-SRC-006, GR-002 | Repository guardrail |
| Cost metadata | AA-SRC-006, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- tasks run with scoped identities and leave job and audit records
- failed tasks reach an owner
- runbook code is reviewed and can be redeployed.

## Scope

### Applicability

Azure Automation is a cloud service that helps you automate processes with
runbooks, schedules, webhooks, shared assets and hybrid workers [OV]. A webhook
is a web address that starts a runbook when something calls it.

A sandbox is the shared Azure environment that runs cloud jobs. Use a hybrid
worker, or another service, where a task:

- is long-running or resource-intensive
- needs local services or third-party executables
- needs elevation.

Cloud sandboxes do not allow elevation or calling processes [EXE].

Microsoft lists infrastructure deployment as a use of Automation [OV]. This
repository uses Terraform for infrastructure. That is a repository choice, not
Microsoft guidance.

You supply the task inventory, regions, schedules, support targets and owners.

### Inclusions

Automation accounts, runbooks and runtimes, triggers, cloud and hybrid
execution, identities, network access, logging, recovery and operating
boundaries.

### Exclusions

Infrastructure provisioning, patching (Azure Update Manager), machine
configuration (Azure Machine Configuration), business workflow orchestration
and the logic of each consumer's task.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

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
| Consumers and interfaces | Task owners publish runbooks and use schedules, webhooks and alert triggers. Eligible consumers TBD. | Platform and task owners. Agreement unverified. |
| Variants and prerequisites | Cloud or hybrid execution. PowerShell 7.6 recommended for new runbooks, with a webhook payload caveat (see AA-D5). Consumers supply target scope, schedule, duration, trigger and data needs. | Platform owner. Inputs unverified. |
| Service expectations | Start delay, support hours, recovery point objective (RPO, tolerable data loss) and recovery time objective (RTO, time to restore) are TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | Platform operates accounts, workers, identities and logs. Task owners own code, permissions and failure handling. | Split unverified. |

## Requirements and traceability

These design requirements need approval from the adopting organisation.
Use the [Automation standard](../../standards/automation.md) for account and job requirements.

| Source ID | Source | Verification status |
| --- | --- | --- |
| AA-SRC-001 | Automation overview, [OV] | Checked 2026-12-08 |
| AA-SRC-002 | Authentication overview, [AUTH] | Checked 2026-12-08 |
| AA-SRC-003 | Hybrid Runbook Worker, [HRW] | Checked 2026-12-08 |
| AA-SRC-004 | State Configuration overview, [DSC] | Checked 2026-12-08 |
| AA-SRC-005 | Request to author an Automation platform design | Not a versioned record. Business requirements unverified |
| AA-SRC-006 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| AA-SRC-007 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08, not tested in Azure |
| AA-SRC-008 | Python Developer's Guide version status, [PYV], **not Microsoft Learn** | Upstream source, checked 2026-12-08 |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| AA-REQ-001 | Run agreed tasks in a suitable place (AA-SRC-001, 003, 005) | Duration, resources and reach recorded per task | AA-D2, D5 | Test run missing |
| AA-REQ-002 | Limit what a job or trigger can do (AA-SRC-002, 006) | Denied actions tested, triggers reviewed | AA-D1, D6, D8 | Access tests missing |
| AA-REQ-003 | Detect failed, stopped and missing jobs (AA-SRC-005) | Alert thresholds and response times TBD | AA-D4 | Alert test missing |
| AA-REQ-004 | Keep runbooks reviewed and on supported runtimes (AA-SRC-005, 007) | No runbook on an unsupported runtime without an exception. Inventory includes runtimes and modules on worker hosts | AA-D3, D5 | Runtime inventory missing |
| AA-REQ-005 | Recover tasks after account or region loss (AA-SRC-005, 007) | RPO and RTO TBD | AA-D7 | Exercise missing |
| AA-REQ-006 | Attribute and control cost (AA-SRC-006) | Run-time budget and GR-003 values TBD | AA-D2 | Cost evidence missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08. Owner TBD. Not rendered or visually reviewed. Generic shapes.
Legend: "Recommended" is proposed here, "Optional" depends on need, "External"
is owned elsewhere. A solid arrow is initiation or flow and a dotted arrow is a
reference or signal. Related: [decisions](#variants-and-key-decisions) and
[ADR (architecture decision record) catalogue](../../standards/decisions/README.md).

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
    replica["Optional: replica Automation account, triggers disabled"]
    replicaworkers["Optional: replica hybrid workers, for hybrid tasks"]
  end

  deploy -->|"deploys"| account
  deploy -->|"deploys"| workers
  deploy -.->|"redeploys content and settings"| replica
  deploy -.->|"deploys"| replicaworkers
  replicaworkers -->|"collect jobs"| replica
  endpoint -.->|"private link to"| account
  workers -->|"collect jobs, with private link"| endpoint
  workers -->|"collect jobs over 443, without private link"| account
  account -->|"diagnostic settings"| workspace
```

Text description: the account is a regional service outside the virtual
network. Optional hybrid workers and private endpoints sit in the network. A
replica account in a second region is something the adopter deploys and
maintains. The service does not create it. Its triggers stay disabled until
failover, and hybrid tasks need their own workers there. The view does not show
replica private networking.

Private Link, which gives private endpoint access, applies only to accounts
whose jobs all run on hybrid workers. It does not support cloud jobs [PL].
Without private link, workers reach the account over outbound port 443.

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| AA-D1 | AA-REQ-002 | Use managed identities with least privilege. Use separate accounts for environments, delegated duties and hybrid privilege levels. More accounts, within quota. | Recommended, using [AUTH], [HRUN] | TBD |
| AA-D2 | AA-REQ-001, 006 | Run in the cloud sandbox by default. Use hybrid workers for private or local access, jobs over three hours, larger resources, elevation or executables. You then patch and secure those machines. Private Link does not support cloud jobs, so accounts that run them keep public access. | Recommended. [EXE], [HRW], [PL] | TBD |
| AA-D3 | AA-REQ-004 | Keep runbooks in source control with review. Publish by pipeline for PowerShell 7 and Python, because built-in sync supports PowerShell 5.1 only. Python 3.10 runbooks are currently supported only from the portal and REST API, so the pipeline publishes them through REST. A pipeline needs building. Until then, use the [interim method](#source-control-and-release). | Recommended. [SC], [TYP] | TBD |
| AA-D4 | AA-REQ-003 | Make runbooks safe to rerun. Alert on failed, suspended and stopped jobs, error streams, expected jobs that did not run and security changes. Adds development and rule upkeep. The missing-job alert is a design choice with no documented Automation feature behind it. | Recommended. [LOG], [EXE], [ALR] | TBD |
| AA-D5 | AA-REQ-001, 004 | Write new runbooks for PowerShell 7.6 and inventory older runtimes. PowerShell 7.6 needs a runtime environment and has no source control sync. For webhook and alert-triggered runbooks, use 5.1 or first prove that payload parsing works. [WH] says PowerShell 7 receives invalid JSON from webhooks. | Recommended. [WH], see [runtimes](#runtimes) | TBD |
| AA-D6 | AA-REQ-002 | Treat webhooks as credentials. Set an explicit expiry, keep URLs out of template and Terraform outputs and state, and validate requests in the runbook. Avoid them for highly sensitive actions. | Recommended, following [WH] | TBD |
| AA-D7 | AA-REQ-005 | Hold everything needed to rebuild an account in code and a secret store. Add a second-region replica where objectives require it, with triggers disabled until failover. Replicas add cost and drift. | Recommended. [REL], [DR] | TBD |
| AA-D8 | AA-REQ-002 | Disable local authentication unless the account needs webhooks (including alert action groups that use them), source control auto-sync or State Configuration. Only Microsoft Entra ID authentication is then accepted. | Recommended. [DLA] | TBD |

No ADR records an Automation decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Cloud sandbox only | AA-REQ-001, AA-D2 | Short tasks against public Azure endpoints | No machines to run. Cannot reach private endpoints, and Private Link on the account does not support these jobs [PL]. |
| Hybrid worker group | AA-REQ-001, AA-D2 | Private, local, long or elevated tasks | Machines to patch. Jobs run as a high-privilege local account. |
| Built-in source control sync | AA-REQ-004, AA-D3 | PowerShell 5.1 runbooks only | No pipeline needed. One-way sync. |
| Another compute service or pipeline | AA-REQ-001 | The task does not fit runbook limits or supported runtimes | Needs its own design. None is compared here. |
| State Configuration | AA-REQ-004 | Existing use only, until migrated | Retiring. See [retirements](#retirements). |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Capabilities and triggers

The service offers graphical, PowerShell and Python runbooks, schedules,
webhooks, shared assets, source control integration, Azure role-based access
control (RBAC) and audit logs. Azure Monitor action groups can start a runbook
from an alert [OV]. A webhook cannot start a Python runbook [TYP].

### Accounts and isolation

Account resources are associated with a single region, but an account can
manage all resources in its subscription. Accounts can separate environments or
delegated responsibility, for example one for development and another for
production [AUTH]. **Recommended:** use separate accounts for these.

### Runtimes

A runtime environment sets the language, version and packages a runbook uses
[RTE]. The runbook types page lists PowerShell 7.6, 7.4 and 5.1 and Python 3.10
as supported. PowerShell 7.x does not support workflows. PowerShell 7.4 is
available only in the runtime environment experience [TYP].

| Runtime | Position here | Reason |
| --- | --- | --- |
| PowerShell 7.6 | Use for new runbooks. Test webhook payload parsing | The PowerShell lifecycle page gives support to 14 November 2028 [PSL]. Needs a runtime environment. No source control [TYP]. Webhook input caveat for PowerShell 7 [WH]. |
| PowerShell 7.4 | Migrate. Upstream support ended 10 November 2026 | **Conflict:** [PSL] gives end of support as 10 November 2026. Automation support ends at community end of support or the underlying base operating system's end of support, whichever is first [RT]. But [TYP] still lists it as supported and recommends it. |
| PowerShell 5.1 | Existing, sync-dependent, webhook or alert-triggered runbooks | The only type source control sync supports [SC]. Microsoft recommends it for webhooks [WH]. |
| Python 3.10 | Plan migration. No new runbook without a recorded exception | Upstream end of life was 1 October 2026 [PYV] (not Microsoft Learn). Automation support ends at community end of support or the underlying base operating system's end of support, whichever is first [RT]. **Conflict:** [TYP] still lists it as supported. Publish only from the portal or REST API [TYP]. No replacement Python version is assessed here. |
| Python 2.7 and 3.8, PowerShell 7.1 and 7.2 | Migrate | Unsupported by Automation after 30 September 2026 [NEW]. They may still run with reduced support, possibly limited to one instance [RT]. |

**Recommended:** write a new Python task in PowerShell 7.6, or run it in another
service. If neither works, the accountable approver you appoint decides on a
Python 3.10 exception.

AzureRM runbooks were discontinued from 1 February 2025 [NEW].

To create a runtime environment, use the portal or REST API. These are the only
supported methods [RTE], and [RTM] gives the steps. The [RTM] steps and examples
name PowerShell 7.4, not 7.6, so confirm 7.6 in your account. Before you change
one:

- deleted runtime environments cannot be recovered, and RBAC permissions cannot
  be assigned to them [RTE]
- changing its packages automatically updates every linked runbook [RTM].

### Execution and limits

New accounts use the Basic SKU (pricing tier), with the first 500 job run-time
minutes free per subscription [OV]. From [LIM], where CSP means Cloud Solution
Provider:

| Item | Limit |
| --- | --- |
| Accounts per subscription per region | 10 (Enterprise or CSP), 2 (pay-as-you-go, Sponsored, MSDN, MPN, Azure Pass), 1 (free trial or student) |
| Concurrent running jobs per account, public regions | 50, 10 and 5 for the same groups |
| New jobs per account | 100 per 30 seconds |
| Runbooks per account | 800 |
| Job data retention | 30 days |
| Job stream, webhook payload | 1 MiB, 512 KB |
| Azure sandbox only | 400 MB memory, 1 GB disk, 1,000 sockets, 3 hours per runbook |
| Hybrid workers per account | 4,000 user and 4,000 system workers |
| Concurrent jobs per hybrid worker | 50 |

- Fair share is the rule that shares cloud capacity between jobs. It stops cloud
  PowerShell and Python jobs that run longer than three hours. They are stopped
  and not restarted [EXE].
- A sandbox runs at most 10 jobs, and jobs that share one can affect each other
  [EXE].
- An interrupted runbook restarts from the beginning [EXE], possibly on
  different infrastructure [REL].
- After a hybrid host reboot jobs restart, and are suspended after more than
  three restarts [HRW]. **Inference:** this does not contradict fair share, which
  stops without restart.
- **Microsoft recommends** retry logic, checkpoints and external state [REL].
  Checkpoints apply to PowerShell Workflow only, so PowerShell 7 and Python
  runbooks need their own progress records.
- Scale with child runbooks [EXE], more workers in a group [HRW] or a quota
  request [NEW].

### Hybrid Runbook Workers

- Workers run on Azure virtual machines (VMs) or Azure Arc-enabled machines.
  Arc connects machines outside Azure to Azure management. The extension-based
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

**Warning: a sign-in can carry over between jobs.** An Azure context saved by one
runbook persists on the worker. A later runbook can use it without
authenticating [HRUN].

- **Recommended:** put `Disable-AzContextAutosave -Scope Process` before sign-in
  in every runbook.
- **Recommended:** also disable context autosave on each worker, for the account
  that jobs run as.
- **Recommended:** use a separate account, worker group and VMs for each trust
  level. Do not share a group between tasks of different privilege.
- **Inference:** anyone who can publish or start a runbook on a group can act as
  its local job account and use the identity jobs get there. Grant those rights
  as you would grant those permissions.

For PowerShell 7.6 on a hybrid worker [HRUN]:

1. Use the extension-based worker. Check the extension is 1.3.63 or later on
   Windows, or 1.1.23 or later on Linux. Version 1.3.74 above also meets the
   Windows minimum.
2. Install PowerShell on each worker.
3. Create the environment variable `powershell_7_6_path` with the executable's
   path.
4. Restart the worker. It worked when a test PowerShell 7.6 job completes on
   each worker.

Python 3.10 hybrid jobs also need Python installed on the worker and the
`python_3_10_path` variable [HRUN].

The hybrid worker page expects the host to have the PowerShell modules the
runbook needs [HRUN]. No page checked says runtime environment packages are
installed on hybrid workers. **Recommended:** the host owner installs and updates
PowerShell, Python and modules on every worker in a group, and records them.

### Network access

- Hybrid workers and State Configuration need only outbound port 443, to
  `*.azure-automation.net`, or `*.azure-automation.us` in US Government [NET].
- Cloud jobs cannot reach resources secured with private endpoints [PL].
- Storage, Key Vault and SQL firewalls block runbooks even with the trusted
  Microsoft services exception. Use a hybrid worker with a service endpoint
  [EXE].
- The `GuestAndHybridManagement` service tag does not support runbook jobs in
  an Azure sandbox [HRW].
- Private Link has `Webhook` and `DSCAndHybridWorker` sub-resources and is
  available only in Azure Commercial and US Government [PL]. DSC means Desired
  State Configuration.
- **Private Link breaks cloud jobs.** The current implementation supports only
  jobs on a Hybrid Runbook Worker connected to an Azure virtual network, and
  does not support cloud jobs [PL].
- With public access disabled, Azure alerts cannot trigger a webhook [PL].
- Source control auto-sync does not work with Automation Private Link [SC].
- **Conflict:** the customer-managed key page says enabling Private Link on Key
  Vault removes Automation's access, even with a hybrid worker [CMK]. The
  hybrid worker and Private Link pages say workers reach private resources
  [HRW], [PL]. Test before promising Key Vault private endpoint access.

**Recommended:** apply [GR-001](../../standards/all-resources/GR-001-network-isolation.md)
by use:

- Do not apply Private Link or disable public access on accounts that run cloud
  sandbox jobs. Record a GR-001 exception for them.
- For hybrid-only accounts, use private link and disable public access where
  triggers and source control still work. Record any exception.

Each exception records the reason, compensating controls, accountable approver
and review or expiry date, as GR-001 requires. You supply the approver and date.
**Recommended** compensating controls:

- least-privilege managed identity and operator roles
- local authentication disabled where AA-D8 allows
- no webhooks, or webhooks with an explicit expiry and request validation
- [security alerts](#monitoring-and-alerts) on changes to the account.

### Identity and access

- **Microsoft recommends** managed identities for runbooks. They are the default
  method [AUTH]. A managed identity is an identity that Azure manages, with no
  secret for you to rotate.
- User-assigned identities are supported for cloud jobs only [AUTH].
- Hybrid workers on Azure VMs can use managed identity. Resources outside Azure
  need their own credentials [AUTH].

Which identity a hybrid job can use depends on the account [HRUN]:

| Automation account | Identity for a hybrid job |
| --- | --- |
| Has any account managed identity enabled | Only the account's system-assigned identity. Not the VM identity, the Arc identity or the account's user-assigned identity |
| Has no account managed identity | An Azure VM's system-assigned or user-assigned identity, or an Arc machine's system-assigned identity |

Source control sync requires an account managed identity [SC]. **Recommended:**
use the account's system-assigned identity for hybrid jobs. Cloud and hybrid
jobs in that account then share it, so use separate accounts to separate
privileges. Give the VM or Arc identity no roles for runbook work. **Inference:**
a role on a host identity is exposed to whoever compromises that host.

- Roles include Automation Contributor, Operator, Job Operator and Runbook
  Operator. Automation Contributor can be used to access any resource through
  the account's managed identity, where that identity has permission [RBAC].
- **Conflict:** the role page says assignment is only at account scope, then
  documents runbook scope for Runbook Operator [RBAC]. The security guidelines
  also recommend runbook-level access control [SEC]. Verify in the target
  tenant.
- Runbook-level read permissions alone do not restrict job creation. The role
  page's example grants Automation Job Operator at account scope, permitting
  job management for all runbooks [RBAC]. Treat job submission as access to the
  runbook's privileges. Separate accounts and identities by trust boundary.
  Test permitted and denied job starts as the actual caller. Do not use the
  example as proof of per-runbook execution isolation.
- **Microsoft recommends** least privilege, no wildcard actions and Privileged
  Identity Management (PIM, time-limited role activation) [SEC].

### Data protection and webhooks

- Data is encrypted with Microsoft-managed keys by default. A customer-managed
  key is optional, RSA only, cannot be set at account creation and uses the
  system-assigned identity [CMK].
- With a customer-managed key [CMK]:
  - the vault needs "Soft Delete and Do Not Purge" enabled
  - after rotating the key, you must update the Automation account to use the
    new key URI
  - revoking access blocks access to all secure assets
  - enabling Private Link on the vault removes Automation's access. Do not put
    this vault behind Private Link. Record a GR-001 exception.
- **Microsoft recommends** not printing credentials in job output and rotating
  account keys [SEC].
- Disabling local authentication stops webhook starts, source control auto-sync,
  State Configuration and agent-based hybrid workers [DLA]. It takes a few
  minutes to apply. See AA-D8. [DLA] does not list extension-based workers as
  affected. Test yours.
- Prefer authenticated job submission using Azure Resource Manager, the
  Microsoft alternative to a webhook [DLA]. Give the caller narrow permissions,
  validate the payload and target scope, and handle duplicate execution.
  Replace and test every incompatible trigger before disabling local auth.
- A webhook URL holds a token that starts the runbook with no further
  authentication. Input parameters, including the caller's payload, are logged
  with the job. **Microsoft recommends** not using webhooks for highly
  sensitive operations without another way to validate the request [WH].
- The URL cannot be retrieved again after creation. Azure Resource Manager
  template outputs are kept in deployment history and are readable by anyone
  with Reader on the resource group. Do not return webhook URLs or secrets as
  outputs [WH].
- **Recommended:** keep them out of Terraform outputs too, and save the URL to an
  approved secret store when you create it. Treat a leaked URL as a credential
  incident: disable it, issue a replacement, update approved callers and test
  that the old URL cannot start a job. Validate the request before privileged
  actions. Keep secrets out of webhook payloads.
- **Warning:** Terraform stores secret values from configuration, and sensitive
  resource attributes, in state and plan files. Marking a value `sensitive` does
  not remove it [TFS].
- **Recommended:** create webhooks, credentials and encrypted variables outside
  Terraform, or use write-only arguments after you verify the provider has them.
  None was verified here. If Terraform holds such a value, encrypt state and plan
  files, and restrict and audit access to them as secrets.
- **A PowerShell 7 runbook started by webhook receives its input converted to
  invalid JSON. Microsoft recommends** using the webhook with a PowerShell 5
  runbook [WH]. The detail [WH] links to is a PowerShell 7.1 (preview) known
  issue. The 7.4 and 7.6 known-issue lists do not include it, so their behaviour
  is unconfirmed [TYP].
- **Inference:** alert action groups that start a runbook through a webhook are
  affected too. Test payload parsing or use 5.1.
- **Conflict:** the webhook page gives a one-year portal default and also
  mentions a ten-year validity period [WH]. Neither is stated here as the
  limit. Require an explicit expiry.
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
  secret values from an approved store, so they can be recreated. Declaring a
  secret in Terraform puts it in state. See
  [data protection](#data-protection-and-webhooks).

**Recommended** for a replica account:

- Keep its schedules and webhooks disabled, and do not point alert action groups
  at it. Otherwise privileged jobs can run twice.
- Name the role that decides failover and failback. You supply it.
- Give its identity the role assignments it needs.
- For hybrid tasks, prepare separate workers in the secondary region. One machine
  serves one account [HRW]. [DR] also describes moving a worker that is outside
  the failed region to the replica.

To fail over:

1. The named role declares failover.
2. Disable primary triggers if the primary can still be reached.
3. Enable replica schedules and webhooks.
4. Repoint webhook callers and alert action groups to the replica URLs. Each
   webhook has its own generated URL [WH].
5. Run a test job. It worked when the job completes on the intended target.

To fail back, first keep primary triggers disabled until its content is current.
Then disable replica triggers, enable primary triggers, repoint callers and
action groups, and run a test job. If the primary was unreachable at failover,
**Inference:** its triggers can resume when the region returns.
Disable them as soon as you can reach it, so jobs do not run twice. No exercise has tested these steps.

### Source control and release

- Sync is one-way, from GitHub or Azure DevOps (Git or Team Foundation Version
  Control, TFVC) into the account. It needs a managed identity with Contributor
  on the account. The access token cannot be updated in the portal, and the
  auto-sync webhook expires after one year [SC].
- It supports PowerShell 5.1 runbooks only [SC]. PowerShell 7.4 and 7.6
  runbooks synced this way are created as 5.1, and Python is not supported
  [TYP]. The source control page's sample output shows other types, including
  Python 2. Treat the sample as stale.
- Sync jobs are billed like other jobs [SC].

**Recommended** interim method for PowerShell 7.6 until a pipeline exists:

1. Have a second person review and merge the runbook in source control.
2. Create the [runtime environment](#runtimes) in the portal or REST API.
3. Upload the merged file in the portal, or create the runbook through REST with
   its `runtimeEnvironment` [RTM].
4. Test, then publish. Only the published version runs [PUB].
5. Record the source revision. It worked when the published content matches that
   revision and a test job completes.

A future pipeline manages runtime environments through the REST API [RTE].

### Monitoring and alerts

- Diagnostic categories are `JobLogs`, `JobStreams`, `DSCNodeStatus`,
  `AuditEvent` and metrics. Records land in `AzureDiagnostics`, with up to 15
  minutes delay [LOG].
- Alert when `ResultType` is `Failed`, `Suspended` or `Stopped`. The logging
  page has a query for failed, suspended or stopped jobs [LOG]. **Inference:**
  including `Stopped` catches fair share stops.
- Non-terminating errors do not fail or suspend a job, so query error records
  in `JobStreams` too [LOG].
- Job data is kept for 30 days [LIM]. Set workspace retention for longer
  evidence.

**Recommended** missing-job alert, one log search alert rule per expected
runbook:

```kusto
AzureDiagnostics
| where ResourceProvider == "MICROSOFT.AUTOMATION" and Category == "JobLogs"
| where Resource =~ "<account name>" and RunbookName_s == "<runbook name>"
| where ResultType == "Completed"
```

Alert when the number of rows is less than 1. Set the time window to cover the
schedule interval, job duration and 15 minute log delay. A log search alert reads
at most two days of data [ALR]. This method does not cover longer cycles.

**Recommended** security alerts, owned by the security role (TBD):

| Change | Where to look |
| --- | --- |
| Runbook, credential, variable, connection or certificate create, update or delete | `AuditEvent` records [LOG] |
| `webhooks/write`, `modules/write`, `python3Packages/write` or `runbooks/publish/action` under `Microsoft.Automation/automationAccounts` | Activity log [PERM] |
| `hybridRunbookWorkerGroups/write` or `hybridRunbookWorkerGroups/hybridRunbookWorkers/write` under the same path | Activity log [PERM] |
| Account or identity change (`Microsoft.Automation/automationAccounts/write`), or `Microsoft.Authorization/roleAssignments/write` for its identities | Activity log [PERM] |

The activity log keeps events for 90 days [ACT]. Export it to keep them longer.
You supply the retention period.

### Cost

Charges are for job run-time minutes and watcher hours [OV]. A watcher task is a
runbook task that watches for a change, such as a new file. **Inference:** hybrid
worker machines and log ingestion are billed by their own services. The price
list was not checked.

### Retirements

| Item | Status |
| --- | --- |
| State Configuration | Retires 30 September 2027. Microsoft directs users to Azure Machine Configuration [DSC]. The announcement address names 16 September, but the page text says 30 |
| DSC for Linux | Retired 30 September 2023 [DSC] |
| Run As accounts | Retired 30 September 2023 [NEW] |
| Update Management and Change Tracking with Log Analytics | Retired 31 August 2024. Use Azure Update Manager, and change tracking with the Azure Monitor Agent [NEW] |
| Agent-based hybrid worker | Retired 31 August 2024 [HRW] |
| AzureRM runbooks | Discontinued from 1 February 2025 [NEW] |
| Start/Stop VMs v1 | Deprecated [NEW] |

**Recommended:** do not onboard new machines to State Configuration.

Some pages still mention Run As accounts or say `AzureRM.Automation` is
installed by default. Treat that text as stale.

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Automation account and runbooks | Task definition and jobs. AA-REQ-001, 004 | Management API, runtime environments | Platform and task owners. Account-only component, see deployment below |
| Triggers | Start jobs. AA-REQ-001–002 | Schedules, webhooks, action groups | Task owner. Unverified |
| Hybrid worker group | Private and local execution. AA-REQ-001 | VM or Arc extension, port 443 | Platform and host owners. Unverified |
| Managed identities and roles | Access to targets. AA-REQ-002 | Microsoft Entra ID, Azure RBAC | Identity and task owners. Unverified |
| Logs and alerts | Detection and audit. AA-REQ-003 | Diagnostic settings | Operations owner. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscription, region, quota, state | Enterprise supplies scope. Platform operates accounts | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) provides a runnable base network. Its optional inspection candidate remains policy-blocked. Service composition and effective paths need separate verification |
| Identity | Managed identities, operator roles, PIM | Identity team supplies. Task owners justify scope | Untested |
| Networking | Private endpoints, DNS, worker egress | Network owner supplies. Task owners state targets | Untested |
| Governance | Policy, tags, runtime exceptions | Governance and security owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies. Task owners respond | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Automation alerts |

## Security and threat model

Assets are runbook code, managed identities and their role assignments, stored
credentials and variables, webhook URLs, worker machines and job output. Trust
boundaries are trigger to account, publisher to runbook, and job to target. No
formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| AA-T1: a compromised runbook or webhook uses its identity to change resources | AA-REQ-002, GR-002 | AA-D1, D3, D6, D8. Security owner | Denied action and trigger review missing | Account contributors can use the identity. Acceptance TBD |
| AA-T2: a job fails silently, stops part way or runs twice | AA-REQ-003 | AA-D4. Task and operations owners | Failure and rerun tests missing | Acceptance TBD |
| AA-T3: a hybrid worker host is compromised | AA-REQ-002, GR-001 | Hardened, patched, dedicated hosts. No roles on the host identity for runbook work. Host owner | Host review missing | Local high privilege. Identities usable from the host are exposed. Acceptance TBD |
| AA-T4: secrets appear in job inputs, output or Terraform state | AA-REQ-002, GR-002 | No secrets in payloads or output. Scoped log and state readers. Task owner | Output review missing | Acceptance TBD |
| AA-T5: a retired runtime or feature stops a critical task | AA-REQ-004 | Inventory and migration plan. Platform owner | Inventory missing | Acceptance TBD |
| AA-T6: account or region loss removes automation needed for recovery | AA-REQ-005 | AA-D7 and manual fallback. Operations owner | Exercise missing | Job history lost across regions. Acceptance TBD |
| AA-T7: a user or job with lower privilege reaches higher privilege through a shared worker or saved sign-in | AA-REQ-002 | Worker group and VMs per trust level, context autosave disabled, publish and start rights limited. Platform owner | Denial test missing: a lower-trust user cannot publish or start on a higher-trust group, and a runbook without sign-in cannot reach Azure through a saved context | Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | AA-REQ-003 | Automation alerts not mapped |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Network access](#network-access) | AA-REQ-001–002 | Network and subnets only |
| [Private hybrid account pattern](../../patterns/management/automation-standard.md), guidance | Account, runtimes, triggers, workers, recovery | AA-REQ-001–006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Azure
Automation
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | AA-REQ-003, 005, AA-D4, D7 | Rerunnable jobs, worker groups, rebuildable accounts, manual fallback | Single region. Objectives missing |
| Security | AA-REQ-002, AA-D1, D6, D8 | Managed identity, scoped roles, controlled triggers and paths | Conflicting access statements. No threat model |
| Cost Optimization | AA-REQ-006, AA-D2 | Cloud jobs by default. Review schedules and worker hosts | Prices unchecked |
| Operational Excellence | AA-REQ-004, AA-D3, D5 | Reviewed code, pipeline, runtime inventory | [Operating procedure](../../runbooks/automation-operations.md) exists. Pipeline and rehearsal remain open |
| Performance Efficiency | AA-REQ-001, AA-D2 | Match tasks to sandbox or worker limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Check fit and limits. Create identity, schedule and alerts | Name an owner, scope, fallback and test run | Follow [Start here](#start-here). Rehearse the [operating procedure](../../runbooks/automation-operations.md) |
| Operations | Watch failed, stopped and missing jobs. Patch workers. Install and update runtimes and modules on workers (host owner). Review roles and webhooks | Fix task failures. Validate results | Thresholds TBD |
| Change and transition | Track runtime and feature retirements. Version releases | Test on the new runtime before cutover | No migration plan |
| Exceptions and deprecation | Review unsupported runtimes and public access | Accept risk through the accountable authority | None approved |
| Offboarding | Remove schedules, webhooks, role assignments, assets and unused workers | Confirm replacement and log retention | Evidence TBD |

## Deployment and guardrails

The [module](../../../infra/terraform/modules/management/automation/README.md) and [example](../../../infra/terraform/examples/automation/README.md) create one Basic account for compatible hybrid jobs.
The account has a system identity, with public and local access disabled.
Workers, endpoints, DNS, runbooks, jobs, triggers and role grants remain external.
Apply the [standard](../../standards/automation.md) through the [pattern](../../patterns/management/automation-standard.md) for AA-REQ-001–006.
Mock plan assertions cover selected settings. No job or recovery exercise is established. Azure Verified Modules lists a Terraform resource module,
`avm-res-automation-automationaccount`, at version 0.3.0 in its
[index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn, checked 2026-12-08). Its
contents were not inspected.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| AA-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for Automation | Public access and private endpoint checks, with an exception for cloud job accounts. Network and policy owners |
| AA-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for Automation | Identity, local authentication and encrypted variable checks. Security and policy owners |
| AA-REQ-006, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for Automation | Tag values and controls. Governance owner |

Built-in policies cover managed identity (audit), encrypted variables, disabling
public network access, disabling local authentication, customer-managed keys,
private endpoints and diagnostic settings (`DeployIfNotExists`) [PREF]. This
repository implements or assigns none of them. **Recommended:** exclude
accounts that run cloud sandbox jobs from the public access and private endpoint
policies. Exclude accounts that need webhooks, auto-sync or State Configuration
from the disable local authentication policy.

## Current guardrail applicability

AA-REQ-002 and AA-D1/D3/D6 inherit AA-STD-001–006 for worker reachability, authentication, identity scope, account separation and webhook secrets. The account-only module sets selected account properties. The operating procedure verifies the remaining outcomes.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace AA-REQ-001–006 through the [automation standard](../../standards/automation.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify job and worker identity against each target. AA-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate publishing, starting jobs and target privileges. AA-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect webhooks, credentials and sensitive job output. AA-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Prove job, account-change and missing-job alert receipt. AA-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Rebuild accounts and worker dependencies, then reconcile incomplete jobs. AA-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Inventory supported runtimes and patch worker hosts. AA-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve worker, job-output and log locations. AA-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review runbook revision, trigger bindings and rollback before publication. AA-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Compare accounts, worker groups, grants and runtime inventory with the approved revision. AA-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Execution model, identity scope, threat model and responsibilities | Architecture, security and operations. Open |
| Deployable | Component, pipeline, controls, tests and operating procedure at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised job, denial, alert and recovery tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm tasks, owners, regions, targets and quotas.
- [ ] Recheck runtime support and retirement dates.
- [ ] Run a normal job. Check its status is `Completed`, the intended target
      changed, and the intended identity made the change (target's activity
      log).
- [ ] Find that job's record in `AzureDiagnostics`, allowing up to 15 minutes.
- [ ] Test denied actions, webhook expiry and private access.
- [ ] Run the AA-T7 denial test for each worker group.
- [ ] Test payload parsing for every webhook and alert-triggered runbook.
- [ ] Confirm no account that runs cloud jobs uses Private Link or has public
      access disabled.
- [ ] Trigger failure, stop, missing-job and security alerts. Rerun a job safely.
- [ ] Rebuild an account from code and exercise manual fallback.
- [ ] Exercise replica failover and failback, where a replica exists.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| AA-OPEN-001 | AA-REQ-001 | Tasks not listed or compared with other options | Operations owners | Open |
| AA-OPEN-002 | AA-REQ-004 | State Configuration use not found or planned for migration | Platform owner | Open |
| AA-OPEN-003 | AA-D1–D8 | Account-only module exists. Dedicated policy coverage and live job proof remain open | Engineering owner | Open |
| AA-OPEN-004 | AA-REQ-001–006 | Account profile is registered. Task targets, accountable owners and deployment-specific records remain open | Architecture and repository owners | Open |
| AA-OPEN-005 | AA-T1–T7 | No threat model or risk acceptance | Security owner | Open |
| AA-OPEN-006 | AA-REQ-004, AA-D3, D5 | Runtime inventory and pipeline missing. PowerShell 7.4 and Python 3.10 are past upstream end of support but still listed as supported | Platform and evidence-verifier roles | Open |
| AA-OPEN-007 | AA-REQ-005 | No recovery objectives or exercise | Operations owner | Open |
| AA-OPEN-008 | AA-REQ-002 | Key Vault private endpoint access and runbook-scope role assignment need testing | Engineering and security owners | Open |
| AA-OPEN-009 | AA-REQ-001, 004 | Runtime environment packages on hybrid workers, and PowerShell 7.6 selection in runtime environments, are unverified | Engineering owner | Open |
| AA-OPEN-010 | AA-REQ-003 | No missing-job method for cycles longer than the two-day alert window | Operations owner | Open |

SLA (service level agreement), prices, Azure security baseline, regional
availability, Terraform resource detail and the older release notes were not
checked.

## Related artefacts and sources

- Reference architectures: [Azure Monitor](azure-monitor-platform.md),
  [Azure Chaos Studio](azure-chaos-studio-platform.md), whose scenarios can
  start runbooks.
- Patterns: [central monitoring](../../patterns/management/central-monitoring.md),
  [virtual network](../../patterns/networking/virtual-network.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- No service guide or selection guide for Automation was identified in this repository.

Sources, checked 2026-12-08. All are Microsoft Learn except [PYV] and [TFS]:

- [OV] — [Azure Automation overview](https://learn.microsoft.com/en-us/azure/automation/overview)
- [AUTH] — [Authentication overview](https://learn.microsoft.com/en-us/azure/automation/automation-security-overview)
- [SEC] — [Security guidelines](https://learn.microsoft.com/en-us/azure/automation/automation-security-guidelines)
- [RBAC] — [Role-based access control](https://learn.microsoft.com/en-us/azure/automation/automation-role-based-access-control)
- [EXE] — [Runbook execution](https://learn.microsoft.com/en-us/azure/automation/automation-runbook-execution)
- [TYP] — [Runbook types](https://learn.microsoft.com/en-us/azure/automation/automation-runbook-types)
- [HRW] — [Hybrid Runbook Worker](https://learn.microsoft.com/en-us/azure/automation/automation-hybrid-runbook-worker)
- [HRUN] — [Run runbooks on a Hybrid Runbook Worker](https://learn.microsoft.com/en-us/azure/automation/automation-hrw-run-runbooks)
- [INST] — [Install extension-based workers](https://learn.microsoft.com/en-us/azure/automation/extension-based-hybrid-runbook-worker-install)
- [RTE] — [Runtime environment overview](https://learn.microsoft.com/en-us/azure/automation/runtime-environment-overview)
- [RTM] — [Manage runtime environments](https://learn.microsoft.com/en-us/azure/automation/manage-runtime-environment)
- [PUB] — [Manage runbooks](https://learn.microsoft.com/en-us/azure/automation/manage-runbooks)
- [PL] — [Private Link](https://learn.microsoft.com/en-us/azure/automation/how-to/private-link-security)
- [NET] — [Network configuration](https://learn.microsoft.com/en-us/azure/automation/automation-network-configuration)
- [DLA] — [Disable local authentication](https://learn.microsoft.com/en-us/azure/automation/disable-local-authentication)
- [WH] — [Webhooks](https://learn.microsoft.com/en-us/azure/automation/automation-webhooks)
- [SC] — [Source control integration](https://learn.microsoft.com/en-us/azure/automation/source-control-integration)
- [LOG] — [Send job logs to Log Analytics](https://learn.microsoft.com/en-us/azure/automation/automation-manage-send-joblogs-log-analytics)
- [ALR] — [Create a log search alert rule](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule)
- [ACT] — [Activity log](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log)
- [PERM] — [Azure permissions for management and governance](https://learn.microsoft.com/en-us/azure/role-based-access-control/permissions/management-and-governance)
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
- [TFS] — **Not Microsoft Learn:** [Terraform, manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
