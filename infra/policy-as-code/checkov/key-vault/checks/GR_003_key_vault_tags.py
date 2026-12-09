# Guardrail GR-003. Requirements: KV-STD-007, KV-REQ-007, from architecture/standards/key-vault.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")


class GR003KeyVaultTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 Key Vault and private endpoint required tags must have non-blank values",
            id="CKV_AAC_KV_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azapi_resource",),
        )

    def scan_resource_conf(self, conf):
        # Checkov wraps each planned value in a one-item list. A resource whose
        # type is unknown is failed by CKV_AAC_KV_001.
        kind = str(conf.get("type", [""])[0]).lower()
        if kind.startswith("microsoft.network/privateendpoints@"):
            # Skip only an endpoint whose every target is visibly not a vault.
            try:
                connections = conf["body"][0]["properties"][0]["privateLinkServiceConnections"]
                targets = [c["properties"][0]["groupIds"][0] for c in connections]
            except (KeyError, IndexError, TypeError):
                targets = []
            if targets and all(
                isinstance(groups, list) and groups
                and all(isinstance(g, str) and "${" not in g and g.lower() not in ("vault", "true_after_unknown") for g in groups)
                for groups in targets
            ):
                return CheckResult.UNKNOWN
        elif not kind.startswith("microsoft.keyvault/vaults@"):
            return CheckResult.UNKNOWN
        tags = conf.get("tags", [None])[0]
        if isinstance(tags, dict) and all(
            isinstance(tags.get(k), str) and tags[k].strip() and "${" not in tags[k] and tags[k] != "true_after_unknown"
            for k in REQUIRED
        ):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003KeyVaultTags()
