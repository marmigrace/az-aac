"""GR-004 FND-STD-004. Disable local authentication on Foundry AIServices."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR004FndLocalAuth(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-004 Disable local authentication on Foundry AIServices",
            id="CKV_AAC_FND_004",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_cognitive_account",),
        )

    def scan_resource_conf(self, conf):
        kind = conf.get("kind")
        if not isinstance(kind, list) or len(kind) != 1:
            return CheckResult.FAILED
        if not isinstance(kind[0], str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9.]*", kind[0]):
            return CheckResult.FAILED
        if kind[0].lower() != "aiservices":
            return CheckResult.UNKNOWN
        flag = conf.get("local_auth_enabled")
        if isinstance(flag, list) and len(flag) == 1 and flag[0] is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR004FndLocalAuth()
