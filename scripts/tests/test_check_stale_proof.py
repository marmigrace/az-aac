import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_stale_proof as freshness  # noqa: E402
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
        "standards/widget.md": "generated",
        "modules/widget/main.tf": "a",
        "root/.terraform.lock.hcl": "pin",
        "infra/tests/azure/widget/service.sh": "a",
    })
    return tmp_path


def register(*rows):
    return {"resources": list(rows)}


def revision(root):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def bound(root):
    return {**ROW, "azure_proof": {**PROOF, "tested_revision": revision(root)}}


def test_older_history_cannot_identify_a_date_only_proof(tmp_path):
    found = stale(register(ROW), repo(tmp_path))
    assert len(found) == 1 and "UNKNOWN" in found[0] and "tested_revision" in found[0]


def test_stale_module_change_names_path_and_date(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"modules/widget/main.tf": "b"})
    found = stale(register(ROW), root)
    assert len(found) == 2 and "UNKNOWN" in found[1]
    assert "Widget" in found[0] and "2026-12-11" in found[0]
    assert "module" in found[0] and "2026-12-12" in found[0]


def test_same_day_change_with_only_a_date_is_unknown(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-11", {"modules/widget/main.tf": "b"})
    found = stale(register(ROW), root)
    assert len(found) == 1 and "UNKNOWN" in found[0] and "same day" in found[0]


def test_revision_detects_a_change_on_the_same_day_only_in_its_scope(tmp_path):
    root = repo(tmp_path)
    commit(root, PROOF["date"], {"modules/widget/main.tf": "tested"})
    row = bound(root)
    commit(root, PROOF["date"], {"modules/widget/main.tf": "changed"})
    found = stale(register(row), root)
    assert len(found) == 1 and "CHANGED" in found[0] and "module" in found[0]


def test_row_without_proof_is_skipped(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"modules/widget/main.tf": "b"})
    assert stale(register({**ROW, "azure_proof": None}), root) == []


def test_kit_evidence_only_change_is_not_stale(tmp_path):
    root = repo(tmp_path)
    row = bound(root)
    commit(root, "2026-12-12", {"infra/tests/azure/widget/evidence-2026-12-12.md": "new"})
    assert stale(register(row), root) == []


def test_kit_script_change_is_stale(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"infra/tests/azure/widget/service.sh": "b"})
    assert "kit" in stale(register(ROW), root)[0]


def test_standard_and_generated_page_both_count(tmp_path):
    root = repo(tmp_path)
    commit(root, "2026-12-12", {"standards/widget.md": "page"})
    assert "standard" in stale(register(ROW), root)[0]


@pytest.mark.parametrize("change", ["edited", "deleted", "staged", "untracked", "added", "removed"])
def test_a_changed_module_does_not_invalidate_the_provider_pin(tmp_path, change):
    root = repo(tmp_path)
    tested = revision(root)
    main = root / "modules/widget/main.tf"
    if change in ("edited", "staged"):
        main.write_text("new")
    elif change in ("deleted", "removed"):
        main.unlink()
    else:
        (main.parent / "new.tf").write_text("new")
    if change in ("staged", "added", "removed"):
        git(root, "add", "-A")
    if change in ("added", "removed"):
        git(root, "commit", "-m", "change", day=PROOF["date"])
    assert freshness.revision_status(root, tested, ["modules/widget"])[0] == "changed"
    assert freshness.revision_status(root, tested, "root/.terraform.lock.hcl")[0] == "comparable"


def test_unavailable_history_and_untracked_scope_are_unknown(tmp_path):
    assert freshness.revision_status(tmp_path, "f" * 40, ["x"])[0] == "unknown"
    root = repo(tmp_path)
    old = revision(root)
    commit(root, PROOF["date"], {"other": "b"})
    future = revision(root)
    git(root, "checkout", "--detach", old)
    for ref in (None, "HEAD", old[:7], "f" * 40, future):
        assert freshness.revision_status(root, ref, ["modules/widget"])[0] == "unknown"
    for paths in (None, [], ["../modules"], ["/outside"], ["modules/widget", "missing"], ["modules/*"]):
        assert freshness.revision_status(root, old, paths)[0] == "unknown"


def test_missing_local_object_is_not_a_comparable_input(tmp_path):
    root = repo(tmp_path)
    path = "root/.terraform.lock.hcl"
    blob = subprocess.check_output(["git", "rev-parse", f"HEAD:{path}"], cwd=root, text=True).strip()
    # Simulate a partial checkout in this disposable fixture only.
    (root / ".git/objects" / blob[:2] / blob[2:]).rename(root / "unavailable")
    assert freshness.revision_status(root, revision(root), path)[0] == "unknown"


def test_unverified_worktree_inputs_are_unknown(tmp_path):
    root = repo(tmp_path)
    (root / "modules/widget/link").symlink_to("main.tf")
    git(root, "add", "-A")
    git(root, "commit", "-m", "link")
    git(root, "update-index", "--assume-unchanged", "root/.terraform.lock.hcl")
    (root / "root/.terraform.lock.hcl").write_text("unreported change")
    for path in ("root/.terraform.lock.hcl", "modules/widget"):
        assert freshness.revision_status(root, revision(root), path)[0] == "unknown"


def test_shallow_cli_is_advisory_and_never_reports_a_pass(tmp_path, monkeypatch, capsys):
    root = repo(tmp_path)
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "--depth=1", tmp_path.as_uri(), str(clone))
    monkeypatch.setattr(freshness, "ROOT", clone)
    monkeypatch.setattr(freshness, "load_yaml", lambda _: register(ROW, bound(root)))
    assert freshness.revision_status(clone, revision(root), ["modules/widget"])[0] == "unknown"
    assert freshness.main() in (0, None)
    out = capsys.readouterr().out
    assert "UNKNOWN" in out and "shallow" in out and "OK" not in out
