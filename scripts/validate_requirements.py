"""Every requirement traces through the spine, or states the gap."""

from repo_docs import ROOT, finish, load_yaml, schema_errors


def main():
    errors, seen = [], set()
    registers = sorted((ROOT / "architecture/requirements").glob("*.yaml"))
    if not registers:
        errors.append("architecture/requirements: no registers")
    for path in registers:
        label = str(path.relative_to(ROOT))
        register = load_yaml(path)
        found = schema_errors(register, "requirements.schema.json", label)
        errors += found
        if found:
            continue
        for requirement in register["requirements"]:
            identifier = requirement["id"]
            if identifier in seen:
                errors.append(f"{label}: duplicate {identifier}")
            seen.add(identifier)
            if not identifier.startswith(register["slice"] + "-"):
                errors.append(f"{label}: {identifier} is outside slice {register['slice']}")
            for stage, value in requirement.items():
                if stage in ("id", "statement", "status", "source") or isinstance(value, dict):
                    continue
                errors += [
                    f"{label}: {identifier} {stage}: {target} does not exist"
                    for target in value
                    if not (ROOT / target).exists()
                ]
    finish(errors, "requirements")


if __name__ == "__main__":
    main()
