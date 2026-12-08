"""Validate the domain register and the references inside it."""

from repo_docs import ROOT, finish, load_yaml, schema_errors

REGISTER = "architecture/capabilities/azure-domain-register.yaml"


def main():
    register = load_yaml(ROOT / REGISTER)
    errors = schema_errors(register, "domain-register.schema.json", REGISTER)
    for name, domain in register.get("domains", {}).items():
        for adr in domain.get("adrs", []):
            if not list(ROOT.glob(f"architecture/adrs/{adr[4:]}-*.md")):
                errors.append(f"{name}: {adr} has no file")
        for guardrail in domain.get("guardrails", []):
            if not list(ROOT.glob(f"architecture/guardrails/{guardrail}-*.md")):
                errors.append(f"{name}: {guardrail} has no file")
    # A module that exists must be registered; registered paths may be planned.
    registered = {m for d in register["domains"].values() for m in d["terraform_modules"]}
    for module in ROOT.glob("infra/terraform/modules/*/*/"):
        path = f"{module.relative_to(ROOT).as_posix()}/"
        if path not in registered:
            errors.append(f"{path}: not in the domain register")
    finish(errors, "domain coverage")


if __name__ == "__main__":
    main()
