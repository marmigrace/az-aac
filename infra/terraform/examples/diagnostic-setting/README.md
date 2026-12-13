# Key Vault audit logging example

Send the AuditEvent category from an existing Key Vault to one Log Analytics workspace.

**Renaming or removing this setting can interrupt audit logging. Obtain the monitoring owner's approval and confirm continuity before changing it.**

## Prerequisites

Use Terraform 1.11 or later within 1.x with the AzureRM 4.81.0 lock. Arrange permission to manage the diagnostic setting and use the workspace.
Confirm the vault supports the category and resource-specific destination. Check for existing settings and any policies that manage them.
Keep existing settings intact. Stop if another deployment owns the same setting.

## Usage

Run the example checks here. Expect every synthetic plan to pass without Azure access.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
```

For an authorised lab, supply all four values privately.

- `subscription_id` selects the approved subscription for both resources.
- `resource_id` is the existing Key Vault ID.
- `workspace_id` is the existing Log Analytics workspace ID.
- `name` identifies the new setting. Keep it fixed once created.

Configure an isolated Azure Storage backend using federated access, `storage_account_name`, `container_name` and a unique `key`.
Keep backend values, state, inputs, raw logs and plans outside Git.

Follow the [monitoring pattern](../../../../architecture/patterns/management/central-monitoring.md) and [runbook](../../../../architecture/runbooks/azure-monitor.md).
Expect one new setting with `Dedicated` routing, no vault or workspace changes and no role grants.
Use the `diagnostic_setting_id` and `name` outputs for readback. Perform an authorised synthetic operation and check for its recent record in `AZKVAuditLogs`.
If the table or row is missing, investigate routing, permissions, delays and destination support before claiming delivery.

## Security

The [module](../../modules/management/diagnostic-setting/README.md) leaves retention, alerting and audit-reader access with the monitoring owner.
The example has no Azure test record. A passing mock cannot confirm ingestion, destination support or the cost of logging.
