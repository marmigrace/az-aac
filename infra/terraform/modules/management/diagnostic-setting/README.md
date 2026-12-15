# Diagnostic setting module

Adds one Azure Monitor diagnostic setting to a resource that already exists. Use
it to onboard a deployed resource to monitoring without redeploying it. Key
Vault and Kubernetes Service have verified diagnostic categories in Azure test
evidence. It sends logs and metrics to a Log Analytics workspace only.

## Changes that delete or replace something

- Setting `enabled` back to `false`, or removing the module, **deletes the
  diagnostic setting this module made**. Log data already in the workspace stays
  until its retention ends. Logging stops.
- Changing `name` **replaces** the setting: Terraform deletes the old one and
  creates the new one.
- The module never creates, changes or deletes the monitored resource or the
  workspace. It reads only their IDs, and sets no `lifecycle` block on them.

## What it manages

It manages **one setting, the one you name**. A setting with a different name on
the same resource is not read, changed or removed. If you reuse the name of a
setting that already exists, import it first with `terraform import`, or
Terraform will normally refuse to create it. That refusal is unverified here.

Azure limits how many diagnostic settings one resource can have. The Azure
Monitor standard (AZMON-STD-006) records, as verified on 2026-12-10 against the
[diagnostic settings page](https://learn.microsoft.com/azure/azure-monitor/data-collection/diagnostic-settings),
that a resource can have up to five. Count the settings already on a resource
before you add one.

## Why not an Azure Verified Module

The Terraform registry has no Azure Verified Module for a standalone diagnostic
setting (checked on the registry's module search, not on the Verified Module
index). The Verified Modules for single resources, such as the Key Vault one,
embed their own `diagnostic_settings` input, but they create the resource. This
module uses `azurerm_monitor_diagnostic_setting` instead. The
[Key Vault module](../../security/key-vault/README.md) can also create a
setting, but only for a vault it creates.

## Resources created

| Terraform resource type | Azure resource type | Tagged | When |
| --- | --- | --- | --- |
| `azurerm_monitor_diagnostic_setting` | `Microsoft.Insights/diagnosticSettings` | No. The resource has no tags. | Only when `enabled` is `true` |

Provider: `hashicorp/azurerm`, 4.81 up to but not including 5.0. Terraform 1.11
or later.

## Inputs

| Input | Type | Default | Meaning |
| --- | --- | --- | --- |
| `enabled` | bool | `false` | `false` creates nothing. `true` needs at least one log category or category group (AZMON-STD-006). Metric categories alone are rejected. |
| `name` | string | none | Name of the setting. 1 to 260 characters, not blank. The 260 limit is this module's choice and is unverified. |
| `resource_id` | string | none | ID of the existing resource to monitor. |
| `workspace_id` | string | none | ID of the existing Log Analytics workspace. |
| `log_categories` | list of string | `[]` | Log categories, for example `AuditEvent`. |
| `category_groups` | list of string | `[]` | Category groups, for example `allLogs`. |
| `metric_categories` | list of string | `[]` | Metric categories, for example `AllMetrics`. |
| `log_analytics_destination_type` | string | `null` | `null` writes to the `AzureDiagnostics` table (query that table, not `AZKVAuditLogs`, for a Key Vault). `"Dedicated"` writes to resource-specific tables, when the resource supports them. The standard asks for `Dedicated` (AZMON-STD-007), but the default is `null`, so set it. |

You supply every value. The module chooses no name, region or category. Do not
guess categories for other resource types. Read them from the Microsoft Learn
reference for that service. Key Vault (`AuditEvent`) and Kubernetes Service
(`kube-audit-admin`) are verified in the recorded diagnostics evidence.

Azure keeps `"Dedicated"` only for categories that have a resource-specific table.
Key Vault `AuditEvent` and Kubernetes Service `kube-audit-admin` re-plan with
no change in the recorded evidence. Service Bus `OperationalLogs` and
`RuntimeAuditLogs` also re-planned with no change in a 15 December 2026 Azure
run, but the repository's Service Bus module does not set the attribute, so that
run does not come from the module as written. For the Storage categories
(`StorageRead`, `StorageWrite`, `StorageDelete`) and the Container Apps
categories, Azure drops the value, so setting it shows as drift on every plan.
The Blob storage, Data Lake Storage, Azure Files and Container Apps modules
therefore leave it unset. Set it only after a second plan of your own shows no
change.

## Outputs

| Output | Meaning |
| --- | --- |
| `id` | ID of the setting, or `null` when disabled. |
| `name` | The `name` input. |
| `diagnostic_setting_id` | Same value as `id`. |

## Security notes

- The module holds no credentials. It writes to the workspace through Azure's
  own routing.
- The identity that runs Terraform needs rights to write diagnostic settings on
  the resource and to use the workspace. The exact built-in roles are
  unverified here. Grant them yourself. The module grants none.
- Audit logs can hold sensitive request details. Set workspace access,
  retention and any daily cap with the workspace owner. The module sets none.

## Use it on an existing Key Vault

1. Get the vault ID and the workspace ID. For example, in a root module:

   ```hcl
   module "kv_diagnostics" {
     source = "../../modules/management/diagnostic-setting"

     enabled                        = true
     name                           = "diag-audit"
     resource_id                    = "<vault-resource-id>"
     workspace_id                   = "<workspace-resource-id>"
     log_categories                 = ["AuditEvent"]
     log_analytics_destination_type = "Dedicated"
   }
   ```

2. Run `terraform init`, then `terraform plan`.
3. Read the plan. It worked if it shows exactly one
   `azurerm_monitor_diagnostic_setting` to create and no change to the vault.
4. Apply only when the owner of the vault and workspace has approved it.
5. After apply, `diagnostic_setting_id` is not null.

Azure may take some minutes to deliver the first rows. To prove
delivery, query the `AZKVAuditLogs` table in the workspace, for example:

```kusto
AZKVAuditLogs
| where TimeGenerated >= ago(24h)
| where _ResourceId =~ "<vault-resource-id>"
| take 10
```

Rows mean it worked. The [Key Vault 11 December 2026 diagnostics run](../../../../tests/azure/key-vault/evidence-2026-12-11-diagnostics.md)
verified `AuditEvent` delivery to `AZKVAuditLogs`, and the
[Kubernetes Service 12 December 2026 diagnostics run](../../../../tests/azure/kubernetes-service/evidence-2026-12-12-diagnostics.md)
verified `kube-audit-admin` delivery to `AKSAuditAdmin`. Other resource types
and categories remain unverified.

## Test it

From this folder. The mock provider makes no Azure call.

```sh
terraform init -backend=false
terraform test
```

It worked when every run passes. These runs prove a requirement:

- `KV_STD_011_audit_event_resource_specific` proves KV-STD-011.
- `AZMON_STD_006_resource_logs_go_to_the_workspace` proves that the setting
  sends the chosen logs from the given resource to the workspace (AZMON-STD-006).
- `AZMON_STD_006_destination_that_is_not_a_workspace_is_rejected` and
  `AZMON_STD_006_metrics_only_without_resource_logs_is_rejected` prove that a
  non-workspace destination, or a setting with no resource logs, is refused.

The other runs prove that disabled creates nothing, that the outputs are null
when disabled, and that bad input is rejected.

## What this module does not do

- It writes no policy. A guardrail for it would need its own identifier, a
  Checkov check, an OPA policy with tests, and an Azure Policy definition.
- It does not create the workspace, alerts, roles or action groups.
- It has been exercised in Azure through the Key Vault and Kubernetes Service
  diagnostics runs above, not for other resource types.
