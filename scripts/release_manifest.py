"""Generate a release evidence manifest and WAF test matrix from existing records.

    python scripts/release_manifest.py architecture/releases/<id>.yaml           report
    python scripts/release_manifest.py architecture/releases/<id>.yaml --write   write
    python scripts/release_manifest.py architecture/releases/<id>.yaml --check   fail if stale

It reads, and never writes, the release definition, the overlay (through
check_overlay.py, which must return VALID), the resource standards, the Azure
evidence file each capability's `azure_proof` names, the Terraform lock file and
the module's pinned Azure Verified Module version.

Each requirement gets the highest level its records support, at the scope stated:

  azure tested       a passed Azure run (RESULT: PASS) of a kit that builds this
                     release's Terraform root has "passed" in its as-built table.
                     The kit used its own values, not this overlay's.
  offline validated  a design check, a Terraform test or a policy control exists
                     for it. CI runs them. This script does not run them.
  buildable          the root or a module it uses sets it (set_by), with no test.
  guidance           only a runbook or document covers it.

"end-to-end verified" is never assigned: no test sends traffic through the
composed design. A skipped step, a missing file or an unread evidence row is
never a pass. Whether a proof is older than a later change is reported by
scripts/check_stale_proof.py (issue #81), not here, because it needs git history.
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

import check_overlay
from repo_docs import ROOT, load_yaml

PILLARS = {
    "SE": "Security",
    "RE": "Reliability",
    "PE": "Performance Efficiency",
    "CO": "Cost Optimization",
    "OE": "Operational Excellence",
}
LEVELS = ("guidance", "buildable", "offline validated", "azure tested")
KIT_SOURCE = re.compile(r"^SVC_TF_SOURCE=(\S+)", re.M)
ROW = re.compile(r"^\|\s*([A-Z0-9]+-(?:STD|REQ|MS)-\d{3})\s*\|\s*(.+?)\s*\|\s*$", re.M)
OFFLINE = re.compile(r"\.tftest\.hcl$|/opa/.+\.rego$|/checkov/.+\.py$")


def as_built(text):
    """{requirement id: outcome} from an evidence file's as-built table."""
    return {rid: outcome for rid, outcome in ROW.findall(text)}


def kit_root(root, kit):
    """The Terraform root a test kit builds, as a repository path."""
    service = root / "infra/tests/azure" / kit / "service.sh"
    found = KIT_SOURCE.search(service.read_text(encoding="utf-8")) if service.exists() else None
    return f"infra/terraform/{found.group(1) if found else 'examples/' + kit}"


def evidence_for(standard, index, terraform_root):
    """(coverage row or None, {id: outcome}, note) for the capability whose standard this is.

    Outcomes count only from a passed run of a kit that builds terraform_root.
    """
    for row in index.capabilities.values():
        if row.get("standard") != standard or not row.get("azure_proof"):
            continue
        proof = row["azure_proof"]
        path = index.root / proof["evidence"]
        if not path.is_file():
            return row, {}, f"evidence file {proof['evidence']} is missing"
        text = path.read_text(encoding="utf-8")
        if proof.get("result") != "PASS" or "RESULT: PASS" not in text:
            return row, {}, f"{proof['evidence']} does not record RESULT: PASS"
        built = kit_root(index.root, row["kit"]) if row.get("kit") else None
        if built != terraform_root:
            return row, {}, f"Azure tested by the {row['kit']} kit, which builds {built}, not this composition"
        return row, as_built(text), None
    return None, {}, None


def level_of(req, outcome, terraform_root=None):
    if outcome and outcome.lower().startswith("passed"):
        return "azure tested"
    if req.get("design_check") or req.get("policy_controls") or any(OFFLINE.search(p) for p in req["proven_by"]):
        return "offline validated"
    if req.get("set_by") and terraform_root:
        return "buildable"
    return "guidance"


def pins(root, terraform_root, modules):
    lock = (root / terraform_root / ".terraform.lock.hcl").read_text(encoding="utf-8")
    providers = dict(re.findall(r'provider "registry\.terraform\.io/([^"]+)" \{\s*version\s*=\s*"([^"]+)"', lock))
    avm = {}
    for module in modules:
        text = (root / "infra/terraform/modules" / module / "main.tf").read_text(encoding="utf-8")
        for source, version in re.findall(r'source\s*=\s*"(Azure/avm-[^"]+)"\s*\n\s*version\s*=\s*"([^"]+)"', text):
            avm[source] = version
    return {"providers": dict(sorted(providers.items())), "avm_modules": dict(sorted(avm.items()))}


def build(definition_path, index, as_of):
    """Return (status, messages, files or None)."""
    definition = load_yaml(definition_path)
    status, messages, generated = check_overlay.evaluate(index.root / definition["overlay"], index, as_of)
    if status != "VALID":
        return status, [f"overlay {definition['overlay']}: {m}" for m in messages], None
    design = json.loads(generated["effective-design.json"])
    model = load_yaml(index.root / design["model"]["path"])

    root = design["capability"]["terraform_root"]
    lock = index.root / root / ".terraform.lock.hcl"
    if not lock.is_file():
        return "FAIL", [f"{root}: no .terraform.lock.hcl, so provider versions cannot be pinned"], None
    evidence, rows = {}, []
    for req in design["requirements"]:
        rec = index.requirements[req["id"]]
        if rec["standard"] not in evidence:
            evidence[rec["standard"]] = evidence_for(rec["standard"], index, root)
        cap, outcomes, note = evidence[rec["standard"]]
        outcome = outcomes.get(req["id"])
        rows.append({
            "id": req["id"],
            "level": req["level"],
            "status": req["status"],
            "maturity": level_of(req, outcome, root),
            "pillars": sorted({PILLARS[w.split(":")[0]] for w in rec.get("waf", []) if w.split(":")[0] in PILLARS}),
            "azure_outcome": outcome or note or (
                "not in the as-built table" if cap
                else "a guardrail has no as-built row of its own" if req["id"].startswith("GR-")
                else "no Azure evidence"
            ),
            "azure_evidence": cap["azure_proof"]["evidence"] if cap and outcome else None,
            "azure_date": cap["azure_proof"]["date"] if cap else None,
        })

    counts = {level: sum(1 for r in rows if r["maturity"] == level) for level in LEVELS}
    pillars = {}
    for name in PILLARS.values():
        mine = [r for r in rows if name in r["pillars"]]
        note = definition["pillar_notes"].get(name)
        if note is None:
            return "FAIL", [f"pillar_notes: {name} has no note. Every pillar needs a status, even GAP"], None
        pillars[name] = {
            "status": note["status"],
            "note": note["note"],
            "requirements": {level: [r["id"] for r in mine if r["maturity"] == level] for level in LEVELS},
        }
    plan = index.root / definition["live_test_plan"]
    if not plan.exists():
        return "FAIL", [f"live_test_plan: {definition['live_test_plan']} does not exist"], None

    modules = sorted({n["module"] for n in model["nodes"] if n.get("module")})
    manifest = {
        "release": {"id": definition["id"], "version": definition["release"], "name": definition["name"]},
        "notice": design["notice"],
        "source": {
            "commit": "the commit that holds this file; tag it to release",
            "model": design["model"],
            "overlay": design["overlay"],
            "standards": sorted({index.requirements[r["id"]]["standard"] for r in rows}),
            "pattern": design["capability"]["pattern"],
            "terraform_root": design["capability"]["terraform_root"],
        },
        "pins": pins(index.root, design["capability"]["terraform_root"], modules),
        "maturity": {
            "lowest_must": min((LEVELS.index(r["maturity"]) for r in rows if r["level"] == "must"), default=0),
            "statement": (
                "Design checks ran on the overlay's values"
                + (", which are synthetic" if "SYNTHETIC" in design["notice"] else "")
                + ". Requirements marked Azure tested were read back in Azure by a kit that builds this root, "
                "with the kit's own values. No end-to-end test of this composition has run."
            ),
            "requirements": counts,
            "end_to_end_verified": 0,
        },
        "live_test": {"status": "NOT RUN", "plan": definition["live_test_plan"],
                      "reason": "Needs owner authorisation and budget for a run with these overlay values."},
        "valid_until": design["valid_until"],
        "freshness": "Not checked here. Run scripts/check_stale_proof.py (issue #81).",
        "pillars": pillars,
        "requirements": rows,
        "out_of_scope": design["out_of_scope"],
        "exceptions": design["exceptions"],
    }
    files = {
        "manifest.json": json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        "test-matrix.md": matrix_page(manifest),
    }
    return "VALID", [], files


def matrix_page(m):
    lines = [
        "<!-- Generated by scripts/release_manifest.py --write. Do not edit. -->",
        "",
        f"# Test matrix: {m['release']['name']} {m['release']['version']}",
        "",
        f"> {m['notice']}",
        "",
        f"Lowest level among the must requirements: **{LEVELS[m['maturity']['lowest_must']]}**. "
        + ", ".join(f"{level}: {n}" for level, n in m["maturity"]["requirements"].items()) + ".",
        "",
        m["maturity"]["statement"],
        "",
        f"Live test with these values: **{m['live_test']['status']}**. See the [live test plan](../../../{m['live_test']['plan']}).",
        "",
        f"Freshness: {m['freshness']}",
        "",
        "## By pillar",
        "",
        "| Pillar | Reviewer status | Azure tested | Offline validated | Buildable | Guidance only | What is known |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, p in m["pillars"].items():
        r = p["requirements"]
        lines.append(
            f"| {name} | {p['status']} | {', '.join(r['azure tested']) or 'none'} | "
            f"{', '.join(r['offline validated']) or 'none'} | {', '.join(r['buildable']) or 'none'} | "
            f"{', '.join(r['guidance']) or 'none'} | {p['note']} |"
        )
    lines += [
        "",
        "The reviewer status comes from the release definition's pillar notes. The ID columns come from",
        "the standards' WAF tags. A requirement can count for more than one pillar. One with no WAF tag",
        "is in the table below only.",
        "",
        "## By requirement",
        "",
        "| Requirement | Level | Maturity | Azure as-built outcome | Evidence | Status |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in m["requirements"]:
        source = f"`{r['azure_evidence']}`" if r["azure_evidence"] else "none"
        lines.append(f"| {r['id']} | {r['level']} | {r['maturity']} | {r['azure_outcome']} | {source} | {r['status']} |")
    lines += ["", "## Pins", ""]
    lines += [f"- Provider `{k}` {v}" for k, v in m["pins"]["providers"].items()]
    lines += [f"- Module `{k}` {v}" for k, v in m["pins"]["avm_modules"].items()]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("definition", help="release definition, such as architecture/releases/azure-foundation.yaml")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--as-of", type=datetime.date.fromisoformat, default=datetime.date.today())
    args = parser.parse_args(argv)

    path = (Path.cwd() / args.definition).resolve()
    status, messages, files = build(path, check_overlay.Index(), args.as_of)
    for message in messages:
        print(f"{status}: {message}")
    target = path.with_suffix("")
    if files and args.write:
        target.mkdir(exist_ok=True)
        for name, text in files.items():
            (target / name).write_text(text, encoding="utf-8")
        print(f"wrote {len(files)} files to {target.relative_to(ROOT)}")
    elif files and args.check:
        stale = [n for n, t in files.items() if not (target / n).exists() or (target / n).read_text(encoding="utf-8") != t]
        for name in stale:
            print(f"FAIL: {target.relative_to(ROOT)}/{name} is out of date. Run with --write")
        status = "FAIL" if stale else status
    print(f"release {Path(args.definition).as_posix()}: {status}")
    return {"VALID": 0, "FAIL": 1, "BLOCKED": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
