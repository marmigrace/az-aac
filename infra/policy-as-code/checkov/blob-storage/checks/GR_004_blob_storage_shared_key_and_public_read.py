"""GR-004 BLOB-STD-002. Disallow Shared Key and anonymous blob access at the account."""

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class GR004BlobSharedKeyAndPublicRead(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-004 Disallow Shared Key and anonymous blob access at the account",
            id="CKV_AAC_BLOB_004",
            categories=(CheckCategories.IAM,),
            supported_resources=("azurerm_storage_account",),
        )

    def scan_resource_conf(self, conf):
        for name in ("shared_access_key_enabled", "allow_nested_items_to_be_public"):
            flag = conf.get(name)
            if not isinstance(flag, list) or len(flag) != 1 or flag[0] is not False:
                return CheckResult.FAILED
        return CheckResult.PASSED


check = GR004BlobSharedKeyAndPublicRead()
