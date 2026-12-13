"""GR-009 VM-STD-014. Check the example image family and version format."""

import re

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class LinuxImage(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-009 Require the pinned Ubuntu 22.04 Gen2 image profile",
            id="CKV_AAC_VM_009",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_linux_virtual_machine",),
        )

    def scan_resource_conf(self, conf):
        images = conf.get("source_image_reference")
        if not isinstance(images, list) or len(images) != 1 or not isinstance(images[0], dict):
            return CheckResult.FAILED
        image = images[0]
        version = image.get("version")
        if (image.get("publisher") == ["Canonical"]
                and image.get("offer") == ["0001-com-ubuntu-server-jammy"]
                and image.get("sku") == ["22_04-lts-gen2"]
                and isinstance(version, list) and len(version) == 1
                and isinstance(version[0], str) and re.fullmatch(r"22\.04\.[0-9]+", version[0])):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = LinuxImage()
