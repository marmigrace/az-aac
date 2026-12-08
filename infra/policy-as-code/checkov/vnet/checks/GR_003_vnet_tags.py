from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")


class GR003VnetTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 VNet required tags must have non-empty values",
            id="CKV_AAC_VNET_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_virtual_network", "azapi_resource"),
        )

    def scan_resource_conf(self, conf):
        # Only azapi_resource carries "type". The "@" excludes child types.
        if "type" in conf:
            kind = conf["type"][0] if isinstance(conf["type"], list) else conf["type"]
            # A type that is a variable could be a virtual network: fail it.
            if isinstance(kind, str) and "${" in kind.split("@")[0]:
                return CheckResult.FAILED
            if not isinstance(kind, str) or not kind.lower().startswith("microsoft.network/virtualnetworks@"):
                return CheckResult.UNKNOWN
        tags = conf.get("tags")
        if not isinstance(tags, list) or len(tags) != 1 or not isinstance(tags[0], dict):
            return CheckResult.FAILED
        values = tags[0]
        if all(isinstance(values.get(k), str) and values[k] != "" and "${" not in values[k] for k in REQUIRED):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003VnetTags()
