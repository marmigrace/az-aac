# Documentation addresses and a public test key. No guest or actual database.
mock_provider "azurerm" {}

variables {
  subscription_id    = "00000000-0000-0000-0000-000000000000"
  tags               = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  licence_review_ref = "synthetic-licence"
  host = {
    engine              = "oracle"
    name                = "db-example"
    resource_group_name = "rg-example"
    location            = "exampleregion"
    zone                = "1"
    size                = "Standard_D4s_v5"
    image_version_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Compute/galleries/gallery/images/dbhost/versions/1.2.3"
    image_review_ref    = "synthetic-image"
    identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example"
    subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-db"
    admin_username      = "hostops"
    ssh_public_key      = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPwwF59TKBelmlw05ey1iIxqwitwGN+AmRYRYACcfoo0"
    admin_cidr          = "192.0.2.4/32"
    client_cidr         = "198.51.100.4/32"
    data_disk_gib       = 256
    log_disk_gib        = 128
  }
}

run "private_oracle_host" {
  command = plan
  assert {
    condition     = output.host_profile.listener_port == "1521" && output.host_profile.image_version_id == var.host.image_version_id && output.licence_type == null
    error_message = "Use the Oracle host profile without Windows registration."
  }
}

run "private_sql_host" {
  command = plan
  variables { host = merge(var.host, { engine = "sqlserver" }) }
  assert {
    condition     = output.host_profile.listener_port == "1433" && output.host_profile.zone == var.host.zone && output.licence_type == null
    error_message = "Select a SQL Linux host without Windows registration."
  }
}

run "refuse_foreign_host" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
