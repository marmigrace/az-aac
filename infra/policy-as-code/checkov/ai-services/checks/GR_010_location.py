"""GR-010 AIS-STD-005. Supply approved regions outside the Terraform plan."""
import json
import os
import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class ApprovedLocation(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-010 Use an approved cognitive account location",
            id="CKV_AAC_AIS_010",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_cognitive_account",),
        )

    def scan_resource_conf(self, conf):
        try:
            allowed = json.loads(os.environ.get("AAC_ALLOWED_LOCATIONS", ""))
        except ValueError:
            return CheckResult.FAILED
        if not isinstance(allowed, list) or not all(
            isinstance(code, str) and re.fullmatch("[a-z][a-z0-9]{2,29}", code) for code in allowed
        ):
            return CheckResult.FAILED
        location = conf.get("location")
        if isinstance(location, list) and len(location) == 1 and location[0] in allowed:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = ApprovedLocation()
