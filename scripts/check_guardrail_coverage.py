"""Every module declares its coverage of every guardrail, and claims are real."""

from repo_docs import ROOT, finish, load_yaml, schema_errors

REGISTER = "architecture/guardrails/coverage.yaml"
CONTROLS = ("checkov", "opa", "opa_test", "azure_policy")


def main():
    register = load_yaml(ROOT / REGISTER)
    errors = schema_errors(register, "guardrail-coverage.schema.json", REGISTER)
    guardrails = sorted(p.name[:6] for p in ROOT.glob("architecture/guardrails/GR-*.md"))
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
    policy = ROOT / "infra/policy-as-code"
    found = [
        *policy.glob("checkov/**/GR_*.py"),
        *policy.glob("opa/**/*.rego"),
        *policy.glob("azure-policy/**/*.json"),
    ]
    for path in found:
        if path.relative_to(ROOT).as_posix() not in claimed:
            errors.append(f"{path.relative_to(ROOT)}: control not in {REGISTER}")
    finish(errors, "guardrail coverage")


if __name__ == "__main__":
    main()
