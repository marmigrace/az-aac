"""Report the evidence for each requirement of a release without certifying a deployment.

Use --check to compare the generated files, --write to regenerate them and
--as-of for a reproducible fixture. No run is inferred from the presence of
a file, a registered control, a review date or a historical Azure kit pass.
"""

import argparse
import datetime
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

import check_overlay
import check_traceability
import dependency_inventory
from check_stale_proof import revision_status
from claim_index import EvidenceLoader, build_index, safe_path
from repo_docs import ROOT, load_yaml

PILLARS = {
    "SE": "Security",
    "RE": "Reliability",
    "PE": "Performance Efficiency",
    "CO": "Cost Optimization",
    "OE": "Operational Excellence",
}
SCOPES = {"offline": "passed offline", "azure": "observed in Azure",
          "end_to_end": "verified end to end"}
LEVELS = ("guidance", "implemented", "test present", *SCOPES.values())
KIT_SOURCE = re.compile(r"^SVC_TF_SOURCE=(\S+)", re.M)
ROW = re.compile(r"^\|\s*([A-Z0-9]+-(?:STD|REQ|MS)-\d{3})\s*\|\s*(.+?)\s*\|\s*$", re.M)
RESULT = re.compile(r"(?i)\bRESULT:\s*([^\s`]+)")
TEST = re.compile(r"\.tftest\.(hcl|json)$|_test\.rego$|/tests/test_[^/]+\.py$")
HEX = re.compile(r"[a-f0-9]{64}")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate evidence key")
        result[key] = value
    return result


def pinned_json(path, expected):
    content = path.read_bytes()
    if digest(content) != expected:
        raise ValueError("evidence digest mismatch")
    data = json.loads(content, object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("expected an evidence object")
    return data


def local_file(root, name):
    if not safe_path(root, name) or not (root / name).is_file():
        raise ValueError("unsafe or missing input")
    return root / name


def stage(req, status, scope=None):
    """A stage describes one requirement. Only the assessed run can raise its level."""
    if status == "passed":
        return SCOPES[scope]
    if any(TEST.search(p) for p in req.get("proven_by", [])):
        return "test present"
    if req.get("set_by") or req.get("design_check") or req.get("policy_controls"):
        return "implemented"
    return "guidance"


def requirement_digest(content, rid, source):
    if source.endswith(".md"):
        return digest(content)
    rows = [r for r in check_overlay.requirements(yaml.load(content, Loader=EvidenceLoader)) if r["id"] == rid]
    if len(rows) != 1:
        raise ValueError("expected one standard row")
    return digest(json.dumps(rows[0], sort_keys=True, default=str).encode())


def binding(root, req, context):
    """Derive the scope from the effective design, never from a producer's path list."""
    def hashes(paths):
        return {p: digest(local_file(root, p).read_bytes()) for p in sorted(paths)}

    terraform = context["root"]
    dependencies = {terraform + "/.terraform.lock.hcl", "scripts/requirements.txt"}
    for folder in [terraform, *("infra/terraform/modules/" + m for m in context["modules"])]:
        if not safe_path(root, folder) or not (root / folder / "main.tf").is_file():
            raise ValueError("missing Terraform source")
        dependencies.update(p.relative_to(root).as_posix() for p in (root / folder).iterdir()
                            if p.name.endswith((".tf", ".tf.json")))
    inputs = {context["model"], context["overlay"]}
    controls = set(req["policy_controls"])
    if req.get("design_check"):
        controls.update({"scripts/check_overlay.py", "scripts/check_pattern_standards.py", "scripts/repo_docs.py",
                         "schemas/architecture-model.schema.json", "schemas/organisation-overlay.schema.json"})
    for path in req["proven_by"]:
        if TEST.search(path):
            inputs.add(path)
            if path.endswith("/checkov/vnet/tests/test_vnet.py"):
                fixtures = (root / path).parent / "fixtures"
                inputs.update(p.relative_to(root).as_posix() for p in fixtures.rglob("*")
                              if p.suffix in {".tf", ".json"})
        elif path.startswith("infra/policy-as-code/"):
            controls.add(path)
    # These policies call helpers from a second file in the same package.
    for policy in tuple(controls):
        if policy.endswith(("HUB_STD_002.rego", "HUB_STD_008.rego")):
            controls.add(Path(policy).with_name("HUB_STD_007.rego").as_posix())
        if policy.endswith("GR_003.rego"):
            controls.add(Path(policy).with_name("GR_001.rego").as_posix())
    source = req["source"]
    return {"requirement": req["id"], "release": context["release"], "root": terraform,
            "applies_to": sorted(req["applies_to"]), "source": source,
            "requirement_sha256": requirement_digest(local_file(root, source).read_bytes(), req["id"], source),
            "inputs": hashes(inputs), "dependencies": hashes(dependencies), "controls": hashes(controls)}


def check_inventory(root, run):
    """Bind #224 by exact report bytes. Its status cannot authorise a release."""
    report = pinned_json(local_file(root, run["inventory"]), run["inventory_sha256"])
    lock = run["dependencies"][run["root"] + "/.terraform.lock.hcl"]
    roots = [r for r in report["terraform"]["roots"] if r["path"] == run["root"]]
    dependencies = dict(run["dependencies"])
    dependencies.update({p: h for p, h in run["inputs"].items() if p.startswith("infra/terraform/")})
    if (report["schema"] != "az-aac/dependency-inventory/v1" or report["errors"] != []
            or not isinstance(report["gaps"], list)
            or report["status"] != ("incomplete" if report["gaps"] else "complete")
            or len(roots) != 1 or roots[0]["lock_sha256"] != lock
            or not isinstance(report["inputs"], dict)
            or not dependencies.items() <= report["inputs"].items()):
        raise ValueError("inconsistent dependency inventory")
    return report["status"]


def git_bytes(root, *args, data=None):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], cwd=root, input=data, stderr=subprocess.DEVNULL,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})


def inventory_at(root, revision):
    """Reproduce #224 on the tested data with the current verifier, never executing old code."""
    paths = (".github/workflows", "scripts/requirements.txt", "infra/terraform", "infra/tests/azure")
    entries = git_bytes(root, "ls-tree", "-rz", revision, "--", *paths).split(b"\0")
    with tempfile.TemporaryDirectory() as work:
        snapshot = Path(work).resolve()
        files = []
        for entry in filter(None, entries):
            header, name = entry.decode().split("\t", 1)
            mode, kind, oid = header.split()
            if mode not in ("100644", "100755") or kind != "blob" or not safe_path(snapshot, name):
                raise ValueError("unsafe dependency inventory input")
            files.append((oid, snapshot / name))
        query = "".join(oid + "\n" for oid, path in files).encode()
        blobs = io.BytesIO(git_bytes(root, "cat-file", "--batch", data=query))
        for oid, path in files:
            header = blobs.readline().decode().split()
            if header[:2] != [oid, "blob"] or len(header) != 3:
                raise OSError("missing dependency input")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blobs.read(int(header[2])))
            if blobs.read(1) != b"\n":
                raise OSError("incomplete input")
        return digest(dependency_inventory.canonical(dependency_inventory.build(snapshot)))


def confirm_live(root, ref, run):
    """A separate, reviewed harness observation must identify the exact receipt."""
    if "observation" not in ref:
        return False
    proof = ref["observation"]
    if (run["scope"] == "offline" or run["result"] != "passed" or not isinstance(proof, dict)
            or set(proof) != {"evidence", "sha256"} or proof["evidence"] == ref["evidence"]):
        raise ValueError("invalid live observation reference")
    observed = pinned_json(local_file(root, proof["evidence"]), proof["sha256"])
    if observed != {"schema": "az-aac/observation/v1", "receipt_sha256": ref["sha256"],
                    "check": run["check"], "targets": dict.fromkeys(run["applies_to"], "passed")}:
        raise ValueError("live observation does not cover this run")
    return True


def check_observations(run, req):
    observations = run["observations"]
    if not isinstance(observations, dict) or len(observations) != run["cases"]:
        raise ValueError("case count does not match observations")
    if run["scope"] == "offline":
        checks = {p for p in run["inputs"] if TEST.search(p)}
        checks.update(p for p in req["policy_controls"] if p.endswith((".py", ".rego")))
        if req.get("design_check"):
            checks.add("scripts/check_overlay.py")
        if run["check"] not in checks:
            raise ValueError("unbound offline check")
        kind = "test"
    else:
        kind = run["check"]
        allowed = ("readback",) if run["scope"] == "azure" else ("traffic", "recovery")
        if kind not in allowed:
            raise ValueError("observation does not match run scope")
    if run["result"] == "passed":
        if observations != {target: kind for target in req["applies_to"]}:
            raise ValueError("incomplete observation coverage")
        if req.get("no_targets"):
            raise ValueError("no applicable deployment targets")
    elif observations:
        raise ValueError("non-passing receipt must have no successful observations")


def assess_run(root, req, context, ref, as_of):
    """Read a pinned, independently supplied requirement receipt. Never infer a deployment."""
    if not isinstance(ref, dict) or set(ref) - {"observation"} != {"evidence", "sha256"}:
        raise ValueError("invalid evidence reference")
    run = pinned_json(local_file(root, ref["evidence"]), ref["sha256"])
    expected = binding(root, req, context)
    fields = {"schema", "tested_revision", "date", "scope", "result", "cases",
              "inventory", "inventory_sha256", "check", "observations"}
    if set(run) != expected.keys() | fields or run["schema"] != "az-aac/requirement-run/v1":
        raise ValueError("unsupported run record")
    if any(run[k] != expected[k] for k in ("requirement", "release", "root", "applies_to", "source")):
        raise ValueError("mismatched requirement, release, root or coverage")
    revision = run["tested_revision"]
    if (not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{40}", revision)
            or not isinstance(run["date"], str) or not re.fullmatch(r"\d{4}-\d\d-\d\d", run["date"])
            or datetime.date.fromisoformat(run["date"]) > as_of
            or run["scope"] not in SCOPES or run["result"] not in ("passed", "failed", "skipped")
            or type(run["cases"]) is not int or run["cases"] < int(run["result"] == "passed")):
        raise ValueError("invalid revision, date, scope or run result")
    groups = ("inputs", "dependencies", "controls")
    folders = {str(Path(p).parent) for p in expected["dependencies"] if p.endswith(".tf")}
    for key in groups:
        if not isinstance(run[key], dict) or not all(isinstance(h, str) and HEX.fullmatch(h) for h in run[key].values()):
            raise ValueError(f"incorrect {key} coverage")
        # A file can be added or removed between otherwise comparable Terraform trees.
        for name in run[key].keys() ^ expected[key].keys():
            if (key != "dependencies" or not name.endswith((".tf", ".tf.json"))
                    or str(Path(name).parent) not in folders or not safe_path(root, name)):
                raise ValueError(f"incorrect {key} coverage")
    if not isinstance(run["requirement_sha256"], str) or not HEX.fullmatch(run["requirement_sha256"]):
        raise ValueError("bad requirement digest")
    check_observations(run, req)
    observed = confirm_live(root, ref, run)
    inventory = check_inventory(root, run)
    paths = sorted({p for key in groups for p in expected[key]} | set(run["dependencies"]))
    state, reason = revision_status(root, revision, paths)
    status = "unknown"
    if state == "changed":
        status = "stale"
    elif state == "comparable":
        try:
            day = git_bytes(root, "show", "-s", "--format=%cs", revision).decode().strip()
            tested = git_bytes(root, "show", f"{revision}:{req['source']}")
            previous = requirement_digest(tested, req["id"], req["source"])
            old_sources = {f"{folder}/{name}" for folder in folders for name in git_bytes(
                root, "ls-tree", "--name-only", "-z", f"{revision}:{folder}").decode().split("\0")
                if name.endswith((".tf", ".tf.json"))}
        except (OSError, subprocess.CalledProcessError, ValueError, yaml.YAMLError):
            reason = "the tested standard cannot be compared"
        else:
            if run["date"] < day:
                raise ValueError("the recorded run predates the tested commit")
            if previous != run["requirement_sha256"] or any(run[k] != expected[k] for k in groups):
                raise ValueError("run digests disagree with the tested revision")
            if old_sources != {p for p in expected["dependencies"] if p.endswith((".tf", ".tf.json"))}:
                status, reason = "stale", "Terraform source set changed"
            elif previous != expected["requirement_sha256"]:
                status, reason = "stale", "requirement changed"
            elif run["result"] == "passed" and inventory != "complete":
                reason = "dependency provenance is incomplete"
            elif run["result"] == "passed" and run["scope"] != "offline" and (context.get("synthetic") or not observed):
                reason = "a live observation for a non-synthetic deployment is required"
            elif run["result"] == "passed":
                try:
                    reproduced = inventory_at(root, revision)
                except (OSError, subprocess.CalledProcessError):
                    reason = "dependency history cannot be compared"
                else:
                    if reproduced != run["inventory_sha256"]:
                        raise ValueError("cannot reproduce complete dependency inventory")
                    status = "passed"
            else:
                status = run["result"]
    return {**run, **ref, "status": status, "reason": reason, "inventory_status": inventory}


def as_built(text):
    """{requirement id: outcome} from an evidence file's as-built table."""
    return unique(ROW.findall(text))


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
        if not safe_path(index.root, proof["evidence"]):
            raise ValueError("unsafe historical evidence path")
        path = index.root / proof["evidence"]
        if not path.is_file():
            return row, {}, f"evidence file {proof['evidence']} is missing"
        text = path.read_text(encoding="utf-8")
        if proof.get("result") != "PASS" or RESULT.findall(text) != ["PASS"]:
            return row, {}, f"{proof['evidence']} does not record RESULT: PASS"
        built = kit_root(index.root, row["kit"]) if row.get("kit") else None
        if built != terraform_root:
            return row, {}, f"The {row['kit']} kit builds {built}, not this composition"
        return row, as_built(text), None
    return None, {}, None


def pins(root, terraform_root, modules):
    lock = (root / terraform_root / ".terraform.lock.hcl").read_text(encoding="utf-8")
    providers = dict(re.findall(r'provider "registry\.terraform\.io/([^"]+)" \{\s*version\s*=\s*"([^"]+)"', lock))
    avm = {}
    for module in modules:
        text = (root / "infra/terraform/modules" / module / "main.tf").read_text(encoding="utf-8")
        for source, version in re.findall(r'source\s*=\s*"(Azure/avm-[^"]+)"\s*\n\s*version\s*=\s*"([^"]+)"', text):
            avm[source] = version
    return {"providers": dict(sorted(providers.items())), "avm_modules": dict(sorted(avm.items()))}


def add_module_tests(root, req):
    module = req["set_by"]
    if not module:
        return
    if not safe_path(root, module) or not (root / module / "main.tf").is_file():
        raise ValueError(f"{req['id']}: missing implementation")
    for path in sorted((root / module / "tests").glob("*.tftest.hcl")):
        name = path.relative_to(root).as_posix()
        runs = check_traceability.RUN.findall(local_file(root, name).read_text(encoding="utf-8"))
        if check_traceability.runs_name(req["id"]) in runs and name not in req["proven_by"]:
            req["proven_by"].append(name)


def add_guardrails(req, standard, policies, variables):
    """Resolve checked_by from the standard, including any shared guardrail tests."""
    guard = req["id"] if req["id"].startswith("GR-") else standard.get("checked_by")
    if not guard:
        return
    for service in policies.values():
        rule = service.get(guard, {})
        if rule.get("status") not in ("partial", "implemented"):
            continue
        if req["id"] != guard and "requirements" in rule and req["id"] not in rule["requirements"]:
            continue
        for key in ("checkov", "opa", "azure_policy"):
            if rule.get(key) and rule[key] not in req["policy_controls"]:
                req["policy_controls"].append(rule[key])
        if rule.get("opa_test") and rule["opa_test"] not in req["proven_by"]:
            req["proven_by"].append(rule["opa_test"])
    if guard == "GR-001":
        networks = [variables["hub"], *variables["spokes"].values()]
        req["no_targets"] = not any(n.get("subnets") for n in networks)


def source_documents(root, design):
    """Use the exact #223 mapping. A document association does not verify an individual rule."""
    docs = {design["capability"]["pattern"]}
    for req in design["requirements"]:
        docs.add(str(Path(req["source"]).with_suffix(".md")))
        docs.update(path for path in req["proven_by"] if path.startswith("architecture/runbooks/"))
    claims = build_index(root)
    return {doc: {"facts": claims.owners.get(doc),
                  "quotation": "unchecked" if doc in claims.owners else "unmatched",
                  "issues": claims.messages(doc) if doc in claims.problems else []}
            for doc in sorted(docs)}


def build(definition_path, index, as_of, runs=None):
    try:
        return generate(definition_path, index, as_of, {} if runs is None else runs)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, yaml.YAMLError) as exc:
        return "FAIL", [f"invalid release evidence: {exc}"], None


def generate(definition_path, index, as_of, runs):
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
    if not isinstance(runs, dict) or runs.keys() - {r["id"] for r in design["requirements"]}:
        return "FAIL", ["unmatched requirement in run index"], None
    if datetime.date.fromisoformat(design["valid_until"]) < as_of:
        return "FAIL", ["release review date has passed"], None
    modules = sorted({n["module"] for n in model["nodes"] if n.get("module")})
    context = {"release": f"{definition['id']}@{definition['release']}", "root": root,
               "overlay": design["overlay"]["path"], "model": design["model"]["path"],
               "modules": modules}
    context["synthetic"] = "SYNTHETIC" in design["notice"]
    policies = json.loads(generated["policy-manifest.json"])["guardrails"]
    variables = json.loads(generated["terraform.tfvars.json"])
    evidence, rows, standards = {}, [], {}
    for req in design["requirements"]:
        if req["source"].endswith(".yaml") and req["source"] not in standards:
            doc = load_yaml(index.root / req["source"])
            standards[req["source"]] = unique((r["id"], r) for r in check_overlay.requirements(doc))
        standard = standards.get(req["source"], {}).get(req["id"], {})
        add_module_tests(index.root, req)
        add_guardrails(req, standard, policies, variables)
        rec = index.requirements[req["id"]]
        if rec["standard"] not in evidence:
            evidence[rec["standard"]] = evidence_for(rec["standard"], index, root)
        cap, outcomes, note = evidence[rec["standard"]]
        outcome = outcomes.get(req["id"])
        run = None
        if req["id"] in runs:
            run = assess_run(index.root, req, context, runs[req["id"]], as_of)
        result = run["status"] if run else "unknown" if note or (outcome and outcome.startswith("passed")) else "missing"
        if req["status"] != "applies":
            result = "excepted"
        for name in [*req["policy_controls"], *req["proven_by"]]:
            if TEST.search(name) or name.startswith("infra/policy-as-code/"):
                local_file(index.root, name)
        rows.append({
            "id": req["id"],
            "source": req["source"],
            "applies_to": req["applies_to"],
            "result": result,
            "run": run,
            "target_gap": "no subnets in the overlay" if req.get("no_targets") else None,
            "design_check": req["design_check"],
            "tests": [p for p in req["proven_by"] if TEST.search(p)],
            "policy_controls": req["policy_controls"],
            "level": req["level"],
            "status": req["status"],
            "maturity": stage(req, result, run["scope"] if run else None),
            "pillars": sorted({PILLARS[w.split(":")[0]] for w in rec.get("waf", []) if w.split(":")[0] in PILLARS}),
            "azure_outcome": outcome or note or (
                "not in the as-built table" if cap
                else "a guardrail has no as-built row of its own" if req["id"].startswith("GR-")
                else "no Azure evidence"
            ),
            "azure_evidence": cap["azure_proof"]["evidence"] if cap else None,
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

    manifest = {
        "release": {"id": definition["id"], "version": definition["release"], "name": definition["name"]},
        "notice": design["notice"],
        "source": {
            "documents": source_documents(index.root, design),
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
                "No end-to-end test of this deployment is established. Each result covers one "
                "requirement and its listed scope. Earlier kit observations use different values."
            ),
            "deployment": "unknown",
            "requirements": counts,
            "end_to_end_verified": counts["verified end to end"],
        },
        "live_test": {"status": "NOT RUN", "plan": definition["live_test_plan"],
                      "reason": "Needs owner authorisation and budget for a run with these overlay values."},
        "valid_until": design["valid_until"],
        "freshness": "Only scoped inputs tied to a tested revision can establish current evidence.",
        "pillars": pillars,
        "requirements": rows,
        "out_of_scope": design["out_of_scope"],
        "extra_requirements": design["extra_requirements"],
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
        "| Pillar | Reviewer status | Requirements with passing run evidence | What is known |",
        "| --- | --- | --- | --- |",
    ]
    for name, p in m["pillars"].items():
        passed = [rid for stage in SCOPES.values() for rid in p["requirements"][stage]]
        lines.append(f"| {name} | {p['status']} | {', '.join(passed) or 'none'} | {p['note']} |")
    lines += [
        "",
        "The release definition supplies the pillar notes. A requirement can support several pillars.",
        "The review date for this design is " + m["valid_until"] + ".",
        "",
        "## By requirement",
        "",
        "Missing means no matching run. Unknown means the available evidence cannot establish a current result.",
        "A test or a control can exist without passing. An exception can apply without a test.",
        "",
        "| Requirement | Level | Maturity | Current result | Run reference | Applicability |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in m["requirements"]:
        run = r["run"]
        reference = (f"`{run['evidence']}` at `{run['tested_revision']}` ({run['result']})"
                     if run else "none")
        applies = r["target_gap"] or r["status"]
        lines.append(f"| {r['id']} | {r['level']} | {r['maturity']} | {r['result']} | {reference} | {applies} |")
    lines += [
        "", "## Historical kit evidence", "",
        "The hub kit checked its own values. The virtual network kit built a different Terraform root.",
        "These records cannot establish the result for the current overlay.",
        "",
        "| Requirement | Date | Recorded outcome or limitation | Evidence |",
        "| --- | --- | --- | --- |",
    ]
    for r in m["requirements"]:
        if r["azure_evidence"]:
            lines.append(f"| {r['id']} | {r['azure_date']} | {r['azure_outcome']} | `{r['azure_evidence']}` |")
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
    parser.add_argument("--runs", type=Path, help="Explicitly reviewed index of sanitised run records")
    parser.add_argument("--runs-sha256", help="Expected SHA-256 of the reviewed index bytes")
    args = parser.parse_args(argv)
    if bool(args.runs) != bool(args.runs_sha256):
        parser.error("supply --runs and --runs-sha256 together")
    try:
        runs = pinned_json(args.runs, args.runs_sha256) if args.runs else {}
    except (OSError, ValueError) as exc:
        print(f"FAIL: invalid run index: {exc}")
        return 1

    path = (Path.cwd() / args.definition).resolve()
    status, messages, files = build(path, check_overlay.Index(), args.as_of, runs)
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
    if files and status == "VALID":
        summary = json.loads(files["manifest.json"])["maturity"]
        print("Requirement counts:", json.dumps(summary["requirements"], sort_keys=True))
        print(f"Deployment assurance: {summary['deployment']}. VALID refers to report consistency.")
    print(f"release {Path(args.definition).as_posix()}: {status}")
    return {"VALID": 0, "FAIL": 1, "BLOCKED": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
