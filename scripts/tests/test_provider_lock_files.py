"""Exercise lock checks against independent, offline Terraform configurations."""

import base64
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from terraform_inventory import collect  # noqa: E402

SOURCE = "registry.terraform.io/hashicorp/azurerm"
MODULE = "Azure/avm-res-keyvault-vault/azurerm"
PLATFORMS = ("darwin_amd64", "darwin_arm64", "linux_amd64", "linux_arm64")
HASHES = ["h1:" + base64.b64encode(bytes([n]) * 32).decode() for n in range(4)]
CONFIG = """
terraform {
  required_providers {
    azurerm = {
      source = "hashicorp/azurerm"
      version = "~> 4.2.0"
    }
  }
}
provider "azurerm" {}
"""


def lock_text(hashes=HASHES, version="4.2.3"):
    return f'''provider "{SOURCE}" {{
  version = "{version}"
  hashes = {json.dumps(hashes)}
}}
'''


class ProviderLockFileTests(unittest.TestCase):
    def test_repository(self):
        result = collect(ROOT)
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["roots"])
        self.assertEqual(set(result["platforms"]), set(PLATFORMS))
        for area in ("examples", "environments"):
            expected = {p.parent.relative_to(ROOT).as_posix()
                        for p in ROOT.glob(f"infra/terraform/{area}/*/*.tf")}
            self.assertTrue(expected)
            self.assertLessEqual(expected, {r["path"] for r in result["roots"]})


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.tf = self.root / "infra/terraform"
        self.example = self.tf / "examples/unit"
        self.example.mkdir(parents=True)
        self.config = self.example / "versions.tf"
        self.config.write_text(CONFIG)
        self.lock = self.example / ".terraform.lock.hcl"
        self.lock.write_text(lock_text())
        self.proof = {"hashes": list(HASHES), "platforms": dict(zip(PLATFORMS, HASHES))}
        self.evidence = {"providers": {SOURCE + "@4.2.3": self.proof}}

    def test_matching_identity_version_and_platform_evidence(self):
        result = collect(self.root, self.evidence)
        self.assertEqual(result["errors"] + result["gaps"], [])
        root, = result["roots"]
        self.assertEqual(root["lock_sha256"], hashlib.sha256(self.lock.read_bytes()).hexdigest())
        provider, = root["providers"]
        self.assertEqual(provider["source"], SOURCE)
        self.assertEqual(provider["version"], "4.2.3")
        self.assertEqual(provider["platforms"], dict.fromkeys(PLATFORMS, "matched"))

    def test_root_discovery_ignores_a_lock_elsewhere_and_cached_modules(self):
        unrelated = self.tf / "modules/sample/unrelated"
        unrelated.mkdir(parents=True)
        self.lock.rename(unrelated / self.lock.name)
        cached = self.example / ".terraform/modules/dependency"
        cached.mkdir(parents=True)
        (cached / "main.tf").write_text(CONFIG)
        env = self.tf / "environments/demo"
        env.mkdir(parents=True)
        (env / "other.tf").write_text(CONFIG)
        result = collect(self.root)
        self.assertEqual(len(result["roots"]), 2)
        for path in ("examples/unit", "environments/demo"):
            self.assertTrue(any(path in e and "missing lock" in e for e in result["errors"]))

    def test_missing_local_child_provider_and_incompatible_version(self):
        child = self.tf / "modules/sample/test"
        child.mkdir(parents=True)
        (self.example / "main.tf").write_text('module "test" { source = "../../modules/sample/test" }')
        for config in (CONFIG.replace("azurerm", "azapi").replace("hashicorp", "Azure"),
                       CONFIG.replace("~> 4.2.0", ">= 4.3, < 5")):
            with self.subTest(config=config):
                (child / "main.tf").write_text(config)
                self.assertTrue(collect(self.root)["errors"])

    def test_wrong_provider_cannot_satisfy_a_lock(self):
        self.lock.write_text(lock_text().replace("azurerm", "random"))
        self.assertTrue(any("missing provider" in e for e in collect(self.root)["errors"]))

    def test_lock_must_have_distinct_well_formed_hashes_and_one_selection(self):
        for text in (lock_text(HASHES[:2]), lock_text(HASHES[:1] * 4),
                     lock_text(HASHES + ["zh:bad"]), lock_text() * 2,
                     lock_text(version="4.3.0"), lock_text(version="latest"),
                     lock_text().replace("hashes =", 'constraints = ">= 5"\n  hashes ='), ""):
            with self.subTest(text=text):
                self.lock.write_text(text)
                self.assertTrue(collect(self.root)["errors"])

    def test_hash_count_alone_never_proves_a_platform(self):
        self.assertTrue(collect(self.root)["gaps"])
        del self.proof["platforms"]["linux_arm64"]
        report = collect(self.root, self.evidence)
        self.assertEqual(report["roots"][0]["providers"][0]["platforms"]["linux_arm64"],
                         "unverified")
        self.assertTrue(any("linux_arm64" in gap for gap in report["gaps"]))

    def test_different_locks_for_one_release_need_their_own_platform_hashes(self):
        env = self.tf / "environments/demo"
        env.mkdir(parents=True)
        (env / "main.tf").write_text(CONFIG)
        (env / self.lock.name).write_text(lock_text(HASHES[:3]))
        self.proof["hashes"].append("zh:" + "0" * 64)
        result = collect(self.root, self.evidence)
        self.assertEqual(result["errors"], [])
        results = {row["path"]: row["providers"][0]["platforms"]["linux_arm64"]
                   for row in result["roots"]}
        self.assertEqual(results["infra/terraform/examples/unit"], "matched")
        self.assertEqual(results["infra/terraform/environments/demo"], "unverified")

    def test_reject_changed_or_extra_hash_and_malformed_evidence(self):
        extra = "zh:" + "0" * 64
        for hashes in (HASHES + [extra], HASHES[1:] + [extra]):
            self.lock.write_text(lock_text(hashes))
            self.assertTrue(collect(self.root, self.evidence)["errors"])
        self.lock.write_text(lock_text())
        for bad in (None, "invalid", {}, {"platforms": []},
                    dict(self.proof, platforms=dict.fromkeys(PLATFORMS, HASHES[0]))):
            with self.subTest(bad=bad):
                self.assertTrue(collect(self.root, {"providers": {SOURCE + "@4.2.3": bad}})["errors"])

    def test_a_different_version_does_not_inherit_proof(self):
        self.lock.write_text(lock_text(version="4.2.4"))
        self.assertTrue(collect(self.root, self.evidence)["gaps"])

    def test_unexpected_or_implicit_provider_is_an_error(self):
        self.lock.write_text(lock_text().replace("hashicorp", "unknown"))
        self.config.write_text(CONFIG.replace("hashicorp", "unknown"))
        self.assertTrue(collect(self.root)["errors"])
        self.lock.write_text(lock_text())
        for kind in ("resource", "data", "ephemeral", "action"):
            self.config.write_text(CONFIG + f'{kind} "random_id" "test" {{}}')
            self.assertTrue(collect(self.root)["errors"], kind)

    def test_nested_and_explicit_provider_names_cannot_bypass_declarations(self):
        for block in ('check "sample" { data "random_id" "seed" {} }',
                      'resource "azurerm_test" "sample" { provider = other.alias }',
                      'provider "azurerm_other" {}'):
            with self.subTest(block=block):
                self.config.write_text(CONFIG + block)
                self.assertTrue(collect(self.root)["errors"])

    def test_dont_accept_comment_decoys_or_unsupported_inputs(self):
        for text in ('/*' + CONFIG + '*/\nprovider "azurerm" {}',
                     CONFIG + 'module "outside" { source = "../../../../outside" }',
                     CONFIG + 'module "cycle" { source = "./" }',
                     CONFIG + 'module "missing" { source = "./gone" }'):
            self.config.write_text(text)
            self.assertTrue(collect(self.root)["errors"])
        self.config.write_text(CONFIG)
        (self.example / "override.tf.json").write_text("{}")
        self.assertTrue(collect(self.root)["errors"])

    def test_version_content_and_nested_dependencies_are_separate(self):
        self.config.write_text(CONFIG + f'''module "store" {{
  source = "{MODULE}"
  version = "1.2.3"
  options = {{ version = "latest" }}
}}
''')
        key = MODULE + "@1.2.3"
        record, = collect(self.root)["modules"]
        self.assertEqual((record["source"], record["version"], record["content"]),
                         (MODULE, "1.2.3", "unverified"))
        digest = hashlib.sha256(b"fixture").hexdigest()
        self.evidence["modules"] = {key: {"sha256": digest}}
        reviewed, = collect(self.root, self.evidence)["modules"]
        self.assertEqual(reviewed["reviewed_sha256"], digest)
        self.assertEqual(reviewed["content"], "unverified")
        self.evidence["archives"] = {key: b"fixture"}
        matched = collect(self.root, self.evidence)
        self.assertFalse(matched["errors"])
        self.assertEqual(matched["modules"][0]["content"], "matched")
        self.assertEqual(matched["modules"][0]["nested"], "unresolved")
        self.assertTrue(matched["gaps"])
        self.evidence["archives"][key] = b"changed"
        self.assertTrue(collect(self.root, self.evidence)["errors"])

    def test_mutable_or_unrecognised_module_cannot_be_hidden_by_a_comment(self):
        for source, version in ((MODULE, "~> 1.0"), ("Other/avm-res-store/azurerm", "1.0.0"),
                                ("git::https://secret@example.invalid/store?ref=main", "")):
            self.config.write_text(CONFIG + f'''module "store" {{
  # source = "{MODULE}"
  source = "{source}"
  version = "{version}"
}}
''')
            result = collect(self.root)
            self.assertTrue(result["errors"])
            self.assertNotIn("secret", json.dumps(result))

    def test_alternate_recognised_source_cannot_shadow_the_declared_name(self):
        self.lock.write_text(lock_text().replace("hashicorp/azurerm", "hashicorp/random"))
        self.config.write_text(CONFIG.replace("hashicorp/azurerm", "hashicorp/random"))
        self.assertTrue(collect(self.root)["errors"])

    def test_nested_local_requirements_are_not_skipped(self):
        wrapper = self.tf / "modules/demo/wrapper"
        leaf = self.tf / "modules/demo/leaf"
        for folder in (wrapper, leaf):
            folder.mkdir(parents=True)
        (self.example / "main.tf").write_text('module "wrap" { source = "../../modules/demo/wrapper" }')
        (wrapper / "main.tf").write_text('module "nested" { source = "../leaf" }')
        (leaf / "main.tf").write_text(CONFIG.replace("~> 4.2.0", ">= 5.0"))
        self.assertTrue(collect(self.root)["errors"])

    def test_bad_evidence_container_and_dynamic_expressions(self):
        self.assertTrue(collect(self.root, {"providers": []})["errors"])
        self.config.write_text(CONFIG.replace('"~> 4.2.0"', '"~> 4.2.0" != "" ? "9.0" : "1.0"'))
        self.assertTrue(collect(self.root)["errors"])

    def test_module_under_test_is_not_an_execution_root(self):
        test = self.example / "unit.tftest.hcl"
        test.write_text('run "test" { module { source = "./tests/fixture" } }')
        fixture = self.example / "tests/fixture"
        fixture.mkdir(parents=True)
        (fixture / "test.tf").write_text(CONFIG)
        report = collect(self.root)
        self.assertEqual(len(report["roots"]), 1)
        self.assertTrue(any("test module" in gap for gap in report["gaps"]))
        test.write_text('run "test" { module { source = "outside/package/test" } }')
        self.assertTrue(collect(self.root)["errors"])
