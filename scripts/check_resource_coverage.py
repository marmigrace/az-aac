"""Keep COVERAGE.md in step with the repository. Use --write to regenerate."""

import sys

from repo_docs import ROOT, finish, front_matter, load_yaml, schema_errors

REGISTER = "architecture/resource-coverage.yaml"
SCHEMA = "resource-coverage.schema.json"
OUTPUT = "COVERAGE.md"
SINGLE = ("architecture", "module", "standard", "runbook")
HEADINGS = (
    "Resource", "RA", "Patterns", "Terraform", "Deploy root", "Policy checks",
    "Standard", "ADRs", "Runbook",
    "Sources checked", "Tested in Azure",
)
GLOBS = (
    "architecture/reference-architectures/*/*.md",
    "architecture/patterns/*/*.md",
    "infra/terraform/modules/*/*",
    "architecture/standards/*.yaml",
    "architecture/runbooks/*.md",
    "architecture/standards/decisions/0*[1-9]-*.md",
)


def paths(row):
    for key in SINGLE:
        if row.get(key):
            yield row[key]
    yield from row.get("patterns") or []
    yield from row.get("adrs") or []


def schema_problems(register):
    return schema_errors(register, SCHEMA, REGISTER)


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
    proof = row.get("azure_proof")
    return [
        row["name"],
        "–" if not row.get("architecture") else "○" if meta.get("outline") else "✓",
        str(len(patterns) or "–"),
        tick(module),
        tick(example),
        "partial" if any(e["status"] != "none" for e in entries.values()) else "–",
        tick(row.get("standard")),
        str(len(row.get("adrs") or []) or "–"),
        tick(row.get("runbook")),
        str(meta.get("sources_checked") or "–"),
        proof["date"] if proof else "–",
    ]


PROGRAMME_INTRO = (
    "The programme is the set of platform and technology topics agreed for delivery on "
    "2026-12-08. They describe reusable platform capabilities, not complete workload "
    "solutions. Deliver them incrementally, starting with the ACR pilot. Priority is the "
    "delivery order the repository owner set where one exists, and a dash where none is set. "
    "A topic stays open until its architecture and applicable implementation, control, "
    "operational and validation evidence have been reviewed. Azure testing and deployment "
    "need separate authorisation. Diagrams remain placeholders for a later pass. Documents "
    "are not evidence of completed implementation or approval: only the Tested in Azure "
    "column, read from a recorded Azure test run, is evidence of a deployment."
)


def status(row, proof):
    if proof:
        return f"tested in Azure {proof['date']}"
    if row.get("module"):
        return "built, not tested in Azure"
    if row.get("architecture"):
        return "reference architecture only"
    return "no reference architecture"


def programme_lines(register):
    topics = [r for r in register["resources"] if r.get("programme")]
    topics.sort(key=lambda r: (r.get("priority") is None, r.get("priority") or 0))
    lines = [
        "",
        "## Programme",
        "",
        PROGRAMME_INTRO,
        "",
        f"**{len(topics)} topics.**",
        "",
        "| Priority | Topic | Domain | Deployable | Status |",
        "| --- | --- | --- | :-: | --- |",
    ]
    for r in topics:
        lines.append(
            f"| {r.get('priority') or '–'} | {r['name']} | {r['domain']} | "
            f"{'yes' if r.get('deployable') else 'no'} | {status(r, r.get('azure_proof'))} |"
        )
    return lines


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
        "[guardrail coverage](architecture/standards/all-resources/coverage.yaml). Standard is the "
        "[resource standard](architecture/standards/README.md): what you must have and, where "
        "compared, what Microsoft also advises. Ownership and approval are the "
        "adopting organisation's, so they are not tracked here.",
        "",
        f"**{len(cells)} resources:** {count(1, '✓')} full, {count(1, '○')} outline and "
        f"{count(1, '–')} missing reference architectures, "
        f"{sum(int(c[2]) for c in cells if c[2] != '–')} patterns, {count(3)} Terraform modules, "
        f"{count(5)} with policy checks, {count(6)} resource standards, "
        f"{count(8)} runbooks, {count(10)} tested in Azure.",
        *programme_lines(register),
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
    coverage = load_yaml(ROOT / "architecture/standards/all-resources/coverage.yaml")
    found = schema_problems(register) + errors(register, ROOT)
    table = render(register, coverage, ROOT)
    output = ROOT / OUTPUT
    if "--write" in sys.argv:
        output.write_text(table, encoding="utf-8")
    elif not output.exists() or output.read_text(encoding="utf-8") != table:
        found.append(f"{OUTPUT}: table is out of date")
    finish(found, "resource coverage")


if __name__ == "__main__":
    main()
