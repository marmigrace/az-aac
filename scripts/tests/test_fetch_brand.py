import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fetch_brand  # noqa: E402

TOKENS = json.dumps({"light": {}, "dark": {}, "typography": {}}, indent=2) + "\n"
SHA = "a" * 40


def fake_gh(tokens=TOKENS):
    def run(path):
        if "/commits" in path:
            return json.dumps([{"sha": SHA}])
        return json.dumps({"content": base64.b64encode(tokens.encode()).decode()})

    return run


@pytest.fixture
def files(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch_brand, "ROOT", tmp_path)
    monkeypatch.setattr(fetch_brand, "TOKENS", tmp_path / "tokens.json")
    monkeypatch.setattr(fetch_brand, "SOURCE", tmp_path / "source.json")
    return tmp_path


def test_fetch_writes_the_tokens_and_the_source_commit(files):
    assert fetch_brand.main([], fake_gh()) == 0
    assert (files / "tokens.json").read_text() == TOKENS
    assert json.loads((files / "source.json").read_text())["commit"] == SHA


def test_check_passes_after_a_fetch_and_fails_when_the_copy_changes(files):
    fetch_brand.main([], fake_gh())
    assert fetch_brand.main(["--check"], fake_gh()) == 0
    (files / "tokens.json").write_text(TOKENS.replace("light", "lite"))
    assert fetch_brand.main(["--check"], fake_gh()) == 1


def test_check_fails_when_the_source_has_a_newer_commit(files):
    fetch_brand.main([], fake_gh())
    (files / "source.json").write_text(fetch_brand.source_note("b" * 40))
    assert fetch_brand.main(["--check"], fake_gh()) == 1


def test_check_says_what_to_do(files, capsys):
    fetch_brand.main([], fake_gh())
    capsys.readouterr()
    assert fetch_brand.main(["--check"], fake_gh()) == 0
    assert "brand: OK" in capsys.readouterr().out
    (files / "tokens.json").write_text("{}")
    assert fetch_brand.main(["--check"], fake_gh()) == 1
    assert "run python scripts/fetch_brand.py" in capsys.readouterr().out


def test_a_file_that_is_not_the_tokens_is_refused(files):
    with pytest.raises(SystemExit, match="does not look like the brand tokens"):
        fetch_brand.main([], fake_gh(json.dumps({"hello": 1})))
    assert not (files / "tokens.json").exists()
