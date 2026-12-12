# Management patterns

The patterns cover monitoring, backup and recovery. Live recovery exercises remain outstanding.

| Pattern | Maturity |
| --- | --- |
| [Central monitoring](central-monitoring.md) | Guidance only, no Terraform yet |
| [Private Log Analytics workspace](private-log-analytics-workspace.md) | Guidance only, no Terraform yet |
| [Protect one Ubuntu virtual machine with daily Azure Backup](management-backup-standard.md) | Guidance with an offline example |
| [Decide whether to replicate a Linux virtual machine between zones](management-siterecovery-standard.md) | Design only pending an approved source and target |

`infra/terraform/modules/management/monitor/` is a planned component path
that does not exist.
Assess [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document telemetry sources, retention, alert ownership and
operational dependencies. See the [pattern index](../README.md).
