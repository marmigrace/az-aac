import contextlib
import io
import json
import os
from pathlib import Path
import unittest
import sys
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_backend as guard  # noqa: E402

ENV = {
    "ACR_BACKEND_RESOURCE_GROUP": "mockgroup",
    "ACR_BACKEND_STORAGE_ACCOUNT": "mockstorage",
    "ACR_BACKEND_CONTAINER": "mockcontainer",
    "ACR_BACKEND_KEY": "mock/acr.tfstate",
}
CONFIG = {
    "resource_group_name": "mockgroup",
    "storage_account_name": "mockstorage",
    "container_name": "mockcontainer",
    "key": "mock/acr.tfstate",
    "use_azuread_auth": True,
}


class BackendGuardTest(unittest.TestCase):
    def run_guard(self, metadata, env=ENV, error=None):
        contents = json.dumps(metadata)
        with patch.dict(os.environ, env, clear=True), patch.object(
            Path, "open", mock_open(read_data=contents)
        ), contextlib.redirect_stderr(io.StringIO()):
            if error:
                with self.assertRaises(SystemExit) as result:
                    guard.main()
                self.assertEqual(result.exception.code, 1)
            else:
                guard.main()

    def test_matching_azurerm_backend_is_allowed(self):
        self.run_guard({"backend": {"type": "azurerm", "config": CONFIG}})

    def test_missing_backend_or_invalid_metadata_is_rejected(self):
        self.run_guard({}, error=True)

    def test_local_backend_is_rejected(self):
        self.run_guard({"backend": {"type": "local", "config": CONFIG}}, error=True)

    def test_each_different_coordinate_is_rejected(self):
        for key in ("resource_group_name", "storage_account_name", "container_name", "key"):
            with self.subTest(key=key):
                config = dict(CONFIG, **{key: "different"})
                self.run_guard({"backend": {"type": "azurerm", "config": config}}, error=True)

    def test_authentication_must_use_entra(self):
        config = dict(CONFIG, use_azuread_auth=False)
        self.run_guard({"backend": {"type": "azurerm", "config": config}}, error=True)

    def test_key_and_sas_authentication_are_rejected(self):
        for key in ("access_key", "sas_token"):
            with self.subTest(key=key):
                config = dict(CONFIG, **{key: "synthetic"})
                self.run_guard({"backend": {"type": "azurerm", "config": config}}, error=True)
        for key in ("ARM_ACCESS_KEY", "ARM_SAS_TOKEN"):
            with self.subTest(key=key):
                env = dict(ENV, **{key: "synthetic"})
                self.run_guard({"backend": {"type": "azurerm", "config": CONFIG}}, env, True)

    def test_missing_or_blank_input_is_rejected(self):
        for key in ENV:
            for value in ("", " "):
                with self.subTest(key=key, value=value):
                    env = dict(ENV, **{key: value})
                    self.run_guard({"backend": {"type": "azurerm", "config": CONFIG}}, env, True)

    def test_missing_metadata_file_is_rejected(self):
        with patch.dict(os.environ, ENV, clear=True), patch.object(
            Path, "open", side_effect=FileNotFoundError
        ), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as result:
                guard.main()
            self.assertEqual(result.exception.code, 1)

    def run_pre_init(self, env=ENV, args=(), contents=None, error=False):
        opener = (
            patch.object(Path, "open", mock_open(read_data=contents))
            if contents is not None else patch.object(Path, "open", side_effect=FileNotFoundError)
        )
        with patch.dict(os.environ, env, clear=True), opener, contextlib.redirect_stderr(
            io.StringIO()
        ):
            if error:
                with self.assertRaises(SystemExit) as result:
                    guard.pre_init(args)
                self.assertEqual(result.exception.code, 1)
            else:
                guard.pre_init(args)

    def test_pre_init_allows_fresh_and_offline_metadata(self):
        self.run_pre_init(args=["init", "-backend=false", "-lockfile=readonly"])
        self.run_pre_init(contents=json.dumps({"backend": None}))
        self.run_pre_init(contents=json.dumps({"backend": {"config": CONFIG}}))

    def test_pre_init_allows_the_four_backend_coordinates(self):
        args = ["init", "-lockfile=readonly", "-backend-config=use_azuread_auth=true"]
        for key, variable in (
            ("resource_group_name", "ACR_BACKEND_RESOURCE_GROUP"),
            ("storage_account_name", "ACR_BACKEND_STORAGE_ACCOUNT"),
            ("container_name", "ACR_BACKEND_CONTAINER"),
            ("key", "ACR_BACKEND_KEY"),
        ):
            args += [f"-backend-config={key}={ENV[variable]}"]
        self.run_pre_init(args=args)
        self.run_pre_init(args=["-backend-config", "key=mock/acr.tfstate"])

    def test_pre_init_rejects_environment_credentials(self):
        for key in ("ARM_ACCESS_KEY", "ARM_SAS_TOKEN"):
            with self.subTest(key=key):
                self.run_pre_init(env=dict(ENV, **{key: "synthetic"}), error=True)

    def test_pre_init_rejects_backend_overrides(self):
        for args in (
            ["-backend-config=access_key=synthetic"],
            ["-backend-config", "backend.hcl"],
            ["-backend-config=backend.hcl"],
            ["--backend-config=sas_token=synthetic"],
            ["-backend-config=subscription_id=synthetic"],
            ["-backend-config=use_azuread_auth=false"],
            ["-backend-config"],
        ):
            with self.subTest(args=args):
                self.run_pre_init(args=args, error=True)
        for key in ("TF_CLI_ARGS", "TF_CLI_ARGS_init"):
            for value in (
                '-backend-config="backend.hcl"',
                '-backend"-config"=backend.hcl',
                "-input=false",
            ):
                with self.subTest(key=key, value=value):
                    self.run_pre_init(env=dict(ENV, **{key: value}), error=True)

    def test_pre_init_rejects_existing_credentials_and_invalid_metadata(self):
        for key in ("access_key", "sas_token"):
            with self.subTest(key=key):
                contents = json.dumps({"backend": {"config": dict(CONFIG, **{key: "synthetic"})}})
                self.run_pre_init(contents=contents, error=True)
        for contents in ("not json", "[]", '{"backend": {}}'):
            with self.subTest(contents=contents):
                self.run_pre_init(contents=contents, error=True)

    def test_pre_init_rejects_unreadable_metadata(self):
        with patch.dict(os.environ, ENV, clear=True), patch.object(
            Path, "open", side_effect=PermissionError
        ), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as result:
                guard.pre_init([])
            self.assertEqual(result.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
