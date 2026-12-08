"""Keep resource standards real and their pages in step. Use --write to regenerate."""

import sys

from repo_docs import ROOT, finish, load_yaml, schema_errors

FOLDER = "architecture/standards"
ANSWERS = {"in-code": "In code", "you-do-it": "You do it", "not-covered": "Not covered"}
PILLARS = {
    "reliability": "Reliability",
    "security": "Security",
    "cost-optimization": "Cost Optimization",
    "operational-excellence": "Operational Excellence",
    "performance-efficiency": "Performance Efficiency",
}
WAF = "https://learn.microsoft.com/en-us/azure/well-architected"
# The page of each design review checklist code, in code order, read 2026-12-08.
CHECKLISTS = {
    "RE": ("reliability", "simplify identify-flows failure-mode-analysis metrics redundancy "
           "scaling self-preservation reliability-test disaster-recovery monitoring"),
    "SE": ("security", "establish-baseline secure-development-lifecycle data-classification "
           "segmentation identity-access networking encryption harden-resources "
           "application-secrets monitor-threats test incident-response"),
    "CO": ("cost-optimization", "create-culture-financial-responsibility cost-model "
           "collect-review-cost-data set-spending-guardrails get-best-rates "
           "align-usage-to-billing-increments optimize-component-costs "
           "optimize-environment-costs optimize-flow-costs optimize-data-costs "
           "optimize-code-costs optimize-scaling-costs optimize-personnel-time consolidation"),
    "OE": ("operational-excellence", "devops-culture formalize-operations-tasks "
           "formalize-development-practices tools-processes infrastructure-as-code-design "
           "workload-supply-chain observability incident-response testing enable-automation "
           "safe-deployments"),
    "PE": ("performance-efficiency", "performance-targets capacity-planning select-services "
           "monitoring scale-partition performance-test optimize-code-infrastructure "
           "optimize-data-performance prioritize-critical-flows optimize-operational-tasks "
           "respond-live-performance-issues continuous-performance-optimize"),
}
CODES = {
    f"{prefix}:{number:02}": f"{WAF}/{pillar}/{page}"
    for prefix, (pillar, pages_) in CHECKLISTS.items()
    for number, page in enumerate(pages_.split(), 1)
}


def codes(row):
    return ", ".join(f"[{code}]({CODES.get(code, WAF)})" for code in row["waf"]) or "None fits"


def coverage(lines_):
    """How many lines map to each pillar, so a pillar with none is seen."""
    out = [
        "",
        "## Well-Architected coverage",
        "",
        "The codes come from the Azure Well-Architected Framework design review checklists.",
        "The mapping is repository judgement, not a Microsoft assessment, and a code on a line",
        "does not mean the advice is met.",
        "",
        "| Pillar | Lines |",
        "| --- | --- |",
    ]
    for prefix, (pillar, _) in CHECKLISTS.items():
        count = sum(any(c.startswith(prefix) for c in row.get("waf", [])) for row in lines_)
        out.append(f"| {PILLARS[pillar]} | {count or 'No line'} |")
    return out



def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def front(block):
    """Front matter, so the weekly source and review checks cover the page."""
    return [
        "---",
        "type: resource-standard",
        "maturity: guidance",
        f"sources_checked: {block['sources_checked']}",
        f"review_by: {block['review_by']}",
        "---",
        "",
    ]


def advice(block, known):
    """The page section for what Microsoft advises beyond the musts."""
    rows = block["recommendations"]
    counts = {a: sum(r["answer"] == a for r in rows) for a in ANSWERS}
    lines = [
        "",
        "## Also advised by Microsoft",
        "",
        f"Source: [Microsoft guidance]({block['source_url']}).",
        *(
            []
            if block.get("service_guide", True)
            else [
                "There is no Well-Architected service guide for this service, so these rows",
                "come from the pages above and below, not from a service guide.",
            ]
        ),
        *(f"Also used: <{url}>." for url in block.get("other_sources", [])),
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
        lines += ["", f"### {title}", ""]
        lines += ["| ID | Microsoft recommends | Our answer | Evidence and gaps |"]
        lines += ["| --- | --- | --- | --- |"]
        for row in chosen:
            links = files(row.get("evidence", []))
            detail = ". ".join(filter(None, [links, cell(row.get("note", ""))]))
            lines.append(
                f"| {row['id']} | {cell(row['summary'])} | {ANSWERS[row['answer']]} | {detail} |"
            )
    if known:
        used = {name for r in rows for name in r.get("requirements", [])}
        own = sorted(set(known) - used)
        lines += ["", "### Requirements not taken from this guide", ""]
        lines += [
            "These requirements meet no recommendation above. Each is our own choice or rests",
            "on another page; do not read it as a recommendation of this guide:",
            "",
            ", ".join(own) + "." if own else "None.",
        ]
    return lines


def link(path):
    """A link from architecture/standards/ to a repository path."""
    if path.startswith("architecture/"):
        target = "../" + path.removeprefix("architecture/")
    else:
        target = "../../" + path
    return f"[{path.rstrip('/').split('/')[-1].removesuffix('.md')}]({target})"


def files(paths):
    """Links to repository files, named in full, from architecture/standards/."""
    return ", ".join(f"[{path.rsplit('/', 1)[-1]}](../../{path})" for path in paths)


def also(rows):
    """The page section for requirements that are not one of the musts."""
    lines = [
        "",
        "## Also required",
        "",
        "These must be met too. They are this repository's own requirements, not Microsoft",
        "recommendations. A linked test or runbook does not show that a test passed or that a",
        "procedure has been exercised.",
        "",
        "| ID | Requirement | Test or runbook | Gap |",
        "| --- | --- | --- | --- |",
    ]
    if any("waf" in row for row in rows):
        lines[-2:] = [lines[-2] + " WAF |", lines[-1] + " --- |"]
    for row in rows:
        gap = cell(row.get("gap", ""))
        proof = files(row.get("proven_by", [])) or "None"
        end = f" {gap} |" if gap else " |"
        if "waf" in row:
            end += f" {codes(row)} |"
        lines.append(f"| {row['id']} | {cell(row['statement'])} | {proof} |{end}")
    return lines


def render(standard, known=()):
    name = standard["resource"]
    proven = any(must.get("proven_by") for must in standard["musts"])
    heads = ["ID", "You must", "Unless", "Set by", "Checked by", "Source"]
    if proven:
        heads.insert(5, "Test or runbook")
    every = [*standard["musts"], *standard.get("also_required", [])]
    mapped = any("waf" in row for row in every)
    if mapped:
        heads.append("WAF")
    lines = [
        *(front(standard["microsoft"]) if "microsoft" in standard else []),
        f"# {name} standard",
        "",
        "Generated from the YAML file beside this page by "
        "`python scripts/check_resource_standards.py --write`. Do not edit by hand.",
        "",
        f"If you provision {name}, it must meet every line below. To differ, record an "
        "exception your organisation approves. **Set by** says what applies the line for "
        "you. **Not checked** means nothing stops you getting it wrong.",
        "",
        "| " + " | ".join(heads) + " |",
        "|" + " --- |" * len(heads),
    ]
    for must in standard["musts"]:
        old = ", ".join(must.get("replaces", []))
        cells = [
            f"{must['id']} (was {old})" if old else must["id"],
            must["must"],
            must.get("unless") or "No exception",
            link(must["set_by"]) if must["set_by"] else "You set it",
            must["checked_by"] or "Not checked",
            f"[Microsoft]({must['source']})",
        ]
        if proven:
            cells.insert(5, files(must.get("proven_by", [])) or "None")
        if mapped:
            cells.append(codes(must) if "waf" in must else "")
        lines.append("| " + " | ".join(cells) + " |")
    if standard.get("also_required"):
        lines += also(standard["also_required"])
    if mapped:
        lines += coverage(every)
    if "microsoft" in standard:
        lines += advice(standard["microsoft"], known)
    return "\n".join(lines) + "\n"


def known_requirements(standard):
    """The requirement IDs a Microsoft block may cite."""
    known = {name for must in standard["musts"] for name in must.get("replaces", [])}
    return known | {row["id"] for row in standard.get("also_required", [])}


def row_errors(block, known, root):
    errors, seen = [], set()
    for row in block["recommendations"]:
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


def errors(standards, resources, root):
    names = {row["name"] for row in resources}
    found, seen = [], set()
    for standard in standards:
        if standard["resource"] not in names:
            found.append(f"{standard['resource']}: not in resource-coverage.yaml")
        for must in standard["musts"]:
            if must["id"] in seen:
                found.append(f"{must['id']}: id used more than once")
            seen.add(must["id"])
            if must["set_by"] and not (root / must["set_by"]).exists():
                found.append(f"{must['id']}: missing {must['set_by']}")
            guard = must["checked_by"]
            if guard and not list(root.glob(f"architecture/standards/all-resources/{guard}-*.md")):
                found.append(f"{must['id']}: no guardrail {guard}")
        for row in standard.get("also_required", []):
            if row["statement"].count("must") != 1:
                found.append(f"{row['id']}: joins outcomes; use one 'must' each")
        old = [name for must in standard["musts"] for name in must.get("replaces", [])]
        for identifier in [*old, *(row["id"] for row in standard.get("also_required", []))]:
            if identifier in seen:
                found.append(f"{identifier}: id used more than once")
            seen.add(identifier)
        for row in [*standard["musts"], *standard.get("also_required", [])]:
            found += [
                f"{row['id']}: no such Well-Architected code {code}"
                for code in row.get("waf", [])
                if code not in CODES
            ]
            found += [
                f"{row['id']}: proof not found: {path}"
                for path in row.get("proven_by", [])
                if not (root / path).is_file()
            ]
        block = standard.get("microsoft")
        if block:
            found += row_errors(block, known_requirements(standard), root)
    return found


def index(standards, resources):
    by_name = {s["resource"]: (slug, s) for slug, s in standards.items()}
    lines = [
        "# Resource standards",
        "",
        "Generated by `python scripts/check_resource_standards.py --write`. Do not edit by hand.",
        "",
        "A resource standard answers one question: **if you provision this resource, what "
        "must it have?** Find the resource below and meet every line, or record an approved "
        "exception. These are this repository's standards. Your organisation approves them.",
        "",
        "- A [reference architecture](../reference-architectures/README.md) explains how the "
        "platform works.",
        "- A [pattern](../pattern-catalogue.md) is one configuration of a service. It should "
        "meet the standard. Nothing checks that yet.",
        "- A [decision record](decisions/README.md) explains why, for a choice worth debating.",
        "",
        "Some pages also list what is **Also advised by Microsoft**, and this repository's "
        "answer to each item, including what it does not cover. The check cannot find a "
        "recommendation that was never copied, so compare the rows with the source page when "
        "the [weekly guidance check](../../scripts/check_guidance_changes.py) reports a change.",
        "",
        "To add or change a standard, copy the "
        "[template](../../template/resource-standard-template.yaml) or edit `<resource>.yaml` "
        "here, then run the command above.",
        "",
        "## For every resource",
        "",
        "Meet these whatever you provision. Policy code checks parts of them. See "
        "[what is and is not checked](all-resources/coverage.yaml).",
        "",
        "- [GR-001](all-resources/GR-001-network-isolation.md): keep it off the public internet.",
        "- [GR-002](all-resources/GR-002-encryption-and-tls.md): encrypt it and use secure TLS.",
        "- [GR-003](all-resources/GR-003-mandatory-finops-tags.md): tag it for cost and ownership.",
        "",
        "## Per resource",
        "",
        f"**{len(by_name)} of {len(resources)} resources have a standard.**",
        "",
        "| Resource | Standard |",
        "| --- | --- |",
    ]
    for row in resources:
        if row["name"] in by_name:
            slug, standard = by_name[row["name"]]
            count = len(standard["musts"])
            cell = f"[{count} must{'' if count == 1 else 's'}]({slug}.md)"
        else:
            cell = "Not written"
        lines.append(f"| {row['name']} | {cell} |")
    return "\n".join(lines) + "\n"


def pages(standards, resources):
    """Every generated page, by file name."""
    made = {
        f"{slug}.md": render(data, known_requirements(data))
        for slug, data in standards.items()
    }
    made["README.md"] = index(standards, resources)
    return made


def writes(name, argv):
    """--write alone writes every page; with slugs, only theirs, never the shared index."""
    if "--write" not in argv:
        return False
    slugs = [arg for arg in argv if not arg.startswith("--")]
    return not slugs or name.removesuffix(".md") in slugs and name != "README.md"


def main():
    resources = load_yaml(ROOT / "architecture/resource-coverage.yaml")["resources"]
    standards, found = {}, []
    for path in sorted((ROOT / FOLDER).glob("*.yaml")):
        data = load_yaml(path)
        problems = schema_errors(data, "resource-standard.schema.json", f"{FOLDER}/{path.name}")
        found += problems
        if not problems:
            standards[path.stem] = data
    found += errors(list(standards.values()), resources, ROOT)
    for name, page in pages(standards, resources).items():
        output = ROOT / FOLDER / name
        if writes(name, sys.argv[1:]):
            output.write_text(page, encoding="utf-8")
        elif "--write" in sys.argv:
            continue
        elif not output.exists() or output.read_text(encoding="utf-8") != page:
            found.append(f"{FOLDER}/{name}: page is out of date")
    finish(found, "resource standards")


if __name__ == "__main__":
    main()
