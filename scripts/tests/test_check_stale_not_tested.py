import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_stale_not_tested import stale  # noqa: E402

PASS = {"date": "2026-12-09", "result": "PASS", "evidence": "run 1"}


def register(proof, **links):
    return {"resources": [{"name": "Widget", "azure_proof": proof, **links}]}


def write(root, path, text):
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text(text, encoding="utf-8")


def test_pass_row_with_phrase_names_document_and_line(tmp_path):
    write(tmp_path, "ra.md", "# Widget\n\nNothing has been deployed.\n")
    found = stale(register(PASS, architecture="ra.md"), tmp_path)
    assert found == [
        "ra.md:3: Nothing has been deployed (Widget has an Azure PASS dated 2026-12-09)"
    ]


def test_row_without_proof_is_ignored(tmp_path):
    write(tmp_path, "ra.md", "Nothing has been deployed.\n")
    assert stale(register(None, architecture="ra.md"), tmp_path) == []


def test_pass_row_with_clean_document_passes(tmp_path):
    write(tmp_path, "ra.md", "Deployed and tested in Azure on 2026-12-09.\n")
    assert stale(register(PASS, architecture="ra.md"), tmp_path) == []


@pytest.mark.parametrize("text", [
    "Nothing has been deployed.",
    "Nothing was deployed to Azure.",
    "NOTHING HAS BEEN DEPLOYED",
    "This pattern is not tested in Azure.",
    "Not tested in Azure yet.",
    "Untested in Azure.",
    "No Azure test run.",
    "No Azure test has run.",
    "The module has not been tested in Azure.",
])
def test_phrase_variants(tmp_path, text):
    write(tmp_path, "p.md", f"intro\n{text}\n")
    found = stale(register(PASS, patterns=["p.md"]), tmp_path)
    assert len(found) == 1 and found[0].startswith("p.md:2: ")


def test_only_linked_documents_are_scanned(tmp_path):
    write(tmp_path, "other.md", "Nothing has been deployed.\n")
    write(tmp_path, "ra.md", "Clean.\n")
    assert stale(register(PASS, architecture="ra.md"), tmp_path) == []


def test_each_linked_kind_is_scanned(tmp_path):
    for name in ("ra.md", "p.md", "rb.md", "s.md"):
        write(tmp_path, name, "not tested in Azure\n")
    row = register(PASS, architecture="ra.md", patterns=["p.md"], runbook="rb.md", standard="s.md")
    assert len(stale(row, tmp_path)) == 4
