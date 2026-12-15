"""GR-012 SQL-STD-007. Planned state only. Inspect drift records with OPA."""
from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck


class ExpressAssessment(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-012 Require Azure SQL express vulnerability assessment",
            id="CKV_AAC_SQL_012",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_mssql_server",),
        )

    def scan_resource_conf(self, conf):
        flag = conf.get("express_vulnerability_assessment_enabled")
        if isinstance(flag, list) and len(flag) == 1 and flag[0] is True:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = ExpressAssessment()
