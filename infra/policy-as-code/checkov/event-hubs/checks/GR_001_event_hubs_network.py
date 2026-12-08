# Guardrail GR-001. Requirements: EH-STD-001, from architecture/standards/event-hubs.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR001EventHubsNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Event Hubs public network access must be disabled and network rules must deny by default",
            id="CKV_AAC_EH_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_eventhub_namespace",),
        )

    def scan_resource_conf(self, conf):
        # Missing, unknown and unresolved values are never False or "Deny", so they fail.
        rules = unwrap(conf.get("network_rulesets"))
        if (
            unwrap(conf.get("public_network_access_enabled")) is False
            and isinstance(rules, dict)
            and unwrap(rules.get("public_network_access_enabled")) is False
            and unwrap(rules.get("default_action")) == "Deny"
        ):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001EventHubsNetwork()
