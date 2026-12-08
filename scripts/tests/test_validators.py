import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_links import anchors  # noqa: E402
from check_reviews import due, report  # noqa: E402
from repo_docs import schema_errors  # noqa: E402


def test_anchors_match_github_style():
    text = "# A & B\n## `code` [link](x.md)\n## Same\n## Same\n```\n# not a heading\n```\n"
    assert anchors(text) == {"a--b", "code-link", "same", "same-1"}


def test_only_arrived_reviews_are_due():
    docs = [
        ("old.md", {"review_by": "2026-01-01", "sources_checked": None}),
        ("new.md", {"review_by": "2027-01-01", "sources_checked": "2026-12-08"}),
    ]
    rows = due(docs, "2026-06-01")
    assert [row[1] for row in rows] == ["old.md"]
    assert "never" in report(rows)
    assert report([]) == ""


def test_requirement_without_trace_or_gap_is_rejected():
    register = {
        "version": 1,
        "slice": "ACR",
        "requirements": [
            {"id": "ACR-REQ-001", "statement": "It shall.", "status": "proposed", "source": "x"}
        ],
    }
    assert schema_errors(register, "requirements.schema.json", "r")


def test_pattern_must_account_for_every_requirement(tmp_path, monkeypatch):
    import validate_requirements as module

    (tmp_path / "p.md").write_text("x")
    (tmp_path / "r.yaml").write_text("requirements: [{id: A-REQ-001}, {id: A-REQ-002}]")
    inheritance = tmp_path / "p.requirements.yaml"
    inheritance.write_text(
        "{version: 1, pattern: p.md, register: r.yaml,"
        " requirements: [{id: A-REQ-001, disposition: inherited}]}"
    )
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "schema_errors", lambda *args: [])
    assert module.inheritance_errors(inheritance) == [
        "p.requirements.yaml: A-REQ-002 not accounted for"
    ]


def test_public_safety_flags_identifiers_not_placeholders():
    from check_public_safety import findings

    real = "subscription_id = \"1b2c3d4e-1111-2222-3333-444455556666\""
    zero = "subscription_id = \"00000000-0000-0000-0000-000000000000\""
    assert findings(real) == [(1, "subscription or tenant identifier")]
    assert findings(zero) == []


def test_requirement_states_one_outcome():
    from validate_requirements import wording_errors

    assert wording_errors({"id": "A-REQ-001", "statement": "It shall log."}) == []
    joined = {"id": "A-REQ-002", "statement": "It shall log and shall alert."}
    assert wording_errors(joined) == ["A-REQ-002 joins outcomes; use one 'shall' each"]


def test_public_safety_flags_camel_case_and_identity_ids():
    from check_public_safety import findings

    guid = "1b2c3d4e-1111-2222-3333-444455556666"
    lines = [
        f'"tenantId": "{guid}"',
        f'"subscriptionId": "{guid}"',
        f'object_id = "{guid}"',
        f'client_id = "{guid}"',
        f'"principalId": "{guid}"',
        f'admin_group_object_ids = ["{guid}"]',
        f"--assignee-object-id {guid}",
    ]
    kind = "subscription or tenant identifier"
    assert findings("\n".join(lines)) == [(n, kind) for n in range(1, len(lines) + 1)]


def test_public_safety_flags_private_addresses_only():
    from check_public_safety import findings

    private = "10.20.30.40\n172.16.0.1\n172.31.255.254\n192.168.1.0/24"
    assert findings(private) == [(n, "private IP address") for n in range(1, 5)]
    public = "192.0.2.10\n172.32.0.1\n8.8.8.8\nversion 10.1.2\n210.20.30.40"
    assert findings(public) == []
