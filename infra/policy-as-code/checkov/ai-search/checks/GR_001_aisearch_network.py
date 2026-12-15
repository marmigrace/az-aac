"""GR-001 SEA-STD-001. Public network access only."""

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR001AiSearchNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Azure AI Search public network access must be disabled",
            id="CKV_AAC_SEA_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_search_service",),
        )

    def scan_resource_conf(self, conf):

        value = conf.get("public_network_access_enabled")
        if isinstance(value, list) and len(value) == 1 and value[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001AiSearchNetwork()
