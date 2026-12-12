terraform {
  backend "azurerm" {}
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.81.0"
    }
  }
}

provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {
    recovery_service {
      vm_backup_stop_protection_and_retain_data_on_destroy = true
      purge_protected_items_from_vault_on_destroy          = false
    }
  }
}

module "backup" {
  source                    = "../../modules/management/backup"
  source_vm_id              = var.source_vm_id
  vault_name                = var.vault_name
  vault_resource_group_name = var.vault_resource_group_name
  policy_name               = var.policy_name
  backup_time_utc           = var.backup_time_utc
  retention_days            = var.retention_days
}
