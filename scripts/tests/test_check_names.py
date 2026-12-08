import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_names import wrong  # noqa: E402


@pytest.mark.parametrize("name", [
    "rg-aactest-evh-test-australiaeast-001",
    "vnet-aactest-evh-test-${location}-${suffix}",
    "rg-aactest-evh-test-<location>-<suffix>",
    "kv-orders-test-001",
    "rg-aactest-platform-test-001",
])
def test_follows_the_convention(name):
    assert wrong(f'x = "{name}"') == []


@pytest.mark.parametrize("name", [
    "rg-aactest-evh-test-ci",
    "rg-aactest-evh-test-001",
    "evh-aactest-test-$suffix",
    "evhns-aactest-australiaeast-001",
    "vnet-aactest-evh-test-australiaeast-1",
])
def test_breaks_the_convention(name):
    assert wrong(f'x = "{name}"') == [(1, name)]
