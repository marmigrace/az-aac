#!/usr/bin/env python3
"""Check backend authentication before init and backend metadata afterwards.

Run `python scripts/check_backend.py --pre-init [init arguments]` before
`terraform init`, and `python scripts/check_backend.py` before `terraform plan`
and `apply`. It needs the four ACR_BACKEND_* variables and reads the working
data of the directory it runs in, so it is not part of `scripts/check.py`.
"""

import json
import os
from pathlib import Path
import sys


def fail(message):
    print(f"AzureRM backend check: {message}", file=sys.stderr)
    sys.exit(1)


fields = {
    "resource_group_name": "ACR_BACKEND_RESOURCE_GROUP",
    "storage_account_name": "ACR_BACKEND_STORAGE_ACCOUNT",
    "container_name": "ACR_BACKEND_CONTAINER",
    "key": "ACR_BACKEND_KEY",
}


def check_environment():
    if os.environ.get("ARM_ACCESS_KEY") or os.environ.get("ARM_SAS_TOKEN"):
        fail("storage account keys and SAS tokens are not supported; use an Entra identity.")


def check_credentials(config):
    if config.get("access_key") or config.get("sas_token"):
        fail("backend metadata contains a storage key or SAS token; use an Entra identity.")


def check_backend_config(args):
    """Allow only the four coordinates and Entra authentication as key=value."""
    allowed = set(fields) | {"use_azuread_auth"}
    pending = False
    for arg in args:
        if pending:
            pending, value = False, arg
        else:
            name = arg.lstrip("-")
            if not name.startswith("backend-config"):
                continue
            name = name[len("backend-config"):]
            if name == "":
                pending = True
                continue
            if not name.startswith("="):
                continue
            value = name[1:]
        key, separator, setting = value.partition("=")
        # A file (no key=value) can hold anything, so reject it.
        if not separator or key not in allowed:
            fail("-backend-config accepts only the four backend coordinates and use_azuread_auth=true as key=value.")
        if key == "use_azuread_auth" and setting != "true":
            fail("use_azuread_auth must be true.")
    if pending:
        fail("-backend-config needs a key=value argument.")


def pre_init(args):
    check_environment()
    check_backend_config(args)
    # Terraform parses these as shell-like argument strings. Reject them
    # rather than attempting to replicate its quoting and flag parsing.
    if any(os.environ.get(name) for name in ("TF_CLI_ARGS", "TF_CLI_ARGS_init")):
        fail("TF_CLI_ARGS and TF_CLI_ARGS_init are not supported during init.")

    metadata = Path(os.environ.get("TF_DATA_DIR", ".terraform")) / "terraform.tfstate"
    try:
        with metadata.open(encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise TypeError
        backend = data.get("backend")
        if backend is not None:
            config = backend["config"]
            if not isinstance(config, dict):
                raise TypeError
            check_credentials(config)
    except FileNotFoundError:
        pass  # A fresh or offline initialisation need not have metadata yet.
    except (OSError, ValueError, KeyError, TypeError):
        fail("existing backend metadata is invalid or unreadable; stop and review it before init.")


def main():
    check_environment()
    for variable in fields.values():
        value = os.environ.get(variable, "")
        if not value or value != value.strip():
            fail(f"{variable} must be set without surrounding whitespace.")

    metadata = Path(os.environ.get("TF_DATA_DIR", ".terraform")) / "terraform.tfstate"
    try:
        with metadata.open(encoding="utf-8") as file:
            backend = json.load(file)["backend"]
        config = backend["config"]
        if backend["type"] != "azurerm" or config["use_azuread_auth"] is not True:
            fail("initialised backend is not AzureRM with Entra data-plane authentication.")
        check_credentials(config)
        if any(config[key] != os.environ[variable] for key, variable in fields.items()):
            fail("initialised backend differs from runtime configuration; stop and review state migration.")
    except (OSError, ValueError, KeyError, TypeError):
        fail("backend metadata is missing or invalid; run terraform init with the approved backend.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--pre-init":
        pre_init(sys.argv[2:])
    elif len(sys.argv) == 1:
        main()
    else:
        fail("unknown check mode.")
