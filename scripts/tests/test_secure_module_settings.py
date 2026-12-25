"""Pins the settings that the wrapper modules pass to Azure Verified Modules.

`terraform test` cannot read the arguments of a child module call, so these
tests read the HCL. Any added, removed or changed argument or local fails.
Update the expected values only after a security review of the change.
"""

import re
from pathlib import Path

TERRAFORM = Path(__file__).resolve().parents[2] / "infra" / "terraform"

TOKEN = re.compile(
    r'(?P<string>"(?:\\.|[^"\\])*")'
    r"|(?P<comment>#[^\n]*|//[^\n]*|/\*.*?\*/)"
    r"|(?P<newline>\n)"
    r"|(?P<space>[ \t\r]+)"
    r"|(?P<word>[A-Za-z0-9_.-]+)"
    r"|(?P<punct>==|!=|<=|>=|=>|&&|\|\||.)",
    re.S,
)


def tokens(text):
    return [
        match.group()
        for match in TOKEN.finditer(text)
        if match.lastgroup not in ("comment", "space")
    ]


def normalise(parts):
    return " ".join(part for part in parts if part != "\n")


def body(parts):
    """Split a block body into (attributes, nested blocks)."""
    attributes, blocks, index = {}, [], 0
    while index < len(parts):
        if parts[index] == "\n":
            index += 1
            continue
        name = parts[index]
        index += 1
        if parts[index] == "=":
            index += 1
            start, depth = index, 0
            while index < len(parts) and (depth or parts[index] != "\n"):
                depth += parts[index] in ("{", "[", "(")
                depth -= parts[index] in ("}", "]", ")")
                index += 1
            assert name not in attributes, f"duplicate argument {name}"
            attributes[name] = normalise(parts[start:index])
            continue
        labels = [name]
        while parts[index] != "{":
            labels.append(parts[index].strip('"'))
            index += 1
        start, depth = index + 1, 1
        while depth:
            index += 1
            depth += parts[index] == "{"
            depth -= parts[index] == "}"
        blocks.append((tuple(labels), parts[start:index]))
        index += 1
    return attributes, blocks


def blocks_in(path):
    return body(tokens(path.read_text()))[1]


def expected(**values):
    return {key: normalise(tokens(value)) for key, value in values.items()}


def module_calls_and_locals(directory):
    calls, local_values = {}, {}
    for labels, parts in blocks_in(TERRAFORM / directory / "main.tf"):
        if labels[0] == "module":
            calls[labels[1]] = body(parts)[0]
        elif labels[0] == "locals":
            local_values.update(body(parts)[0])
    return calls, local_values


POSTGRESQL_CALL = expected(
    source='"Azure/avm-res-dbforpostgresql-flexibleserver/azurerm"',
    version='"0.3.0"',
    name="var.name",
    resource_group_name="var.resource_group_name",
    location="var.location",
    tags="var.tags",
    sku_name="var.sku_name",
    server_version="var.server_version",
    storage_mb="var.storage_mb",
    auto_grow_enabled="var.storage_autogrow_enabled",
    public_network_access_enabled="false",
    firewall_rules="{}",
    private_endpoints="local.private_endpoints",
    authentication="local.authentication",
    ad_administrator="local.ad_administrator",
    server_configuration="local.server_configuration",
    high_availability="local.high_availability",
    backup_retention_days="var.backup_retention_days",
    geo_redundant_backup_enabled="var.geo_redundant_backup_enabled",
    maintenance_window="var.maintenance_window",
    diagnostic_settings="var.diagnostic_settings",
    lock="var.lock",
    enable_telemetry="var.enable_telemetry",
)

POSTGRESQL_LOCALS = expected(
    authentication="""{
      active_directory_auth_enabled = true
      password_auth_enabled         = false
      tenant_id                     = var.entra_administrator.tenant_id
    }""",
    ad_administrator="""{
      primary = {
        tenant_id      = var.entra_administrator.tenant_id
        object_id      = var.entra_administrator.object_id
        principal_name = var.entra_administrator.principal_name
        principal_type = var.entra_administrator.principal_type
      }
    }""",
    server_configuration="""{
      require_secure_transport = {
        name   = "require_secure_transport"
        config = "on"
      }
      ssl_min_protocol_version = {
        name   = "ssl_min_protocol_version"
        config = var.ssl_min_protocol_version
      }
    }""",
    high_availability="""var.high_availability_mode == null ? null : {
      mode = var.high_availability_mode
    }""",
    private_endpoints="""{
      server = {
        name                          = "pep-${var.name}"
        subnet_resource_id            = var.private_endpoint_subnet_id
        private_dns_zone_resource_ids = [var.private_dns_zone_id]
        tags                          = var.tags
      }
    }""",
)


def test_postgresql_module_call_and_locals_are_unchanged():
    calls, local_values = module_calls_and_locals(
        "modules/data/postgresql-flexible-server"
    )
    assert list(calls) == ["server"]
    assert calls["server"] == POSTGRESQL_CALL
    assert local_values == POSTGRESQL_LOCALS


AKS_CALL = expected(
    source='"Azure/avm-res-containerservice-managedcluster/azurerm"',
    version='"0.9.0"',
    name="var.name",
    parent_id="var.parent_id",
    location="var.location",
    tags="var.tags",
    sku="""{
      name = "Base"
      tier = var.sku_tier
    }""",
    managed_identities="""{
      user_assigned_resource_ids = [var.identity_id]
    }""",
    api_server_access_profile="local.api_server_access_profile",
    aad_profile="local.aad_profile",
    disable_local_accounts="true",
    enable_rbac="true",
    oidc_issuer_profile="{ enabled = true }",
    security_profile="""{
      workload_identity = { enabled = true }
      image_cleaner     = { enabled = true, interval_hours = 168 }
      defender = var.defender_workspace_id == null ? null : {
        log_analytics_workspace_resource_id = var.defender_workspace_id
        security_monitoring                 = { enabled = true }
      }
    }""",
    network_profile="local.network_profile",
    default_agent_pool="local.system_pool",
    agent_pools="{ user = local.user_pool }",
    auto_upgrade_profile="local.auto_upgrade_profile",
    addon_profile_azure_policy="{ enabled = true }",
    addon_profile_key_vault_secrets_provider="""{
      enabled = true
      config  = { enable_secret_rotation = true }
    }""",
    diagnostic_settings="var.diagnostic_settings",
    lock="var.lock",
    enable_telemetry="var.enable_telemetry",
)

AKS_LOCALS = expected(
    api_server_access_profile="""{
      enable_private_cluster             = true
      enable_private_cluster_public_fqdn = false
      disable_run_command                = true
    }""",
    aad_profile="""{
      managed                = true
      enable_azure_rbac      = true
      admin_group_object_ids = var.admin_group_object_ids
    }""",
    network_profile="""{
      network_plugin      = "azure"
      network_plugin_mode = "overlay"
      network_dataplane   = "cilium"
      network_policy      = "cilium"
      outbound_type       = var.outbound_type
    }""",
    auto_upgrade_profile="""{
      upgrade_channel         = "stable"
      node_os_upgrade_channel = "NodeImage"
    }""",
    pool_defaults="""{
      enable_auto_scaling   = true
      enable_node_public_ip = false
      os_sku                = "Ubuntu"
      vnet_subnet_id        = var.node_subnet_id
      availability_zones    = var.availability_zones
      tags                  = var.tags
    }""",
    system_pool="""merge(local.pool_defaults, {
      name        = "system"
      mode        = "System"
      vm_size     = var.system_node_pool.vm_size
      min_count   = var.system_node_pool.min_count
      max_count   = var.system_node_pool.max_count
      count_of    = var.system_node_pool.min_count
      node_taints = tolist(["CriticalAddonsOnly=true:NoSchedule"])
    })""",
    user_pool="""merge(local.pool_defaults, {
      name      = "user"
      mode      = "User"
      vm_size   = var.user_node_pool.vm_size
      min_count = var.user_node_pool.min_count
      max_count = var.user_node_pool.max_count
      count_of  = var.user_node_pool.min_count
    })""",
)


def test_aks_module_call_and_locals_are_unchanged():
    calls, local_values = module_calls_and_locals(
        "modules/containers/kubernetes-service"
    )
    assert list(calls) == ["cluster"]
    assert calls["cluster"] == AKS_CALL
    assert local_values == AKS_LOCALS


EVENT_HUBS_CALL = expected(
    source='"Azure/avm-res-eventhub-namespace/azurerm"',
    version='"0.2.0"',
    name="var.name",
    resource_group_name="var.resource_group_name",
    location="var.location",
    tags="var.tags",
    sku="var.sku",
    capacity="var.capacity",
    auto_inflate_enabled="var.maximum_throughput_units != null",
    maximum_throughput_units="var.maximum_throughput_units",
    public_network_access_enabled="false",
    local_authentication_enabled="false",
    network_rulesets="local.network_rulesets",
    private_endpoints="local.private_endpoints",
    event_hubs="local.event_hubs",
    lock="var.lock",
    enable_telemetry="var.enable_telemetry",
)

EVENT_HUBS_LOCALS = expected(
    network_rulesets="""{
      default_action                 = "Allow"
      public_network_access_enabled  = false
      trusted_service_access_enabled = var.trusted_service_access_enabled
    }""",
    private_endpoints="""{
      namespace = {
        name                          = "pep-${var.name}"
        subnet_resource_id            = var.private_endpoint_subnet_id
        private_dns_zone_resource_ids = [var.private_dns_zone_id]
        tags                          = var.tags
      }
    }""",
    event_hubs="""{
      for name, hub in var.event_hubs : name => {
        namespace_name      = var.name
        resource_group_name = var.resource_group_name
        partition_count     = hub.partition_count
        message_retention   = hub.message_retention_days
      }
    }""",
    consumer_groups="""merge([
      for hub_name, hub in var.event_hubs : {
        for group in hub.consumer_groups : "${hub_name}/${group}" => {
          eventhub_name = hub_name
          name          = group
        }
      }
    ]...)""",
)


def test_event_hubs_module_call_and_locals_are_unchanged():
    calls, local_values = module_calls_and_locals("modules/integration/event-hubs")
    assert list(calls) == ["namespace"]
    assert calls["namespace"] == EVENT_HUBS_CALL
    assert local_values == EVENT_HUBS_LOCALS


def test_event_hubs_module_writes_only_the_consumer_groups():
    directory = TERRAFORM / "modules/integration/event-hubs"
    assert not list(directory.glob("*override.tf*"))
    assert not list(directory.glob("*.tf.json"))
    resources = {}
    for path in directory.glob("*.tf"):
        for labels, parts in blocks_in(path):
            if labels[0] == "resource":
                resources[path.name, labels[1], labels[2]] = body(parts)[0]
            if path.name != "main.tf":
                assert labels[0] not in ("module", "locals"), path.name
    assert resources == {
        ("main.tf", "azurerm_eventhub_consumer_group", "this"): expected(
            for_each="local.consumer_groups",
            name="each.value.name",
            eventhub_name="each.value.eventhub_name",
            namespace_name="var.name",
            resource_group_name="var.resource_group_name",
            depends_on="[module.namespace]",
        )
    }


KEY_VAULT_CALL = expected(
    source='"Azure/avm-res-keyvault-vault/azurerm"',
    version='"0.13.2"',
    name="var.name",
    parent_id="var.parent_id",
    location="var.location",
    tenant_id="var.tenant_id",
    tags="var.tags",
    sku_name="var.sku_name",
    soft_delete_retention_days="var.soft_delete_retention_days",
    purge_protection_enabled="var.purge_protection",
    legacy_access_policies_enabled="false",
    public_network_access_enabled="false",
    network_acls="local.network_acls",
    private_endpoints="local.private_endpoints",
    private_endpoints_manage_dns_zone_group="true",
    enabled_for_deployment="false",
    enabled_for_disk_encryption="false",
    enabled_for_template_deployment="false",
    diagnostic_settings="var.diagnostic_settings",
    lock="var.lock",
    enable_telemetry="var.enable_telemetry",
)

KEY_VAULT_LOCALS = expected(
    network_acls="""{
      default_action = "Deny"
      bypass         = var.trusted_service_access_enabled ? "AzureServices" : "None"
    }""",
    private_endpoints="""{
      vault = {
        name                          = "pep-${var.name}"
        subnet_resource_id            = var.private_endpoint_subnet_id
        private_dns_zone_resource_ids = [var.private_dns_zone_id]
        tags                          = var.tags
      }
    }""",
)


def test_key_vault_module_call_and_locals_are_unchanged():
    calls, local_values = module_calls_and_locals("modules/security/key-vault")
    assert list(calls) == ["vault"]
    assert calls["vault"] == KEY_VAULT_CALL
    assert local_values == KEY_VAULT_LOCALS


def test_nothing_outside_main_tf_can_change_the_settings():
    for module_directory in (
        "modules/data/postgresql-flexible-server",
        "modules/containers/kubernetes-service",
        "modules/security/key-vault",
    ):
        directory = TERRAFORM / module_directory
        assert not list(directory.glob("*override.tf*"))
        assert not list(directory.glob("*.tf.json"))
        for path in directory.glob("*.tf"):
            kinds = {labels[0] for labels, _ in blocks_in(path)}
            assert "resource" not in kinds, path.name
            if path.name != "main.tf":
                assert not kinds & {"module", "locals"}, path.name


def variables_in(directory):
    return {
        labels[1]: body(parts)[0]
        for labels, parts in blocks_in(directory / "variables.tf")
        if labels[0] == "variable"
    }


def assert_example_passes_every_input(example, module_directory, derived, default_changes=None):
    """Check every input, with exact module/root pairs for reviewed default changes."""
    default_changes = default_changes or {}
    root = TERRAFORM / "examples" / example
    module_variables = variables_in(TERRAFORM / module_directory)
    root_variables = variables_in(root)
    assert default_changes.keys() <= module_variables.keys()
    assert all("default" in module_variables[name] for name in default_changes)
    # A root may call other modules too, such as the diagnostic-setting module.
    # Only the call to this module has to pass every one of its inputs.
    (call,) = [
        c for c in module_calls_and_locals(root)[0].values()
        if c["source"].strip('"').endswith(module_directory)
    ]

    assert call.pop("source")
    assert call == {
        name: derived.get(name, f"var.{name}") for name in module_variables
    }
    for name, variable in module_variables.items():
        if "default" in variable:
            for key in ("type", "default", "nullable"):
                if key == "default" and name in default_changes:
                    assert (variable.get(key), root_variables[name].get(key)) == default_changes[name], (name, key)
                else:
                    assert root_variables[name].get(key) == variable.get(key), (name, key)


def test_postgresql_example_passes_every_module_input():
    assert_example_passes_every_input(
        "postgresql-flexible-server", "modules/data/postgresql-flexible-server", {}
    )


def test_postgresql_example_sends_server_logs_to_the_given_workspace():
    # The example's own test sees only the name output, which is set even when nothing is made.
    calls, _ = module_calls_and_locals("examples/postgresql-flexible-server")
    assert calls["diagnostic_setting"] == {
        "count": "var.log_analytics_workspace_id == null ? 0 : 1",
        "source": '"../../modules/management/diagnostic-setting"',
        "enabled": "true",
        "name": '"diag-${var.name}"',
        "resource_id": "module.postgresql.id",
        "workspace_id": "var.log_analytics_workspace_id",
        "log_categories": '[ "PostgreSQLLogs" ]',
        "log_analytics_destination_type": '"Dedicated"',
    }


def test_event_hubs_example_passes_every_module_input():
    assert_example_passes_every_input(
        "event-hubs", "modules/integration/event-hubs", {}
    )


def test_key_vault_example_passes_every_module_input():
    # The root builds parent_id from the subscription and resource group.
    # The example requests a lock. The reusable module permits controlled removal.
    assert_example_passes_every_input(
        "key-vault",
        "modules/security/key-vault",
        {"parent_id": "local.parent_id"},
        default_changes={"lock": ("null", '{ kind = "CanNotDelete" }')},
    )


def test_aks_example_passes_every_module_input():
    # The root builds parent_id from the subscription and resource group.
    assert_example_passes_every_input(
        "kubernetes-service",
        "modules/containers/kubernetes-service",
        {"parent_id": "local.parent_id"},
    )
