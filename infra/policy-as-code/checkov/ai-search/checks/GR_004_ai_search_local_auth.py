"""GR-004 SEA-STD-004. Disable local authentication on AI Search."""

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR004SeaLocalAuth(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-004 Disable local authentication on AI Search",
            id="CKV_AAC_SEA_004",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_search_service",),
        )

    def scan_resource_conf(self, conf):
        flag = conf.get("local_authentication_enabled")
        if isinstance(flag, list) and len(flag) == 1 and flag[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR004SeaLocalAuth()
