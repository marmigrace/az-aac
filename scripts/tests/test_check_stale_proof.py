import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_stale_proof import stale  # noqa: E402

PROOF = {"date": "2026-12-11", "result": "PASS", "evidence": "x"}
ROW = {
    "name": "Widget",
    "kit": "widget",
    "standard": "standards/widget.yaml",
    "module": "modules/widget",
    "azure_proof": PROOF,
}


def git(root, *args, day=None):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
           "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}
    if day:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{day}T12:00:00+00:00"
    subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True)


def commit(root, day, files):
    for path, text in files.items():
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-m", "change", day=day)


def repo(tmp_path):
    git(tmp_path, "init", "-q")
    commit(tmp_path, "2026-12-01", {
        "standards/widget.yaml": "a",
        "modules/widget/main.tf": "a",
        "infra/tests/azure/widget/service.sh": "a",
    })
    return tmp_path


def register(*rows):
    return {"resources": list(rows)}


def test_fresh_when_nothing_changed_after_proof(tmp_path):
    assert stale(register(ROW), repo(tmp_path)) == []


def test_stale_module_change_names_path_and_date(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"modules/widget/main.tf": "b"})
    found = stale(register(ROW), root)
    assert len(found) == 1
    assert "Widget" in found[0] and "2026-12-11" in found[0]
    assert "module" in found[0] and "2026-12-12" in found[0]


def test_same_day_change_is_not_stale(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-11", {"modules/widget/main.tf": "b"})
    assert stale(register(ROW), root) == []


def test_row_without_proof_is_skipped(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"modules/widget/main.tf": "b"})
    assert stale(register({**ROW, "azure_proof": None}), root) == []


def test_kit_evidence_only_change_is_not_stale(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"infra/tests/azure/widget/evidence-2026-12-12.md": "new"})
    assert stale(register(ROW), root) == []


def test_kit_script_change_is_stale(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"infra/tests/azure/widget/service.sh": "b"})
    assert "kit" in stale(register(ROW), root)[0]


def test_standard_and_generated_page_both_count(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"standards/widget.md": "page"})
    assert "standard" in stale(register(ROW), root)[0]
