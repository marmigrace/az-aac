# Guardrail GR-003. Requirement: MI-STD-019, from architecture/standards/managed-identity.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")

# Unicode White_Space, matching Terraform trimspace/Go strings.TrimSpace.
WHITESPACE = "\t\n\v\f\r \x85\xa0                　"

# Checkov's marker for unknown values when EVAL_TF_PLAN_AFTER_UNKNOWN is set.
UNKNOWN_MARKER = "true_after_unknown"


def tagged(value):
    return (
        isinstance(value, str) and "${" not in value and value != UNKNOWN_MARKER
        and value.strip(WHITESPACE) != ""
    )


class GR003ManagedIdentityTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 user-assigned managed identity required tags must have non-blank values",
            id="CKV_AAC_MI_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_user_assigned_identity",),
        )

    def scan_resource_conf(self, conf):
        # Checkov wraps each planned value in a one-item list.
        tags = conf.get("tags", [None])[0]
        if isinstance(tags, dict) and all(tagged(tags.get(k)) for k in REQUIRED):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003ManagedIdentityTags()
