# Guardrail GR-001. Requirements: KV-STD-002, from architecture/standards/key-vault.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR001KeyVaultNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Key Vault public network access must be disabled",
            id="CKV_AAC_KV_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        kind = unwrap(conf.get("type"))
        name = kind.split("@")[0] if isinstance(kind, str) else ""
        # A type that is a variable, or unknown in a plan, could be a vault: fail
        # it. The "@" below excludes child types.
        if "/" not in name or "${" in name:
            return CheckResult.FAILED
        if not kind.lower().startswith("microsoft.keyvault/vaults@"):
            return CheckResult.UNKNOWN
        body = unwrap(conf.get("body"))
        properties = unwrap(body.get("properties")) if isinstance(body, dict) else None
        # Missing, unknown and unresolved values are never "Disabled", so they fail.
        if isinstance(properties, dict) and unwrap(properties.get("publicNetworkAccess")) == "Disabled":
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001KeyVaultNetwork()
