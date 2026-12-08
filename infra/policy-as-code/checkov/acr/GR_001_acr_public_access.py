from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR001AcrPublicAccess(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 ACR public network access must be disabled",
            id="CKV_AAC_ACR_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_container_registry",),
        )

    def scan_resource_conf(self, conf):
        value = conf.get("public_network_access_enabled")
        return (
            CheckResult.PASSED
            if isinstance(value, list) and len(value) == 1 and value[0] is False
            else CheckResult.FAILED
        )


check = GR001AcrPublicAccess()
