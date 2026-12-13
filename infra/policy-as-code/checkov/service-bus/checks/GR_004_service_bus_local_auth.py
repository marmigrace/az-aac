"""GR-004 SB-STD-004. Disable local authentication on Service Bus."""

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR004SbLocalAuth(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-004 Disable local authentication on Service Bus",
            id="CKV_AAC_SB_004",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_servicebus_namespace",),
        )

    def scan_resource_conf(self, conf):
        flag = conf.get("local_auth_enabled")
        if isinstance(flag, list) and len(flag) == 1 and flag[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR004SbLocalAuth()
