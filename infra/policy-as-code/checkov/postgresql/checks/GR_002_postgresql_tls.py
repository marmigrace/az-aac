from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

# Allowed values per server parameter, compared without case.
ALLOWED = {
    "require_secure_transport": ("on",),
    "ssl_min_protocol_version": ("tlsv1.2", "tlsv1.3"),
}
# Checkov's marker for unknown values when EVAL_TF_PLAN_AFTER_UNKNOWN is set.
UNKNOWN_MARKER = "true_after_unknown"


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


class GR002PostgresqlTls(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-002 PostgreSQL must require TLS 1.2 or higher",
            id="CKV_AAC_PG_002",
            categories=(CheckCategories.ENCRYPTION,),
            supported_resources=("azurerm_postgresql_flexible_server_configuration",),
        )

    def scan_resource_conf(self, conf):
        name = unwrap(conf.get("name"))
        # An unresolved name could be either TLS parameter: fail it.
        if not isinstance(name, str) or "${" in name or name == UNKNOWN_MARKER:
            return CheckResult.FAILED
        allowed = ALLOWED.get(name.lower())
        if allowed is None:
            return CheckResult.UNKNOWN
        value = unwrap(conf.get("value"))
        if isinstance(value, str) and value.lower() in allowed:
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR002PostgresqlTls()
