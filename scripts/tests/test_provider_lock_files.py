"""Committed provider lock files must work on every platform that uses them."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLATFORMS = ("linux_amd64", "darwin_arm64", "darwin_amd64")


class ProviderLockFileTests(unittest.TestCase):
    def test_each_provider_has_a_hash_for_every_platform(self):
        # CI initialises examples with -lockfile=readonly, so a lock file
        # written on one platform fails on the others.
        locks = sorted(ROOT.glob("infra/terraform/examples/*/.terraform.lock.hcl"))
        self.assertTrue(locks)
        for lock in locks:
            blocks = re.findall(
                r'provider "([^"]+)" \{(.*?)\n\}', lock.read_text(), re.DOTALL
            )
            for provider, body in blocks:
                with self.subTest(lock=lock.parent.name, provider=provider):
                    self.assertGreaterEqual(
                        body.count('"h1:'),
                        len(PLATFORMS),
                        "run: terraform providers lock "
                        + " ".join(f"-platform={p}" for p in PLATFORMS),
                    )


if __name__ == "__main__":
    unittest.main()
