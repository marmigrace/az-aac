# Guardrail GR-001. Requirements: SB-STD-002, from architecture/standards/service-bus.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR001ServiceBusNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Service Bus public network access must be disabled on the namespace and in its network rules",
            id="CKV_AAC_SB_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_servicebus_namespace",),
        )

    def scan_resource_conf(self, conf):
        # Missing, unknown and unresolved values are never False, so they fail.
        # default_action is not read: it has no effect while public access is off,
        # and any open public path already fails here.
        rules = unwrap(conf.get("network_rule_set"))
        if (
            unwrap(conf.get("public_network_access_enabled")) is False
            and isinstance(rules, dict)
            and unwrap(rules.get("public_network_access_enabled")) is False
        ):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001ServiceBusNetwork()
