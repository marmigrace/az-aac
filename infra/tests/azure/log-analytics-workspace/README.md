# Log Analytics workspace test

This test builds the
[Log Analytics workspace example](../../../terraform/examples/log-analytics-workspace/README.md),
reads it back, tries to delete the locked workspace, allows shared-key
authentication by hand, fixes it, and removes it. On 25 December 2026 the kit
passed steps 1 to 8 on the current module and guard
([evidence](evidence-2026-12-25.md)). The earlier pass of 11 December 2026
([evidence](evidence-2026-12-11.md)) pre-dates the module change of 13 December
2026 (`check_stale_proof.py`).

## What this deletes, and what stays

**Azure keeps a deleted workspace for 14 days and holds its name for that time**
([delete a workspace](https://learn.microsoft.com/azure/azure-monitor/logs/delete-workspace)).
Each run leaves one soft-deleted workspace behind. The kit does not force-delete,
purge or recover it, so each run makes a new workspace name instead. The test
sends no data, so the deleted workspace holds none. Whether a soft-deleted
workspace costs anything is not verified.

- The run deletes the workspace and its lock. It makes nothing else.
- Without `--keep-group`, it also deletes the group
  `rg-aactest-lawkit-test-<code>-<suffix>`.
- A run does not start while the group holds a resource.
- **The kit never uses the group that holds the shared observability sink.**
  [The Azure tests README](../README.md#shared-observability-sink) names it. No
  test may delete the sink, and a teardown deletes the group it ran in. The kit has
  its own group, marker and workspace name, and nothing in it names the sink. A
  test checks this.

## Inputs and command

Set up once as the [Azure tests README](../README.md#one-time-setup) says. Run
`setup-groups.sh` again if you ran it before this kit existed: it makes the kit's
group and gives the identity the lock role on it. The fixed values are in
[log-analytics-workspace.tfvars.json](log-analytics-workspace.tfvars.json).

```sh
export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
. infra/tests/azure/config.sh
infra/tests/azure/run.sh log-analytics-workspace "$TEST_LOCATION" "$TEST_SUFFIX" "<subscription name or ID>" <work directory> --keep-group
```

Each run makes a new workspace name, for example `log-aac1a2b3c4d-test-eus-001`,
so a repeat run within 14 days does not meet a soft-deleted workspace.

To fix the name for a reviewed run, so a plan scope written beforehand can match
it, set `AAC_WORKSPACE_NAME`, for example `log-aactest-lawkit-test-eus-001`: aactest,
a workload, test, the region code, the suffix. Unset or empty keeps the random
name. Any other value stops the run before the plan. A fixed name used again within
14 days meets the soft-deleted workspace, so change it between runs.

It worked when it ends `RESULT: PASS` and step 8d shows the group is empty. If
the run fails, read the step lines and then
[clear what is left](../README.md#a-run-was-cancelled). That also soft-deletes
any workspace in the group.

## What it builds and costs

One workspace with a 30-day retention, a 1 GB daily cap, public query and
ingestion off, shared-key authentication off, and a `CanNotDelete` lock. The
module takes the pricing tier from the Azure Verified Module. This kit does not
check that it is `PerGB2018`, so that is unproven. The kit needs no network,
private endpoint, diagnostic setting or role assignment.

The test sends no data. The cost per run is not estimated. Check current prices
for your region, and that teardown passed.

## What it checks

- Step 3 runs the repository's Checkov checks (`CKV_AAC_*`) and OPA policy on
  the plan, and refuses to apply if either reports a problem. OPA covers GR-001,
  GR-003, GR-007 and LAW-STD-016. The Checkov directory is
  `infra/policy-as-code/checkov/log-analytics/checks`.
- Step 5 reads the workspace back with [as-built.yaml](as-built.yaml).
- Step 6 (`lock-refuses-delete`) tries to delete the workspace with the CLI.
  Azure must refuse with `ScopeLocked`, the workspace must still read back, and
  the lock must be `CanNotDelete` (LAW-STD-016). If the delete works, the step
  reports a finding. That delete soft-deletes this run's own workspace, nothing
  else.
- Step 7 sets `disableLocalAuth` to `false` by hand. The plan and the as-built
  check must both notice (LAW-STD-003). The run then applies the plan to put it
  back. The 11 December 2026 run verified `disableLocalAuth` drift detection in
  a real `azapi` plan.

## What is not checked

[as-built.yaml](as-built.yaml) checks LAW-STD-002, 003, 005, 006, 016, 017, 023
and 027, and gives a reason for each requirement it does not check. The gaps are
role assignments (001, 004), the private link scope (007, 008, 009, 028), the
audit diagnostic setting (010), alerts and budgets (011, 022), table settings
(018, 024), data export (019) and the pricing tier (026).
