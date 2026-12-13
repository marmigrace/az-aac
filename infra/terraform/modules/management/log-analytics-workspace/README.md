# Log Analytics workspace module

Creates one Log Analytics workspace with public access off. It uses the Azure
Verified Module
[`Azure/avm-res-operationalinsights-workspace/azurerm`](https://registry.terraform.io/modules/Azure/avm-res-operationalinsights-workspace/azurerm/0.7.0)
0.7.0 (Terraform 1.16+). The module is before version 1.0. It can also create
one optional workspace-based Application Insights component, written here with
`azurerm`.

It creates no private link scope, private endpoint or private DNS. The network
owner supplies those, and adds the workspace to the scope. Private client
query and applicable ingestion require those paths. Azure resource diagnostic
settings use a service-managed channel that the workspace public network flags
do not govern; see the [workspace design](../../../../../architecture/reference-architectures/management/log-analytics-workspace-platform.md).

## Changes that lose data

Read this before you plan a change to an existing workspace.

- **Changing `name` or `location` replaces the workspace.** The new workspace is
  empty. The old data goes with the old workspace (inferred, not tested).
- **Shortening retention can remove data for good.** Azure Monitor Logs waits
  30 days, then removes it. See the
  [runbook](../../../../../architecture/runbooks/log-analytics.md).
- **A permanent delete cannot be undone.** The recorded test proves only that
  the lock refused an ordinary delete. Permanent-delete behaviour with the
  lock present is unverified. Do not remove the lock without approval; a
  permitted soft delete has a 14-day recovery window.
- **Turning `lock` off, then destroying, deletes the workspace.** Remove the
  lock through a reviewed plan first.
- Stop and ask for approval if a plan replaces or destroys the workspace.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azapi_resource` | `Microsoft.OperationalInsights/workspaces` | Yes | Always |
| `azapi_resource_action` | Reads the workspace shared keys once, at creation | No | Always |
| `azapi_resource` | `Microsoft.OperationalInsights/workspaces/tables` | No tags | One per `tables` entry |
| `azapi_resource` | `Microsoft.Insights/diagnosticSettings` | No tags | One per `diagnostic_settings` entry |
| `azapi_resource` | `Microsoft.Authorization/locks` | No tags | Unless `lock = null` |
| `time_sleep` | None (pause before removing the lock) | No tags | Unless `lock = null` |
| `azurerm_application_insights` | `Microsoft.Insights/components` | Yes | Only with `application_insights` |

Policy checks must match `azapi_resource` by its `type`, not
`azurerm_log_analytics_workspace`. The shared-key action also carries the
workspace type but is `azapi_resource_action`.

Providers installed: `Azure/azapi`, `hashicorp/azurerm` and `hashicorp/time`.

## Defaults to check

| Input | Default | Standard line and basis |
| --- | --- | --- |
| `public_network_access_for_query_enabled` | `false` | LAW-STD-005. Queries through Azure Resource Manager (Logic Apps, VM insights, Container insights) cannot use private link and stop working. An approved GR-001 exception allows `true` |
| `public_network_access_for_ingestion_enabled` | `false` | LAW-STD-006. A sender with no private path loses its logs, so list the senders first |
| `local_authentication_enabled` | `false` | LAW-STD-003. A sender that needs a shared key loses its logs. Which senders is unverified |
| `resource_only_permissions_allowed` | `false` | LAW-STD-002. `false` requires workspace permissions |
| `retention_in_days` | None, you supply it | LAW-STD-017. 30 to 730 |
| `daily_quota_gb` | None (no cap) | LAW-STD-023. Collection stops at the cap, security data included. Set an alert (LAW-STD-011) |
| `tables` | None | LAW-STD-018 and LAW-STD-024. Plan is `Analytics` or `Basic` |
| `diagnostic_settings` | None | LAW-STD-010. Send the query audit category to a destination you approve |
| `lock` | `CanNotDelete` | LAW-STD-016. `null` removes it, for a throwaway test workspace only |
| `application_insights` | None | Optional. Stores its data in this workspace |

Retention limits. A workspace rejected less than 30 days when the shared test
workspace was created in a test subscription on 2026-12-09. That was not this
module, and Microsoft Learn is not yet checked. The
4-day minimum applies to each table only, and
[Microsoft Learn](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)
gives 4 to 730 days for the Analytics retention of a table. The workspace upper
limit of 730 is unverified. A Basic table sets only `total_retention_in_days`.

The module does not accept the Auxiliary table plan, because the Azure Verified
Module documents only `Basic` and `Analytics`. The pricing tier stays at the
module's default of `PerGB2018`. LAW-STD-026 is yours to review.

## Inputs and outputs

**You supply:** `name`, `parent_id` (the resource ID of an existing resource
group), `location`, `retention_in_days` and `tags`. The tags must hold non-blank
`cost_centre`, `owner`, `environment` and `data_classification` values (GR-003).

**Outputs:**

| Output | Use |
| --- | --- |
| `id` | Pass as `workspace_resource_id` in another module's `diagnostic_settings` |
| `name` | The workspace name |
| `workspace_id` | The customer ID (a GUID), used by agents and data collection. It is not the resource ID |
| `public_network_access_for_query`, `public_network_access_for_ingestion` | Read back from Azure after apply |
| `local_authentication_disabled`, `resource_only_permissions_allowed` | Read back from Azure after apply |
| `retention_in_days`, `daily_quota_gb` | Read back from Azure after apply. A daily cap of `-1` means no cap |
| `table_settings`, `diagnostic_setting_keys`, `lock_level` | What the module asked for. They are not read back |
| `application_insights_id` | `null` unless `application_insights` is set |

The module does not output the shared keys or the Application Insights
connection string.

## How each requirement is tested

Both proofs use mock providers and make no Azure call. The mock provider in
`tests/baseline.tftest.hcl` returns fixed values. A run that reads an `output.*`
read-back therefore proves only how the module maps what Azure returns. It does
not prove what the module sends. The planned values are proven in
[test_log_analytics_planned_workspace.py](../../../../policy-as-code/opa/tests/test_log_analytics_planned_workspace.py).

| Requirement | Run in `tests/baseline.tftest.hcl` | Test on the planned resources |
| --- | --- | --- |
| LAW-STD-002 | `LAW_STD_002_*` | `test_law_std_002_*` |
| LAW-STD-003 | `LAW_STD_003_*` | `test_law_std_003_*` |
| LAW-STD-005 | `LAW_STD_005_*` | `test_law_std_005_*` |
| LAW-STD-006 | `LAW_STD_006_*` | `test_law_std_006_*` |
| LAW-STD-010 | `LAW_STD_010_*` | `test_law_std_010_*` |
| LAW-STD-016 | `LAW_STD_016_*` | `test_law_std_016_*` |
| LAW-STD-017 | `LAW_STD_017_*` (read-back and range) | `test_law_std_017_*` |
| LAW-STD-018 | `LAW_STD_018_*` | `test_law_std_018_*` |
| LAW-STD-023 | `LAW_STD_023_*` | `test_law_std_023_*` |
| LAW-STD-024 | `LAW_STD_024_*` | `test_law_std_024_*` |
| LAW-STD-027 | `LAW_STD_027_*` (missing tag rejected) | `test_law_std_027_*` |

Run the module tests, then the planned-resource tests, from the repository root:

```sh
terraform -chdir=infra/terraform/modules/management/log-analytics-workspace init -backend=false
terraform -chdir=infra/terraform/modules/management/log-analytics-workspace test
python -m pytest -q infra/policy-as-code/opa/tests/test_log_analytics_planned_workspace.py
```

It worked when every run passes and pytest reports no skip. A skip proves
nothing.

Lines the module does not set are LAW-STD-001, 004, 007 to 009, 011 to 015,
019 to 022, 025, 026 and 028. The pattern and the
[runbook](../../../../../architecture/runbooks/log-analytics.md) say who does them.

The [11 December 2026 Azure test run](../../../../tests/azure/log-analytics-workspace/evidence-2026-12-11.md)
passed in `eastus`, though the module changed on 13 December 2026
(`check_stale_proof.py`) and has not been re-run since. The
[policy checks](../../../../policy-as-code/LogAnalytics.md) are partial.
