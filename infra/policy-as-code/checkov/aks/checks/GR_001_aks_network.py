from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

CLUSTER = "microsoft.containerservice/managedclusters"
POOL = CLUSTER + "/agentpools"
ABSENT = object()


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def dig(value, *path):
    """Return the value at path, ABSENT if not set, or None if unreadable."""
    for key in path:
        value = unwrap(value)
        if not isinstance(value, dict):
            return None
        if key not in value:
            return ABSENT
        value = value[key]
    return unwrap(value)


class GR001AksNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 AKS cluster must be private and nodes must have no public IP",
            id="CKV_AAC_AKS_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azapi_resource", "azapi_update_resource"),
        )

    def scan_resource_conf(self, conf):
        kind = unwrap(conf.get("type"))
        # A type that is missing or unresolved could be a cluster: fail it.
        if not isinstance(kind, str) or "${" in kind.split("@")[0]:
            return CheckResult.FAILED
        kind = kind.split("@")[0].lower()
        if kind not in (CLUSTER, POOL):
            return CheckResult.UNKNOWN
        properties = dig(conf, "body", "properties")
        if not isinstance(properties, dict):
            return CheckResult.FAILED

        found = []  # (value, required value)
        if kind == POOL:
            found.append((dig(properties, "enableNodePublicIP"), False))
        else:
            found.append((dig(properties, "apiServerAccessProfile", "enablePrivateCluster"), True))
            pools = dig(properties, "agentPoolProfiles")
            if pools is not ABSENT and pools is not None:
                # A single inline pool has already been unwrapped to a dict.
                pools = [pools] if isinstance(pools, dict) else pools
                if not isinstance(pools, list):
                    return CheckResult.FAILED
                found += [(dig(pool, "enableNodePublicIP"), False) for pool in pools]

        # An update only changes what it sets, so an unset value is not decided.
        if self.entity_type == "azapi_update_resource":
            found = [pair for pair in found if pair[0] is not ABSENT]
            if not found:
                return CheckResult.UNKNOWN
        if all(value is required for value, required in found):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001AksNetwork()
