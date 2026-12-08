from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")

# Unicode White_Space, matching Terraform trimspace/Go strings.TrimSpace.
WHITESPACE = "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"

# Checkov's marker for unknown values when EVAL_TF_PLAN_AFTER_UNKNOWN is set.
UNKNOWN_MARKER = "true_after_unknown"


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def tagged(value):
    return (
        isinstance(value, str) and "${" not in value and value != UNKNOWN_MARKER
        and value.strip(WHITESPACE) != ""
    )


class GR003VnetTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 VNet required tags must have non-blank values",
            id="CKV_AAC_VNET_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_virtual_network", "azapi_resource", "azapi_update_resource"),
        )

    def scan_resource_conf(self, conf):
        if self.entity_type != "azurerm_virtual_network":
            kind = unwrap(conf.get("type"))
            name = kind.split("@")[0] if isinstance(kind, str) else ""
            # A type that is a variable, or unknown in a plan, could be a
            # virtual network: fail it. The "@" below excludes child types.
            if "/" not in name or "${" in name:
                return CheckResult.FAILED
            if not kind.lower().startswith("microsoft.network/virtualnetworks@"):
                return CheckResult.UNKNOWN
        if self.entity_type == "azapi_update_resource":
            # Updates must state the tags too: Checkov drops values that are
            # unknown at plan time, so "not set" and "unknown" look the same.
            body = unwrap(conf.get("body"))
            tags = unwrap(body.get("tags")) if isinstance(body, dict) else None
        else:
            tags = unwrap(conf.get("tags"))
        if isinstance(tags, dict) and all(tagged(tags.get(k)) for k in REQUIRED):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003VnetTags()
