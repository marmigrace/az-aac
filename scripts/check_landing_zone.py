"""Check the trusted reference landing zone with local Terraform dependencies only."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from release_manifest import unique
from terraform_inventory import _blocks, _requirements

ROOT = Path(__file__).resolve().parents[1] / "infra/terraform/environments/reference-landing-zone"
SUITES = {"tests/hub_spoke.tftest.hcl", "tests/network_composition.tftest.hcl"}
AZURE = {"azapi", "azurerm"}


def cases(path):
    """Only support unaliased mocks and runs against the root under test."""
    mocks, runs = set(), []
    for header, body in _blocks(path.read_text(encoding="utf-8")):
        kind = header[0]
        if kind == "mock_provider" and len(header) == 2:
            name = header[1].strip('"')
            if name in mocks or "alias" in body or "source" in body:
                raise ValueError(f"{path.name}: expected one local default mock per provider")
            mocks.add(name)
        elif kind == "run" and len(header) == 2:
            name = header[1].strip('"')
            if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_-]*", name) or name in runs:
                raise ValueError(f"{path.name}: invalid or repeated run name")
            if "providers" in body or "module" in body:
                raise ValueError(f"{path.name}: alternate providers and modules are out of scope")
            assertion = any(
                key == "assert" and isinstance(block, list) and "condition" in block
                for key, block in zip(body, body[1:])
            )
            refusal = any(
                key == "expect_failures" and op == "=" and isinstance(items, tuple) and items
                for key, op, items in zip(body, body[1:], body[2:])
            )
            if not assertion and not refusal:
                raise ValueError(f"{path.name}: {name} has no assertion or expected failure")
            runs.append(name)
        elif kind not in {"variables", "override_resource", "override_data"}:
            raise ValueError(f"{path.name}: unsupported test block {kind}")
    if mocks != AZURE or not runs:
        raise ValueError(f"{path.name}: require azapi and azurerm mocks and at least one run")
    return runs


def inventory(root):
    if list(root.glob("*.tf.json")) or list(root.glob("*.tftest.*")) or list((root / "tests").glob("*.tftest.json")):
        raise ValueError("Only root HCL and tests/*.tftest.hcl fixtures are supported")
    providers = set()
    for file in root.glob("*.tf"):
        for header, body in _blocks(file.read_text(encoding="utf-8")):
            if header == ["terraform"]:
                if "backend" in body or "cloud" in body:
                    raise ValueError("Refusing a backend or cloud configuration")
                providers.update(name for name, _, _ in _requirements(body))
            if header[0] == "provider" and ("alias" in body or header[1].strip('"') not in AZURE):
                raise ValueError("Only the default Azure provider configurations are supported")
    if providers != AZURE:
        raise ValueError("Unexpected root provider requirements")
    files = sorted((root / "tests").glob("*.tftest.hcl"))
    expected = {path.relative_to(root).as_posix(): cases(path) for path in files}
    if not SUITES.issubset(expected):
        raise ValueError("Both hub_spoke and network_composition suites are required")
    return expected


def verify_events(stream, expected):
    """Match test discovery, completed files, individual results and final totals."""
    remaining = {(path, name) for path, names in expected.items() for name in names}
    files = set(expected)
    total = len(remaining)
    discovered = finished = False
    for line in stream.splitlines():
        event = json.loads(line, object_pairs_hook=unique)
        if not isinstance(event, dict) or finished or event.get("@level") == "error":
            raise ValueError("Invalid Terraform event or error diagnostic")
        kind = event.get("type")
        if kind == "test_abstract":
            if discovered or event.get(kind) != expected:
                raise ValueError("Terraform discovered a different set of tests")
            discovered = True
        elif kind in ("test_run", "test_file"):
            result = event.get(kind)
            if not discovered or not isinstance(result, dict):
                raise ValueError("Missing Terraform test discovery or result")
            if result.get("progress") != "complete":
                continue
            path = result.get("path")
            if result.get("status") != "pass" or path not in files:
                raise ValueError(f"Failed, skipped or unexpected result for {path}")
            if kind == "test_run":
                key = (path, result.get("run"))
                if key not in remaining:
                    raise ValueError(f"Unexpected or repeated run {key}")
                remaining.remove(key)
            else:
                files.remove(path)
        elif kind == "test_summary":
            summary = event.get(kind)
            if not isinstance(summary, dict) or any(
                type(summary.get(k)) is not int for k in ("passed", "failed", "errored", "skipped")
            ):
                raise ValueError("Terraform test counts must be integers")
            if summary != dict(status="pass", passed=total, failed=0, errored=0, skipped=0):
                raise ValueError("Terraform summary disagrees with expected passes")
            finished = True
    if not total or not finished or files or remaining:
        raise ValueError("Incomplete Terraform test results")


def execute(root, expected):
    data = root / ".terraform"
    if (data / "terraform.tfstate").exists():
        raise ValueError("Refusing cached backend settings")
    if not ((root / ".terraform.lock.hcl").is_file() and (data / "modules/modules.json").is_file()
            and (data / "providers").is_dir()):
        raise ValueError("Missing local modules, providers or lock file. No init or download attempted.")
    terraform = shutil.which("terraform")
    if not terraform:
        raise ValueError("Terraform is missing from PATH")
    with tempfile.TemporaryDirectory() as home:
        # Drop inherited cloud credentials, provider overrides and Terraform CLI arguments.
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "TEMP", "TMP") if k in os.environ}
        config = Path(home) / "offline.tfrc"
        config.write_text("", encoding="utf-8")
        env.update(HOME=home, CHECKPOINT_DISABLE="1", TF_INPUT="0", TF_CLI_CONFIG_FILE=str(config))
        filters = [f"-filter={file}" for file in expected]
        for args in (["validate", "-no-color"], ["test", "-json", *filters]):
            result = subprocess.run([terraform, *args], cwd=root, env=env, text=True,
                                    capture_output=True, timeout=600, check=False)
            if result.returncode:
                raise ValueError(f"terraform {args[0]} exited with {result.returncode}. Check local dependencies and diagnostics.")
        verify_events(result.stdout, expected)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", action="store_true", help="List cases without executing Terraform")
    args = parser.parse_args(argv)
    try:
        expected = inventory(ROOT)
        if args.inventory:
            print(json.dumps({"status": "not run", "tests": expected}, indent=2))
        else:
            execute(ROOT, expected)
            print(f"Landing zone: {sum(map(len, expected.values()))} mocked Terraform tests passed")
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"Landing zone check failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
