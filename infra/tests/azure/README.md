# Azure tests

These tests build an example in a real test subscription and then remove it.
Nine services have a test kit: Event Hubs, Virtual Network, Container Registry,
Key Vault, Kubernetes Service, PostgreSQL, a managed identity, the Log Analytics
workspace and the hub-spoke platform.

## What a run deletes

- Everything it built: the namespace and its events, the virtual network and its
  security group (or three virtual networks, subnets, security group and four
  peerings for the hub-spoke platform), the registry and its images, the key
  vault, the cluster, the PostgreSQL server, the managed identity and its
  federated credentials, or the Log Analytics workspace.
- Azure removes a cluster's node group with the cluster. No kit deletes that
  group itself.
- A deleted key vault stays soft-deleted for 7 days. Purge protection stops
  anyone removing it sooner.
- A deleted Log Analytics workspace stays soft-deleted for 14 days and its name
  stays taken. The kit makes a new name each run and never force-deletes or
  purges one. The kit's workspace lives in its own group. The shared
  observability sink lives in a different group that no run deletes.
- Without `--keep-group`, the whole test resource group.
- A run deletes only inside a group that carries the kit's `created-by` tag, holds
  only the resource types the kit creates, and is in the subscription you named.
- Use a test subscription only.

## Settings

All test settings are in [config.sh](config.sh): the region (`TEST_LOCATION`),
the instance number (`TEST_SUFFIX`), the organisation part of each name, the
tags, and the names of the platform group and the identities. It also holds the
region codes. Every value can be set in the environment for one run.

To move the tests to another region, change `TEST_LOCATION` in `config.sh` and
nothing else. The default is East US, whose code is `eus`. If the region is not
listed, add its Microsoft Cloud Adoption Framework abbreviation to `region_code`
in `config.sh`. Every script refuses an unlisted region before it calls Azure.

See [prices by region](PRICING.md) for what each kit costs per run in nine regions
and the recommended region rule.

Resource names use the region code, not the region name, as the
[naming convention](../../../architecture/naming-convention.md) asks. This page
writes them as `<code>-<suffix>`. With the defaults that is `eus-001`.

Four names already exist in Azure and cannot change without rebuilding what is
in them: the platform group and the three identities. They are exceptions to the
convention. `config.sh` sets them by hand, with a comment, and they do not move
with the region. `scripts/check_names.py` lists the same exceptions.

## One-time setup

1. Create the platform group (`IDENTITY_GROUP` in `config.sh`) with a
   user-assigned managed identity for the tests (`IDENTITY`).
2. Create the custom role `AAC test lock operator`, which lets the identity make
   and remove delete locks. `setup-groups.sh` does not create it.
3. Sign in as yourself, with rights to create roles and assign them on the
   subscription, and run:

   ```sh
   infra/tests/azure/setup-groups.sh "<subscription name>"
   ```

   It creates and tags 58 test groups (nine with a kit, eight without, see
   [Groups with no kit yet](#groups-with-no-kit-yet), and 41 empty groups for the
   other register rows, see [Groups for the other register rows](#groups-for-the-other-register-rows)),
   gives the identity **Contributor** on each, and gives it the lock role once, on
   the whole subscription. It adds the subscription to the role's assignable
   scopes first if it is not there. A second run changes nothing.
   For AKS it makes a second identity for the cluster, gives that identity
   **Network Contributor** on the AKS group, and gives the test identity
   **Managed Identity Operator** on it. It also makes the custom role
   `AAC test group reader` and gives it to the test identity on the
   [whole subscription](#what-the-identity-can-see). It checks all 58
   groups first. If one has no tag but holds resources, or that role already
   exists and allows more, it changes nothing and says so. It also makes the
   [shared observability sink](#shared-observability-sink). It worked when
   nineteen lines start with `OK`. You can run it again safely.
4. Register any resource provider it names. Give the identity nothing else at
   subscription scope.
5. For the workflow, create a GitHub environment named `azure-test`, limited to
   the `main` branch. Add a
   [federated credential](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
   for that environment, and the repository secrets `AZURE_CLIENT_ID`,
   `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`.

Anyone who can change `main` can use the identity. Protect that branch.

### What the identity can see

`AAC test group reader` allows one action on the whole subscription,
`Microsoft.Resources/subscriptions/resourceGroups/read`. The AKS test needs it
to confirm that the cluster's node group has gone.

| With this role, the identity | |
| --- | --- |
| Can see | Every resource group in the subscription: whether it exists, its name, region, tags and the resource that manages it |
| Cannot see | The resources inside those groups, their data, keys or role assignments |
| Cannot do | Create, change or delete anything |

Group names and tags can say things about other work in the subscription. Use a
test subscription that holds nothing else. The identity's rights inside the 58
test groups come from the other roles above.

| Service | Resource group | Kit notes |
| --- | --- | --- |
| `event-hubs` | `rg-aactest-evh-test-<code>-<suffix>` | [Event Hubs](event-hubs/README.md) |
| `virtual-network` | `rg-aactest-network-test-<code>-<suffix>` | [Virtual Network](virtual-network/README.md) |
| `container-registry` | `rg-aactest-acr-test-<code>-<suffix>` | [Container Registry](container-registry/README.md) |
| `key-vault` | `rg-aactest-kv-test-<code>-<suffix>` | [Key Vault](key-vault/README.md) |
| `kubernetes-service` | `rg-aacaks-test-<code>-<suffix>` | [Kubernetes Service](kubernetes-service/README.md) |
| `postgresql-flexible-server` | `rg-aactest-postgresql-test-<code>-<suffix>` | [PostgreSQL](postgresql-flexible-server/README.md) |
| `log-analytics-workspace` | `rg-aactest-lawkit-test-<code>-<suffix>` | [Log Analytics workspace](log-analytics-workspace/README.md) |
| `managed-identity` | `rg-aactest-mi-test-<code>-<suffix>` | [Managed identity](managed-identity/README.md) |
| `hub-spoke-platform` | `rg-aactest-hubspoke-test-<code>-<suffix>` | [Hub-spoke platform](hub-spoke-platform/README.md) |

### Groups with no kit yet

`setup-groups.sh` also makes and tags the groups for eight resources that have no
kit. The identity has **Contributor** on each, and the lock role covers them
through the subscription, so access is ready before the kit is written. The
list is `ACCESS_ONLY` in `lib.sh`. These names are not runnable. `run.sh`,
`prerequisites.sh` and `teardown.sh` refuse them as unknown services.

| Resource | Resource group |
| --- | --- |
| `log-analytics` | `rg-aactest-law-test-<code>-<suffix>` |
| `blob-storage` | `rg-aactest-blob-test-<code>-<suffix>` |
| `service-bus` | `rg-aactest-sb-test-<code>-<suffix>` |
| `container-apps` | `rg-aactest-ca-test-<code>-<suffix>` |
| `azure-sql` | `rg-aactest-sql-test-<code>-<suffix>` |
| `app-service` | `rg-aactest-app-test-<code>-<suffix>` |
| `functions` | `rg-aactest-fn-test-<code>-<suffix>` |
| `api-management` | `rg-aactest-apim-test-<code>-<suffix>` |

### Groups for the other register rows

Every row in `architecture/resource-coverage.yaml` with `deployable: true` has a
`test_group` code. [test-groups.txt](test-groups.txt) lists the codes in register
order. `setup-groups.sh` makes one empty group, `rg-aactest-<group code>-test-<code>-<suffix>`,
for each code that no kit or access-only service above already covers (41 today),
and gives the identity **Contributor** on it. An empty group costs nothing.
`scripts/tests/test_test_groups.py` fails when the list and the register differ, or
when a deployable row has no code.

When you add a kit, move its name from `ACCESS_ONLY` to `SERVICES` in `lib.sh`
and to the list in `load_service`. Remove its case from `load_access_only`, and
add its `service.sh`.

`log-analytics` is the exception and stays in `ACCESS_ONLY`. Its group holds the
[shared observability sink](#shared-observability-sink), and a teardown deletes
the group it runs in. The Log Analytics workspace kit is the service
`log-analytics-workspace`, with its own group, marker and workspace name, so the
sink's group never has a kit. A test checks that the two groups differ.

### Shared observability sink

`setup-groups.sh` makes one Log Analytics workspace and one workspace-based
Application Insights component in the `log-analytics` group. All their settings
are in `config.sh`, and each can be set in the environment: `LAW_NAME`,
`LAW_APPINSIGHTS_NAME`, `LAW_GROUP`, `LAW_RETENTION_DAYS` (default 30, the shortest a workspace takes) and
`LAW_DAILY_CAP_GB` (default 1).

- **They are never deleted by a test.** `run.sh`, `prerequisites.sh` and
  `teardown.sh` do not name them. A test checks this. The test identity has
  **Contributor** on the group. Setup applies a delete lock directly to the
  workspace and verifies it before reporting success.
- **Public network access is left at Azure's default.** The sink is for test
  data only, and a private link needs a network the test subscription does not
  have.
- **Retention is a request, not a promise.** Microsoft Learn gives 4 days as the
  shortest retention for a table. The shortest for a whole workspace is not
  verified. After it creates the workspace, setup reads the retention and the cap
  back from Azure. If either differs, setup prints a line that does not start
  with `OK`, names the stored value, and exits with an error.
- **It needs the Azure CLI `application-insights` extension.** Setup does not
  install it. If it is missing, setup stops before it changes anything and gives
  the command: `az extension add --name application-insights`.
- **Kits can read the workspace.** `workspace_id` in `lib.sh` prints its resource
  ID. `export_workspace_id` sets `WORKSPACE_ID` for a later change to pass to a
  module's `diagnostic_settings`. The Key Vault and
  Kubernetes Service kits use it, through the example's
  `log_analytics_workspace_id`, and only read the workspace. The ID holds the
  subscription ID, so keep it in a variable and out of logs. The wait for rows is
  one function, `diagnostics_wait_for_rows` in `lib.sh`.

It worked when `az monitor log-analytics workspace show --resource-group <LAW_GROUP> --name <LAW_NAME>`
returns the retention and cap above.

## Run from your machine

You need Terraform, `az`, `jq`, `opa`, `rsync`, `git` and the repository's `.venv`
with Checkov. Run from the repository root, one service at a time:

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
WORK=<a directory outside the repository that does not exist yet>
. infra/tests/azure/config.sh
for service in event-hubs virtual-network container-registry key-vault kubernetes-service postgresql-flexible-server managed-identity log-analytics-workspace hub-spoke-platform; do
  infra/tests/azure/run.sh "$service" "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" "$WORK/$service" --keep-group
done
```

The command is
`run.sh <service> <location> <suffix> <subscription> <work-dir> [--keep-group]`.
Each run tears itself down before the next one starts. The loop carries on after a
failed run, so read each result. `--keep-group` keeps the groups that
`setup-groups.sh` made, with their role assignments.

It refuses to start, and changes nothing, if the service is unknown,
`AZURE_CONFIG_DIR` is unset, the work directory is inside the repository, the
signed-in subscription does not match, or the resource group already holds a
resource. AKS also refuses if its node group exists or cannot be read. After a
refusal nothing is torn down. Clear leftovers as in
[A run was cancelled](#a-run-was-cancelled).

Each step prints one line.

| Line | Meaning |
| --- | --- |
| `PASS` | The step showed what it set out to show |
| `FAIL` | The test could not show it. Read the log named in the work directory |
| `FINDING` | The test ran and found a defect in the design |
| `SKIP` | The step does not apply to this service. The reason follows |

Exit codes: 0 all passed, 1 a step failed or something remains, 2 refused to start,
3 a finding and nothing else.

It worked when each run ends `RESULT: PASS` after `STEP 8d empty-group: PASS` (or
`delete-group` without `--keep-group`). Each run that starts writes `evidence.md`
and `junit.xml`. When Azure returns Activity Log entries, `activity-log.json`
contains the event times, operations, levels and statuses for the test group.
The report says when the snapshot is truncated. Later events can still arrive.

After teardown, the harness reports the cost Azure returned for the group in the
query window or explains why the result is unavailable. Costs can arrive later.
If the group is reused, the result can include earlier runs. Activity Log and cost
reads require separate access at their Azure scopes.

Delete the work directories when you have what you need. They hold state, plans
and logs with real resource IDs. Do not copy them into this repository.

## Steps

| Step | Name | What it proves |
| --- | --- | --- |
| 1 | prerequisites | The tagged group exists, with anything the example needs first |
| 2 | plan | The example plans with nothing changed or destroyed |
| 3 | policy-checks | The expected resource types are in the plan, OPA denies nothing and Checkov passes. Otherwise nothing is applied |
| 4 | apply | The saved plan applies as planned |
| 5 | as-built | Azure's settings match the requirements in `<service>/as-built.yaml` |
| 5b | diagnostics | Key Vault, Kubernetes Service and PostgreSQL only: rows for the resource reach the shared workspace within 15 minutes, or 20 for PostgreSQL (`AZKVAuditLogs`, `AKSAuditAdmin`, `PGSQLServerLogs`). The other kits have no such step, see [Diagnostics by kit](#diagnostics-by-kit) |
| 5c | policy | Owner-run only, skipped by default. Azure evaluates the kit's Azure Policy definitions on the kit's group and calls the right resources Compliant, see [Policy step](#policy-step-5c) |
| 6 | per service | A delete is refused (Event Hubs, Container Registry, Key Vault, managed identity, Log Analytics workspace), a local administrator credential is refused (AKS), or public network access reads Disabled and no firewall rule is listed (PostgreSQL) |
| 7 | drift | A hand change is caught by plan and as-built, then fixed |
| 8 | destroy and clean up | Nothing is left behind. For AKS, 8e shows the node group has gone |

Teardown runs on a normal finish, a failure, Ctrl-C, TERM or HUP, and ignores a
second signal while it runs. For Event Hubs it first removes the delete lock with
`lock=null`, because Azure refuses to delete child resources that inherit it.

## Policy step (5c)

Event Hubs, Container Registry, Key Vault, Kubernetes Service and PostgreSQL
carry `SVC_POLICY_DIR`. Step 5c is off unless `AAC_POLICY_RUN=1` is set, and a
default run records it as `SKIP`. The owner runs it by hand.

- It needs Resource Policy Contributor at subscription scope, held by the person
  running it. A policy definition lives at subscription scope even when the
  assignment is at the group, so a role on the group is not enough.
- The test identity has no such role and is not given one. It cannot run this step.
- The whole opt-in run, not only this step, then uses the owner's elevated rights.
  Its result is not evidence of what the Contributor-only test identity can do.
- It makes each definition, assigns it to the kit's group, scans, reads the state
  and removes everything. Names and metadata carry a per-run token, and it deletes
  only what carries that token.
- `POLICY_WAIT` (default 900 seconds) bounds the scan, and `POLICY_POLL` (default
  15) the read. Both must be positive whole numbers. A scan took about 12 minutes
  on 15 December 2026, so raise `POLICY_WAIT` if a run times out.
- Both must be whole numbers: `POLICY_WAIT` 1 to 7200, `POLICY_POLL` 1 to 300. The run
  refuses to start otherwise. It accepts a result only when two reads one poll apart
  agree, and says how many resources Azure evaluated.
- After a killed run, list what is left with
  `az policy definition list --query "[?starts_with(name,'aactest-')].name" -o tsv`
  and delete only the names you recognise with `az policy definition delete --name <name>`.
  Assignments sit on the kit's group, which the run deletes.
- Only `Compliant` passes. `NonCompliant` is a FINDING. Any other state is a FAIL.

## Diagnostics by kit

Step 5b proves a resource's logs reach the shared workspace. Azure Monitor's
supported-logs reference, read 12 December 2026, gives the category for each kit.

| Kit | Category | Table | Status |
| --- | --- | --- | --- |
| Key Vault | `AuditEvent` | `AZKVAuditLogs` | Step 5b, proved on 11 December 2026 |
| Container Registry | `ContainerRegistryLoginEvents` | `ContainerRegistryLoginEvents` | Not wired. See its [evidence](container-registry/evidence-2026-12-12-diagnostics.md) |
| Kubernetes Service | `kube-audit-admin` | `AKSAuditAdmin` | Wired. PASS, 68 seconds. See its [evidence](kubernetes-service/evidence-2026-12-12-diagnostics.md) |
| PostgreSQL | `PostgreSQLLogs` | `PGSQLServerLogs` | Wired, with a server restart as the event. Not yet run on real Azure. Earlier idle runs wrote no row. See its [evidence](postgresql-flexible-server/evidence-2026-12-15-diagnostics.md) |
| Event Hubs | `RuntimeAuditLogs` | `AZMSRuntimeAuditLogs` | Not wired. See its [evidence](event-hubs/evidence-2026-12-12-diagnostics.md) |
| Virtual Network, Hub-spoke platform | `VMProtectionAlerts` | `AzureDiagnostics` | Not proven. The category records DDoS alerts only, so rows may never arrive. They return when a category that produces rows exists |
| Managed identity | None | None | Unsupported. Azure Monitor's supported-logs and supported-metrics reference has no page for `Microsoft.ManagedIdentity/userAssignedIdentities`, so there is no category to send. Checked 12 December 2026 |
| Log Analytics workspace | `Audit` | Not checked | Out of scope here. It has its own ticket |

## A run was cancelled

After a `kill -9` or a lost machine, the next run refuses to start because the
group is not empty. This command deletes every resource of the kit's types in the
group, including any you added by hand, so list the group first
(`az resource list -g <group> -o table`). Then delete what is left:

```sh
infra/tests/azure/teardown.sh <service> "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" --keep-group --remove-leftovers
```

It worked when it ends `is empty and kept.` and exits 0. It refuses, before it
deletes anything, if the tag is wrong, the group holds a type the kit does not
create, or someone else's lock is there.

## Run from GitHub

The [Azure test workflow](../../../.github/workflows/azure-test.yml) signs in as
the managed identity, so no secret or personal sign-in is used.

1. Run setup above once. A run does not create its resource group.
2. Open **Actions**, **Azure test**, **Run workflow** on `main`.
3. Choose one pattern, or `all` to run them one at a time.

The job summary shows the harness and cleanup outcomes and the evidence report.
Each job uploads its report, JUnit results and any Activity Log evidence it received.
A job stops without changing anything if its group already holds resources.

For PostgreSQL, set the repository secrets `PG_ENTRA_ADMIN_OBJECT_ID` and
`PG_ENTRA_ADMIN_NAME` so Actions masks them in logs. Set the repository variable
`PG_ENTRA_ADMIN_TYPE` for the administrator type.

The GitHub identity may lack permission to read Activity Log or costs. The
summary reports when those results are unavailable.

Do not run a kit from your machine while the workflow is running.

## Tests of the scripts

`python -m pytest -q infra/policy-as-code` runs the scripts against stub `az`,
`terraform`, `opa` and `checkov` commands. The stubs prove the scripts' logic, not
Azure's behaviour. Only a real run does that.

## Results

| Date | Example | Result | Not covered |
| --- | --- | --- | --- |
| 8 December 2026 | `virtual-network`, `australiaeast`, one subnet | Plan, apply and destroy succeeded. Subnet had the security group and default outbound access off, all four tags present, and Azure's activity log showed the managed identity as the caller | Flow logs, peering, reserved subnets, DDoS, encryption, diagnostics, lock, policy checks on the real plan, runbook steps |
| 11–12 December 2026 | All nine kits (`container-registry`, `event-hubs`, `hub-spoke-platform`, `key-vault`, `kubernetes-service`, `log-analytics-workspace`, `managed-identity`, `postgresql-flexible-server`, `virtual-network`) | Each kit recorded a `PASS` in its `evidence-2026-12-11.md` file (plus `evidence-2026-12-11-diagnostics.md` / `evidence-2026-12-12-diagnostics.md` for diagnostics runs). See each kit folder and `architecture/resource-coverage.yaml` for exact scope and limits | Production workloads, unexercised features, unassigned Azure Policy definitions and services changed after the test date (`check_stale_proof.py`) |

One successful run does not make a pattern `verified`.
