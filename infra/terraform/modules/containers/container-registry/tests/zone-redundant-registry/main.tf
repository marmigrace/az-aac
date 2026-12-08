# Test fixture only. Seeds mock state for ../baseline.tftest.hcl: the module's
# registry as Azure would report it with zone redundancy on. Do not deploy.
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 4.0, < 5.0"
    }
  }
}

variable "name" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "tags" {
  type = map(string)
}

resource "azurerm_container_registry" "this" {
  #checkov:skip=CKV_AZURE_164:Mock-only test fixture; the module itself is scanned.
  #checkov:skip=CKV_AZURE_165:Mock-only test fixture; the module itself is scanned.
  #checkov:skip=CKV_AZURE_166:Mock-only test fixture; the module itself is scanned.
  #checkov:skip=CKV_AZURE_167:Mock-only test fixture; the module itself is scanned.
  #checkov:skip=CKV_AZURE_237:Mock-only test fixture; the module itself is scanned.
  name                          = var.name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  sku                           = "Premium"
  public_network_access_enabled = false
  admin_enabled                 = false
  anonymous_pull_enabled        = false
  network_rule_bypass_option    = "None"
  zone_redundancy_enabled       = true
  tags                          = var.tags
}
