import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_names import wrong  # noqa: E402


@pytest.mark.parametrize("name", [
    "rg-aactest-evh-test-eus-001",
    "rg-aactest-evh-test-wus2-001",
    "vnet-aactest-evh-test-${code}-${suffix}",
    "vnet-aactest-evh-test-$code-$suffix",
    "rg-aactest-evh-test-<code>-<suffix>",
    "kv-orders-test-001",
    "rg-${TEST_ORG}-${group_code}-test-${code}-${suffix}",
    "rg-<org>-<code>-test-<region>-<suffix>",
    "rg-aactest-<group_code>-test-<code>-<suffix>",
    "pep-${var.name}",
    "rg-aactest-platform-test-001",
    "id-aactest-github-test-australiaeast-001",
    "id-aactest-owner-test-australiaeast-001",
    "id-aactest-aks-test-australiaeast-001",
])
def test_follows_the_convention(name):
    assert wrong(f'x = "{name}"') == []


@pytest.mark.parametrize("name", [
    "rg-aactest-evh-test-ci",
    "rg-${TEST_ORG}-${group_code}-${code}-${suffix}",
    "rg-<org>-<code>-test-<suffix>",
    "pep-${var",
    "rg-aactest-evh-test-001",
    "evh-aactest-test-$suffix",
    "evhns-aactest-australiaeast-001",
    "rg-aactest-evh-test-eastus-001",
    "rg-aactest-evh-test-xyz-001",
    "vnet-aactest-evh-test-australiaeast-1",
])
def test_breaks_the_convention(name):
    assert wrong(f'x = "{name}"') == [(1, name)]


def test_the_log_analytics_service_names_are_not_resource_names():
    assert wrong('service="log-analytics"; kit=log-analytics-workspace') == []
    assert wrong("log-aacabcd1234-test-eus-001") == []
