import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[2]


def write_standard(tmp_path, name, requirements, key="requirements"):
    path = tmp_path / f"architecture/standards/{name}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"version": 2, "resource": name, key: requirements}))
    return f"architecture/standards/{name}.yaml"


def register(*rows):
    return {"resources": list(rows), "supporting": []}


def test_waf_oe_requirement_is_observability(tmp_path):
    from observability_rows import observability_rows

    standard = write_standard(tmp_path, "a", [
        {"id": "A-1", "waf": ["SE:05"], "statement": "Use roles."},
        {"id": "A-2", "waf": ["OE:07"], "statement": "Something else."},
    ])
    rows = observability_rows(register({"name": "A", "standard": standard}), tmp_path)
    assert rows == [{"name": "A", "standard": standard, "ids": ["A-2"]}]


def test_monitoring_topic_and_keywords_count_in_either_shape(tmp_path):
    from observability_rows import observability_rows

    v2 = write_standard(tmp_path, "b", [
        {"id": "B-1", "waf": ["SE:05"], "topic": "monitoring", "statement": "x"},
        {"id": "B-2", "waf": ["SE:05"], "topic": "network", "statement": "Set a diagnostic setting."},
    ])
    v1 = write_standard(tmp_path, "c", [
        {"id": "C-1", "waf": ["SE:05"], "must": "Alert on deletions."},
        {"id": "C-2", "waf": ["SE:05"], "must": "Turn on purge protection."},
    ], key="musts")
    rows = observability_rows(
        register({"name": "B", "standard": v2}, {"name": "C", "standard": v1}), tmp_path
    )
    assert [(r["name"], r["ids"]) for r in rows] == [("B", ["B-1", "B-2"]), ("C", ["C-1"])]


def test_rows_without_a_standard_or_a_match_are_left_out(tmp_path):
    from observability_rows import observability_rows

    standard = write_standard(tmp_path, "d", [{"id": "D-1", "waf": ["SE:05"], "statement": "Use roles."}])
    rows = observability_rows(
        register({"name": "D", "standard": standard}, {"name": "E"}, {"name": "F", "standard": None}),
        tmp_path,
    )
    assert rows == []


def test_every_row_comes_from_the_register():
    from observability_rows import observability_rows
    from repo_docs import load_yaml

    reg = load_yaml(ROOT / "architecture/resource-coverage.yaml")
    names = {r["name"] for r in reg["resources"]}
    assert {r["name"] for r in observability_rows(reg, ROOT)} <= names


def test_no_register_row_with_a_waf_oe_requirement_is_missed():
    from observability_rows import observability_rows
    from repo_docs import load_yaml

    reg = load_yaml(ROOT / "architecture/resource-coverage.yaml")
    listed = {r["name"] for r in observability_rows(reg, ROOT)}
    for row in reg["resources"]:
        if not row.get("standard"):
            continue
        data = load_yaml(ROOT / row["standard"])
        items = data.get("requirements") or data.get("musts") or []
        has_oe = any(w.startswith("OE:") for i in items for w in i.get("waf", []))
        assert not has_oe or row["name"] in listed, row["name"]
