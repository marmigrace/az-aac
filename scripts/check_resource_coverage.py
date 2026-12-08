"""Keep COVERAGE.md in step with the repository. Use --write to regenerate."""

import sys

from repo_docs import ROOT, finish, front_matter, load_yaml

REGISTER = "architecture/resource-coverage.yaml"
OUTPUT = "COVERAGE.md"
SINGLE = ("architecture", "module", "recommendations", "requirements", "runbook", "service_guide")
HEADINGS = (
    "Resource", "RA", "Patterns", "Terraform", "Deploy root", "Policy checks",
    "Recommendations", "Requirements", "ADRs", "Runbook", "Service guide",
    "Sources checked", "Tested in Azure",
)
GLOBS = (
    "architecture/reference-architectures/*/*.md",
    "architecture/patterns/*/*.md",
    "infra/terraform/modules/*/*",
    "architecture/recommendations/*.yaml",
    "architecture/runbooks/*.md",
    "architecture/service-guides/*/*.md",
    "architecture/requirements/*.yaml",
    "architecture/adrs/0*[1-9]-*.md",
)


def paths(row):
    for key in SINGLE:
        if row.get(key):
            yield row[key]
    yield from row.get("patterns") or []
    yield from row.get("adrs") or []


def errors(register, root):
    found, listed = [], set(register.get("supporting") or [])
    for row in register["resources"]:
        if row.get("architecture") in listed:
            found.append(f"{row['architecture']}: listed more than once")
        for path in paths(row):
            listed.add(path)
            if not (root / path).exists():
                found.append(f"{row['name']}: missing {path}")
    for pattern in GLOBS:
        for item in sorted(root.glob(pattern)):
            path = item.relative_to(root).as_posix()
            if item.name != "README.md" and path not in listed:
                found.append(f"{path}: not in the register")
    return found


def tick(value):
    return "✓" if value else "–"


def metadata(root, path):
    file = root / path
    return (front_matter(file) or {}) if file.is_file() else {}


def row_cells(row, coverage, root):
    meta = metadata(root, row["architecture"]) if row.get("architecture") else {}
    module = row.get("module")
    entries = coverage["services"].get(module.split("modules/")[1], {}) if module else {}
    example = module and (root / "infra/terraform/examples" / module.rstrip("/").split("/")[-1]).is_dir()
    patterns = row.get("patterns") or []
    verified = any(metadata(root, p).get("maturity") == "verified" for p in patterns)
    return [
        row["name"],
        "–" if not row.get("architecture") else "○" if meta.get("outline") else "✓",
        str(len(patterns) or "–"),
        tick(module),
        tick(example),
        "partial" if any(e["status"] != "none" for e in entries.values()) else "–",
        tick(row.get("recommendations")),
        tick(row.get("requirements")),
        str(len(row.get("adrs") or []) or "–"),
        tick(row.get("runbook")),
        tick(row.get("service_guide")),
        str(meta.get("sources_checked") or "–"),
        tick(verified),
    ]


def render(register, coverage, root):
    rows = [(row["domain"], row_cells(row, coverage, root)) for row in register["resources"]]
    cells = [c for _, c in rows]

    def count(column, mark=None):
        return sum(c[column] == mark if mark else c[column] != "–" for c in cells)

    lines = [
        "# Resource coverage",
        "",
        f"Generated from [{REGISTER}]({REGISTER}) by "
        "`python scripts/check_resource_coverage.py --write`. Do not edit by hand.",
        "",
        "✓ present, ○ outline only, – none. Present does not mean complete, reviewed or "
        "approved. `partial` policy checks are listed in "
        "[guardrail coverage](architecture/guardrails/coverage.yaml). Recommendations is the "
        "Microsoft service guide and Well-Architected mapping. Ownership and approval are the "
        "adopting organisation's, so they are not tracked here.",
        "",
        f"**{len(cells)} resources:** {count(1, '✓')} full, {count(1, '○')} outline and "
        f"{count(1, '–')} missing reference architectures, "
        f"{sum(int(c[2]) for c in cells if c[2] != '–')} patterns, {count(3)} Terraform modules, "
        f"{count(5)} with policy checks, {count(6)} recommendation tables, "
        f"{count(9)} runbooks, {count(12)} tested in Azure.",
    ]
    domain = None
    for name, c in sorted(rows, key=lambda r: list(dict.fromkeys(d for d, _ in rows)).index(r[0])):
        if name != domain:
            domain = name
            lines += [
                "",
                f"## {domain}",
                "",
                "| " + " | ".join(HEADINGS) + " |",
                "| --- |" + " :-: |" * (len(HEADINGS) - 1),
            ]
        lines.append("| " + " | ".join(c) + " |")
    return "\n".join(lines) + "\n"


def main():
    register = load_yaml(ROOT / REGISTER)
    coverage = load_yaml(ROOT / "architecture/guardrails/coverage.yaml")
    found = errors(register, ROOT)
    table = render(register, coverage, ROOT)
    output = ROOT / OUTPUT
    if "--write" in sys.argv:
        output.write_text(table, encoding="utf-8")
    elif not output.exists() or output.read_text(encoding="utf-8") != table:
        found.append(f"{OUTPUT}: table is out of date")
    finish(found, "resource coverage")


if __name__ == "__main__":
    main()
