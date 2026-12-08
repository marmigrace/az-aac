"""Every requirement traces through the spine, or states the gap."""

from repo_docs import ROOT, finish, load_yaml, schema_errors


def inheritance_errors(path):
    """A pattern accounts for every requirement in its register, exactly once."""
    label = str(path.relative_to(ROOT))
    data = load_yaml(path)
    errors = schema_errors(data, "pattern-requirements.schema.json", label)
    if errors:
        return errors
    for key in ("pattern", "register"):
        if not (ROOT / data[key]).is_file():
            errors.append(f"{label}: {key} {data[key]} does not exist")
    if errors:
        return errors
    expected = [r["id"] for r in load_yaml(ROOT / data["register"])["requirements"]]
    listed = [r["id"] for r in data["requirements"]]
    errors += [f"{label}: {i} not accounted for" for i in expected if i not in listed]
    errors += [f"{label}: {i} is not in the register" for i in listed if i not in expected]
    errors += [f"{label}: {i} listed twice" for i in sorted(set(listed)) if listed.count(i) > 1]
    return errors


def wording_errors(requirement):
    if requirement["statement"].count("shall") == 1:
        return []
    return [f"{requirement['id']} joins outcomes; use one 'shall' each"]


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
            errors += [f"{label}: {e}" for e in wording_errors(requirement)]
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
    for path in sorted((ROOT / "architecture/patterns").glob("**/*.requirements.yaml")):
        errors += inheritance_errors(path)
    finish(errors, "requirements")


if __name__ == "__main__":
    main()
