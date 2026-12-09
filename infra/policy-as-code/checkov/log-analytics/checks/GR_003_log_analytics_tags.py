# Guardrail GR-003. Requirement: LAW-STD-027, from architecture/standards/log-analytics.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")


class GR003LogAnalyticsTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 Log Analytics workspace required tags must have non-blank values",
            id="CKV_AAC_LAW_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        # Checkov wraps each planned value in a one-item list. A resource whose type
        # is not known is failed by CKV_AAC_LAW_001.
        if not str(conf.get("type")).lower().startswith("['microsoft.operationalinsights/workspaces@"):
            return CheckResult.UNKNOWN
        tags = conf.get("tags", [None])[0]
        if not isinstance(tags, dict):
            return CheckResult.FAILED
        for key in REQUIRED:
            value = tags.get(key)
            if not isinstance(value, str) or not value.strip() or "${" in value or value == "true_after_unknown":
                return CheckResult.FAILED
        return CheckResult.PASSED


check = GR003LogAnalyticsTags()
