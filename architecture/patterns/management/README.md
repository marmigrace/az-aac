# Management patterns

Match monitoring, recovery and change procedures to the service under management.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Automation](automation-standard.md) | Prepare the account for hybrid jobs. Supply workers, private endpoints and reviewed job content. | [Example](../../../infra/terraform/examples/automation/README.md) | [Runbook](../../runbooks/automation-operations.md) |
| [Azure Monitor](central-monitoring.md) | Route Key Vault audit events to an existing workspace. Confirm recent records and monitoring ownership. | Separate components · [Diagnostic setting](../../../infra/terraform/examples/diagnostic-setting/README.md), [Workspace](../../../infra/terraform/examples/log-analytics-workspace/README.md) | [Runbook](../../runbooks/azure-monitor.md) |
| [Chaos Studio](chaos-standard.md) | Create a workspace covering one disposable group. Keep scenario execution under separate authority. | [Example](../../../infra/terraform/examples/chaos-studio/README.md) | [Runbook](../../runbooks/chaos-studio-operations.md) |
| [Portal dashboards](dashboards-standard.md) | Publish a read-only health view and verify the reader can access only the intended data. | Design only | [Runbook](../../runbooks/portal-dashboards-operations.md) |
| [Database Watcher](databasewatcher-standard.md) | Migrate an existing watcher. Validate replacement coverage before stopping collection. | Design only | [Runbook](../../runbooks/database-watcher-operations.md) |
| [ARM and Bicep deployment](deployment-standard.md) | Review an incremental change for one resource group and check for unexpected differences. | Design only | [Runbook](../../runbooks/arm-bicep-deployment-operations.md) |
| [Backup](management-backup-standard.md) | Protect one Linux virtual machine daily. Rehearse an isolated restore. | [Example](../../../infra/terraform/examples/backup/README.md) | [Runbook](../../runbooks/backup-operations.md) |
| [Site Recovery](management-siterecovery-standard.md) | Check replication eligibility before choosing a source. Exclude the machine-level Backup profile on the same source. | [Example](../../../infra/terraform/examples/site-recovery/README.md) | [Runbook](../../runbooks/site-recovery-operations.md) |
| [Network Watcher](networkwatcher-standard.md) | Send virtual network flow logs through an existing watcher. Reserve empty, dedicated storage first. | [Example](../../../infra/terraform/examples/network-watcher/README.md) | [Runbook](../../runbooks/network-watcher-operations.md) |
| [Log Analytics](private-log-analytics-workspace.md) | Prepare a private workspace. Check ingestion, query access and retention separately. | [Example](../../../infra/terraform/examples/log-analytics-workspace/README.md) | [Runbook](../../runbooks/log-analytics.md) |

Review alert ownership, retention and the recovery deadline. Protect the original logs before changing collection or storage.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md),
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md),
[security logging](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) and
[backup and recoverability](../../standards/all-resources/GR-008-backup-and-recoverability.md).
The standalone [Log Analytics workspace](../../../infra/tests/azure/log-analytics-workspace/evidence-2026-12-11.md)
kit passed an Azure component test on 11 December 2026. Check the
[pattern index](../README.md) for maturity and the
[coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
