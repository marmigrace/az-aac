"""Unsafe example changes must fail the reviewed module-input contract."""

import re
import shutil

import pytest

import test_secure_module_settings as settings


@pytest.fixture
def key_vault_copy(tmp_path, monkeypatch):
    for directory in ("examples/key-vault", "modules/security/key-vault"):
        target = tmp_path / directory
        target.mkdir(parents=True)
        for name in ("main.tf", "variables.tf"):
            shutil.copyfile(settings.TERRAFORM / directory / name, target / name)
    monkeypatch.setattr(settings, "TERRAFORM", tmp_path)
    return tmp_path


def test_reviewed_key_vault_default_difference_is_accepted(key_vault_copy):
    settings.test_key_vault_example_passes_every_module_input()


@pytest.mark.parametrize("directory,variable,before,after", [
    ("examples/key-vault", "lock", '{ kind = "CanNotDelete" }', "null"),
    ("examples/key-vault", "lock", '{ kind = "CanNotDelete" }', '{ kind = "ReadOnly" }'),
    ("modules/security/key-vault", "lock", "default = null", 'default = { kind = "CanNotDelete" }'),
    ("modules/security/key-vault", "lock", "default = null", ""),
    ("examples/key-vault", "soft_delete_retention_days", "default     = 90", "default     = 7"),
    ("examples/key-vault", "sku_name", "type        = string", "type        = number"),
    ("examples/key-vault", "sku_name", "nullable    = false", "nullable    = true"),
])
def test_unreviewed_default_type_or_nullability_change_is_rejected(
    key_vault_copy, directory, variable, before, after,
):
    path = key_vault_copy / directory / "variables.tf"
    prefix, marker, rest = path.read_text().partition(f'variable "{variable}" {{')
    block, next_variable, suffix = rest.partition('\nvariable ')
    assert marker and block.count(before) == 1
    path.write_text(prefix + marker + block.replace(before, after) + next_variable + suffix)
    with pytest.raises(AssertionError):
        settings.test_key_vault_example_passes_every_module_input()


@pytest.mark.parametrize("replacement", ["null", None])
def test_dropping_or_bypassing_lock_input_is_rejected(key_vault_copy, replacement):
    path = key_vault_copy / "examples/key-vault/main.tf"
    text, count = re.subn(
        r'^\s*lock\s*=\s*var.lock\s*$',
        '' if replacement is None else f'  lock = {replacement}',
        path.read_text(), flags=re.M,
    )
    assert count == 1
    path.write_text(text)
    with pytest.raises(AssertionError):
        settings.test_key_vault_example_passes_every_module_input()
