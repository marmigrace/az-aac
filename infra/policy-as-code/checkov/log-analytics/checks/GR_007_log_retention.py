"""GR-007 and LAW-STD-017. Validate the default range, not the owner's target."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def scalar(value):
    return value[0] if isinstance(value, list) and len(value) == 1 else value


class WorkspaceRetention(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-007 Explicit workspace default retention in the module range",
            id="CKV_AAC_LAW_007",
            categories=(CheckCategories.LOGGING,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        kind = scalar(conf.get("type"))
        if not isinstance(kind, str) or not re.fullmatch(r"[^@]+/[^@]+@[^@]+", kind) or "${" in kind:
            return CheckResult.FAILED
        if not kind.lower().startswith("microsoft.operationalinsights/workspaces@"):
            return CheckResult.UNKNOWN
        body = scalar(conf.get("body"))
        props = scalar(body.get("properties")) if isinstance(body, dict) else None
        days = scalar(props.get("retentionInDays")) if isinstance(props, dict) else None
        if type(days) is int and 30 <= days <= 730:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = WorkspaceRetention()
