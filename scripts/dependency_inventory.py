"""Report declared build inputs offline. Never execute a dependency or accept a release."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = "scripts/requirements.txt"
HEX = r"[0-9a-f]{64}"
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
SETUP = {
    "actions/setup-python": ("python", "python-version"),
    "actions/setup-node": ("node", "node-version"),
    "hashicorp/setup-terraform": ("terraform", "terraform_version"),
    "open-policy-agent/setup-opa": ("opa", "version"),
}
# Observed paths are a drift check. Matching a name does not authenticate a publisher.
ACTION_PATHS = set(SETUP) | {
    "actions/checkout", "actions/upload-artifact", "azure/login",
    "DavidAnson/markdownlint-cli2-action", "lycheeverse/lychee-action",
    "ossf/scorecard-action", "github/codeql-action/upload-sarif",
    "marmigrace/engineering-standards", "marmigrace/engineering-standards/actions/linked-issue",
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def inputs(root):
    """Bind byte changes even in constructs outside the static extractors."""
    paths = [root / REQUIREMENTS]
    for folder, suffixes in (
        (".github/workflows", (".yml", ".yaml")),
        ("infra/terraform", (".tf", ".tf.json", ".tftest.hcl", ".tftest.json", ".terraform.lock.hcl")),
        ("infra/tests/azure", (".sh",)),
    ):
        base = root / folder
        if base.resolve() != base:
            raise ValueError("linked input directory")
        for path in base.rglob("*"):
            if ".terraform" in path.relative_to(base).parts:
                continue
            if path.is_symlink():
                raise ValueError("linked input")
            if path.name.endswith(suffixes):
                paths.append(path)
    result = {}
    for path in sorted(paths):
        if path.resolve() != path:
            raise ValueError("linked input")
        if path.exists():
            result[path.relative_to(root).as_posix()] = sha256(path.read_bytes())
    return result


def unique(pairs):
    data = {}
    for key, value in pairs:
        if not isinstance(key, str) or key in data or key == "<<":
            raise ValueError("ambiguous key")
        data[key] = value
    return data


class WorkflowLoader(yaml.BaseLoader):
    """Keep every scalar a string, including numeric-looking Git SHAs."""

    def construct_mapping(self, node, deep=False):
        return unique(self.construct_pairs(node, deep))


def requirements(root, report):
    path = root / REQUIREMENTS
    direct = report["python"]["direct"]
    seen = set()
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    for number, line in enumerate(lines, 1):
        text = line.split("#", 1)[0].strip()
        if not text:
            continue
        match = re.fullmatch(r"([\w.-]+)==(" + VERSION + r")((?:\s+--hash=sha256:" + HEX + r")*)", text, re.ASCII)
        name = re.sub("[-_.]+", "-", match[1].lower()) if match else None
        if not match or name in seen:
            report["errors"].append(f"{REQUIREMENTS}:{number} expected a unique exact pin")
            continue
        seen.add(name)
        hashes = sorted(re.findall(HEX, match[3]))
        direct.append({"name": name, "version": match[2], "sha256": hashes})
        if not hashes:
            report["gaps"].append(f"{name} has no package hash")
    if not direct:
        report["errors"].append("missing or empty requirements")
    report["gaps"].append("Python index, resolved transitive versions and wheel provenance unverified")


def action(step, where, report):
    value = step["uses"]
    if not isinstance(value, str):
        raise ValueError
    source, _, ref = value.rpartition("@")
    if (not re.fullmatch(r"[\w.-]+(?:/[\w.-]+)+", source, re.ASCII)
            or not re.fullmatch(r"[a-fA-F0-9]{40}", ref) or ref == "0" * 40):
        report["errors"].append(f"{where} expected an action path and full commit")
        return
    if source not in ACTION_PATHS:
        report["errors"].append(f"{where} unexpected action source")
    report["actions"].append({"at": where, "source": source, "commit": ref.lower(), "origin": "unverified"})
    if source in SETUP:
        tool, key = SETUP[source]
        version = step.get("with", {}).get(key)
        pattern = VERSION if tool in {"terraform", "opa"} else r"[0-9]+(?:\.[0-9]+){0,2}"
        if not isinstance(version, str) or not re.fullmatch(pattern, version):
            report["errors"].append(f"{where} missing or dynamic {tool} version")
            version = None
        elif not re.fullmatch(VERSION, version):
            report["gaps"].append(f"{where} {tool} resolves at runtime")
        report["tools"].append({"at": where, "name": tool, "version": version, "source": source})


def pinned_install(line, report):
    """Exact name==version wheels, each one already pinned in scripts/requirements.txt."""
    match = re.fullmatch(r"pip install --only-binary=:all: ((?:[\w.-]+==" + VERSION + r"(?: |$))+)", line, re.ASCII)
    if not match:
        return False
    direct = {(row["name"], row["version"]) for row in report["python"]["direct"]}
    for pin in match[1].split():
        name, _, version = pin.partition("==")
        if (re.sub("[-_.]+", "-", name.lower()), version) not in direct:
            return False
    return True


def installations(run, where, report):
    """Extract the install forms in this project's workflows. Never run the shell."""
    errors, gaps = report["errors"], report["gaps"]
    run = run.replace("\\\n", " ")
    for line in run.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if re.search(r"\bpip3?\b.*\binstall\b", line):
            if not re.fullmatch(r"pip install (?:--only-binary=:all: )?-r scripts/requirements\.txt", line) \
                    and not pinned_install(line, report):
                errors.append(f"{where} unsupported pip install")
            report["python"]["installs"].append({"at": where, "wheels_only": "--only-binary=:all:" in line})
        if re.search(r"\baz\s+extension\s+(?:add|update)\b", line):
            match = re.fullmatch(r"az extension add --name ([a-z0-9-]+)(?: --version (" + VERSION
                                 + r"))?(?: --(?:yes|only-show-errors))*", line)
            if not match:
                errors.append(f"{where} unrecognised extension source or arguments")
                continue
            report["extensions"].append({"at": where, "name": match[1], "version": match[2],
                                         "source": "configured index", "sha256": None})
            gaps.append(f"{where} extension index, resolved version and bytes unverified")
        if re.search(r"\bnpm\b.*\b(?:install|i|ci|add)\b", line):
            match = re.fullmatch(r"npm install --global (@mermaid-js/mermaid-cli)@(" + VERSION + ")", line)
            if not match:
                errors.append(f"{where} unexpected or mutable npm install")
            else:
                report["tools"].append({"at": where, "name": match[1], "version": match[2], "source": "npm"})
                gaps.append(f"{where} npm registry, transitives and bytes unverified")
        if re.search(r"\bapt(?:-get)?\b.*\binstall\b", line):
            if line != "command -v xmllint || { sudo apt-get update && sudo apt-get install -y libxml2-utils; }":
                errors.append(f"{where} unexpected OS package install")
                continue
            report["tools"].append({"at": where, "name": "libxml2-utils", "version": None, "source": "apt"})
            gaps.append(f"{where} conditional OS package version and source unverified")
        if re.search(r"\b(?:curl|wget)\s+", line):
            download(line, run, where, report)


def download(line, run, where, report):
    match = re.fullmatch(
        r'curl -sSfL -o ([a-z]+)\.tar\.gz "https://github\.com/([\w-]+)/\1/releases/download/v('
        + VERSION + r')/\1_\3_linux_\$\{arch\}\.tar\.gz"', line)
    if not match or (match[2], match[1]) not in {("gitleaks", "gitleaks"), ("rhysd", "actionlint")}:
        report["errors"].append(f"{where} unrecognised download source")
        return
    name, owner, version = match.groups()
    sums = re.findall(r"(?m)^\s*arch=(\w+) sum=(" + HEX + r")\s*$", run)
    expected = {"arm64", "x64" if name == "gitleaks" else "amd64"}
    check = f'echo "$sum  {name}.tar.gz" | sha256sum -c -'
    if len(sums) != 2 or set(dict(sums)) != expected or check not in map(str.strip, run.splitlines()):
        report["errors"].append(f"{where} missing download checksum declarations or check")
    report["tools"].append({"at": where, "name": name, "source": f"github.com/{owner}/{name}",
                            "version": version, "sha256": dict(sums)})
    report["gaps"].append(f"{where} declared checksums only, publisher and downloaded bytes unverified")


def workflow(path, root, report):
    label = path.relative_to(root).as_posix()
    jobs = yaml.load(path.read_bytes(), Loader=WorkflowLoader)["jobs"]
    if not isinstance(jobs, dict) or not jobs:
        raise ValueError
    for job, data in jobs.items():
        if not re.fullmatch(r"[\w-]+", job, re.ASCII) or not isinstance(data, dict):
            raise ValueError
        if ("uses" in data) == ("steps" in data):
            raise ValueError
        if "container" in data or "services" in data:
            report["errors"].append(f"{label} job images require review")
        steps = data.get("steps", [data])
        if not isinstance(steps, list) or not steps:
            raise ValueError
        runner = data.get("runs-on")
        if not isinstance(runner, str) or not re.fullmatch(r"ubuntu-[\d.]+", runner):
            runner = None
        report["jobs"].append({"path": label, "job": job, "runner": runner})
        for number, step in enumerate(steps, 1):
            where = f"{label}#{job}/{number}"
            if not isinstance(step, dict) or ("uses" in step) == ("run" in step):
                raise ValueError
            if "uses" in step:
                action(step, where, report)
            else:
                runner_tools(step["run"], label, report)
                installations(step["run"], where, report)


def runner_tools(script, path, report):
    """Record command references, not observations of the runner or PATH."""
    commands = r"az|bash|checkov|curl|gh|git|jq|npm|opa|pip|python3?|rsync|sha256sum|tar|terraform|xmllint"
    for line in script.splitlines():
        if line.lstrip().startswith("#"):
            continue
        for command in re.findall(r"(?<![\w./-])(" + commands + r")(?=\s|$)", line):
            row = report["runner_tools"].setdefault(command, {"version": None, "paths": []})
            if path not in row["paths"]:
                row["paths"].append(path)


def automation(root):
    report = {"jobs": [], "actions": [], "tools": [], "runner_tools": {}, "extensions": [],
              "python": {"direct": [], "transitive": "unresolved", "installs": []},
              "errors": [], "gaps": []}
    requirements(root, report)
    for path in sorted((root / "infra/tests/azure").rglob("*.sh")):
        runner_tools(path.read_text(encoding="utf-8"), path.relative_to(root).as_posix(), report)
    for path in sorted((root / ".github/workflows").glob("*")):
        if path.suffix in (".yml", ".yaml"):
            try:
                workflow(path, root, report)
            except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError, RecursionError):
                report["errors"].append(f"{path.name} invalid or unsupported workflow")
    if not report["actions"]:
        report["errors"].append("no workflow action pins found")
    report["gaps"].extend([
        "Action commit origin, action code and transitive downloads unverified",
        "Runner images, setup tool bytes and shell dependencies unverified",
    ])
    return report


def read_evidence(path, archives):
    """Only the operator supplies review material. Never discover trust in the checkout."""
    if path is None:
        if archives is not None:
            raise ValueError("archives require review material")
        return {}
    evidence = json.loads(path.read_bytes(), object_pairs_hook=unique)
    if not isinstance(evidence, dict) or set(evidence) - {"providers", "modules"}:
        raise ValueError("invalid review sections")
    for section in evidence.values():
        if not isinstance(section, dict) or not all(isinstance(v, dict) for v in section.values()):
            raise ValueError("invalid review entry")
    for proof in evidence.get("providers", {}).values():
        if set(proof) != {"hashes", "platforms"}:
            raise ValueError("invalid provider review")
    for key, proof in evidence.get("modules", {}).items():
        digest = proof.get("sha256")
        if set(proof) != {"sha256"} or not isinstance(digest, str) or not re.fullmatch(HEX, digest):
            raise ValueError("invalid module review")
        if archives is not None:
            file = archives / digest
            if file.is_symlink() or not file.is_file():
                raise ValueError("missing or linked archive")
            evidence.setdefault("archives", {})[key] = file.read_bytes()
    return evidence


def build(root, evidence=None):
    import terraform_inventory

    root = root.resolve()
    files = inputs(root)
    report = automation(root)
    evidence = evidence or {}
    review = {key: data for key, data in evidence.items() if key != "archives"}
    tf = terraform_inventory.collect(root, evidence)
    for section, rows in (
        ("modules", tf["modules"]),
        ("providers", [p for r in tf["roots"] + tf["module_locks"] for p in r["providers"]]),
    ):
        selected = {row["source"] + "@" + row["version"] for row in rows}
        if review.get(section, {}).keys() - selected:
            report["errors"].append(f"unused {section} evidence")
    for field in ("gaps", "errors"):
        report[field] = sorted(set(report[field] + tf.pop(field)))
    report.update(schema="az-aac/dependency-inventory/v1", inputs=files, terraform=tf,
                  evidence_sha256=sha256(canonical(review)) if review else None)
    if files != inputs(root):
        raise ValueError("inputs changed during scan")
    report["status"] = "invalid" if report["errors"] else "incomplete" if report["gaps"] else "complete"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, help="separately reviewed JSON")
    parser.add_argument("--archives", type=Path, help="directory of local module archives named by SHA-256")
    parser.add_argument("--expect-sha256", help="compare the exact report bytes with a prior SHA-256")
    args = parser.parse_args()
    try:
        report = build(ROOT, read_evidence(args.evidence, args.archives))
        body = canonical(report)
    except (OSError, ValueError, RecursionError, RuntimeError):
        print("Cannot read inventory inputs or review evidence safely.", file=sys.stderr)
        return 1
    digest = sha256(body)
    print(f"{report['status']} sha256={digest}", file=sys.stderr)
    sys.stdout.buffer.write(body)
    if args.expect_sha256 is not None and digest != args.expect_sha256:
        print("Inventory digest mismatch.", file=sys.stderr)
        return 1
    return {"invalid": 1, "incomplete": 2, "complete": 0}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
