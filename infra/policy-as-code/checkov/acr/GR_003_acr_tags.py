from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")

# Unicode White_Space, matching Terraform trimspace/Go strings.TrimSpace.
# Python's default strip() also removes U+001C–U+001F, which are not in it.
WHITESPACE = "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"

# Checkov's marker for unknown values when EVAL_TF_PLAN_AFTER_UNKNOWN is set.
UNKNOWN_MARKER = "true_after_unknown"


class GR003AcrTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 ACR required tags must have non-blank values",
            id="CKV_AAC_ACR_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_container_registry",),
        )

    def scan_resource_conf(self, conf):
        tags = conf.get("tags")
        if not isinstance(tags, list) or len(tags) != 1 or not isinstance(tags[0], dict):
            return CheckResult.FAILED
        values = tags[0]
        if all(isinstance(values.get(k), str) and values[k].strip(WHITESPACE) and "${" not in values[k] and values[k] != UNKNOWN_MARKER for k in REQUIRED):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003AcrTags()
