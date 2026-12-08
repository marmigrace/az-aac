from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

# Azure reserved subnet names that cannot take an NSG. Exact match: any other
# spelling is not exempt. See VNet.md for the source of each name.
NSG_EXEMPT = ("GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet")
VNET = "microsoft.network/virtualnetworks@"
SUBNET = "microsoft.network/virtualnetworks/subnets@"
# Checkov's marker for unknown values when EVAL_TF_PLAN_AFTER_UNKNOWN is set.
UNKNOWN_MARKER = "true_after_unknown"


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def nsg_result(value):
    nsg = unwrap(value)
    if not isinstance(nsg, dict):
        return CheckResult.FAILED
    if "id" in nsg:
        identifier = unwrap(nsg["id"])
        if identifier == UNKNOWN_MARKER:
            return CheckResult.UNKNOWN
        if isinstance(identifier, str) and identifier != "":
            return CheckResult.PASSED
        return CheckResult.FAILED
    # A plan omits an ID that is unknown until apply, which looks the same as a
    # literal "{}". Checkov cannot tell them apart, so never report a pass; OPA
    # reads after_unknown and decides. HCL "{}" has no line markers.
    return CheckResult.UNKNOWN if "__startline__" in nsg else CheckResult.FAILED


def subnet_result(name, properties):
    properties = unwrap(properties)
    if not isinstance(properties, dict):
        return CheckResult.FAILED
    if unwrap(properties.get("defaultOutboundAccess")) is not False:
        return CheckResult.FAILED
    if unwrap(name) in NSG_EXEMPT:
        return CheckResult.PASSED
    return nsg_result(properties.get("networkSecurityGroup"))


def unresolved_type(kind):
    """True when the resource type itself, before "@", is not known.

    A plan scan shows an unknown type as missing, as a marker or as the address
    it references. None of these is a "Namespace/type" name.
    """
    if not isinstance(kind, str):
        return True
    name = kind.split("@")[0]
    return "/" not in name or "${" in name


class GR001VnetSubnets(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 VNet subnets must have an NSG and default outbound access disabled",
            id="CKV_AAC_VNET_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azapi_resource", "azapi_update_resource"),
        )

    def scan_resource_conf(self, conf):
        kind = unwrap(conf.get("type"))
        if unresolved_type(kind):
            return CheckResult.FAILED
        if not kind.lower().startswith((VNET, SUBNET)):
            return CheckResult.UNKNOWN
        update = self.entity_type == "azapi_update_resource"
        body = unwrap(conf.get("body"))
        properties = unwrap(body.get("properties")) if isinstance(body, dict) else None
        # A VNet update may change only other things, such as tags.
        if update and kind.lower().startswith(VNET) and isinstance(body, dict) and "properties" not in body:
            return CheckResult.UNKNOWN
        if not isinstance(properties, dict):
            return CheckResult.FAILED
        if kind.lower().startswith(SUBNET):
            return subnet_result(conf.get("name"), properties)
        subnets = unwrap(properties.get("subnets"))
        if subnets is None:
            # A plan drops an unknown subnet list, so never report a pass for a
            # plan or an update; OPA reads after_unknown and decides.
            return CheckResult.UNKNOWN if update or "__change_actions__" in conf else CheckResult.PASSED
        if isinstance(subnets, dict):  # one inline subnet, unwrapped above
            subnets = [subnets]
        if not isinstance(subnets, list):
            return CheckResult.FAILED
        results = [
            subnet_result(subnet.get("name"), subnet.get("properties"))
            if isinstance(subnet, dict) else CheckResult.FAILED
            for subnet in map(unwrap, subnets)
        ]
        for result in (CheckResult.FAILED, CheckResult.UNKNOWN):
            if result in results:
                return result
        return CheckResult.PASSED


check = GR001VnetSubnets()
