"""Keep COVERAGE.md in step with the repository. Use --write to regenerate."""

import re
import sys
from datetime import date

import coverage_charts
from repo_docs import ROOT, finish, front_matter, load_yaml, schema_errors

REGISTER = "architecture/resource-coverage.yaml"
SCHEMA = "resource-coverage.schema.json"
OUTPUT = "COVERAGE.md"
CHARTS_DIR = "assets/coverage"
SINGLE = ("architecture", "module", "composition", "standard", "runbook")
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


def supporting_modules(row):
    """A resource may have several components without an integrated service module."""
    if row.get("supporting_module"):
        return [row["supporting_module"]]
    return row.get("supporting_modules") or []


def paths(row):
    for key in SINGLE:
        if row.get(key):
            yield row[key]
    yield from supporting_modules(row)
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
            if path.startswith("infra/terraform/") and path in listed:
                found.append(f"{path}: listed more than once")
            listed.add(path)
            if not (root / path).exists():
                found.append(f"{row['name']}: missing {path}")
        if row.get("composition") and not (root / row["composition"] / "main.tf").is_file():
            found.append(f"{row['name']}: composition needs main.tf")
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
    support = supporting_modules(row)
    modules = [row["module"]] if row.get("module") else support
    policies = [
        entry for path in modules
        for entry in coverage["services"].get(path.split("modules/")[1], {}).values()
    ]
    examples = sum(
        (root / "infra/terraform/examples" / path.rstrip("/").split("/")[-1]).is_dir()
        for path in modules
    )
    code, roots = tick(modules), tick(examples)
    if support:
        code = "component" if len(support) == 1 else f"{len(support)} components"
        if examples:
            roots = "offline" if len(support) == 1 else f"{examples} offline"
    if row.get("composition"):
        code, roots = "composition", tick((root / row["composition"] / "main.tf").is_file())
    patterns = row.get("patterns") or []
    proof = row.get("azure_proof")
    return [
        row["name"],
        "–" if not row.get("architecture") else "○" if meta.get("outline") else "✓",
        str(len(patterns) or "–"),
        code,
        roots,
        "partial" if any(e["status"] in ("partial", "implemented") for e in policies) else "–",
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
    "need separate authorisation. The Tested in Azure column records a past test. "
    "Check what changed since that run before relying on it."
)


def gap_lines(register, cells):
    """Count missing layers by resource, including the deployable subset of the programme."""
    deployable = [(row, c) for row, c in zip(register["resources"], cells) if row.get("deployable")]
    programme = [(row, c) for row, c in deployable if row.get("programme")]
    lines = [
        "",
        "## Coverage gaps",
        "",
        "Only resources marked deployable are counted here. The programme is a subset. "
        "A resource can appear in several columns. A component counts as Terraform coverage "
        "and a partial check counts as a policy check. Some gaps reflect design choices.",
        "",
        "| Scope | Resources | No pattern | No module or component | No policy checks | No runbook | No Azure test record |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, group in (("All deployable resources", deployable), ("Deployable programme topics", programme)):
        missing = [sum(c[i] == "–" for _, c in group) for i in (2, 3, 5, 8, 10)]
        lines.append(f"| {label} | {len(group)} | " + " | ".join(map(str, missing)) + " |")

    by_domain = {}
    for row, c in deployable:
        if c[2] == "–":
            by_domain.setdefault(row["domain"], []).append(row["name"])
    if by_domain:
        lines += ["", "### Deployable resources without a pattern", "",
                  "| Domain | Count | Resources |", "| --- | ---: | --- |"]
        for domain, names in sorted(by_domain.items()):
            lines.append(f"| [{domain}](#{domain.lower()}) | {len(names)} | {', '.join(names)} |")

    for column, label in ((3, "module or component"), (8, "runbook")):
        names = [c[0] for _, c in deployable if c[2] != "–" and c[column] == "–"]
        if names:
            lines += ["", f"### Patterns without a registered {label}", "", ", ".join(names) + "."]
    return lines


def status(row, proof):
    if proof:
        return f"tested in Azure {proof['date']}"
    if row.get("module") or row.get("composition"):
        return "built, not tested in Azure"
    if supporting_modules(row):
        return "supporting component only, no service proof"
    if row.get("patterns"):
        return "pattern guidance, no dedicated module"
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


README = "README.md"
SUMMARY_START = "<!-- coverage-summary:start -->"
SUMMARY_END = "<!-- coverage-summary:end -->"
SUMMARY_HEADINGS = [
    "Resources mapped",
    "Reference architectures",
    "Patterns",
    "Terraform modules",
    "Resource standards",
    "Runbooks",
    "Tested in Azure",
]


def module_count(cells):
    """Count components individually. The charts count resources with any code."""
    return sum(int(c[3].split()[0]) if c[3].endswith(" components") else 1 for c in cells if c[3] not in ("–", "composition"))


def summary_values(cells):
    def count(column, mark=None):
        return sum(c[column] == mark if mark else c[column] != "–" for c in cells)

    return [
        str(len(cells)),
        str(count(1, "✓")),
        str(sum(int(c[2]) for c in cells if c[2] != "–")),
        str(module_count(cells)),
        str(count(6)),
        str(count(8)),
        str(count(10)),
    ]


def format_date(day):
    return f"{day.day} {day:%B %Y}"


def summary_block(cells, as_of):
    """The README counts table. as_of is a date, or the text already in the README."""
    when = as_of if isinstance(as_of, str) else format_date(as_of)
    values = summary_values(cells)
    widths = [len(h) for h in SUMMARY_HEADINGS]
    return "\n".join(
        [
            SUMMARY_START,
            "| " + " | ".join(SUMMARY_HEADINGS) + " |",
            "| " + " | ".join(":" + "-" * (w - 2) + ":" for w in widths) + " |",
            "| " + " | ".join(v.center(w) for v, w in zip(values, widths)) + " |",
            "",
            f"<sub>Counts as of {when}, generated from [Coverage](COVERAGE.md) by "
            "`python3 scripts/check_resource_coverage.py --write`. Present does not mean "
            "complete, reviewed or approved. Only the Tested in Azure column comes from a "
            "recorded Azure test run, and [Coverage](COVERAGE.md) says which of those runs "
            "included drift checks.</sub>",
            SUMMARY_END,
        ]
    )


def readme_problems(readme, cells, today=None):
    """Return (problems, new_text). new_text has the block rewritten with today's date."""
    start, end = readme.find(SUMMARY_START), readme.find(SUMMARY_END)
    if start < 0 or end < start:
        return [f"{README}: missing {SUMMARY_START} and {SUMMARY_END}"], readme
    end += len(SUMMARY_END)
    current = readme[start:end]
    match = re.search(r"Counts as of (\d{1,2} [A-Z][a-z]+ \d{4})", current)
    today = today or date.today()
    if not match:
        return [f"{README}: the counts table has no 'Counts as of <date>'"], (
            readme[:start] + summary_block(cells, today) + readme[end:]
        )
    problems = []
    if current != summary_block(cells, match.group(1)):
        problems.append(f"{README}: counts table is out of date")
    return problems, readme[:start] + summary_block(cells, today) + readme[end:]


SUMMARY_ALT = (
    "Bar chart of how many resources have each layer, and where the programme topics stand. "
    "The numbers are in the line above."
)
DOMAIN_ALT = "Grid of domains against layers, showing how many resources in each domain have each layer."


def picture(name, alt):
    """A picture element that shows the dark chart in dark mode."""
    return (
        f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{CHARTS_DIR}/{name}-dark.svg">\n'
        f'  <img src="{CHARTS_DIR}/{name}-light.svg" width="100%" alt="{alt}">\n</picture>'
    )


def guardrail_lines(coverage):
    services = coverage["services"]
    guards = sorted({key for service in services.values() for key in service})
    if not guards:
        return []
    lines = [
        "", "## Guardrail checks", "",
        "Each row counts Terraform modules. Partial means the policy tests part of the requirement. "
        "The last column includes unassessed cases and gaps. An implementation does not establish "
        "live enforcement. Review the [evidence rules](architecture/standards/all-resources/verification.md) "
        "and the separate [AI profile](architecture/standards/all-resources/ai-profile.md).",
        "", "| Guardrail | Partial | Implemented | No credited check |",
        "| --- | ---: | ---: | ---: |",
    ]
    for guard in guards:
        statuses = [entries.get(guard, {}).get("status") for entries in services.values()]
        partial = statuses.count("partial")
        implemented = statuses.count("implemented")
        lines.append(f"| {guard} | {partial} | {implemented} | {len(statuses) - partial - implemented} |")
    return lines


def direct_note(register, root):
    """Say how many tested rows rest on a direct Terraform run, not a test kit."""
    proofs = [r["azure_proof"]["evidence"] for r in register["resources"] if (r.get("azure_proof") or {}).get("evidence")]
    direct = [e for e in proofs if not (root / e.rsplit("/", 1)[0] / "service.sh").is_file()]
    if not direct:
        return []
    return [
        f"{len(direct)} of the {len(proofs)} tested rows rest on a direct Terraform apply, re-plan and "
        "destroy only. They had no drift-repair, as-built, delete-lock or policy checks. The other "
        f"{len(proofs) - len(direct)} rows have a test kit run. Each row's evidence file says which it is.",
        "",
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
        "`python3 scripts/check_resource_coverage.py --write`. Do not edit by hand.",
        "",
        "✓ present, ○ outline only, – none. Present does not mean complete, reviewed or "
        "approved. A `composition` is an existing deployment root and adds no module to the count. "
        "Each `component` counts as a module. Its `offline` example covers only that component. "
        "Charts count each resource once per layer, even if it has several modules. "
        "`partial` policy checks are listed in "
        "[guardrail coverage](architecture/standards/all-resources/coverage.yaml). Standard is the "
        "[resource standard](architecture/standards/README.md): what you must have and, where "
        "compared, what Microsoft also advises. Ownership and approval are the "
        "adopting organisation's, so they are not tracked here.",
        "",
        f"**{len(cells)} resources:** {count(1, '✓')} full, {count(1, '○')} outline and "
        f"{count(1, '–')} missing reference architectures, "
        f"{sum(int(c[2]) for c in cells if c[2] != '–')} patterns, {module_count(cells)} Terraform modules "
        + (f"and {sum(c[3] == 'composition' for c in cells)} composition(s) " if any(c[3] == "composition" for c in cells) else "")
        +
        f"across {count(3)} {'resource' if count(3) == 1 else 'resources'}, "
        f"{count(5)} with policy checks, {count(6)} resource standards, "
        f"{count(8)} runbooks, {count(10)} tested in Azure.",
        "",
        *direct_note(register, root),
        picture("summary", SUMMARY_ALT),
        "",
        picture("by-domain", DOMAIN_ALT),
        "",
        "Jump to: [Coverage gaps](#coverage-gaps) · [Guardrail checks](#guardrail-checks) · [Programme](#programme)"
        + "".join(f" · [{d}](#{d.lower()})" for d in dict.fromkeys(d for d, _ in rows)),
        *gap_lines(register, cells),
        *guardrail_lines(coverage),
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


def charts(register, coverage, root):
    """Return {path: svg} for the coverage charts, a light and a dark version of each."""
    rows = [(row["domain"], row_cells(row, coverage, root)) for row in register["resources"]]
    topics = [r for r in register["resources"] if r.get("programme")]
    statuses = [status(r, r.get("azure_proof")) for r in topics]
    out = {}
    for mode in coverage_charts.MODES:
        out[f"{CHARTS_DIR}/summary-{mode}.svg"] = coverage_charts.summary_svg([c for _, c in rows], statuses, mode)
        out[f"{CHARTS_DIR}/by-domain-{mode}.svg"] = coverage_charts.domain_svg(rows, mode)
    return out


def main():
    register = load_yaml(ROOT / REGISTER)
    coverage = load_yaml(ROOT / "architecture/standards/all-resources/coverage.yaml")
    found = schema_problems(register) + errors(register, ROOT)
    table = render(register, coverage, ROOT)
    output = ROOT / OUTPUT
    cells = [row_cells(row, coverage, ROOT) for row in register["resources"]]
    readme = ROOT / README
    text = readme.read_text(encoding="utf-8")
    readme_found, rewritten = readme_problems(text, cells)
    images = charts(register, coverage, ROOT)
    if "--write" in sys.argv:
        output.write_text(table, encoding="utf-8")
        for path, svg in images.items():
            (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / path).write_text(svg, encoding="utf-8")
        if rewritten != text:
            readme.write_text(rewritten, encoding="utf-8")
        elif readme_found:
            found += readme_found
    else:
        if not output.exists() or output.read_text(encoding="utf-8") != table:
            found.append(f"{OUTPUT}: table is out of date")
        for path, svg in images.items():
            if not (ROOT / path).exists() or (ROOT / path).read_text(encoding="utf-8") != svg:
                found.append(f"{path}: chart is out of date")
        found += readme_found
    finish(found, "resource coverage")


if __name__ == "__main__":
    main()
