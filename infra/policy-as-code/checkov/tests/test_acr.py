import importlib.util
import json
from pathlib import Path
import unittest

from checkov.common.models.enums import CheckResult

ROOT = Path(__file__).resolve().parents[1] / "acr"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


class AcrChecks(unittest.TestCase):
    def test_boolean_checks(self):
        for name, key in [
            ("GR_001_acr_public_access", "public_network_access_enabled"),
            ("GR_002_acr_admin", "admin_enabled"),
            ("ACR_STD_004", "admin_enabled"),
            ("ACR_STD_005", "anonymous_pull_enabled"),
        ]:
            check = load(name)
            self.assertEqual(check.scan_resource_conf({}), CheckResult.FAILED)
            for value, expected in [
                ([False], CheckResult.PASSED),
                ([True], CheckResult.FAILED),
                ([None], CheckResult.FAILED),
                (["true_after_unknown"], CheckResult.FAILED),
                ([0], CheckResult.FAILED),
                ([0.0], CheckResult.FAILED),
                (["false"], CheckResult.FAILED),
                ([False, False], CheckResult.FAILED),
                (False, CheckResult.FAILED),
                (["${var.unknown}"], CheckResult.FAILED),
                (None, CheckResult.FAILED),
            ]:
                with self.subTest(name=name, value=value):
                    self.assertEqual(check.scan_resource_conf({key: value}), expected)

    def test_identity_checks_are_independent(self):
        admin = load("ACR_STD_004")
        pull = load("ACR_STD_005")
        self.assertEqual(admin.id, "CKV_AAC_ACR_STD_004")
        self.assertEqual(pull.id, "CKV_AAC_ACR_STD_005")
        for check, field in [(admin, "admin_enabled"), (pull, "anonymous_pull_enabled")]:
            with self.subTest(field=field):
                conf = {"admin_enabled": [True], "anonymous_pull_enabled": [True]}
                conf[field] = [False]
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.PASSED)
                self.assertEqual(check.supported_resources, ("azurerm_container_registry",))

    def test_identity_definition_structure_only(self):
        # No alias or Azure evaluation is implied by a local JSON comparison.
        folder = ROOT.parents[1] / "azure-policy-requirements" / "acr"
        resource = "Microsoft.ContainerRegistry/registries"
        for requirement, suffix, alias in [
            ("ACR-STD-004", "admin", "adminUserEnabled"),
            ("ACR-STD-005", "anonymous-pull", "anonymousPullEnabled"),
        ]:
            with self.subTest(requirement=requirement):
                path = folder / f"{requirement}-{suffix}.json"
                properties = json.loads(path.read_text(encoding="utf-8"))["properties"]
                self.assertEqual(properties["mode"], "Indexed")
                self.assertEqual(properties["metadata"]["requirementIds"], [requirement])
                self.assertEqual(properties["metadata"]["aliasStatus"], "unverified")
                self.assertNotIn("guardrail", properties["metadata"])
                self.assertEqual(properties["policyRule"], {
                    "if": {"allOf": [
                        {"field": "type", "equals": resource},
                        {"field": f"{resource}/{alias}", "notEquals": False},
                    ]},
                    "then": {"effect": "Audit"},
                })
                self.assertIs(properties["policyRule"]["if"]["allOf"][1]["notEquals"], False)

    def test_tags(self):
        check = load("GR_003_acr_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)
        for changes in ({"owner": ""}, {"owner": "${var.owner}"}, {"owner": None}, {"owner": "true_after_unknown"}):
            self.assertEqual(check.scan_resource_conf({"tags": [{**tags, **changes}]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"tags": [{k: v for k, v in tags.items() if k != "owner"}]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({}), CheckResult.FAILED)

    def test_nonblank_tags_are_not_catalogue_validated(self):
        check = load("GR_003_acr_tags")
        tags = {key: "not-validated-against-catalogue" for key in
                ("cost_centre", "owner", "environment", "data_classification")}
        self.assertEqual(check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)

    def test_tag_whitespace_boundaries_for_each_required_key(self):
        check = load("GR_003_acr_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        cases = [
            (" ", CheckResult.FAILED),
            ("\t\n\r", CheckResult.FAILED),
            ("\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000", CheckResult.FAILED),
            (" \tteam\u00a0", CheckResult.PASSED),
            ("team name", CheckResult.PASSED),
            ("\u200b", CheckResult.PASSED),  # Zero-width space is not Unicode White_Space.
            ("\x1c", CheckResult.PASSED),  # Python's default strip() differs here.
        ]
        for key in tags:
            for value, expected in cases:
                with self.subTest(key=key, value=value):
                    self.assertEqual(check.scan_resource_conf({"tags": [{**tags, key: value}]}), expected)


if __name__ == "__main__":
    unittest.main()
