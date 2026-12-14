"""Flag reference architectures that still say runbooks or implementation are missing.

A row in `architecture/resource-coverage.yaml` links a reference architecture to
its delivered runbook and Terraform module, supporting module or composition.
When those artefacts exist, blanket claims such as "Runbooks missing" or
"No implementation or control evidence" mislead readers.

By default this check runs in advisory mode (exits zero, printing `WARN` lines)
so open domain PRs can land cleanly. Pass `--strict` to fail when any stale
claim is found.
"""

import argparse
import re

from repo_docs import ROOT, finish, load_yaml

REGISTER = "architecture/resource-coverage.yaml"
CODE_FENCE = re.compile(r"^\s*```")

RUNBOOK_STALE = re.compile(
    r"(?:^|[|.!?]\s+)(?:Alert ownership and\s+)?Runbooks?"
    r"(?:,\s*(?:alerts|telemetry|escalation|targets|support hours)"
    r"(?:,\s*[a-z ]+)*(?:\s+and\s+[a-z ]+)?)?\s+missing\b",
    re.IGNORECASE,
)

IMPLEMENTATION_STALE = re.compile(
    r"\bNo implementation or control evidence\b"
    r"|,\s*no component\s*\|"
    r"|\|\s*None exists\.?\s*\|",
    re.IGNORECASE,
)

TF_KEYS = ("module", "supporting_module", "supporting_modules", "composition")


def has_terraform(row):
    return any(bool(row.get(key)) for key in TF_KEYS)


def stale(register, root):
    found = []
    seen = set()
    for row in register["resources"]:
        arch = row.get("architecture")
        if not arch:
            continue
        file = root / arch
        if not file.is_file():
            continue
        check_runbook = bool(row.get("runbook"))
        check_tf = has_terraform(row)
        if not (check_runbook or check_tf):
            continue

        in_fence = False
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if CODE_FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            if check_runbook:
                for match in RUNBOOK_STALE.finditer(line):
                    key = (arch, number, "runbook")
                    if key not in seen:
                        seen.add(key)
                        found.append(
                            f"{arch}:{number}: {match.group(0).strip()} "
                            f"({row['name']} has runbook {row['runbook']})"
                        )
            if check_tf:
                for match in IMPLEMENTATION_STALE.finditer(line):
                    key = (arch, number, "implementation")
                    if key not in seen:
                        seen.add(key)
                        found.append(
                            f"{arch}:{number}: {match.group(0).strip()} "
                            f"({row['name']} has registered Terraform code)"
                        )
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero when stale candidate-artefact claims are found",
    )
    args = parser.parse_args(argv)
    found = stale(load_yaml(ROOT / REGISTER), ROOT)
    if args.strict:
        finish(found, "candidate staleness")
        return
    for line in found:
        print(f"WARN {line}")
    print(f"candidate staleness: {len(found)} warning(s) (advisory)")


if __name__ == "__main__":
    main()
