terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.81, < 5.0"
    }
  }
}

# Written with azurerm, not the Azure Verified Module
# avm-res-managedidentity-userassignedidentity 0.6.0. That module creates every
# federated credential in one for_each, so Terraform sends the writes at the same
# time and Azure refuses them with HTTP 409. It also takes the audience as an
# input and creates role assignments, and this module fixes the audience and
# creates none.
resource "azurerm_user_assigned_identity" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_management_lock" "this" {
  count = var.lock == null ? 0 : 1

  name       = coalesce(var.lock.name, "lock-${var.name}")
  scope      = azurerm_user_assigned_identity.this.id
  lock_level = var.lock.kind
  notes      = "Cannot delete the identity."

  # Made after the last federated credential, so on a full destroy only,
  # Terraform removes the lock before it removes any credential. Removing one
  # credential while the lock is on may be blocked, because the lock is on the
  # parent identity. One Azure CLI run in East US refused deleting a federated credential under the lock (ScopeLocked) and allowed creating one; the Terraform path (delete through a plan) was not tested.
  depends_on = [azurerm_federated_identity_credential.slot_20]
}
