"""GR-008 BAK-STD-008 and BAK-STD-009. Only the daily VM policy profile."""

from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


def single(value):
    return value[0] if isinstance(value, list) and len(value) == 1 else None


class DailyBackup(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-008 Require daily VM backup with explicit daily retention",
            id="CKV_AAC_BAK_008",
            categories=(CheckCategories.BACKUP_AND_RECOVERY,),
            supported_resources=("azurerm_backup_policy_vm",),
        )

    def scan_resource_conf(self, conf):
        schedule = single(conf.get("backup"))
        retention = single(conf.get("retention_daily"))
        if single(conf.get("policy_type")) != "V2" or not isinstance(schedule, dict):
            return CheckResult.FAILED
        if single(schedule.get("frequency")) != "Daily" or not isinstance(retention, dict):
            return CheckResult.FAILED
        days = single(retention.get("count"))
        if type(days) is int and 7 <= days <= 365:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = DailyBackup()
