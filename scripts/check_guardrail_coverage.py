"""Every module declares its coverage of every guardrail, and claims are real."""

import json
import re

from repo_docs import ROOT, finish, load_yaml, schema_errors

REGISTER = "architecture/standards/all-resources/coverage.yaml"
# Control name to its folder under infra/policy-as-code.
CONTROLS = {"checkov": "checkov", "opa": "opa", "opa_test": "opa", "azure_policy": "azure-policy"}


def package(text):
    found = re.search(r"^package\s+(\S+)", text, re.M)
    return found.group(1) if found else None


def control_errors(guardrail, entry):
    """Problems in the content of one entry's controls. Missing files are skipped."""
    errors = []
    for control, folder in CONTROLS.items():
        if control not in entry:
            continue
        path = entry[control]
        if not path.startswith(f"infra/policy-as-code/{folder}/"):
            errors.append(f"{path}: {control} is not under {folder}/")
        filed = path.rsplit("/", 1)[-1].replace("_", "-")
        # One OPA test file may be shared by a service, such as acr_test.rego.
        shared = control == "opa_test" and not filed.startswith("GR-")
        if not shared and not filed.startswith(guardrail):
            errors.append(f"{path}: {control} is not named for {guardrail}")
    name = entry.get("azure_policy")
    if name and (ROOT / name).is_file():
        try:
            properties = json.loads((ROOT / name).read_text(encoding="utf-8"))["properties"]
            if properties["metadata"]["guardrail"] != guardrail:
                errors.append(f"{name}: metadata.guardrail is not {guardrail}")
            if not properties["policyRule"]:
                errors.append(f"{name}: policyRule is empty")
        except (ValueError, KeyError, TypeError):
            errors.append(f"{name}: not a policy definition with metadata.guardrail and policyRule")
    opa, test = entry.get("opa"), entry.get("opa_test")
    if opa and test and (ROOT / opa).is_file() and (ROOT / test).is_file():
        text = (ROOT / test).read_text(encoding="utf-8")
        if not re.search(r"^test_\w+", text, re.M):
            errors.append(f"{test}: has no test_ rules")
        if package(text) != package((ROOT / opa).read_text(encoding="utf-8")):
            errors.append(f"{test}: package differs from {opa}")
    return errors


def folder_errors(services):
    """One module uses one service folder, and no two modules share it."""
    errors, owners = [], {}
    for module, entries in services.items():
        folders = sorted({
            entry[control].split("/")[3]
            for entry in entries.values()
            for control in CONTROLS
            if control in entry and entry[control].count("/") > 3
        })
        if len(folders) > 1:
            errors.append(f"{module}: controls span {', '.join(folders)}")
            continue
        for folder in folders:
            owner = owners.setdefault(folder, module)
            if owner != module:
                errors.append(f"{module}: {folder} controls belong to {owner}")
    return errors


def main():
    register = load_yaml(ROOT / REGISTER)
    errors = schema_errors(register, "guardrail-coverage.schema.json", REGISTER)
    guardrails = sorted(p.name[:6] for p in ROOT.glob("architecture/standards/all-resources/GR-*.md"))
    modules = sorted(
        m.relative_to(ROOT / "infra/terraform/modules").as_posix()
        for m in ROOT.glob("infra/terraform/modules/*/*/")
    )
    claimed = set()
    for module in modules:
        entries = register["services"].get(module, {})
        for guardrail in guardrails:
            entry = entries.get(guardrail)
            if entry is None:
                errors.append(f"{module}: {guardrail} has no coverage entry")
                continue
            for control in CONTROLS:
                if control in entry:
                    claimed.add(entry[control])
                    if not (ROOT / entry[control]).is_file():
                        errors.append(f"{module} {guardrail}: missing {entry[control]}")
            errors += control_errors(guardrail, entry)
    errors += folder_errors(register["services"])
    policy = ROOT / "infra/policy-as-code"
    found = [
        *policy.glob("checkov/**/GR_*.py"),
        *policy.glob("opa/**/*.rego"),
        *policy.glob("azure-policy/**/*.json"),
    ]
    for path in found:
        # A control named after a requirement, not a guardrail: check_traceability.py checks it.
        if re.match(r"[A-Z0-9]+_(STD|REQ)_\d{3}(_test)?\.rego$", path.name):
            continue
        if path.relative_to(ROOT).as_posix() not in claimed:
            errors.append(f"{path.relative_to(ROOT)}: control not in {REGISTER}")
    finish(errors, "guardrail coverage")


if __name__ == "__main__":
    main()
