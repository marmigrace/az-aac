"""Keep the pattern catalogue in step with the repository. Use --write to regenerate."""

import sys

from repo_docs import ROOT, finish, front_matter, load_yaml, schema_errors

REGISTER = "architecture/pattern-catalogue.yaml"
OUTPUT = "architecture/pattern-catalogue.md"


def link(path):
    """A link from architecture/ to a repository path."""
    return path.removeprefix("architecture/") if path.startswith("architecture/") else f"../{path}"


def render(catalogue):
    lines = [
        "# Technology pattern catalogue",
        "",
        "Generated from [pattern-catalogue.yaml](pattern-catalogue.yaml) by "
        "`python scripts/check_pattern_catalogue.py --write`. Do not edit by hand.",
        "",
        "**No entry is verified end to end in Azure.** `Terraform: Yes` means code exists, "
        "not that it is ready for production. Costs are not estimated. Every Terraform root "
        "needs a subscription, a name, a location, the required tags and an existing "
        "resource group.",
        "",
        "| I need | Name | Pattern doc | Terraform | Maturity |",
        "| --- | --- | --- | --- | --- |",
    ]
    for e in catalogue["patterns"]:
        root = e["terraform_root"]
        terraform = f"[Yes]({link(root)}/README.md)" if root else "No"
        lines.append(
            f"| {e['need']} | [`{e['name']}`](#{e['name']}) "
            f"| [Yes]({link(e['pattern_doc'])}) | {terraform} | {e['maturity']} |"
        )
    for e in catalogue["patterns"]:
        lines += [
            "",
            f"### {e['name']}",
            "",
            f"- **Architectural context:** {e['context']}",
            f"- **Problem it solves:** {e['problem']}",
            f"- **When to apply:** {e['apply_when']}",
            f"- **When not to apply:** {e['do_not_apply_when']}",
            f"- **You supply:** {', '.join(e['you_supply']) or 'Nothing more'}",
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
        for key in ("pattern_doc", "terraform_root"):
            if entry[key] and not (root / entry[key]).exists():
                found.append(f"{entry['name']}: missing {entry[key]}")
        for need in entry["needs"]:
            if need not in names:
                found.append(f"{entry['name']}: needs unknown entry {need}")
        doc = entry["pattern_doc"]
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
    return found


def main():
    catalogue = load_yaml(ROOT / REGISTER)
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
