"""Keep resource standards real and their pages in step. Use --write to regenerate."""

import re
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
TOPICS = {
    "network": "Network",
    "identity": "Identity",
    "encryption": "Encryption",
    "resilience": "Resilience",
    "recovery": "Recovery",
    "monitoring": "Monitoring",
    "threat": "Threat protection",
    "lifecycle": "Lifecycle",
    "change": "Change",
    "cost": "Cost",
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


PUBLISHERS = {"nist.gov": "NIST", "apra.gov.au": "APRA", "cisecurity.org": "CIS"}


def default_cell(row):
    """The value to use, the input that carries it and who gives it."""
    chosen = row.get("default")
    if not chosen:
        return "None"
    value = chosen["value"]
    values = value if isinstance(value, list) else [value]
    shown = ", ".join(f"`{str(v).lower() if isinstance(v, bool) else v}`" for v in values)
    shown = shown or "Empty list"
    if chosen.get("unit"):
        shown += f" {chosen['unit']}"
    source, note = chosen["source"], cell(chosen.get("note", ""))
    if source == "our-choice":
        origin = f"Our choice: {note}"
    else:
        host = source.split("/")[2]
        label = next((v for k, v in PUBLISHERS.items() if host.endswith(k)), "Microsoft")
        origin = f"[{label}]({source})" + (f". {note}" if note else "")
    return f"{cell(shown)}<br>Input `{chosen['input']}`<br>{origin}"


def topic_table(rows, defaults=False):
    """One topic's requirements, as the version 2 page shows them."""
    heads = ["ID", "Level", "Requirement", "Rationale", "How to verify", "Exception", "Basis"]
    if defaults:
        heads.insert(5, "Default")
    out = ["| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads)]
    for row in rows:
        old = ", ".join(row.get("replaces", []))
        text = cell(row["statement"])
        if row.get("when"):
            text += f"<br>Applies when: {cell(row['when'])}"
        otherwise = "Approved exception only" if row["level"] == "must" else "Record why"
        basis = "Our choice" if row["basis"] == "our-choice" else "Microsoft recommends"
        if row.get("source"):
            basis = f"[{basis}]({row['source']})"
        cells = [
            f"{row['id']} (was {old})" if old else row["id"],
            row["level"].title(),
            text,
            cell(row["rationale"]),
            cell(row["verify"]),
            cell(row.get("exception", otherwise)),
            basis,
        ]
        if defaults:
            cells.insert(5, default_cell(row))
        out.append("| " + " | ".join(cells) + " |")
    return out


def render_two(standard, known):
    """The version 2 page: one table per topic, then what sets and proves each line."""
    name = standard["resource"]
    rows = standard["requirements"]
    lines = [
        *front(standard),
        f"# {name} standard",
        "",
        "Generated from the YAML file beside this page by "
        "`python scripts/check_resource_standards.py --write`. Do not edit by hand.",
        "",
        *(
            line
            for row in rows
            if "adoption_stop" in row
            for line in (f"**Stop · {row['id']}** {row['adoption_stop']}", "")
        ),
        *([f"**Scope** {standard['scope']}", ""] if standard.get("scope") else []),
        f"What to meet if you provision {name}.",
        "",
        "- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception "
        "your organisation approves. To deviate from a Should you record the reason.",
        "- The level is always this repository's judgement, not Microsoft's. There is no Could "
        "or Won't: optional advice stays in the Microsoft list.",
        "- **Basis** says whether Microsoft recommends the outcome or it is this repository's "
        "own choice. The link is the page it rests on.",
        "- `[your: ...]` is a value your organisation supplies.",
    ]
    defaults = any("default" in row for row in rows)
    aligned = any("aligns" in row for row in rows)
    if defaults:
        lines += [
            "- **Default** is the value to start from. You can override any of them. **Input** is the "
            "name a Terraform variable would use. No Terraform here reads these defaults yet. "
            "**None** means the line has no value to set, or your organisation supplies it.",
        ]
    if aligned:
        lines += [
            "- **Aligns with** lists control identifiers. The mapping is repository judgement, not "
            "an assessment or evidence of compliance. APRA prudential standards apply only to "
            "organisations APRA regulates.",
        ]
    for key, title in TOPICS.items():
        chosen = [row for row in rows if row["topic"] == key]
        reason = standard.get("not_applicable", {}).get(key)
        lines += ["", f"## {title}", ""]
        if chosen:
            lines += topic_table(chosen, defaults)
        if reason:
            lines += [f"Not applicable: {cell(reason)}"]
    lines += [
        "",
        "## Evidence and gaps",
        "",
        "**Not checked** means nothing stops you getting it wrong. A linked test or runbook does",
        "not show that a test passed or that a procedure has been exercised.",
        "",
        "| ID | Set by | Checked by | Test or runbook | Gap | WAF |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    if aligned:
        lines[-2:] = [lines[-2] + " Aligns with |", lines[-1] + " --- |"]
    for row in rows:
        gap = cell(row.get("gap", ""))
        cells = [
            row["id"],
            link(row["set_by"]) if row.get("set_by") else "You set it",
            row.get("checked_by", "Not checked"),
            files(row.get("proven_by", [])) or "None",
        ]
        end = f" {gap} |" if gap else " |"
        tail = f" {codes(row)} |"
        if aligned:
            tail += f" {', '.join(row.get('aligns', [])) or 'None mapped'} |"
        lines.append("| " + " | ".join(cells) + f" |{end}{tail}")
    lines += coverage(rows)
    if "microsoft" in standard:
        block = standard["microsoft"]
        cited = {name for r in block["recommendations"] for name in r.get("requirements", [])}
        # A line cited by an ID it replaces is cited, and old IDs are not lines of their own.
        old = {name for row in rows for name in row.get("replaces", [])}
        met = {row["id"] for row in rows if cited & set(row.get("replaces", []))}
        lines += advice(block, set(known) - old - met)
    return "\n".join(lines) + "\n"


def plan_checks(must):
    """Version 1 reserves checked_by for global guardrails. Identify paired local rules by ID."""
    if must["checked_by"]:
        return must["checked_by"]
    stem = must["id"].replace("-", "_")
    proofs = must.get("proven_by", [])
    for path in proofs:
        match = re.fullmatch(rf"infra/policy-as-code/checkov/([^/]+)/{stem}\.py", path)
        if match and f"infra/policy-as-code/opa/{match[1]}/{stem}.rego" in proofs:
            return "Checkov and OPA (plan)"
    return "Not checked"


def render(standard, known=()):
    if standard.get("version") == 2:
        return render_two(standard, known)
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
            must["must"] + ("<br>**Evidence limits** " + cell(must["gap"]) if must.get("gap") else ""),
            must.get("unless") or "No exception",
            link(must["set_by"]) if must["set_by"] else "You set it",
            plan_checks(must),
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
    two = standard.get("version") == 2
    musts = standard["requirements"] if two else standard["musts"]
    known = {name for must in musts for name in must.get("replaces", [])}
    own = musts if two else standard.get("also_required", [])
    return known | {row["id"] for row in own}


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


# The words a version 2 statement may start with. Add one when a statement needs it.
VERBS = frozenset(
    "accept add alert allow apply assign audit authenticate back block check choose collect "
    "configure create define delete deny deploy disable document enable encrypt give grant host "
    "inspect keep limit lock log map monitor move name patch pin place plan protect put record "
    "rehearse reject release remove renew require resolve restore restrict retain review rotate "
    "route run scale scan send separate serve set spread stop store tag test track turn update "
    "upgrade use".split()
)


def statement_errors(row):
    """One sentence, one outcome, starting with a verb, naming no author."""
    text, found = row["statement"], []
    if text.split()[0].lower() not in VERBS:
        found.append("start with a verb from VERBS")
    if not text.endswith(".") or ". " in text or ";" in text:
        found.append("write one sentence ending in a full stop")
    # "and <verb>" is a second outcome. A noun such as "log" trips it too: reword.
    second = re.search(rf"\band (?:then )?(?:{'|'.join(sorted(VERBS))})\b", text)
    if second:
        found.append(f"one outcome; split at '{second[0]}'")
    banned = re.findall(r"\b(our|repository|microsoft)\b", text, re.IGNORECASE)
    found += [f"do not write '{word}'" for word in banned]
    return [f"{row['id']}: {problem}" for problem in found]


def topic_errors(standard):
    """Every topic has a requirement or a reason it does not apply, never both."""
    name = standard["resource"]
    used = {row["topic"] for row in standard["requirements"]}
    reasons = standard.get("not_applicable", {})
    found = []
    for topic in TOPICS:
        if topic in used and topic in reasons:
            found.append(f"{name}: topic {topic} has requirements and a not_applicable reason")
        elif topic not in used and topic not in reasons:
            found.append(f"{name}: topic {topic} needs a requirement or a not_applicable reason")
    return found


def input_errors(rows):
    """One input name carries one default."""
    found, seen = [], set()
    for row in rows:
        name = row.get("default", {}).get("input")
        if name in seen:
            found.append(f"{row['id']}: input {name} used more than once")
        if name:
            seen.add(name)
    return found


def claim_errors(slug, standard, root):
    """A default taken from a page needs a quoted claim for that page."""
    cited = [
        (row["id"], row["default"]["source"])
        for row in standard.get("requirements", [])
        if "default" in row and row["default"]["source"] != "our-choice"
    ]
    facts = f"sources/claims/{slug}.yaml"
    claims = load_yaml(root / facts)["claims"] if cited and (root / facts).exists() else []
    claimed = {claim["url"].split("#")[0] for claim in claims}
    return [
        f"{identifier}: default source has no claim in {facts}"
        for identifier, url in cited
        if url.split("#")[0] not in claimed
    ]


def errors(standards, resources, root):
    names = {row["name"] for row in resources}
    found, seen = [], set()
    for standard in standards:
        if standard["resource"] not in names:
            found.append(f"{standard['resource']}: not in resource-coverage.yaml")
        two = standard.get("version") == 2
        musts = standard["requirements"] if two else standard["musts"]
        also_required = standard.get("also_required", [])
        if two:
            found += topic_errors(standard)
            found += [error for row in musts for error in statement_errors(row)]
            found += input_errors(musts)
        for must in musts:
            if must["id"] in seen:
                found.append(f"{must['id']}: id used more than once")
            seen.add(must["id"])
            if must.get("set_by") and not (root / must["set_by"]).exists():
                found.append(f"{must['id']}: missing {must['set_by']}")
            guard = must.get("checked_by")
            if guard and not list(root.glob(f"architecture/standards/all-resources/{guard}-*.md")):
                found.append(f"{must['id']}: no guardrail {guard}")
        for row in also_required:
            if row["statement"].count("must") != 1:
                found.append(f"{row['id']}: joins outcomes; use one 'must' each")
        old = [name for must in musts for name in must.get("replaces", [])]
        for identifier in [*old, *(row["id"] for row in also_required)]:
            if identifier in seen:
                found.append(f"{identifier}: id used more than once")
            seen.add(identifier)
        for row in [*musts, *also_required]:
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
        *(
            [
                "Some pages mark each line **Must** or **Should**. There, a **Should** line needs "
                "only a recorded reason.",
                "",
            ]
            if any(s.get("version") == 2 for s in standards.values())
            else []
        ),
        "- A [reference architecture](../reference-architectures/README.md) explains how the "
        "platform works.",
        "- A [pattern](../pattern-catalogue.md) is one configuration of a service. It should "
        "record how it handles each requirement. The checker verifies the list, not the outcome.",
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
        "Assess all twelve guardrails for each workload. Check the [coverage register](all-resources/coverage.yaml) "
        "for the scope of each policy and apply the [evidence rules](all-resources/verification.md) before release.",
        "",
        *[f"- [{path.stem[:6]}](all-resources/{path.name}) {path.stem[7:].replace('-', ' ')}"
          for path in sorted((ROOT / FOLDER / "all-resources").glob("GR-*.md"))],
        "",
        "For AI workloads also apply the [nine AI guardrails](all-resources/ai-profile.md).",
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
            if standard.get("version") == 2:
                levels = [line["level"] for line in standard["requirements"]]
                counts = [(levels.count(level), level) for level in ("must", "should")]
            else:
                counts = [(len(standard["musts"]) + len(standard.get("also_required", [])), "must")]
            text = ", ".join(f"{n} {word}{'' if n == 1 else 's'}" for n, word in counts if n)
            cell = f"[{text}]({slug}.md)"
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
            found += claim_errors(path.stem, data, ROOT)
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
