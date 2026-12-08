import importlib.util
from pathlib import Path
import unittest

from checkov.common.models.enums import CheckResult

spec = importlib.util.spec_from_file_location(
    "vnet_check", Path(__file__).resolve().parents[1] / "checks" / "GR_003_vnet_tags.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VnetTagsTest(unittest.TestCase):
    def test_compliant_and_invalid_tags(self):
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        check = module.check
        self.assertEqual(check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)
        for key in tags:
            for value in ("", None, "${var.unknown}"):
                with self.subTest(key=key, value=value):
                    self.assertEqual(check.scan_resource_conf({"tags": [{**tags, key: value}]}), CheckResult.FAILED)
            self.assertEqual(check.scan_resource_conf({"tags": [{k: v for k, v in tags.items() if k != key}]}), CheckResult.FAILED)
        for conf in ({}, {"tags": ["${var.tags}"]}, {"tags": [None]}):
            self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_whitespace_is_nonempty_but_not_approved(self):
        tags = dict(cost_centre="shared", owner=" ", environment="test", data_classification="internal")
        self.assertEqual(module.check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)


if __name__ == "__main__":
    unittest.main()
