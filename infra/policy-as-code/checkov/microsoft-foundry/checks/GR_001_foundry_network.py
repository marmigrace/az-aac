"""GR-001 FND-STD-001. Public network access only."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR001FoundryNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Foundry AIServices account public network access must be disabled",
            id="CKV_AAC_FND_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_cognitive_account",),
        )

    def scan_resource_conf(self, conf):
        # Unknown kind may be AIServices. Reject unresolved plans, ignore unrelated accounts.
        kind = conf.get("kind")
        if not isinstance(kind, list) or len(kind) != 1:
            return CheckResult.FAILED
        if not isinstance(kind[0], str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9.]*", kind[0]):
            return CheckResult.FAILED
        if kind[0].lower() != "aiservices":
            return CheckResult.UNKNOWN

        value = conf.get("public_network_access_enabled")
        if isinstance(value, list) and len(value) == 1 and value[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001FoundryNetwork()
