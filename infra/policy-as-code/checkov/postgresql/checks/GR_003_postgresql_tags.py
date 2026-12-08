from checkov.common.models.enums import CheckCategories, CheckResult
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck

REQUIRED = ("cost_centre", "owner", "environment", "data_classification")

# Unicode White_Space, matching Terraform trimspace/Go strings.TrimSpace.
WHITESPACE = "\t\n\v\f\r \x85\xa0                　"


def unwrap(value):
    """Checkov wraps plan and HCL values in single-element lists."""
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def other_target(conf):
    """True only when every connection visibly targets something else."""
    connections = conf.get("private_service_connection")
    if not isinstance(connections, list) or not connections:
        return False
    for connection in map(unwrap, connections):
        if not isinstance(connection, dict):
            return False
        names = unwrap(connection.get("subresource_names"))
        names = [names] if isinstance(names, str) else names
        if not isinstance(names, list) or not names:
            return False
        if not all(isinstance(n, str) and "${" not in n and n.lower() != "postgresqlserver" for n in names):
            return False
    return True


class GR003PostgresqlTags(BaseResourceCheck):
    def __init__(self):
        super().__init__(
            name="GR-003 PostgreSQL server and private endpoint required tags must have non-blank values",
            id="CKV_AAC_PG_003",
            categories=(CheckCategories.GENERAL_SECURITY,),
            supported_resources=("azurerm_postgresql_flexible_server", "azurerm_private_endpoint"),
        )

    def scan_resource_conf(self, conf):
        if self.entity_type == "azurerm_private_endpoint" and other_target(conf):
            return CheckResult.UNKNOWN
        tags = unwrap(conf.get("tags"))
        if isinstance(tags, dict) and all(
            isinstance(tags.get(k), str) and tags[k].strip(WHITESPACE) and "${" not in tags[k] for k in REQUIRED
        ):
            return CheckResult.PASSED
        return CheckResult.FAILED


check = GR003PostgresqlTags()
