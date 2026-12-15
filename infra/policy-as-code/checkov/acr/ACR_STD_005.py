from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class AcrAnonymousPullDisabled(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="ACR-STD-005 ACR anonymous pull must be disabled",
            id="CKV_AAC_ACR_STD_005",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_container_registry",),
        )

    def scan_resource_conf(self, conf):
        value = conf.get("anonymous_pull_enabled")
        if isinstance(value, list) and len(value) == 1 and value[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = AcrAnonymousPullDisabled()
