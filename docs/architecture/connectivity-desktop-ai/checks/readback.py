"""Check the six read-back proposals with synthetic objects. Never contact Azure."""
from copy import deepcopy
from pathlib import Path
import sys

import yaml

root = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(root / "scripts"))
from check_as_built import results, safe, uncovered  # noqa: E402

directory = Path(__file__).resolve().parent.parent / "readback"
files = sorted(directory.glob("*.yaml"))
assert len(files) == 6
for file in files:
    spec = yaml.safe_load(file.read_text())
    slug = file.stem
    assert spec["standard"] == f"architecture/standards/{slug}.yaml"
    standard = yaml.safe_load((root / spec["standard"]).read_text())
    outputs = root / "infra/terraform/examples" / slug / "outputs.tf"
    assert f'output "{spec["resource_output"]}"' in outputs.read_text()
    assert not uncovered(spec, standard)
    checked = {check["requirement"] for check in spec["checks"]}
    assert not checked.intersection(spec["not_checked"])
    assert checked == set(spec["notes"])
    assert checked.union(spec["not_checked"]) == {row["id"] for row in standard["requirements"]}
    assert all(reason.strip() for reason in spec["not_checked"].values())

    fixture = {}
    for check in spec["checks"]:
        node = fixture
        *parents, key = check["path"].split(".")
        for parent in parents:
            node = node.setdefault(parent, {})
        assert key not in node
        node[key] = check["equals"]
    actual = results(spec, standard, lambda *_: fixture)
    safe(str(actual))
    assert {rid for rid, status in actual.items() if status.startswith("passed")} == checked

    for check in spec["checks"]:
        sample = deepcopy(fixture)
        node = sample
        *parents, key = check["path"].split(".")
        for parent in parents:
            node = node[parent]
        del node[key]
        for missing in (True, False):
            if not missing:
                node[key] = "mismatch"
            actual = results(spec, standard, lambda *_: sample)
            assert actual[check["requirement"]].startswith("failed")
    print(slug, len(checked), "limited checks,", len(spec["not_checked"]), "manual or excluded rows,",
          len(spec["checks"]), "fields. Valid, missing and incorrect fixtures passed.")
