"""Report changed inputs and uncertainty without rewriting historic Azure proof.

A date alone cannot identify the tested revision, even with complete history.
Keep later commit warnings for those records. For a bound run, compare only the
specified inputs at the tested commit, HEAD and the current working tree.
This advisory command exits zero. Comparable inputs do not establish a pass.
"""

import os
import re
import subprocess
from datetime import date
from pathlib import Path

from repo_docs import ROOT, load_yaml

REGISTER = "architecture/resource-coverage.yaml"
UNAVAILABLE = (OSError, TypeError, ValueError, subprocess.CalledProcessError)


def _git(root, *args):
    """Read the local repository without updating the index or fetching objects."""
    return subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        cwd=root, capture_output=True, text=True, check=True,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    ).stdout


def _scope(paths, exclude):
    """Use literal paths so a path cannot silently change the comparison scope."""
    if isinstance(paths, (str, Path)):
        paths = [paths]
    specs = []
    for path in paths:
        name = str(path)
        item = Path(name)
        if (not isinstance(path, (str, Path)) or not item.parts or item.is_absolute()
                or ".." in item.parts or "\\" in name or item.as_posix() != name):
            raise ValueError("invalid proof input path")
        specs.append(f":(literal){name}")
    if not specs:
        raise ValueError("missing proof scope")
    return specs + [f":(exclude,glob){path}" for path in exclude]


def is_shallow(root):
    if _git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("wrong repository root")
    return _git(root, "rev-parse", "--is-shallow-repository").strip() != "false"


def revision_status(root, tested_revision, paths, exclude=()):
    """Return (comparable, changed or unknown, reason) for a run's declared paths."""
    if not isinstance(tested_revision, str) or not re.fullmatch("[0-9a-f]{40}", tested_revision):
        return "unknown", "a full tested_revision commit is required"
    try:
        if is_shallow(root):
            return "unknown", "shallow history"
        if _git(root, "cat-file", "-t", tested_revision).strip() != "commit":
            return "unknown", "tested_revision is not a commit"
        _git(root, "merge-base", "--is-ancestor", tested_revision, "HEAD")
        specs = _scope(paths, exclude)
        if _git(root, "diff", "--name-only", "--no-renames", tested_revision, "HEAD", "--", *specs):
            return "changed", "inputs differ between tested_revision and HEAD"
        if _git(root, "status", "--porcelain", "--untracked-files=all", "--", *specs):
            return "changed", "uncommitted inputs differ from HEAD"
        # Equal tree IDs alone cannot show that a partial clone has the relevant blobs.
        _git(root, "rev-list", "--objects", "--no-walk", "--sparse", "--missing=error",
             tested_revision, "--", *specs)
        tracked = _git(root, "ls-files", "-v", "-z", "--stage", "--error-unmatch", "--", *specs)
        # Only regular files with normal index tracking are comparable.
        if not tracked or any(not row.startswith("H 100") for row in tracked.rstrip("\0").split("\0")):
            return "unknown", "inputs missing or excluded from working tree checks"
    except UNAVAILABLE:
        return "unknown", "cannot verify history, ancestry or scoped inputs"
    return "comparable", "scoped inputs match the tested revision"


def watched(row):
    """Yield (label, paths, excluded paths) for what the row's proof covers."""
    if row.get("standard"):
        standard = Path(row["standard"])
        yield "standard", [row["standard"], str(standard.with_suffix(".md"))], ()
    if row.get("module"):
        yield "module", [row["module"]], ()
    if row.get("kit"):
        kit = f"infra/tests/azure/{row['kit']}"
        yield "kit", [kit], [f"{kit}/evidence-*.md"]


def _date_only(row, root, proof):
    """Retain dated warnings without treating earlier or same-day commits as proof."""
    name = row["name"]
    reason = "no tested_revision"
    try:
        tested = date.fromisoformat(proof.get("date", ""))
        for label, paths, exclude in watched(row):
            history = _git(root, "log", "-1", "--format=%cs %h %s", "--", *_scope(paths, exclude))
            if not history:
                continue
            day, _, change = history.strip().partition(" ")
            if date.fromisoformat(day) > tested:
                yield (f"CHANGED {name}: {label} changed on {day} ({change}), "
                       f"after the Azure proof dated {tested}")
            elif date.fromisoformat(day) == tested:
                reason = "same day as a change, no tested_revision"
    except UNAVAILABLE:
        reason = "cannot verify date or history"
    yield f"UNKNOWN {name}: {reason}"


def stale(register, root):
    """List changed inputs and records that cannot be compared."""
    found = []
    try:
        if is_shallow(root):
            return ["UNKNOWN shallow history, cannot compare proof"]
    except UNAVAILABLE:
        return ["UNKNOWN repository history unavailable"]
    for row in register["resources"]:
        proof = row.get("azure_proof")
        if not proof:
            continue
        if "tested_revision" not in proof:
            found.extend(_date_only(row, root, proof))
            continue
        scope = list(watched(row))
        if not scope:
            found.append(f"UNKNOWN {row['name']}: no input paths")
        for label, paths, exclude in scope:
            status, reason = revision_status(root, proof["tested_revision"], paths, exclude)
            if status != "comparable":
                found.append(f"{status.upper()} {row['name']}: {label} {reason}")
    return found


def main():
    register = load_yaml(ROOT / REGISTER)
    found = stale(register, ROOT)
    for line in found:
        print(f"WARN {line}")
    changed = sum(line.startswith("CHANGED ") for line in found)
    print(f"stale proof: {changed} changed, {len(found) - changed} unknown warnings (advisory)")


if __name__ == "__main__":
    main()
