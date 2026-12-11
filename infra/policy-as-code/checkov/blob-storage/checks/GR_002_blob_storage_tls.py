# Guardrail GR-002. Requirements: BLOB-STD-003, from architecture/standards/blob-storage.yaml.
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR002BlobStorageTls(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-002 Blob storage must require TLS 1.2 or higher and secure transfer",
            id="CKV_AAC_BLOB_002",
            categories=(CheckCategories.ENCRYPTION,),
            supported_resources=("azurerm_storage_account",),
        )

    def scan_resource_conf(self, conf):
        if unwrap(conf.get("min_tls_version")) in ("TLS1_2", "TLS1_3") and unwrap(conf.get("https_traffic_only_enabled")) is True:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR002BlobStorageTls()
