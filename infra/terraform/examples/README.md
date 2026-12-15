# Terraform examples

Choose one service and run the checks from its example directory.

**Keep deployment inputs, plans and state outside Git. Never use mock values for a live deployment.**
A successful mock plan cannot verify Azure access, regional capacity or recovery.
Read the selected example, its [module and design](../modules/README.md) and the [runbook](../../../architecture/runbooks/README.md).

## Offline checks

Use a clean checkout with the required Terraform version and locally available dependencies.
Run these commands from the selected root with no Azure credentials.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Stop on dependency drift or a failed check. Initialisation can download dependencies if they are missing.
For an authorised Azure test, use a separate checkout and protected backend. Follow the service instructions and agree cleanup before applying a plan.

## Choose a root

Each link opens a separate example. Use the [landing zone](../environments/reference-landing-zone/README.md) to review the hub and spoke composition.

| Domain | Example directories |
| --- | --- |
| AI | [ai-gateway](ai-gateway/README.md), [ai-search](ai-search/README.md), [ai-services](ai-services/README.md), [microsoft-foundry](microsoft-foundry/README.md) |
| Compute | [app-service](app-service/README.md), [batch](batch/README.md), [devtest-labs](devtest-labs/README.md), [functions](functions/README.md), [virtual-desktop](virtual-desktop/README.md), [virtual-machines](virtual-machines/README.md), [vm-image-builder](vm-image-builder/README.md), [vm-scale-sets](vm-scale-sets/README.md) |
| Containers | [container-apps](container-apps/README.md), [container-instances](container-instances/README.md), [container-registry](container-registry/README.md), [kubernetes-service](kubernetes-service/README.md) |
| Data | [azure-files](azure-files/README.md), [azure-sql](azure-sql/README.md), [blob-storage](blob-storage/README.md), [container-storage](container-storage/README.md), [data-explorer](data-explorer/README.md), [data-lake-storage](data-lake-storage/README.md), [database-engines-on-vms](database-engines-on-vms/README.md), [database-migration-service](database-migration-service/README.md), [databricks](databricks/README.md), [elastic-san](elastic-san/README.md), [managed-disks](managed-disks/README.md), [managed-lustre](managed-lustre/README.md), [managed-redis](managed-redis/README.md), [mysql](mysql/README.md), [netapp-files](netapp-files/README.md), [postgresql-flexible-server](postgresql-flexible-server/README.md) |
| Integration | [api-center](api-center/README.md), [api-management](api-management/README.md), [app-configuration](app-configuration/README.md), [event-grid](event-grid/README.md), [event-hubs](event-hubs/README.md), [service-bus](service-bus/README.md) |
| Management | [automation](automation/README.md), [backup](backup/README.md), [chaos-studio](chaos-studio/README.md), [diagnostic-setting](diagnostic-setting/README.md), [log-analytics-workspace](log-analytics-workspace/README.md), [network-watcher](network-watcher/README.md), [site-recovery](site-recovery/README.md) |
| Networking | [azure-firewall](azure-firewall/README.md), [bastion](bastion/README.md), [ddos-protection](ddos-protection/README.md), [edge-traffic-management](edge-traffic-management/README.md), [firewall-policy](firewall-policy/README.md), [hybrid-connectivity](hybrid-connectivity/README.md), [nat-gateway](nat-gateway/README.md), [network-security-group](network-security-group/README.md), [private-dns-zone](private-dns-zone/README.md), [private-endpoint](private-endpoint/README.md), [regional-traffic-management](regional-traffic-management/README.md), [route-table](route-table/README.md), [virtual-network](virtual-network/README.md), [virtual-wan](virtual-wan/README.md) |
| Security | [key-vault](key-vault/README.md), [managed-identity](managed-identity/README.md) |
