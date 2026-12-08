"""A document copied from its template must pass the front matter check."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from repo_docs import ROOT, front_matter, schema_errors  # noqa: E402

TEMPLATES = {
    "template/pattern-template.md": "pattern",
    "template/reference-architecture-template.md": "reference-architecture",
    "template/runbook-template.md": "runbook",
    "architecture/tech-select-guide/technology-selection-guide-template.md": "selection-guide",
}


@pytest.mark.parametrize("path,kind", TEMPLATES.items())
def test_template_front_matter_passes_the_check(path, kind):
    data = front_matter(ROOT / path)
    assert data and data.get("type") == kind
    assert schema_errors(data, "doc-frontmatter.schema.json", path) == []


@pytest.mark.parametrize(
    "path", ["template/reference-architecture-template.md", "template/runbook-template.md"]
)
def test_one_way_choices_are_asked_for_early(path):
    headings = [h for h in (ROOT / path).read_text().splitlines() if h.startswith("## ")]
    assert "## Data loss and one-way choices" in headings[:5], headings


def test_pattern_template_has_the_headings_others_rely_on():
    """Data loss comes before design; the inheritance check and links need the rest."""
    text = (ROOT / "template/pattern-template.md").read_text()
    headings = [h for h in text.splitlines() if h.startswith("## ")]
    assert headings == [
        "## Use this pattern?",
        "## Logical diagram",
        "## Assumptions, dependencies and constraints",
        "## Build it",
        "## Requirement inheritance",
        "## Run it",
        "## Gaps and limits",
        "## Sources",
    ]
    assert text.index("### Decide before you create it") < text.index("## Logical diagram")
