from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")
CLUSTER = "microsoft.containerservice/managedclusters"
POOL = CLUSTER + "/agentpools"

# Unicode White_Space, matching Terraform trimspace/Go strings.TrimSpace.
WHITESPACE = "\t\n\v\f\r \x85\xa0                　"
ABSENT = object()


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def get(value, key):
    return unwrap(value[key]) if key in value else ABSENT


def tagged(tags):
    return isinstance(tags, dict) and all(
        isinstance(tags.get(k), str) and tags[k].strip(WHITESPACE) and "${" not in tags[k] for k in REQUIRED
    )


class GR003AksTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 AKS cluster and node pool required tags must have non-blank values",
            id="CKV_AAC_AKS_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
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
        update = self.entity_type == "azapi_update_resource"
        body = unwrap(conf.get("body", {}))
        if not isinstance(body, dict):
            return CheckResult.FAILED
        properties = unwrap(body.get("properties", {}))
        if not isinstance(properties, dict):
            return CheckResult.FAILED

        found = []  # tag maps that must hold the required tags
        if kind == POOL:
            found.append(get(properties, "tags"))
        else:
            # Cluster tags are a resource argument, or in the body of an update.
            found.append(get(body, "tags") if update else get(conf, "tags"))
            pools = unwrap(properties.get("agentPoolProfiles"))
            if pools is not None:
                # A single inline pool has already been unwrapped to a dict.
                pools = [pools] if isinstance(pools, dict) else pools
                if not isinstance(pools, list):
                    return CheckResult.FAILED
                for pool in map(unwrap, pools):
                    found.append(get(pool, "tags") if isinstance(pool, dict) else None)

        # An update only changes what it sets, so unset tags are not decided.
        if update:
            found = [tags for tags in found if tags is not ABSENT]
            if not found:
                return CheckResult.UNKNOWN
        if all(tagged(tags) for tags in found):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003AksTags()
