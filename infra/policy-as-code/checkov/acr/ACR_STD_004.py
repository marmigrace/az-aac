from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class AcrAdminDisabled(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="ACR-STD-004 ACR local admin account must be disabled",
            id="CKV_AAC_ACR_STD_004",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_container_registry",),
        )

    def scan_resource_conf(self, conf):
        value = conf.get("admin_enabled")
        if isinstance(value, list) and len(value) == 1 and value[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = AcrAdminDisabled()
