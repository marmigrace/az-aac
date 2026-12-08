from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR001PostgresqlPublicAccess(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 PostgreSQL public network access must be disabled, with no firewall rules",
            id="CKV_AAC_PG_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=(
                "azurerm_postgresql_flexible_server",
                "azurerm_postgresql_flexible_server_firewall_rule",
            ),
        )

    def scan_resource_conf(self, conf):
        if self.entity_type.endswith("_firewall_rule"):
            return CheckResult.FAILED
        value = conf.get("public_network_access_enabled")
        return (
            CheckResult.PASSED
            if isinstance(value, list) and len(value) == 1 and value[0] is False
            else CheckResult.FAILED
        )


check = GR001PostgresqlPublicAccess()
