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


def has_nsg(value):
    nsg = unwrap(value)
    if not isinstance(nsg, dict):
        return False
    if "id" in nsg:
        identifier = unwrap(nsg["id"])
        return isinstance(identifier, str) and identifier != ""
    # A plan omits an ID that is unknown until apply, leaving an object that
    # carries only Checkov's line markers. HCL "{}" has no markers.
    return "__startline__" in nsg


def compliant(name, properties):
    properties = unwrap(properties)
    if not isinstance(properties, dict):
        return False
    if unwrap(properties.get("defaultOutboundAccess")) is not False:
        return False
    return unwrap(name) in NSG_EXEMPT or has_nsg(properties.get("networkSecurityGroup"))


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
        if not isinstance(kind, str) or not kind.lower().startswith((VNET, SUBNET)):
            return CheckResult.UNKNOWN
        body = unwrap(conf.get("body"))
        properties = unwrap(body.get("properties")) if isinstance(body, dict) else None
        if not isinstance(properties, dict):
            return CheckResult.FAILED
        if kind.lower().startswith(SUBNET):
            return CheckResult.PASSED if compliant(conf.get("name"), properties) else CheckResult.FAILED
        subnets = unwrap(properties.get("subnets"))
        if subnets is None:
            return CheckResult.PASSED
        if isinstance(subnets, dict):  # one inline subnet, unwrapped above
            subnets = [subnets]
        if not isinstance(subnets, list):
            return CheckResult.FAILED
        for subnet in map(unwrap, subnets):
            if not isinstance(subnet, dict) or not compliant(subnet.get("name"), subnet.get("properties")):
                return CheckResult.FAILED
        return CheckResult.PASSED


check = GR001VnetSubnets()
