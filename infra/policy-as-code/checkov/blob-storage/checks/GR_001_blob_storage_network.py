# Guardrail GR-001. Requirements: BLOB-STD-001, from architecture/standards/blob-storage.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR001BlobStorageNetwork(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-001 Blob storage public network access must be disabled on the storage account",
            id="CKV_AAC_BLOB_001",
            categories=(CheckCategories.NETWORKING,),
            supported_resources=("azurerm_storage_account",),
        )

    def scan_resource_conf(self, conf):
        # Missing, unknown and unresolved values are never False, so they fail.
        if unwrap(conf.get("public_network_access_enabled")) is False:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR001BlobStorageNetwork()
