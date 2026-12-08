#!/usr/bin/env python3
"""Exercise the pinned Terragrunt with a failing mock Terraform, without Azure."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap


UNIT = Path(__file__).resolve().parents[1]
SYNTHETIC = {
    "ACR_BACKEND_RESOURCE_GROUP": "mockgroup",
    "ACR_BACKEND_STORAGE_ACCOUNT": "mockstorage",
    "ACR_BACKEND_CONTAINER": "mockcontainer",
    "ACR_BACKEND_KEY": "mock/acr.tfstate",
}

MOCK = r"""
import json
from pathlib import Path
import sys

args = sys.argv[1:]
if args and args[0] in ("--version", "-version", "version"):
    if "-json" in args:
        print(json.dumps({"terraform_version": "1.10.5"}))
    else:
        print("Terraform v1.10.5\non mock")
    sys.exit(0)
if args and args[0] == "init":
    backend = Path("evaluation_backend.tf").read_text()
    if 'backend "azurerm"' not in backend or "use_azuread_auth     = true" not in backend:
        print("MOCK_WRONG_BACKEND", file=sys.stderr)
        sys.exit(43)
    if "-backend=false" in args:
        print("MOCK_OFFLINE_INIT " + json.dumps(args))
        sys.exit(0)
    print("MOCK_TERRAFORM_INIT " + json.dumps(args))
    print("MOCK_EXISTING_BACKEND_MISSING", file=sys.stderr)
    sys.exit(42)
print("MOCK_UNEXPECTED_COMMAND " + repr(args), file=sys.stderr)
sys.exit(45)
"""


def main():
    terragrunt = shutil.which("terragrunt")
    if terragrunt is None:
        raise RuntimeError("Pinned Terragrunt 0.72.9 must be on PATH.")
    version = subprocess.run(
        [terragrunt, "--version"], check=True, text=True, capture_output=True
    ).stdout.strip()
    if version != "terragrunt version v0.72.9":
        raise RuntimeError(f"Unexpected Terragrunt version: {version}")

    with tempfile.TemporaryDirectory(prefix="acr-terragrunt-bootstrap-test-") as directory:
        root = Path(directory)
        # Copy only the unit configuration, never the operator's Terraform
        # tree or state. The local source is a synthetic root for this test.
        unit = root / "infra" / "terragrunt" / "examples" / "container-registry"
        unit.mkdir(parents=True)
        shutil.copy2(UNIT / "terragrunt.hcl", unit / "terragrunt.hcl")
        shutil.copy2(UNIT / "check-backend.py", unit / "check-backend.py")
        source = root / "infra" / "terraform" / "examples" / "container-registry"
        source.mkdir(parents=True)
        (source / "main.tf").write_text('terraform { required_version = ">= 1.7" }\n', encoding="utf-8")
        terraform = root / "terraform"
        terraform.write_text(f"#!{sys.executable}\n" + textwrap.dedent(MOCK), encoding="utf-8")
        terraform.chmod(0o700)
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": directory,
            "TERRAGRUNT_TFPATH": str(terraform),
            "TERRAGRUNT_DOWNLOAD": str(root / "cache"),
            **SYNTHETIC,
        }
        command = [
            terragrunt,
            "init",
            "--terragrunt-working-dir",
            str(unit),
            "--terragrunt-non-interactive",
            "-lockfile=readonly",
        ]
        result = subprocess.run(command, env=env, text=True, capture_output=True)
        output = result.stdout + result.stderr
        if (
            result.returncode == 0
            or "MOCK_TERRAFORM_INIT" not in output
            or "MOCK_EXISTING_BACKEND_MISSING" not in output
            or "exit status 42" not in output
        ):
            raise RuntimeError(f"Mock backend failure was not propagated:\n{output}")

        for variable in SYNTHETIC:
            missing_env = dict(env)
            del missing_env[variable]
            result = subprocess.run(command, env=missing_env, text=True, capture_output=True)
            output = result.stdout + result.stderr
            if (
                result.returncode == 0
                or variable not in output
                or "MOCK_TERRAFORM_INIT" in output
            ):
                raise RuntimeError(f"Missing {variable} did not fail before init:\n{output}")

        for variable in ("ARM_ACCESS_KEY", "ARM_SAS_TOKEN"):
            for args in ([], ["-backend=false"]):
                unsafe_env = dict(env, **{variable: "synthetic"})
                result = subprocess.run(
                    command + args, env=unsafe_env, text=True, capture_output=True
                )
                output = result.stdout + result.stderr
                if (
                    result.returncode == 0
                    or "check_init_auth" not in output
                    or "storage account keys and SAS tokens" not in output
                    or "MOCK_" in output
                ):
                    raise RuntimeError(f"{variable} did not stop init:\n{output}")

        for args, extra_env, error in (
            (["-backend-config=access_key=synthetic"], {}, "custom -backend-config"),
            (["-backend-config", "backend.hcl"], {}, "custom -backend-config"),
            (["--backend-config=sas_token=synthetic"], {}, "custom -backend-config"),
            ([], {"TF_CLI_ARGS_init": "-backend-config=backend.hcl"}, "TF_CLI_ARGS"),
            ([], {"TF_CLI_ARGS": '-backend"-config"=backend.hcl'}, "TF_CLI_ARGS"),
        ):
            result = subprocess.run(
                command + args, env=dict(env, **extra_env), text=True, capture_output=True
            )
            output = result.stdout + result.stderr
            if result.returncode == 0 or error not in output or "MOCK_" in output:
                raise RuntimeError(f"Backend override did not stop init:\n{output}")

        for key in ("access_key", "sas_token"):
            metadata_dir = root / f"data-{key}"
            metadata_dir.mkdir()
            (metadata_dir / "terraform.tfstate").write_text(
                '{"backend": {"config": {"' + key + '": "synthetic"}}}', encoding="utf-8"
            )
            result = subprocess.run(
                command, env=dict(env, TF_DATA_DIR=str(metadata_dir)), text=True, capture_output=True
            )
            output = result.stdout + result.stderr
            if (
                result.returncode == 0
                or "backend metadata contains" not in output
                or "MOCK_" in output
            ):
                raise RuntimeError(f"Stored {key} did not stop init:\n{output}")

        auto_command = [
            terragrunt, "plan", "--terragrunt-working-dir", str(unit),
            "--terragrunt-non-interactive",
        ]
        for variable in ("ARM_ACCESS_KEY", "ARM_SAS_TOKEN"):
            auto_env = dict(
                env, **{variable: "synthetic", "TERRAGRUNT_DOWNLOAD": str(root / f"auto-{variable}")}
            )
            result = subprocess.run(auto_command, env=auto_env, text=True, capture_output=True)
            output = result.stdout + result.stderr
            if (
                result.returncode == 0
                or "check_init_auth" not in output
                or "storage account keys and SAS tokens" not in output
                or "MOCK_" in output
            ):
                raise RuntimeError(f"{variable} did not stop auto-init:\n{output}")

        auto_env = dict(env, TERRAGRUNT_DOWNLOAD=str(root / "auto-safe"))
        result = subprocess.run(auto_command, env=auto_env, text=True, capture_output=True)
        output = result.stdout + result.stderr
        if (
            result.returncode == 0
            or "check_init_auth" not in output
            or "MOCK_EXISTING_BACKEND_MISSING" not in output
        ):
            raise RuntimeError(f"Safe auto-init did not reach the missing mock backend:\n{output}")

        result = subprocess.run(
            command + ["-backend=false"], env=env, text=True, capture_output=True
        )
        output = result.stdout + result.stderr
        if result.returncode != 0 or "MOCK_OFFLINE_INIT" not in output:
            raise RuntimeError(f"Offline mock init failed:\n{output}")
    print("Mock backend absence, missing inputs and unsafe auth failed closed; "
          "offline init reached mock Terraform.")


if __name__ == "__main__":
    main()
