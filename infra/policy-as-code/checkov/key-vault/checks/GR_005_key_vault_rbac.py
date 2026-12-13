"""GR-005 KV-STD-004. Require the Key Vault data plane to use Azure role-based access control."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov can wrap each nested object and scalar independently."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR005KvRbac(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-005 Require the Key Vault data plane to use Azure role-based access control",
            id="CKV_AAC_KV_005",
            categories=(CheckCategories.IAM,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        kind = unwrap(conf.get("type"))
        if not isinstance(kind, str) or not re.fullmatch(r"[A-Za-z0-9.]+(?:/[A-Za-z0-9.-]+)+@[^/ $@{}]+", kind):
            return CheckResult.FAILED
        if not kind.lower().startswith("microsoft.keyvault/vaults@"):
            return CheckResult.UNKNOWN
        body = unwrap(conf.get("body"))
        props = unwrap(body.get("properties")) if isinstance(body, dict) else None
        if isinstance(props, dict) and unwrap(props.get("enableRbacAuthorization")) is True:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR005KvRbac()
