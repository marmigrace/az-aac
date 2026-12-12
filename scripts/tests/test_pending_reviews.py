"""The accept-review dropdown lists the items awaiting a review. A stale list only warns."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_pattern_standards as patterns_check  # noqa: E402
import check_traceability as trace  # noqa: E402
import pending_reviews  # noqa: E402
from repo_docs import ROOT, load_yaml  # noqa: E402

WORKFLOW = ROOT / ".github/workflows/accept-review.yml"


def dropdown():
    wf = load_yaml(WORKFLOW)
    return (wf.get("on") or wf[True])["workflow_dispatch"]["inputs"]["target"]


def expected():
    return pending_reviews.pending() or [pending_reviews.NOTHING]


def test_target_is_a_dropdown_between_the_markers():
    target = dropdown()
    assert target["type"] == "choice"
    assert target["required"] is True
    assert target["options"]
    lines = WORKFLOW.read_text(encoding="utf-8").split("\n")
    assert pending_reviews.BEGIN in lines
    assert pending_reviews.END in lines
    assert lines.index(pending_reviews.BEGIN) < lines.index(pending_reviews.END)


def test_no_pending_module_or_pattern_is_listed():
    listed = set(dropdown()["options"])
    assert not listed & trace.PENDING
    assert not listed & patterns_check.PENDING


def test_every_listed_item_is_really_unreviewed():
    reviewed = json.loads(patterns_check.REVIEWED.read_text(encoding="utf-8"))
    listed = set(pending_reviews.pending())
    for row in trace.rows():
        if row["module"] in listed:
            assert trace.module_stale(row["loaded"], row["module"], reviewed.get(row["module"]))
        runbook = row.get("runbook")
        if runbook in listed:
            assert trace.runbook_stale(row["loaded"], trace.text(runbook), reviewed.get(runbook))
    for path, standard in patterns_check.patterns():
        if path in listed:
            assert patterns_check.stale(standard, reviewed.get(path))


def test_every_pending_item_matches_the_workflow_allow_list():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "^architecture/patterns/" in text
    for item in pending_reviews.pending():
        assert item.startswith(
            ("architecture/patterns/", "infra/terraform/modules/", "architecture/runbooks/")
        ), item


@pytest.fixture
def fake(monkeypatch):
    standard = {"requirements": []}
    monkeypatch.setattr(
        trace,
        "rows",
        lambda: iter(
            [
                {"module": "infra/terraform/modules/a/old", "runbook": "architecture/runbooks/old.md", "loaded": standard},
                {"module": "infra/terraform/modules/a/held", "runbook": None, "loaded": standard},
                {"module": "infra/terraform/modules/a/done", "runbook": None, "loaded": standard},
            ]
        ),
    )
    monkeypatch.setattr(trace, "PENDING", {"infra/terraform/modules/a/held"})
    monkeypatch.setattr(trace, "text", lambda path: "")
    monkeypatch.setattr(
        trace, "module_stale", lambda s, m, r: [] if m.endswith("done") else ["not yet reviewed"]
    )
    monkeypatch.setattr(trace, "runbook_stale", lambda s, t, r: ["not yet reviewed"])
    monkeypatch.setattr(
        patterns_check,
        "patterns",
        lambda: iter([("architecture/patterns/x/new.md", standard), ("architecture/patterns/x/held.md", standard)]),
    )
    monkeypatch.setattr(patterns_check, "PENDING", {"architecture/patterns/x/held.md"})
    monkeypatch.setattr(patterns_check, "stale", lambda s, r: ["not yet reviewed"])


def test_pending_skips_reviewed_and_held_back_items(fake):
    assert pending_reviews.pending() == [
        "infra/terraform/modules/a/old",
        "architecture/runbooks/old.md",
        "architecture/patterns/x/new.md",
    ]


def test_write_rewrites_only_the_options_block(fake, tmp_path):
    path = tmp_path / "w.yml"
    path.write_text(
        "a: 1\n        options:\n"
        f"{pending_reviews.BEGIN}\n          - stale-entry\n{pending_reviews.END}\nb: 2\n",
        encoding="utf-8",
    )
    pending_reviews.write(path)
    assert path.read_text(encoding="utf-8") == (
        "a: 1\n        options:\n"
        f"{pending_reviews.BEGIN}\n"
        "          - infra/terraform/modules/a/old\n"
        "          - architecture/runbooks/old.md\n"
        "          - architecture/patterns/x/new.md\n"
        f"{pending_reviews.END}\nb: 2\n"
    )


def test_write_lists_a_placeholder_when_nothing_is_pending(fake, monkeypatch, tmp_path):
    monkeypatch.setattr(pending_reviews, "pending", lambda: [])
    path = tmp_path / "w.yml"
    path.write_text(f"{pending_reviews.BEGIN}\n{pending_reviews.END}\n", encoding="utf-8")
    pending_reviews.write(path)
    assert f"          - {pending_reviews.NOTHING}\n" in path.read_text(encoding="utf-8")


def test_write_stops_when_the_markers_are_missing(tmp_path):
    path = tmp_path / "w.yml"
    path.write_text("a: 1\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        pending_reviews.write(path)


def workflow_file(tmp_path, *items):
    path = tmp_path / "w.yml"
    options = "".join(f"          - {item}\n" for item in items)
    path.write_text(f"{pending_reviews.BEGIN}\n{options}{pending_reviews.END}\n", encoding="utf-8")
    return path


def test_check_warns_and_exits_zero_when_the_list_is_stale(fake, tmp_path, capsys, monkeypatch):
    path = workflow_file(tmp_path, "infra/terraform/modules/a/gone")
    monkeypatch.setattr(pending_reviews, "WORKFLOW", path)
    monkeypatch.setattr(sys, "argv", ["pending_reviews.py", "--check"])
    pending_reviews.main()
    out = capsys.readouterr().out
    assert "warning" in out.lower()
    assert "infra/terraform/modules/a/gone" in out
    assert "infra/terraform/modules/a/old" in out
    assert "pending_reviews.py --write" in out


def test_check_is_quiet_when_the_list_is_current(fake, tmp_path, capsys):
    path = workflow_file(
        tmp_path,
        "infra/terraform/modules/a/old",
        "architecture/runbooks/old.md",
        "architecture/patterns/x/new.md",
    )
    assert pending_reviews.check(path) == 0
    assert capsys.readouterr().out == ""


def test_check_accepts_the_placeholder_when_nothing_is_pending(fake, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(pending_reviews, "pending", lambda: [])
    path = workflow_file(tmp_path, pending_reviews.NOTHING)
    assert pending_reviews.check(path) == 0
    assert capsys.readouterr().out == ""


def test_check_exits_non_zero_when_the_markers_are_missing(tmp_path):
    path = tmp_path / "w.yml"
    path.write_text("a: 1\n", encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        pending_reviews.check(path)
    assert stop.value.code not in (0, None)


def test_an_unknown_option_is_refused(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["pending_reviews.py", "--nope"])
    with pytest.raises(SystemExit) as stop:
        pending_reviews.main()
    assert stop.value.code not in (0, None)
