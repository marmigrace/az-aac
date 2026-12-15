"""Check resource counts, policy attribution and invalid inventory paths."""

import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import offline_inventory as offline
from repo_docs import ROOT, load_unique_yaml


def test_inventory_covers_the_register():
    rows = offline.inventory(ROOT)
    assert len(rows) == len({row["name"] for row in rows}) == 74
    assert sum(row["deployable"] for row in rows) == 58
    assert Counter(row["kind"] for row in rows) == {
        "module": 50, "component": 7, "composition": 1, "guidance": 16,
    }
    assert sum(row["policy"] for row in rows if row["deployable"]) == 17
    assert sum(len(row["paths"]) for row in rows if row["kind"] != "composition") == 61
    assert all(not row["paths"] and not row["policy"] for row in rows if not row["deployable"])
    hub = next(row for row in rows if row["kind"] == "composition")
    assert hub["paths"] == ["infra/terraform/environments/reference-landing-zone"]
    assert hub["policy"] is False


def _only_row(monkeypatch, **changes):
    row = load_unique_yaml(ROOT / offline.REGISTER)["resources"][0]
    for key in ("module", "composition", "supporting_module", "supporting_modules"):
        row.pop(key, None)
    row.update(changes)
    monkeypatch.setattr(offline, "load_unique_yaml", lambda path: (
        {"resources": [row]} if path.name == "resource-coverage.yaml" else load_unique_yaml(path)
    ))


def test_deployable_without_paths_is_missing(monkeypatch):
    _only_row(monkeypatch)
    row, = offline.inventory(ROOT)
    assert row["kind"] == "missing" and not row["paths"] and not row["policy"]


@pytest.mark.parametrize("changes", [
    {"module": "infra/terraform/modules/data/no-such-service"},
    {"module": ["infra/terraform/modules/networking/virtual-network"]},
    {"module": "infra/terraform/modules/../environments/reference-landing-zone"},
    {"standard": "architecture/standards/../../architecture/resource-coverage.yaml"},
    {"standard": "architecture/standards/missing.yaml"},
    {"composition": "infra/terraform/environments/reference-landing-zone",
     "module": "infra/terraform/modules/networking/virtual-network"},
])
def test_rejects_invalid_paths_and_double_registration(monkeypatch, changes):
    _only_row(monkeypatch, **changes)
    with pytest.raises(ValueError):
        offline.inventory(ROOT)
