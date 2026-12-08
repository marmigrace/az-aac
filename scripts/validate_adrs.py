"""Validate ADR front matter and numbering."""

from repo_docs import ROOT, finish, front_matter, schema_errors


def main():
    errors, numbers = [], set()
    for path in sorted((ROOT / "architecture/standards/decisions").glob("[0-9]*.md")):
        label = str(path.relative_to(ROOT))
        number = path.name[:4]
        if number in numbers:
            errors.append(f"{label}: duplicate ADR number {number}")
        numbers.add(number)
        if number != "0000":
            errors += schema_errors(front_matter(path), "adr-frontmatter.schema.json", label)
    finish(errors, "ADRs")


if __name__ == "__main__":
    main()
