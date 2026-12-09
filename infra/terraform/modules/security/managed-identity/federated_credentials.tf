# Federated credentials, created one at a time.
#
# Azure refuses concurrent writes of federated credentials under one identity
# with HTTP 409 (MI-STD-018). A for_each sends them together and Terraform cannot
# chain the instances of one resource, so this file has one resource for each
# position in the list, and each depends on the one before it. The standard
# allows at most 20 credentials for each identity, and the variable validation
# stops a longer list. Position N exists only when the list holds N entries.
#
# The audience is fixed to the value Microsoft Learn gives for the public cloud.
# Sovereign clouds are unverified.

locals {
  audience = "api://AzureADTokenExchange"
}

resource "azurerm_federated_identity_credential" "slot_01" {
  count = length(var.federated_credentials) >= 1 ? 1 : 0

  name      = var.federated_credentials[0].name
  parent_id = azurerm_user_assigned_identity.this.id
  issuer    = var.federated_credentials[0].issuer
  subject   = var.federated_credentials[0].subject
  audience  = [local.audience]
}

resource "azurerm_federated_identity_credential" "slot_02" {
  count = length(var.federated_credentials) >= 2 ? 1 : 0

  name       = var.federated_credentials[1].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[1].issuer
  subject    = var.federated_credentials[1].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_01]
}

resource "azurerm_federated_identity_credential" "slot_03" {
  count = length(var.federated_credentials) >= 3 ? 1 : 0

  name       = var.federated_credentials[2].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[2].issuer
  subject    = var.federated_credentials[2].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_02]
}

resource "azurerm_federated_identity_credential" "slot_04" {
  count = length(var.federated_credentials) >= 4 ? 1 : 0

  name       = var.federated_credentials[3].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[3].issuer
  subject    = var.federated_credentials[3].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_03]
}

resource "azurerm_federated_identity_credential" "slot_05" {
  count = length(var.federated_credentials) >= 5 ? 1 : 0

  name       = var.federated_credentials[4].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[4].issuer
  subject    = var.federated_credentials[4].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_04]
}

resource "azurerm_federated_identity_credential" "slot_06" {
  count = length(var.federated_credentials) >= 6 ? 1 : 0

  name       = var.federated_credentials[5].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[5].issuer
  subject    = var.federated_credentials[5].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_05]
}

resource "azurerm_federated_identity_credential" "slot_07" {
  count = length(var.federated_credentials) >= 7 ? 1 : 0

  name       = var.federated_credentials[6].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[6].issuer
  subject    = var.federated_credentials[6].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_06]
}

resource "azurerm_federated_identity_credential" "slot_08" {
  count = length(var.federated_credentials) >= 8 ? 1 : 0

  name       = var.federated_credentials[7].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[7].issuer
  subject    = var.federated_credentials[7].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_07]
}

resource "azurerm_federated_identity_credential" "slot_09" {
  count = length(var.federated_credentials) >= 9 ? 1 : 0

  name       = var.federated_credentials[8].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[8].issuer
  subject    = var.federated_credentials[8].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_08]
}

resource "azurerm_federated_identity_credential" "slot_10" {
  count = length(var.federated_credentials) >= 10 ? 1 : 0

  name       = var.federated_credentials[9].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[9].issuer
  subject    = var.federated_credentials[9].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_09]
}

resource "azurerm_federated_identity_credential" "slot_11" {
  count = length(var.federated_credentials) >= 11 ? 1 : 0

  name       = var.federated_credentials[10].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[10].issuer
  subject    = var.federated_credentials[10].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_10]
}

resource "azurerm_federated_identity_credential" "slot_12" {
  count = length(var.federated_credentials) >= 12 ? 1 : 0

  name       = var.federated_credentials[11].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[11].issuer
  subject    = var.federated_credentials[11].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_11]
}

resource "azurerm_federated_identity_credential" "slot_13" {
  count = length(var.federated_credentials) >= 13 ? 1 : 0

  name       = var.federated_credentials[12].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[12].issuer
  subject    = var.federated_credentials[12].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_12]
}

resource "azurerm_federated_identity_credential" "slot_14" {
  count = length(var.federated_credentials) >= 14 ? 1 : 0

  name       = var.federated_credentials[13].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[13].issuer
  subject    = var.federated_credentials[13].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_13]
}

resource "azurerm_federated_identity_credential" "slot_15" {
  count = length(var.federated_credentials) >= 15 ? 1 : 0

  name       = var.federated_credentials[14].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[14].issuer
  subject    = var.federated_credentials[14].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_14]
}

resource "azurerm_federated_identity_credential" "slot_16" {
  count = length(var.federated_credentials) >= 16 ? 1 : 0

  name       = var.federated_credentials[15].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[15].issuer
  subject    = var.federated_credentials[15].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_15]
}

resource "azurerm_federated_identity_credential" "slot_17" {
  count = length(var.federated_credentials) >= 17 ? 1 : 0

  name       = var.federated_credentials[16].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[16].issuer
  subject    = var.federated_credentials[16].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_16]
}

resource "azurerm_federated_identity_credential" "slot_18" {
  count = length(var.federated_credentials) >= 18 ? 1 : 0

  name       = var.federated_credentials[17].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[17].issuer
  subject    = var.federated_credentials[17].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_17]
}

resource "azurerm_federated_identity_credential" "slot_19" {
  count = length(var.federated_credentials) >= 19 ? 1 : 0

  name       = var.federated_credentials[18].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[18].issuer
  subject    = var.federated_credentials[18].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_18]
}

resource "azurerm_federated_identity_credential" "slot_20" {
  count = length(var.federated_credentials) >= 20 ? 1 : 0

  name       = var.federated_credentials[19].name
  parent_id  = azurerm_user_assigned_identity.this.id
  issuer     = var.federated_credentials[19].issuer
  subject    = var.federated_credentials[19].subject
  audience   = [local.audience]
  depends_on = [azurerm_federated_identity_credential.slot_19]
}
