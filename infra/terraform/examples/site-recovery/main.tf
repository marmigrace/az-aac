module "site_recovery" {
  source                   = "../../modules/management/site-recovery"
  automation_account_id    = var.automation_account_id
  cache_storage_account_id = var.cache_storage_account_id
  location                 = var.location
  managed_disks            = var.managed_disks
  name                     = var.name
  policy                   = var.policy
  readiness                = var.readiness
  source_vm                = var.source_vm
  target                   = var.target
  vault                    = var.vault
}
