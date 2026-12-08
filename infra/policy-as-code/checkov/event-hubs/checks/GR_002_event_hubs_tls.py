# Guardrail GR-002. Requirements: EH-STD-004, EH-STD-005, from architecture/standards/event-hubs.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR002EventHubsTls(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-002 Event Hubs must require TLS 1.2 or higher and use no shared access signature keys",
            id="CKV_AAC_EH_002",
            categories=(CheckCategories.ENCRYPTION,),
            supported_resources=(
                "azurerm_eventhub_namespace",
                "azurerm_eventhub_namespace_authorization_rule",
                "azurerm_eventhub_authorization_rule",
            ),
        )

    def scan_resource_conf(self, conf):
        # A shared access rule creates long-lived keys, which Terraform keeps in state.
        if self.entity_type.endswith("_authorization_rule"):
            return CheckResult.FAILED
        if (
            unwrap(conf.get("minimum_tls_version")) in ("1.2", "1.3")
            and unwrap(conf.get("local_authentication_enabled")) is False
        ):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR002EventHubsTls()
