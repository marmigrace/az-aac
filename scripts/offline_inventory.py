"""Read the registered Terraform inventory without contacting providers."""

import re
from pathlib import Path

from check_resource_coverage import HEADINGS, REGISTER, row_cells, schema_problems, supporting_modules
from repo_docs import load_unique_yaml

GUARDRAILS = "architecture/standards/all-resources/coverage.yaml"


def _file(root, relative, prefix):
    path = root / relative
    if (not relative.startswith(prefix) or ".." in Path(relative).parts
            or not path.resolve().is_relative_to(root / prefix) or not path.is_file()):
        raise ValueError(f"Missing or unsafe inventory file: {relative}")
    return path


def inventory(root: Path) -> list[dict]:
    """Return one row per registered resource, counting only direct policy credit."""
    root = root.resolve()
    register = load_unique_yaml(_file(root, REGISTER, "architecture/"))
    problems = schema_problems(register)
    if problems:
        raise ValueError("\n".join(problems))
    coverage = load_unique_yaml(_file(root, GUARDRAILS, "architecture/standards/"))
    result = []
    for row in register["resources"]:
        standard = row.get("standard")
        if not isinstance(standard, str) or not standard.endswith(".yaml"):
            raise ValueError(f"{row['name']}: expected a standard path")
        _file(root, standard, "architecture/standards/")
        paths = supporting_modules(row)
        if "module" in row and (
            not isinstance(row["module"], str)
            or not re.fullmatch(r"infra/terraform/modules/[a-z0-9-]+/[a-z0-9-]+", row["module"])
        ):
            raise ValueError(f"{row['name']}: invalid module path")
        if row.get("module"):
            kind, paths = "module", [row["module"]]
        elif row.get("composition"):
            kind, paths = "composition", [row["composition"]]
        elif paths:
            kind = "component"
        else:
            kind = "missing" if row["deployable"] else "guidance"
        for path in paths:
            prefix = "infra/terraform/environments/" if kind == "composition" else "infra/terraform/modules/"
            _file(root, f"{path}/main.tf", prefix)

        # Reuse the coverage report's rule. This view needs no architecture front matter.
        cells = row_cells({**row, "architecture": None}, coverage, root)
        result.append({
            "name": row["name"],
            "domain": row["domain"],
            "deployable": row["deployable"],
            "kind": kind,
            "paths": paths,
            "standard": standard,
            "policy": cells[HEADINGS.index("Policy checks")] == "partial",
        })
    return result
