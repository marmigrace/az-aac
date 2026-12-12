"""Render API policies from the real Terraform locals, with a synthetic fixture.

Independent of the AzureRM provider. Tests expressions, XML structure and content only.
Run from the checkout as python3 /path/to/policy_render.py .
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
import re

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
src = root / "infra/terraform/modules/ai/ai-gateway"
with TemporaryDirectory() as folder:
    testdir = Path(folder)
    for filename in ["variables.tf", "policy.xml.tftpl"]:
        shutil.copyfile(src / filename, testdir / filename)
    main = (src / "main.tf").read_text()
    assert main.startswith("locals {")
    locals_block = main.split("\n}", 1)[0] + "\n}\n"
    assert "resource " not in locals_block and "templatefile(" in locals_block
    (testdir / "main.tf").write_text(locals_block + 'output "xml" { value = local.policy }\n')
    tests = (src / "tests/baseline.tftest.hcl").read_text()
    fixture = tests[tests.index("variables {"):tests.index('run "')]
    cases = [block for block in re.findall(r'^run [^\n]+\{\n.*?\n\}', tests, flags=re.M | re.S)
             if "azurerm_api_management_api_policy.this.xml_content" in block]
    assert cases and all("command = plan" in b and "expect_failures" not in b for b in cases)
    cases = [b.replace("azurerm_api_management_api_policy.this.xml_content", "output.xml") for b in cases]
    (testdir / "policy.tftest.hcl").write_text(fixture + "\n\n".join(cases) + "\n")
    env = {key: value for key, value in os.environ.items() if key in ("PATH", "SystemRoot", "TEMP", "TMP")}
    config = testdir / "offline.tfrc"
    config.write_text("")
    env.update(HOME=str(testdir), CHECKPOINT_DISABLE="1", TF_CLI_CONFIG_FILE=str(config))
    for cmd in [["validate"], ["test", "-verbose", "-json"]]:
        result = subprocess.run(["terraform", *cmd, "-no-color"], cwd=testdir, env=env, capture_output=True, text=True)
        if result.returncode:
            print(result.stdout, result.stderr)
            raise SystemExit(result.returncode)
        print("terraform", *cmd, "exit", result.returncode)
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    print([i["test_summary"] for i in events if "test_summary" in i])
    plans = [event["test_plan"] for event in events if "test_plan" in event]
    assert len(plans) == len(cases)
    for plan in plans:
        policy = plan["output_changes"]["xml"]["after"]
        xml = ElementTree.fromstring(policy)
        sections = ["inbound", "backend", "outbound", "on-error"]
        assert [node.tag for node in xml] == sections
        for node in xml:
            assert node[0].tag == "base" and len(node.findall("base")) == 1
        for node in xml[1:]:
            assert len(node) == 1
        inbound = xml[0]
        statements = [node.tag for node in inbound]
        expected = ["base", "validate-azure-ad-token", "rate-limit-by-key", "quota-by-key",
                    "set-backend-service", "rewrite-uri", "authentication-managed-identity", "emit-metric"]
        assert [tag for tag in statements if tag != "set-header"] == expected
        assert all(node.attrib["exists-action"] == "delete" for node in inbound.findall("set-header"))
        removed = {node.attrib["name"].lower() for node in inbound.findall("set-header")}
        assert {"api-key", "ocp-apim-subscription-key", "cookie", "x-policy-id",
                "ocp-apim-trace", "apim-debug-authorization"} <= removed
        assert inbound.find("validate-azure-ad-token").attrib["failed-validation-httpcode"] == "401"
        assert inbound.find("rate-limit-by-key").attrib["renewal-period"] == "60"
        assert inbound.find("quota-by-key").attrib["renewal-period"] == "86400"
        assert inbound.find("rewrite-uri").attrib["copy-unmatched-params"] == "false"
        assert inbound.find("authentication-managed-identity").attrib["ignore-error"] == "false"
        assert [element.attrib for element in inbound.findall("emit-metric/dimension")] == [{"name": "API ID"}]
    print("PASS: XML and inherited-section structure on",len(plans),"template evaluations. Azure policy execution NOT RUN.")
