"""Run the repository's offline checks with one command.

    python scripts/check.py

The Validate workflow runs the same command. Checks that need a tool which is
not installed (opa, terraform) are reported as SKIPPED, never as passed, and
the run fails if any check that ran fails. In CI, opa is installed for this
command and Terraform format runs in its own job. Checks that need the network or an Azure sign-in, such as
check_claims.py and check_as_built.py, are not part of this command.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

SCRIPTS = [
    "check_links.py",
    "check_public_safety.py",
    "validate_docs.py",
    "validate_adrs.py",
    "check_guardrail_coverage.py",
    "check_resource_coverage.py",
    "check_pattern_catalogue.py",
    "check_pattern_standards.py",
    "check_traceability.py",
    "check_plain_writing.py",
    "check_resource_standards.py",
    "check_assistant_files.py",
    "check_names.py",
    "check_no_terragrunt.py",
    "check_stale_not_tested.py",
    "check_stale_proof.py",
    "check_readme.py",
]

# (name, command, tool it needs or None)
CHECKS = [(script, [PY, f"scripts/{script}"], None) for script in SCRIPTS] + [
    # A fixed date: an exception expiring must not fail an unrelated pull request.
    # The overlay tests prove expiry.
    ("check_overlay.py --check overlay/synthetic",
     [PY, "scripts/check_overlay.py", "overlay/synthetic", "--check", "--as-of", "2026-12-12"], None),
    ("release_manifest.py --check azure-foundation",
     [PY, "scripts/release_manifest.py", "architecture/releases/azure-foundation.yaml", "--check",
      "--as-of", "2026-12-12"], None),
    ("Offline report consistency", [PY, "scripts/check_offline_completion.py", "--check"], None),
    ("Landing zone test inventory only", [PY, "scripts/check_landing_zone.py", "--inventory"], None),
    # Warns when the Accept review list lags. It fails only if its markers are missing.
    ("pending_reviews.py --check", [PY, "scripts/pending_reviews.py", "--check"], None),
    ("Python and Checkov tests", [PY, "-m", "pytest", "-q", "scripts/tests", "infra/policy-as-code"], None),
    ("OPA policy tests", ["opa", "test", "infra/policy-as-code/opa"], "opa"),
    ("Terraform format", ["terraform", "fmt", "-check", "-recursive", "infra"], "terraform"),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Require the native landing zone suite and offline evidence")
    parser.add_argument("--runs", help="Path to the reviewed run index for --pilot")
    parser.add_argument("--runs-sha256", help="Independently supplied digest of that index")
    args = parser.parse_args(argv)
    if (args.runs or args.runs_sha256) and not (args.pilot and args.runs and args.runs_sha256):
        parser.error("Use --pilot with both --runs and --runs-sha256")
    checks = list(CHECKS)
    if args.pilot:
        evidence = [PY, "scripts/check_offline_completion.py", "--require-evidence", "--summary"]
        if args.runs:
            evidence.extend(["--runs", args.runs, "--runs-sha256", args.runs_sha256])
        checks.extend([
            ("Native landing zone tests", [PY, "scripts/check_landing_zone.py"], "terraform"),
            ("Release evidence", evidence, None),
        ])
    failed, skipped = [], []
    for name, command, tool in checks:
        if tool and not shutil.which(tool):
            print(f"== {name}: SKIPPED, {tool} is not installed", flush=True)
            skipped.append(name)
            continue
        print(f"== {name}", flush=True)
        if subprocess.run(command, cwd=ROOT).returncode != 0:
            failed.append(name)
    print()
    ran = len(checks) - len(skipped)
    if skipped:
        print(f"SKIPPED: {', '.join(skipped)}")
    if failed:
        print(f"FAILED: {', '.join(failed)}")
        return 1
    if args.pilot and skipped:
        print("Pilot incomplete because required tools were skipped")
        return 2
    print(f"{ran} of {len(checks)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
