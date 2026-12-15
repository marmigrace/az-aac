# Documentation addresses and a public test key. No guest or actual database.
mock_provider "azurerm" {}

variables {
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

run "DBVM_STD_001_oracle_listener" {
  command = plan
  assert {
    condition = (
      length(azurerm_mssql_virtual_machine.this) == 0 &&
      one(azurerm_network_interface.host[0].ip_configuration).subnet_id == var.host.subnet_id &&
      one(azurerm_network_interface.host[0].ip_configuration).public_ip_address_id == null &&
      output.host_profile.listener_port == "1521" &&
      length(azurerm_network_interface_security_group_association.host) == 1
    )
    error_message = "Plan one filtered interface without a public IP or Windows SQL registration."
  }
}

run "DBVM_STD_002_sqlserver_separate_hosts" {
  command = plan
  variables { host = merge(var.host, { engine = "sqlserver" }) }
  assert {
    condition = (
      length(azurerm_mssql_virtual_machine.this) == 0 &&
      length(azurerm_network_security_group.host[0].security_rule) == 3 &&
      alltrue([for rule in azurerm_network_security_group.host[0].security_rule :
        rule.direction == "Inbound" && (
          rule.name == "deny-other-inbound" ? rule.access == "Deny" && rule.priority == 120 :
          rule.access == "Allow" && rule.protocol == "Tcp" && (
            rule.name == "admin" ? rule.source_address_prefix == var.host.admin_cidr && rule.destination_port_range == "22" :
            rule.name == "database" && rule.source_address_prefix == var.host.client_cidr && rule.destination_port_range == "1433"
          )
        )
      ])
    )
    error_message = "Restrict administrative and SQL traffic to their separate source hosts, then deny other inbound traffic."
  }
}

run "DBVM_STD_016_pinned_image_and_host_controls" {
  command = plan
  assert {
    condition = (
      azurerm_linux_virtual_machine.host[0].source_image_id == var.host.image_version_id &&
      azurerm_linux_virtual_machine.host[0].disable_password_authentication &&
      azurerm_linux_virtual_machine.host[0].secure_boot_enabled &&
      azurerm_linux_virtual_machine.host[0].vtpm_enabled &&
      azurerm_linux_virtual_machine.host[0].encryption_at_host_enabled
    )
    error_message = "Use the nominated version and secure host settings. Verify actual vendor support separately."
  }
}

run "DBVM_STD_019_disk_layout" {
  command = plan
  assert {
    condition = (
      azurerm_managed_disk.host["data"].disk_size_gb == 256 &&
      azurerm_managed_disk.host["log"].disk_size_gb == 128 &&
      azurerm_virtual_machine_data_disk_attachment.host["data"].lun == 0 &&
      azurerm_virtual_machine_data_disk_attachment.host["log"].lun == 1 &&
      alltrue([for disk in azurerm_managed_disk.host : !disk.public_network_access_enabled && disk.network_access_policy == "DenyAll" && disk.zone == var.host.zone])
    )
    error_message = "Keep data and log disks separate and deny disk export."
  }
}

run "DBVM_STD_020_host_tags" {
  command = plan
  assert {
    condition = (
      azurerm_linux_virtual_machine.host[0].tags == var.tags &&
      azurerm_network_interface.host[0].tags == var.tags &&
      azurerm_network_security_group.host[0].tags == var.tags &&
      alltrue([for disk in azurerm_managed_disk.host : disk.tags == var.tags])
    )
    error_message = "Tag each managed host component."
  }
}

run "refuse_simultaneous_registration" {
  command = plan
  variables { virtual_machine_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Compute/virtualMachines/vm-example" }
  expect_failures = [var.virtual_machine_id]
}

run "refuse_neither_mode" {
  command = plan
  variables { host = null }
  expect_failures = [var.virtual_machine_id]
}

run "refuse_unversioned_image" {
  command = plan
  variables { host = merge(var.host, { image_version_id = replace(var.host.image_version_id, "1.2.3", "latest") }) }
  expect_failures = [var.host]
}

run "refuse_unreviewed_image" {
  command = plan
  variables { host = merge(var.host, { image_review_ref = "" }) }
  expect_failures = [var.host]
}

run "refuse_shared_access_path" {
  command = plan
  variables { host = merge(var.host, { admin_cidr = var.host.client_cidr }) }
  expect_failures = [var.host]
}

run "refuse_public_client" {
  command = plan
  variables { host = merge(var.host, { client_cidr = "8.8.8.8/32" }) }
  expect_failures = [var.host]
}

run "refuse_unknown_engine" {
  command = plan
  variables { host = merge(var.host, { engine = "other" }) }
  expect_failures = [var.host]
}
