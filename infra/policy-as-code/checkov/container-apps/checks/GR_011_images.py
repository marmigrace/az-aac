"""GR-011 ACR-REQ-016. Compare every image with an independent release list."""
import json
import os
import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


IMAGE = re.compile(
    r"[a-z0-9][a-z0-9-]{3,61}[a-z0-9][.]azurecr[.]io/"
    r"([a-z0-9]+(?:[._/-][a-z0-9]+)*)@sha256:[0-9a-f]{64}"
)


def valid_image(value):
    match = isinstance(value, str) and IMAGE.fullmatch(value)
    return bool(match) and len(match[1]) <= 200


class ApprovedImages(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-011 Require approved Container Apps image digests",
            id="CKV_AAC_CA_011",
            categories=(CheckCategories.SUPPLY_CHAIN,),
            supported_resources=("azurerm_container_app",),
        )

    def scan_resource_conf(self, conf):
        try:
            allowed = json.loads(os.environ.get("AAC_APPROVED_IMAGES", ""))
        except ValueError:
            return CheckResult.FAILED
        if not isinstance(allowed, list) or not allowed or not all(map(valid_image, allowed)):
            return CheckResult.FAILED
        blocks = conf.get("template")
        if not isinstance(blocks, list) or len(blocks) != 1 or not isinstance(blocks[0], dict):
            return CheckResult.FAILED
        if blocks[0].get("init_container", []) != []:
            return CheckResult.FAILED
        containers = blocks[0].get("container")
        if not isinstance(containers, list) or not containers:
            return CheckResult.FAILED
        for item in containers:
            image = item.get("image") if isinstance(item, dict) else None
            if not isinstance(image, list) or len(image) != 1 or image[0] not in allowed:
                return CheckResult.FAILED
        return CheckResult.PASSED


check = ApprovedImages()
