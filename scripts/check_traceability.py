"""Check the link from each requirement to the Terraform test that proves it.

A requirement whose `set_by` is a module needs a test run in that module named
after it: run "EH_STD_004_sas_off". Code may cite only requirement IDs that exist.
A requirement ID never disappears from a standard unless a new one `replaces` it.
When a requirement the module sets is reworded, the module fails until someone
other than its author reviews it again: --accept <module path>.
A traced run must assert the planned resource (module., output. or a resource), not only
var. and local. values, unless it is an input rule (expect_failures).
A requirement the module does not set must be cited in the runbook or in the pattern's
Build it or Run it steps. A runbook is reviewed again when a requirement it cites changes.
A policy control named after a requirement (opa/<service>/EH_STD_009.rego) must name one
that exists and have a test beside it. Policy files may cite only IDs that exist.
It cannot tell that a test asserts the right thing, or that a procedure works.
"""

import json
import re
import subprocess
import sys

import yaml

from check_pattern_standards import IDENTIFIER, REVIEWED, requirements, wording
from repo_docs import ROOT, finish, load_yaml

BASE = ("origin/main", "main")
RUN = re.compile(r'^\s*run\s+"([A-Z0-9]+_(?:STD|REQ)_\d+)_', re.M)
CITED = re.compile(r"(?<![A-Za-z0-9])[A-Z0-9]+[-_](?:STD|REQ)[-_]\d{3}(?![0-9])")
# Modules not yet traced. Remove each one when its tests and delivery steps are
# complete. Never add one.
PENDING = {
    "infra/terraform/modules/containers/container-registry",
    "infra/terraform/modules/containers/kubernetes-service",
    "infra/terraform/modules/data/postgresql-flexible-server",
    "infra/terraform/modules/networking/virtual-network",
    "infra/terraform/modules/security/key-vault",
}


def runs_name(name):
    return name.replace("-", "_")


def sets(standard, module):
    return [row["id"] for row in requirements(standard) if row.get("set_by") == module]


def untested(standard, module, tests, elsewhere=None):
    """elsewhere: {id: text of the Python files in its proven_by}, for a setting
    the module cannot expose to its own tests."""
    elsewhere = elsewhere or {}
    named = set(RUN.findall(tests))
    proving = {
        match[1]
        for name, body in blocks(tests).items()
        if "expect_failures" not in body and (match := RUN.match(f'run "{name}"'))
    }
    found = []
    for name in sets(standard, module):
        if re.search(rf"^def test_{runs_name(name).lower()}_", elsewhere.get(name, ""), re.M):
            continue
        if runs_name(name) not in named:
            found.append(f"{name}: set by this module, but no test run is named {runs_name(name)}_...")
        elif runs_name(name) not in proving:
            found.append(
                f"{name}: every run named {runs_name(name)}_... expects a failure, "
                "so none shows the module sets it"
            )
    return found


def python_proofs(standard):
    return {
        row["id"]: "\n".join(text(p) for p in row.get("proven_by", [])
                       if p.endswith(".py") and (ROOT / p).exists())
        for row in requirements(standard)
    }


def blocks(text):
    """{run name: body} for each run block, skipping braces inside strings."""
    found = {}
    for match in re.finditer(r'^\s*run\s+"([^"]+)"\s*\{', text, re.M):
        depth, quoted, i = 1, False, match.end()
        while i < len(text) and depth:
            char = text[i]
            if quoted:
                quoted = not (char == '"' and text[i - 1] != "\\")
            elif char == '"':
                quoted = True
            elif char in "{}":
                depth += 1 if char == "{" else -1
            i += 1
        found[match[1]] = text[match.end():i]
    return found


REAL = re.compile(r"\b(?:module|output|run|azurerm_\w+|azapi_\w+)\.")


def input_only(text):
    found = []
    for name, body in blocks(text).items():
        traced = re.match(r"([A-Z0-9]+_(?:STD|REQ)_\d+)_", name)
        if not traced or "expect_failures" in body:
            continue
        conditions = re.findall(r"condition\s*=\s*(.+)", body)
        if not any(REAL.search(c) for c in conditions):
            found.append(
                f"{traced[1].replace('_', '-')}: test {name} checks only var. and local. values, "
                "not the planned resource"
            )
    return found


def unknown(text, known):
    return sorted({m.replace("_", "-") for m in CITED.findall(text)} - set(known))


def all_ids(standard):
    return [name for row in requirements(standard) for name in [row["id"], *row.get("replaces", [])]]


def removed(old, new):
    kept = set(all_ids(new)) if new else set()
    return [row["id"] for row in requirements(old) if row["id"] not in kept]


def reviewed_wording(standard, module):
    mine = set(sets(standard, module))
    return {name: mark for name, mark in wording(standard).items() if name in mine}


def module_stale(standard, module, reviewed):
    now = reviewed_wording(standard, module)
    if not reviewed:
        return ["not yet reviewed against the standard's wording"]
    return [
        f"{name}: new or reworded since this module was reviewed"
        for name, mark in now.items()
        if reviewed.get(name) != mark
    ]


CONTROL = re.compile(r"^([A-Z0-9]+_(?:STD|REQ)_\d{3})\.rego$")


def control_problems(files, known):
    """files: {path: text} under infra/policy-as-code."""
    found = []
    for path in sorted(files):
        name = path.rsplit("/", 1)[-1]
        control = CONTROL.match(name)
        if control:
            if path[: -len(name)] + f"{control[1]}_test.rego" not in files:
                found.append(f"{path}: no {control[1]}_test.rego beside it")
            if control[1].replace("_", "-") not in known:
                found.append(f"{path}: {control[1].replace('_', '-')} is in no standard")
        found += [f"{path}: cites {n}, which is in no standard" for n in unknown(files[path], known)]
    return found


def policy_files():
    base = ROOT / "infra/policy-as-code"
    return {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
        for pattern in ("**/*.rego", "**/*.py", "**/*.json")
        for p in base.glob(pattern)
        if "fixtures" not in p.parts
    }


def section(text, *headings):
    """The text under the named second-level headings."""
    parts = re.split(r"^## ", text, flags=re.M)
    return "\n".join(p for p in parts if p.split("\n", 1)[0].strip() in headings)


def undelivered(standard, module, pattern, runbook):
    where = section(pattern, "Build it", "Run it") + "\n" + runbook
    cited = set(unknown(where, ()))
    return [
        f"{row['id']}: the module does not set it, and neither the runbook nor the pattern's "
        "Build it or Run it steps cite it"
        for row in requirements(standard)
        if row.get("set_by") != module and row["id"] not in cited
    ]


def cited_wording(standard, runbook):
    cited = set(unknown(runbook, ()))
    return {name: mark for name, mark in wording(standard).items() if name in cited}


def runbook_stale(standard, runbook, reviewed):
    if not reviewed:
        return ["not yet reviewed against the standard's wording"]
    return [
        f"{name}: new or reworded since this runbook was reviewed"
        for name, mark in cited_wording(standard, runbook).items()
        if reviewed.get(name) != mark
    ]


def rows():
    """Coverage rows with a module and a standard, with the standard loaded."""
    for row in load_yaml(ROOT / "architecture/resource-coverage.yaml")["resources"]:
        if row.get("module") and row.get("standard"):
            yield {**row, "module": row["module"].rstrip("/"), "loaded": load_yaml(ROOT / row["standard"])}


def modules():
    """(module path, its standard) from the coverage register."""
    for row in rows():
        yield row["module"], row["loaded"]


def text(path):
    return (ROOT / path).read_text(encoding="utf-8") if path else ""


def read(module, pattern):
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / module).glob(pattern)))


def base_standards():
    """{path: standard} on the base branch, or None if git cannot tell."""
    for ref in BASE:
        listing = subprocess.run(
            ["git", "ls-tree", "--name-only", ref, "architecture/standards/"],
            cwd=ROOT, capture_output=True, text=True,
        )
        if listing.returncode == 0:
            found = {}
            for path in listing.stdout.split():
                if path.endswith(".yaml"):
                    text = subprocess.run(
                        ["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True
                    ).stdout
                    found[path] = yaml.safe_load(text)
            return found
    return None


def main():
    reviewed = json.loads(REVIEWED.read_text(encoding="utf-8")) if REVIEWED.exists() else {}
    known = {
        name
        for path in (ROOT / "architecture/standards").glob("*.yaml")
        for name in all_ids(load_yaml(path))
    }
    found, waiting, results = [], [], {}
    if sys.argv[1:2] == ["--accept"]:
        targets = dict(modules())
        runbooks = {row["runbook"]: row["loaded"] for row in rows() if row.get("runbook")}
        for target in sys.argv[2:]:
            target = target.rstrip("/")
            if target in runbooks:
                reviewed[target] = cited_wording(runbooks[target], text(target))
                continue
            if target not in targets:
                sys.exit(f"{target}: no standard covers it in resource-coverage.yaml")
            tests = read(target, "tests/*.tftest.hcl")
            issues = untested(targets[target], target, tests, python_proofs(targets[target])) + input_only(tests)
            if issues:
                sys.exit("\n".join(f"{target}: {i}" for i in issues))
            reviewed[target] = reviewed_wording(targets[target], target)
        REVIEWED.write_text(json.dumps(reviewed, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for row in rows():
        module, standard, runbook = row["module"], row["loaded"], row.get("runbook")
        tests = read(module, "tests/*.tftest.hcl")
        issues = untested(standard, module, tests, python_proofs(standard)) + input_only(tests)
        issues += [f"{n}: cited but in no standard" for n in unknown(tests + read(module, "*.tf"), known)]
        pattern = "\n".join(text(p) for p in row.get("patterns") or [])
        if module in PENDING:
            # Finished means tests and delivery steps, or the module could neither stay nor leave.
            issues += undelivered(standard, module, pattern, text(runbook))
            if issues:
                waiting.append(f"NOT CHECKED {module}: {len(issues)} problem(s), pending")
            else:
                found.append(f"{module}: now complete; remove it from PENDING")
            continue
        issues += module_stale(standard, module, reviewed.get(module))
        issues += undelivered(standard, module, pattern, text(runbook))
        found += [f"{module}: {issue}" for issue in issues]
        if runbook:
            found += [f"{runbook}: {i}" for i in runbook_stale(standard, text(runbook), reviewed.get(runbook))]
    found += [f"{m}: in PENDING but has no standard" for m in sorted(PENDING - dict(modules()).keys())]
    found += control_problems(policy_files(), known)
    base = base_standards()
    if base is None:
        print("Could not read the base branch, so removed requirement IDs were not checked")
    for path, old in (base or {}).items():
        new = load_yaml(ROOT / path) if (ROOT / path).exists() else None
        found += [f"{path}: {name} was removed. Keep it, or name it in a new row's replaces" for name in removed(old, new)]
    print("\n".join(waiting))
    finish(found, "traceability")


if __name__ == "__main__":
    main()
