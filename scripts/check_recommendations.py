"""Validate the Microsoft recommendation registers and their generated tables.

`--write` regenerates each table from its register.
"""

import sys

from repo_docs import ROOT, finish, load_yaml, schema_errors

FOLDER = ROOT / "architecture" / "recommendations"
ANSWERS = {"in-code": "In code", "you-do-it": "You do it", "not-covered": "Not covered"}
PILLARS = {
    "reliability": "Reliability",
    "security": "Security",
    "cost-optimization": "Cost Optimization",
    "operational-excellence": "Operational Excellence",
    "performance-efficiency": "Performance Efficiency",
}


def row_errors(register, known, root):
    errors, seen = [], set()
    for row in register["recommendations"]:
        identifier, answer = row["id"], row["answer"]
        if identifier in seen:
            errors.append(f"{identifier}: repeated id")
            continue
        seen.add(identifier)
        evidence = row.get("evidence", [])
        if answer == "not-covered":
            if not row.get("note"):
                errors.append(f"{identifier}: not-covered needs a note")
        elif not evidence:
            errors.append(f"{identifier}: {answer} needs evidence")
        errors += [
            f"{identifier}: evidence not found: {path}"
            for path in evidence
            if not (root / path).is_file()
        ]
        errors += [
            f"{identifier}: unknown requirement {name}"
            for name in row.get("requirements", [])
            if name not in known
        ]
    return errors


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def render(register, known):
    rows = register["recommendations"]
    counts = {a: sum(r["answer"] == a for r in rows) for a in ANSWERS}
    lines = [
        "---",
        "type: recommendations",
        "maturity: guidance",
        f"sources_checked: {register['sources_checked']}",
        f"review_by: {register['review_by']}",
        "---",
        "",
        f"# {register['service']}: Microsoft recommendations and our answer",
        "",
        "Generated from the YAML file beside this page. Do not edit by hand.",
        "",
        f"Source: [Microsoft guidance for {register['service']}]({register['source_url']}).",
        *(
            []
            if register.get("service_guide", True)
            else [
                "There is no Well-Architected service guide for this service, so these rows",
                "come from the pages above and below, not from a service guide.",
            ]
        ),
        *(f"Also used: <{url}>." for url in register.get("other_sources", [])),
        "Summaries are in our words; read the source before relying on a row.",
        "",
        f"{len(rows)} recommendations: {counts['in-code']} in code, "
        f"{counts['you-do-it']} for you to do, {counts['not-covered']} not covered.",
        "",
        "**In code** means code or a check here does it, at least in part: read the note.",
        "**You do it** means we give guidance or a runbook step only.",
    ]
    for key, title in PILLARS.items():
        chosen = [r for r in rows if r["pillar"] == key]
        if not chosen:
            continue
        lines += ["", f"## {title}", ""]
        lines += ["| ID | Microsoft recommends | Our answer | Evidence and gaps |"]
        lines += ["| --- | --- | --- | --- |"]
        for row in chosen:
            links = ", ".join(
                f"[{path.rsplit('/', 1)[-1]}](../../{path})" for path in row.get("evidence", [])
            )
            detail = ". ".join(filter(None, [links, cell(row.get("note", ""))]))
            lines.append(
                f"| {row['id']} | {cell(row['summary'])} | {ANSWERS[row['answer']]} | {detail} |"
            )
    if "requirement_register" in register:
        used = {name for r in rows for name in r.get("requirements", [])}
        own = sorted(known - used)
        lines += ["", "## Requirements not taken from this guide", ""]
        lines += [
            f"These entries in [the requirement register](../../{register['requirement_register']})",
            "meet no recommendation above. Each is our own choice or rests on another page;",
            "do not read it as a recommendation of this guide:",
            "",
            ", ".join(own) + "." if own else "None.",
        ]
    return "\n".join(lines) + "\n"


def main():
    errors = []
    for path in sorted(FOLDER.glob("*.yaml")):
        label = str(path.relative_to(ROOT))
        register = load_yaml(path)
        found = schema_errors(register, "recommendations.schema.json", label)
        if found:
            errors += found
            continue
        known = set()
        if "requirement_register" in register:
            requirements = load_yaml(ROOT / register["requirement_register"])["requirements"]
            known = {r["id"] for r in requirements}
        errors += [f"{label}: {e}" for e in row_errors(register, known, ROOT)]
        table, text = path.with_suffix(".md"), render(register, known)
        if "--write" in sys.argv:
            table.write_text(text, encoding="utf-8")
        elif not table.is_file() or table.read_text(encoding="utf-8") != text:
            errors.append(f"{label}: table is out of date; run with --write")
    finish(errors, "recommendations")


if __name__ == "__main__":
    main()
