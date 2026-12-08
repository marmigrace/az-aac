"""Validate front matter on architecture documents."""

from repo_docs import ROOT, finish, front_matter, schema_errors

# (glob, document type). READMEs and templates are not documents of these types.
TYPES = [
    ("architecture/reference-architectures/**/*.md", "reference-architecture"),
    ("architecture/patterns/**/*.md", "pattern"),
    ("architecture/service-guides/**/*.md", "service-guide"),
    ("architecture/tech-select-guide/*.md", "selection-guide"),
    ("architecture/guardrails/GR-*.md", "guardrail"),
    ("architecture/runbooks/*.md", "runbook"),
    ("architecture/workload-designs/*.md", "workload-design"),
    ("architecture/recommendations/*.md", "recommendations"),
]


def documents():
    for pattern, kind in TYPES:
        for path in sorted(ROOT.glob(pattern)):
            if path.name != "README.md" and not path.stem.endswith("-template"):
                yield path, kind


def main():
    errors = []
    for path, kind in documents():
        label = str(path.relative_to(ROOT))
        data = front_matter(path)
        if data is None:
            errors.append(f"{label}: no front matter")
            continue
        errors += schema_errors(data, "doc-frontmatter.schema.json", label)
        if data.get("type") != kind:
            errors.append(f"{label}: type must be {kind}")
    finish(errors, "documents")


if __name__ == "__main__":
    main()
