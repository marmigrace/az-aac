"""Log Analytics requirement proofs that the module's own tests cannot give.

Behaviour under test: the settings planned by
infra/terraform/modules/management/log-analytics-workspace. The mock provider in
a terraform test answers with fixed values, so a terraform test cannot show what
the module sends. This file copies the module to a temporary folder, adds plan
runs with mock providers and no assertions, runs `terraform test -json -verbose`
and reads the planned resources from the output. No Azure call is made.
`terraform init` downloads the module and providers, so it needs the network.

It is skipped when Terraform is not installed. A skip proves nothing.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
MODULE = ROOT / "infra/terraform/modules/management/log-analytics-workspace"
WORKSPACE_ID = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-audit-001"

SCENARIOS = f"""
mock_provider "azurerm" {{}}
mock_provider "azapi" {{}}

variables {{
  name              = "log-example-test-001"
  parent_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001"
  location          = "example-region"
  retention_in_days = 90
  tags = {{
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }}
}}

run "defaults" {{
  command = plan
}}

run "set" {{
  command = plan
  variables {{
    daily_quota_gb = 5
    tables = {{
      audit = {{ name = "LAQueryLogs", retention_in_days = 30, total_retention_in_days = 365 }}
      noisy = {{ name = "ContainerLogV2", plan = "Basic", total_retention_in_days = 90 }}
    }}
    diagnostic_settings = {{
      audit = {{
        name                  = "audit"
        log_categories        = ["Audit"]
        log_groups            = []
        metric_categories     = []
        workspace_resource_id = "{WORKSPACE_ID}"
      }}
    }}
  }}
}}

run "exceptions" {{
  command = plan
  variables {{
    public_network_access_for_query_enabled     = true
    public_network_access_for_ingestion_enabled = true
    local_authentication_enabled                = true
    resource_only_permissions_allowed           = true
    lock                                        = null
  }}
}}
"""

pytestmark = pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform is not installed")


def planned(message, prefix):
    """The planned values of every managed azapi resource whose ARM type starts with prefix."""
    found = [c["change"]["after"] for c in message["test_plan"]["resource_changes"] if c["mode"] == "managed"]
    # azapi_resource_action (the shared-key read) carries the workspace type too and has an "action".
    return [v for v in found if v and not v.get("action") and str(v.get("type", "")).lower().startswith(prefix.lower())]


@pytest.fixture(scope="module")
def plans(tmp_path_factory):
    """{run name: {ARM type prefix: [planned resources]}}."""
    copy = tmp_path_factory.mktemp("law") / "log-analytics-workspace"
    shutil.copytree(MODULE, copy, ignore=shutil.ignore_patterns(".terraform", ".terraform.lock.hcl"))
    (copy / "tests/planned.tftest.hcl").write_text(SCENARIOS)
    env = {k: v for k, v in os.environ.items() if k != "TF_DATA_DIR" and not k.startswith("TF_CLI_ARGS")}

    def terraform(*args):
        return subprocess.run(["terraform", f"-chdir={copy}", *args], env=env, capture_output=True, text=True, timeout=600)

    init = terraform("init", "-backend=false", "-input=false", "-no-color")
    assert init.returncode == 0, init.stdout + init.stderr
    done = terraform("test", "-json", "-verbose", "-filter=tests/planned.tftest.hcl")
    assert done.returncode == 0, done.stderr or done.stdout[-2000:]
    found = {}
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message["type"] == "test_plan":
            found[message["@testrun"]] = message
    assert sorted(found) == ["defaults", "exceptions", "set"]
    return found


def workspace(plans, run="defaults"):
    found = planned(plans[run], "Microsoft.OperationalInsights/workspaces@")
    assert len(found) == 1, "expected exactly one workspace"
    return found[0]


def properties(plans, run="defaults"):
    return workspace(plans, run)["body"]["properties"]


def test_law_std_006_ingestion_public_access_off_unless_asked(plans):
    assert properties(plans)["publicNetworkAccessForIngestion"] == "Disabled"
    assert properties(plans, "exceptions")["publicNetworkAccessForIngestion"] == "Enabled"


def test_law_std_003_local_auth_disabled_unless_asked(plans):
    assert properties(plans)["features"]["disableLocalAuth"] is True
    assert properties(plans, "exceptions")["features"]["disableLocalAuth"] is False


def test_law_std_002_workspace_permissions_required_unless_asked(plans):
    assert properties(plans)["features"]["enableLogAccessUsingOnlyResourcePermissions"] is False
    assert properties(plans, "exceptions")["features"]["enableLogAccessUsingOnlyResourcePermissions"] is True


def test_law_std_017_retention_sent(plans):
    assert properties(plans)["retentionInDays"] == 90


def test_law_std_023_daily_cap_sent_only_when_set(plans):
    assert properties(plans, "set")["workspaceCapping"]["dailyQuotaGb"] == 5
    # No cap is sent as -1, which Azure reads as unlimited.
    assert properties(plans)["workspaceCapping"]["dailyQuotaGb"] == -1


def test_law_std_027_workspace_tagged(plans):
    tags = workspace(plans).get("tags") or {}
    assert all(str(tags.get(k, "")).strip() for k in ("cost_centre", "owner", "environment", "data_classification")), tags


def test_law_std_016_delete_lock_planned_unless_turned_off(plans):
    locks = planned(plans["defaults"], "Microsoft.Authorization/locks@")
    assert [lock["body"]["properties"]["level"] for lock in locks] == ["CanNotDelete"]
    assert planned(plans["exceptions"], "Microsoft.Authorization/locks@") == []


def test_law_std_010_audit_diagnostic_setting_planned(plans):
    settings = planned(plans["set"], "Microsoft.Insights/diagnosticSettings@")
    assert len(settings) == 1
    properties = settings[0]["body"]["properties"]
    assert properties["workspaceId"].endswith("/workspaces/log-example-audit-001")
    assert [log.get("category") or log.get("categoryGroup") for log in properties["logs"]] == ["Audit"]


def tables(plans):
    found = planned(plans["set"], "Microsoft.OperationalInsights/workspaces/tables@")
    return {table["name"]: table["body"]["properties"] for table in found}


def test_law_std_018_table_retention_planned(plans):
    audit = tables(plans)["LAQueryLogs"]
    assert (audit["retentionInDays"], audit["totalRetentionInDays"]) == (30, 365)


def test_law_std_024_table_plan_planned(plans):
    assert tables(plans)["ContainerLogV2"]["plan"] == "Basic"
    assert "plan" not in tables(plans)["LAQueryLogs"]


def test_law_std_005_query_public_access_off_unless_asked(plans):
    assert properties(plans)["publicNetworkAccessForQuery"] == "Disabled"
    assert properties(plans, "exceptions")["publicNetworkAccessForQuery"] == "Enabled"
