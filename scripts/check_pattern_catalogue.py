"""Keep the pattern catalogue in step with the repository. Use --write to regenerate."""

import json
import sys

from repo_docs import ROOT, finish, front_matter, load_yaml, schema_errors

REGISTER = "architecture/pattern-catalogue.yaml"
OUTPUT = "architecture/pattern-catalogue.md"


def link(path):
    """A link from architecture/ to a repository path."""
    return path.removeprefix("architecture/") if path.startswith("architecture/") else f"../{path}"


def supplies(entry):
    if entry["you_supply"]:
        return ", ".join(entry["you_supply"])
    return "Nothing more" if entry["terraform_root"] else "Not defined yet"


def decisions(entry, resources):
    """ADRs of every resource that shares this entry's design or pattern."""
    mine = {entry.get("reference_architecture"), entry["pattern_doc"]} - {None}
    return sorted(
        {
            adr
            for row in resources
            if mine & {row.get("architecture"), *(row.get("patterns") or [])}
            for adr in row.get("adrs") or []
        }
    )


def terraform_cell(entry):
    if entry["terraform_root"]:
        return f"[Yes]({link(entry['terraform_root'])}/README.md)"
    examples = entry.get("component_roots", [])
    if examples:
        return ", ".join(f"[{path.split('/')[-1]}]({link(path)}/README.md)" for path in examples)
    return "No"


def render(catalogue):
    lines = [
        "# Technology pattern catalogue",
        "",
        "Generated from [pattern-catalogue.yaml](pattern-catalogue.yaml) by "
        "`python scripts/check_pattern_catalogue.py --write`. Do not edit by hand.",
        "",
        "**No entry is verified end to end in Azure.** `Terraform: Yes` means code exists, "
        "not that it is ready for production. Costs are not estimated. Check each root for its inputs and scope. "
        "Named component examples run separately. They do not build the full path.",
        "",
        "`planned` means the menu has the item, but its pattern is not written.",
    ]
    patterns = catalogue["patterns"]
    lines += [
        "",
        f"**{len(patterns)} entries:** {sum(bool(e['pattern_doc']) for e in patterns)} with a "
        f"pattern doc, {sum(bool(e['terraform_root']) for e in patterns)} with a Terraform root, "
        f"{sum(bool(e.get('component_roots')) for e in patterns)} with component examples only, "
        f"{sum(e['maturity'] == 'planned' for e in patterns)} planned.",
    ]
    domain = None
    for e in sorted(patterns, key=lambda e: e["name"].split("-")[0]):
        if e["name"].split("-")[0] != domain:
            domain = e["name"].split("-")[0]
            lines += [
                "",
                f"## {'AI' if domain == 'ai' else domain.capitalize()}",
                "",
                "| I need | Name | Reference architecture | Pattern doc | Terraform | Maturity |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        ra, doc = e.get("reference_architecture"), e["pattern_doc"]
        cells = [
            e["need"],
            f"[`{e['name']}`](#{e['name']})",
            f"[Yes]({link(ra)})" if ra else "No",
            f"[Yes]({link(doc)})" if doc else "No",
            terraform_cell(e),
            e["maturity"],
        ]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## Entries"]
    for e in sorted(patterns, key=lambda e: e["name"].split("-")[0]):
        lines += [
            "",
            f"### {e['name']}",
            "",
            f"- **Architectural context:** {e['context']}",
            f"- **Problem it solves:** {e['problem']}",
            f"- **When to apply:** {e['apply_when']}",
            f"- **When not to apply:** {e['do_not_apply_when']}",
            f"- **You supply:** {supplies(e)}",
            f"- **Notes:** {e['notes']}",
            f"- **Source:** {', '.join(f'<{url}>' for url in e['sources'])}",
        ]
    return "\n".join(lines) + "\n"


def errors(catalogue, root):
    found, seen = [], set()
    names = {entry["name"] for entry in catalogue["patterns"]}
    for entry in catalogue["patterns"]:
        if entry["name"] in seen:
            found.append(f"{entry['name']}: listed more than once")
        seen.add(entry["name"])
        for key in ("pattern_doc", "reference_architecture", "terraform_root"):
            if entry.get(key) and not (root / entry[key]).exists():
                found.append(f"{entry['name']}: missing {entry[key]}")
        if entry.get("component_roots") and entry.get("terraform_root"):
            found.append(f"{entry['name']}: choose a Terraform root or separate component examples")
        for example in entry.get("component_roots", []):
            for file in ("main.tf", "README.md"):
                if not (root / example / file).is_file():
                    found.append(f"{entry['name']}: missing {example}/{file}")
        for need in entry["needs"]:
            if need not in names:
                found.append(f"{entry['name']}: needs unknown entry {need}")
        doc = entry["pattern_doc"]
        if not doc:
            if entry["maturity"] != "planned":
                found.append(
                    f"{entry['name']}: maturity is {entry['maturity']}, "
                    "but there is no pattern document"
                )
            continue
        actual = (front_matter(root / doc) or {}).get("maturity")
        if actual != entry["maturity"]:
            found.append(
                f"{entry['name']}: maturity is {entry['maturity']}, but the pattern says {actual}"
            )
    listed = {entry["pattern_doc"] for entry in catalogue["patterns"]}
    for item in sorted(root.glob("architecture/patterns/*/*.md")):
        path = item.relative_to(root).as_posix()
        if item.name != "README.md" and path not in listed:
            found.append(f"{path}: not in the catalogue")
    return found + uncovered(catalogue, root)


def uncovered(catalogue, root):
    """Resources with no entry: neither their design nor their pattern is listed."""
    register = root / "architecture/resource-coverage.yaml"
    if not register.exists():
        return []
    listed = set()
    for entry in catalogue["patterns"]:
        listed |= {entry.get("reference_architecture"), entry["pattern_doc"]}
    listed.discard(None)
    return [
        f"{row['name']}: not in the catalogue"
        for row in load_yaml(register)["resources"]
        if not listed & {row.get("architecture"), *(row.get("patterns") or [])}
    ]


def next_batch(catalogue, size=4):
    """Documents to write next, in catalogue order; the workflow takes at most four."""
    planned = [e["name"] for e in catalogue["patterns"] if e["maturity"] == "planned"]
    return [
        "architecture/patterns/{}/{}.md".format(*name.split("-", 1)) for name in planned[:size]
    ]


def main():
    catalogue = load_yaml(ROOT / REGISTER)
    if "--next" in sys.argv:
        print(json.dumps({"documents": next_batch(catalogue)}))
        return
    found = schema_errors(catalogue, "pattern-catalogue.schema.json", REGISTER)
    if not found:
        found = errors(catalogue, ROOT)
        page, output = render(catalogue), ROOT / OUTPUT
        if "--write" in sys.argv:
            output.write_text(page, encoding="utf-8")
        elif not output.exists() or output.read_text(encoding="utf-8") != page:
            found.append(f"{OUTPUT}: page is out of date")
    finish(found, "pattern catalogue")


if __name__ == "__main__":
    main()
