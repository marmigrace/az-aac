from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

# Azure reserved subnet names that cannot take an NSG. Exact match: any other
# spelling is not exempt. See VNet.md for the source of each name.
NSG_EXEMPT = ("GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet")
VNET = "microsoft.network/virtualnetworks@"
SUBNET = "microsoft.network/virtualnetworks/subnets@"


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
    """True when the resource type itself, before "@", is not known."""
    return isinstance(kind, str) and "${" in kind.split("@")[0]


class GR001VnetSubnets(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 VNet subnets must have an NSG and default outbound access disabled",
            id="CKV_AAC_VNET_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        kind = unwrap(conf.get("type"))
        if unresolved_type(kind):
            return CheckResult.FAILED
        if not isinstance(kind, str) or not kind.lower().startswith((VNET, SUBNET)):
            return CheckResult.UNKNOWN
        body = unwrap(conf.get("body"))
        properties = unwrap(body.get("properties")) if isinstance(body, dict) else None
        if not isinstance(properties, dict):
            return CheckResult.FAILED
        if kind.lower().startswith(SUBNET):
            return subnet_result(conf.get("name"), properties)
        subnets = unwrap(properties.get("subnets"))
        if subnets is None:
            return CheckResult.PASSED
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
