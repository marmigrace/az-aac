"""GR-006 KV-STD-005. Enable Key Vault purge protection."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov can wrap each nested object and scalar independently."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR006KvPurgeProtection(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-006 Enable Key Vault purge protection",
            id="CKV_AAC_KV_006",
            categories=(CheckCategories.SECRETS,),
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
        if isinstance(props, dict) and unwrap(props.get("enablePurgeProtection")) is True:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR006KvPurgeProtection()
