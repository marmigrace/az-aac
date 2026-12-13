"""Combine an architecture model with an organisation overlay, offline.

    python scripts/check_overlay.py overlay/<name>            report only
    python scripts/check_overlay.py overlay/<name> --write    also write generated/
    python scripts/check_overlay.py overlay/<name> --check    fail if generated/ is stale

The overlay names a model under architecture/models/. The result is one of:

  VALID    every input is present and consistent. --write writes the effective
           design, a proposed Terraform variables file, the policy and
           exception manifest, a CALM export and an evidence page.
  BLOCKED  a value, decision or approval is missing, or the approved setting
           is incompatible with the plan policy.
           Nothing is written. No value is defaulted.
  FAIL     something is wrong: an unknown ID, a contradiction, an expired
           exception, a weakened setting with no approved exception, or a
           relationship the Terraform root cannot build.

Exit codes: 0 VALID, 1 FAIL, 2 BLOCKED.

It never runs Terraform or calls Azure. The variables file is a proposal for a
person to review, plan and apply. It cannot tell that an approval is genuine,
only that one is recorded. It cannot prove anything about a deployed platform.
"""

import argparse
import datetime
import hashlib
import ipaddress
import json
import re
import sys
from pathlib import Path

from check_pattern_standards import requirements
from repo_docs import ROOT, load_yaml, schema_errors

MODELS = ROOT / "architecture/models"
STANDARDS = ROOT / "architecture/standards"
GUARDRAILS = STANDARDS / "all-resources"
DECISIONS = STANDARDS / "decisions"
OPA = ROOT / "infra/policy-as-code/opa"
TBD = "TBD"
GUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
# GR-003 minimum tag set, as enforced by the VNet module and its policy controls.
REQUIRED_TAGS = ("cost_centre", "owner", "environment", "data_classification")
# What each Terraform root can build: (relationship-type, source role, destination role).
SUPPORTED = {
    "infra/terraform/environments/reference-landing-zone": {("connects", "hub", "spoke")},
}
# Node shapes each Terraform root can render: (node-type, role), and how many of each.
RENDERABLE = {
    "infra/terraform/environments/reference-landing-zone": {("network", "hub"): (1, 1), ("network", "spoke"): (1, None)},
}
# Peering settings: (overlay key, requirement it weakens, what the model must hold to allow it).
WEAKENING = {
    "allow_forwarded_traffic": ("HUB-STD-007", "a hub firewall or appliance"),
    "allow_gateway_transit": ("HUB-STD-008", "a hub gateway"),
    "use_remote_gateways": ("HUB-STD-008", "a hub gateway"),
}
# Requirements this script checks at design time, before any plan.
DESIGN_CHECKS = {
    "GR-003": "tag values are in the catalogue",
    "HUB-STD-001": "address plan approved, one allocation per network, no overlaps",
    "HUB-STD-003": "no spoke-to-spoke flow without a hub appliance",
    "HUB-STD-007": "forwarded traffic off on every peering, even with a recorded exception",
    "HUB-STD-008": "gateway transit off, as no gateway exists",
    "HUB-STD-013": "a primary region is set (one hub per region is not checked)",
    "VNET-STD-001": "no overlap between the model's own networks",
    "VNET-REQ-002": "an approved flow matrix with evidence",
    "VNET-REQ-003": "each range is a canonical prefix",
    "VNET-REQ-004": "address plan approved, with an owner role per range",
    "VNET-REQ-006": "tag values are in the catalogue",
    "VNET-REQ-012": "ranges do not overlap or repeat",
    "HUB-STD-023": "an owner role for the hub and each spoke",
    "HUB-STD-024": "an approved flow matrix with evidence",
}
NOTICE = (
    "SYNTHETIC. Every value, owner and approval here is invented. "
    "Do not deploy it or treat it as evidence."
)
GENERATED = (
    "effective-design.json",
    "terraform.tfvars.json",
    "policy-manifest.json",
    "architecture.calm.json",
    "evidence.md",
)


class Index:
    """IDs and records the repository already holds. Built once per run."""

    def __init__(self, root=ROOT):
        self.root = root
        self.requirements = {}
        self.review_by = {}
        for path in sorted((root / "architecture/standards").glob("*.yaml")):
            standard = load_yaml(path)
            rel = path.relative_to(root).as_posix()
            musts = {row["id"] for row in [*standard.get("musts", []), *standard.get("also_required", [])]}
            for row in requirements(standard):
                self.requirements[row["id"]] = {
                    "standard": rel,
                    "level": row.get("level") or ("must" if row["id"] in musts else "should"),
                    "statement": row.get("statement") or row.get("must") or row.get("requirement") or "",
                    "set_by": row.get("set_by"),
                    "proven_by": row.get("proven_by") or [],
                    "waf": row.get("waf") or [],
                    "gap": row.get("gap"),
                }
            if standard.get("review_by"):
                self.review_by[rel] = str(standard["review_by"])
        for path in sorted((root / "architecture/standards/all-resources").glob("GR-*.md")):
            gid = path.name[:6]
            self.requirements[gid] = {
                "standard": path.relative_to(root).as_posix(),
                "level": "must",
                "statement": path.stem[7:].replace("-", " ").capitalize(),
                "set_by": None,
                "proven_by": [],
                "gap": None,
            }
        self.adrs = {
            f"ADR-{p.name[:4]}" for p in (root / "architecture/standards/decisions").glob("[0-9][0-9][0-9][0-9]-*.md")
        } - {"ADR-0000"}
        coverage = load_yaml(root / "architecture/resource-coverage.yaml")["resources"]
        self.capabilities = {row["name"]: row for row in coverage}
        self.module_standard = {
            row["module"].removeprefix("infra/terraform/modules/"): row["standard"]
            for row in coverage if row.get("module") and row.get("standard")
        }
        self.guardrails = load_yaml(root / "architecture/standards/all-resources/coverage.yaml")["services"]
        self.base_prefixes = {rid.split("-")[0] for rid in self.requirements}

    def controls_named(self, rid):
        """Requirement-named policy controls, such as opa/vnet/HUB_STD_002.rego."""
        name = rid.replace("-", "_") + ".rego"
        return sorted(p.relative_to(self.root).as_posix() for p in (self.root / "infra/policy-as-code/opa").rglob(name))


def parse_date(text):
    try:
        return datetime.date.fromisoformat(str(text))
    except ValueError:
        return None


def is_tbd(value):
    if value is None or value == "" or value == [] or value == {}:
        return True
    if isinstance(value, str):
        return value.strip().upper() == TBD or "[your:" in value
    if isinstance(value, list):
        return any(is_tbd(v) for v in value)
    return False


def check_model(model, index):
    """Problems that make the model itself unusable. All are failures."""
    fails = schema_errors(model, "architecture-model.schema.json", "model")
    if fails:
        return fails
    for key in ("standard", "pattern", "terraform_root"):
        if not (index.root / model[key]).exists():
            fails.append(f"model: {key} {model[key]} does not exist")
    if model["capability"] not in index.capabilities:
        fails.append(f"model: capability {model['capability']!r} is not in architecture/resource-coverage.yaml")
    for adr in model["mandatory_decisions"]:
        if adr not in index.adrs:
            fails.append(f"model: unknown decision {adr}")
    boundaries = [b["unique-id"] for b in model["trust_boundaries"]]
    nodes = {n["unique-id"]: n for n in model["nodes"]}
    ids = boundaries + [n["unique-id"] for n in model["nodes"]] + [r["unique-id"] for r in model["relationships"]]
    for uid in sorted({u for u in ids if ids.count(u) > 1}):
        fails.append(f"model: unique-id {uid} is used more than once")
    for node in model["nodes"]:
        if node["trust_boundary"] not in boundaries:
            fails.append(f"model: node {node['unique-id']} is in unknown trust boundary {node['trust_boundary']}")
        if node.get("module") and node["module"] not in index.guardrails:
            fails.append(f"model: node {node['unique-id']} names module {node['module']}, which has no guardrail coverage entry")
    shapes = RENDERABLE.get(model["terraform_root"], {})
    for node in model["nodes"]:
        if (node["node-type"], node["role"]) not in shapes:
            fails.append(
                f"model: node {node['unique-id']} is a {node['node-type']} {node['role']}, which "
                f"{model['terraform_root']} cannot build"
            )
    for (kind, role), (low, high) in shapes.items():
        count = sum(1 for n in model["nodes"] if (n["node-type"], n["role"]) == (kind, role))
        if count < low or (high is not None and count > high):
            fails.append(f"model: {model['terraform_root']} needs {low} to {high or 'any number of'} {role} nodes, found {count}")
    assigned = set(in_scope(model))
    skipped = model.get("out_of_scope") or {}
    linked = {model["standard"]} | {index.module_standard.get(n.get("module")) for n in model["nodes"]} - {None}
    for rid, rec in sorted(index.requirements.items()):
        if rec["standard"] in linked and rec["level"] == "must" and rid not in assigned and rid not in skipped:
            fails.append(f"model: must {rid} in {rec['standard']} is neither assigned to a node nor listed in out_of_scope")
    for rid in sorted(skipped):
        if rid in assigned:
            fails.append(f"model: {rid} is both assigned and listed in out_of_scope")
        elif rid not in index.requirements:
            fails.append(f"model: out_of_scope lists unknown requirement {rid}")
    supported = SUPPORTED.get(model["terraform_root"], set())
    for rel in model["relationships"]:
        ends = [nodes.get(rel["source"]), nodes.get(rel["destination"])]
        if None in ends:
            fails.append(f"model: relationship {rel['unique-id']} names a node that does not exist")
            continue
        shape = (rel["relationship-type"], ends[0]["role"], ends[1]["role"])
        if shape not in supported:
            fails.append(
                f"model: unsupported relationship {rel['unique-id']}: {shape[0]} from a {shape[1]} to a {shape[2]}. "
                f"{model['terraform_root']} builds only {sorted(supported) or 'nothing'}"
            )
    for item in [*model["nodes"], *model["relationships"]]:
        for rid in item["requirements"]:
            if rid not in index.requirements:
                fails.append(f"model: {item['unique-id']} cites unknown requirement {rid}")
    return fails


def in_scope(model):
    """{requirement id: [unique-ids it applies to]} for the model."""
    scope = {}
    for item in [*model["nodes"], *model["relationships"]]:
        for rid in item["requirements"]:
            scope.setdefault(rid, []).append(item["unique-id"])
    return scope


def check_overlay(model, overlay, index, as_of):
    """Return (fails, blocks, active exceptions by requirement id)."""
    fails, blocks = [], []
    scope = in_scope(model)
    nodes = {n["unique-id"]: n for n in model["nodes"]}

    text = json.dumps(overlay)
    if GUID.search(text) or "/subscriptions/" in text.lower():
        fails.append("overlay: holds a GUID or /subscriptions/ path. Never record subscription, tenant or resource IDs")
    if not overlay.get("synthetic") and "SYNTHETIC" in text:
        fails.append("overlay: says SYNTHETIC in a value but synthetic is not true. Replace the invented evidence")
    if overlay.get("model") != model["id"]:
        fails.append(f"overlay: model is {overlay.get('model')!r}, expected {model['id']!r}")
    if is_tbd(overlay.get("organisation")):
        blocks.append("organisation: name the organisation")
    if is_tbd((overlay.get("regions") or {}).get("primary")):
        blocks.append("regions.primary: needed for every node (HUB-STD-013)")
    if is_tbd((overlay.get("decision_owners") or {}).get("network")):
        blocks.append("decision_owners.network: name the network owner role (HUB-STD-023)")

    # Tags: every GR-003 key needs a value, and the value must be in the catalogue.
    catalogue = overlay.get("tag_catalogue") or {}
    tags = overlay.get("platform_tags") or {}
    for key in sorted(set(tags) - set(catalogue)):
        fails.append(f"contradiction: platform_tags.{key} has no tag_catalogue entry")
    for key in REQUIRED_TAGS:
        if is_tbd(tags.get(key)):
            blocks.append(f"platform_tags.{key}: needs a value (GR-003)")
        elif tags[key] not in (catalogue.get(key) or []):
            fails.append(f"contradiction: platform_tags.{key} is {tags[key]!r}, which is not in tag_catalogue.{key}")

    # Address plan: approved, one allocation per network node, no overlaps.
    plan = overlay.get("address_plan") or {}
    if plan.get("status") != "approved":
        blocks.append(f"address_plan.status is {plan.get('status', TBD)!r}: approve the plan before peering (HUB-STD-001)")
    allocations = {}
    for row in plan.get("allocations") or []:
        if row["node"] not in nodes:
            fails.append(f"contradiction: address_plan allocates {row['node']}, which is not a node in {model['id']}")
        elif row["node"] in allocations:
            fails.append(f"contradiction: address_plan allocates {row['node']} more than once")
        else:
            allocations[row["node"]] = row
    networks = []
    for uid, node in nodes.items():
        if node["node-type"] != "network":
            continue
        row = allocations.get(uid)
        if row is None:
            blocks.append(f"address_plan.allocations: no allocation for {uid} (HUB-STD-001)")
            continue
        for field in ("name", "resource_group", "address_space", "owner_role"):
            if is_tbd(row.get(field)):
                blocks.append(f"address_plan.allocations[{uid}].{field}: needs a value (HUB-STD-001, HUB-STD-023)")
        if not is_tbd(row.get("address_space")):
            for cidr in row["address_space"]:
                try:
                    networks.append((uid, ipaddress.ip_network(cidr, strict=True)))
                except ValueError:
                    fails.append(f"address_plan.allocations[{uid}]: {cidr!r} is not a valid network prefix")
    for i, (a_uid, a_net) in enumerate(networks):
        for b_uid, b_net in networks[i + 1 :]:
            if a_net.overlaps(b_net):
                fails.append(f"contradiction: {a_uid} {a_net} overlaps {b_uid} {b_net} (HUB-STD-001)")

    # Flow matrix: approved before peering, and only paths the model can carry.
    matrix = overlay.get("flow_matrix") or {}
    if matrix.get("status") != "approved" or is_tbd(matrix.get("evidence")):
        blocks.append("flow_matrix: needs status approved and evidence before any spoke is peered (HUB-STD-024)")
    for flow in matrix.get("flows") or []:
        ends = [nodes.get(flow["from"]), nodes.get(flow["to"])]
        if None in ends:
            fails.append(f"contradiction: flow {flow['from']} -> {flow['to']} names a node that is not in {model['id']}")
        elif is_tbd(flow["ports"]):
            blocks.append(f"flow_matrix: flow {flow['from']} -> {flow['to']} has TBD ports (HUB-STD-024)")
        elif {e["role"] for e in ends} == {"spoke"}:
            fails.append(
                f"contradiction: flow {flow['from']} -> {flow['to']} is spoke to spoke. It needs a path through "
                f"a hub firewall or appliance, which {model['id']} does not include (HUB-STD-003, HUB-STD-005)"
            )

    # Decisions: mandatory ADRs accepted with evidence. Duplicates contradict.
    seen = {}
    for row in overlay.get("adr_decisions") or []:
        if row["adr"] not in index.adrs:
            fails.append(f"adr_decisions: unknown decision {row['adr']}")
        if row["adr"] in seen:
            fails.append(f"contradiction: {row['adr']} is recorded more than once")
        seen[row["adr"]] = row
    for adr in model["mandatory_decisions"]:
        row = seen.get(adr)
        if row is None or row["decision"] == "pending":
            blocks.append(f"{adr}: pending. {model['id']} needs this decision accepted")
        elif row["decision"] == "rejected":
            fails.append(f"{adr}: rejected. {model['id']} depends on it and has no alternative design")
        elif any(is_tbd(row.get(k)) for k in ("decided_by_role", "date", "evidence")):
            blocks.append(f"{adr}: accepted, but decided_by_role, date or evidence is missing")
        elif parse_date(row["date"]) is None or parse_date(row["date"]) > as_of:
            fails.append(f"{adr}: decision date {row['date']} is not a real date on or before {as_of}")

    # Exceptions: known target, approved, in date, compensated if it relaxes a must.
    active = {}
    ids = [e["id"] for e in overlay.get("exceptions") or []]
    for eid in sorted({i for i in ids if ids.count(i) > 1}):
        fails.append(f"exceptions: {eid} is used more than once")
    for exc in overlay.get("exceptions") or []:
        eid, target = exc["id"], exc["applies_to"]
        if target not in index.requirements:
            fails.append(f"exceptions: {eid} applies to unknown requirement {target}")
            continue
        # Every exception is checked, even one for a requirement this model does
        # not assign. Only an in-scope one changes the effective design.
        due = parse_date(exc["review_by"])
        if is_tbd(exc["approval_evidence"]):
            blocks.append(f"exceptions: {eid} has no approval evidence, so {target} still applies in full")
        elif due is None:
            blocks.append(f"exceptions: {eid} has no review_by date")
        elif due < as_of:
            fails.append(f"exceptions: {eid} expired on {due}. Renew or remove it ({target} applies again)")
        elif index.requirements[target]["level"] == "must" and is_tbd(exc.get("compensating_control")):
            fails.append(f"exceptions: {eid} relaxes must requirement {target} with no compensating_control")
        elif target in scope:
            active[target] = exc

    # Settings that weaken a should requirement need an approved exception.
    for key, value in (overlay.get("peering") or {}).items():
        if not value:
            continue
        rid, needs = WEAKENING[key]
        if key != "allow_forwarded_traffic":
            fails.append(f"contradiction: peering.{key} is true, but {model['id']} has no hub gateway and the root creates none ({rid})")
        elif rid not in active:
            fails.append(f"weakening: peering.{key} is true with no active exception to {rid}. It needs {needs}")
        else:
            blocks.append(
                f"peering.{key}: {rid} exception {active[rid]['id']} is recorded, but the root "
                "sets both directions for every spoke and the plan policy requires false. "
                "Keep forwarding off. No inputs generated."
            )

    # Extra requirements must not reuse a base prefix.
    extra = [r["id"] for r in overlay.get("extra_requirements") or []]
    for rid in sorted(set(extra)):
        if rid.split("-")[0] in index.base_prefixes:
            fails.append(f"extra_requirements: {rid} reuses a base prefix. Use your own, such as ORG-REQ-001")
        if extra.count(rid) > 1:
            fails.append(f"extra_requirements: {rid} is used more than once")
    return fails, sorted(set(blocks)), active


def exception_status(rid, exc, overlay):
    text = f"excepted by {exc['id']} until {exc['review_by']}"
    settings = [k for k, (r, _) in WEAKENING.items() if r == rid and (overlay.get("peering") or {}).get(k)]
    if settings:
        return f"{text}. Turns on {', '.join(settings)}"
    return f"{text}. Recorded only: the generated inputs do not change"


def policy_controls(rid, model, index):
    """Plan-time and Azure Policy controls for a requirement, for the model's modules only."""
    if rid.startswith("GR-"):
        found = []
        for module in sorted({n["module"] for n in model["nodes"] if n.get("module")}):
            entry = index.guardrails[module].get(rid) or {}
            # A legacy path can remain for history without proving this guardrail.
            if entry.get("status") not in ("partial", "implemented"):
                continue
            found += [entry[k] for k in ("checkov", "opa", "azure_policy") if entry.get(k)]
        return found
    return index.controls_named(rid)


def sha256(path):
    """Of the text with LF line endings, so a CRLF checkout gives the same value."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def effective(model, overlay, index, active, model_path, overlay_path):
    """The generated files, as {name: text}. Same inputs, same bytes."""
    nodes = {n["unique-id"]: n for n in model["nodes"]}
    alloc = {r["node"]: r for r in overlay["address_plan"]["allocations"]}
    location = overlay["regions"]["primary"]
    tags = {k: overlay["platform_tags"][k] for k in sorted(overlay["platform_tags"])}
    peering = {k: bool((overlay.get("peering") or {}).get(k, False)) for k in sorted(WEAKENING)}
    capability = index.capabilities[model["capability"]]

    resolved = []
    for uid, node in nodes.items():
        row = alloc[uid]
        resolved.append({
            "unique-id": uid,
            "role": node["role"],
            "trust_boundary": node["trust_boundary"],
            "name": row["name"],
            "resource_group": row["resource_group"],
            "address_space": row["address_space"],
            "owner_role": row["owner_role"],
            "location": location,
        })

    reqs = []
    for rid, applies in sorted(in_scope(model).items()):
        rec = index.requirements[rid]
        exc = active.get(rid)
        reqs.append({
            "id": rid,
            "level": rec["level"],
            "statement": rec["statement"],
            "applies_to": applies,
            "source": rec["standard"],
            "set_by": rec["set_by"],
            "proven_by": rec["proven_by"],
            "policy_controls": policy_controls(rid, model, index),
            "design_check": DESIGN_CHECKS.get(rid),
            "status": exception_status(rid, exc, overlay) if exc else "applies",
        })

    review_dates = [index.review_by.get(model["standard"])] + [e["review_by"] for e in active.values()]
    design = {
        "generated_by": "scripts/check_overlay.py",
        "notice": NOTICE if overlay.get("synthetic") else "Proposed design. A person reviews it before any plan or apply.",
        "model": {"id": model["id"], "version": model["version"], "path": model_path, "sha256": sha256(index.root / model_path)},
        "overlay": {"organisation": overlay["organisation"], "path": overlay_path, "sha256": sha256(index.root / overlay_path)},
        "valid_until": min(d for d in review_dates if d),
        "capability": {
            "name": model["capability"],
            "azure_proof": capability.get("azure_proof"),
            "standard": model["standard"],
            "pattern": model["pattern"],
            "terraform_root": model["terraform_root"],
        },
        "decisions": [d for d in overlay["adr_decisions"] if d["adr"] in model["mandatory_decisions"]],
        "nodes": resolved,
        "relationships": model["relationships"],
        "peering": peering,
        "requirements": reqs,
        "exceptions": [active[k] for k in sorted(active)],
        "out_of_scope": [
            {"id": rid, "level": index.requirements[rid]["level"], "reason": why}
            for rid, why in sorted((model.get("out_of_scope") or {}).items())
        ],
        "extra_requirements": overlay.get("extra_requirements") or [],
        "not_enforced": [
            "Nothing here is deployed, planned or checked in Azure by this script.",
            "Recorded approvals and evidence are not verified as genuine.",
            "Requirements without a set_by or policy control are enforced only by the runbook and review.",
        ],
    }

    hub = next(n for n in resolved if n["role"] == "hub")
    tfvars = {
        "location": location,
        "tags": tags,
        "hub": {"name": hub["name"], "resource_group_name": hub["resource_group"], "address_space": hub["address_space"]},
        "spokes": {
            n["unique-id"]: {"name": n["name"], "resource_group_name": n["resource_group"], "address_space": n["address_space"]}
            for n in resolved if n["role"] == "spoke"
        },
        "peering_allow_forwarded_traffic": peering["allow_forwarded_traffic"],
        "peering_allow_gateway_transit": peering["allow_gateway_transit"],
        "peering_use_remote_gateways": peering["use_remote_gateways"],
    }

    modules = sorted({n["module"] for n in model["nodes"] if n.get("module")})
    manifest = {
        "notice": design["notice"],
        "assignment": "The adopting organisation assigns Azure Policy definitions and creates any exemption. This repository assigns nothing.",
        "guardrails": {
            module: {
                gid: {**entry, "exception": active[gid]["id"] if gid in active else None}
                for gid, entry in sorted(index.guardrails[module].items())
            }
            for module in modules
        },
        "requirement_controls": {r["id"]: r["policy_controls"] for r in reqs if r["policy_controls"]},
        "exemptions_needed": [
            {"exception": e["id"], "guardrail": k, "review_by": e["review_by"]}
            for k, e in sorted(active.items()) if k.startswith("GR-")
        ],
    }

    files = {
        "effective-design.json": design,
        "terraform.tfvars.json": tfvars,
        "policy-manifest.json": manifest,
        "architecture.calm.json": calm(model, design),
    }
    out = {name: json.dumps(data, indent=2, sort_keys=True) + "\n" for name, data in files.items()}
    out["evidence.md"] = evidence_page(design)
    return out


def calm(model, design):
    """The effective design as a FINOS CALM 1.2 architecture document."""
    by_id = {n["unique-id"]: n for n in design["nodes"]}
    reqs = {r["id"]: r for r in design["requirements"]}

    def requirement_metadata(rids):
        # CALM controls expect a JSON Schema per requirement at requirement-url. The
        # standards are YAML rows, not schemas, so requirement IDs go in metadata.
        return [{"requirements": [
            {"id": rid, "source": reqs[rid]["source"], "status": reqs[rid]["status"]} for rid in rids
        ]}]

    nodes = [
        {"unique-id": b["unique-id"], "node-type": "system", "name": b["unique-id"], "description": b["description"]}
        for b in model["trust_boundaries"]
    ]
    for node in model["nodes"]:
        r = by_id[node["unique-id"]]
        nodes.append({
            "unique-id": node["unique-id"],
            "node-type": node["node-type"],
            "name": r["name"],
            "description": f"{node['role']} network, {', '.join(r['address_space'])}, owner {r['owner_role']}",
            "metadata": requirement_metadata(node["requirements"]),
        })
    relationships = [
        {
            "unique-id": rel["unique-id"],
            "description": "Virtual network peering in both directions",
            "relationship-type": {rel["relationship-type"]: {
                "source": {"node": rel["source"]}, "destination": {"node": rel["destination"]},
            }},
            "metadata": requirement_metadata(rel["requirements"]),
        }
        for rel in model["relationships"]
    ]
    for boundary in model["trust_boundaries"]:
        members = [n["unique-id"] for n in model["nodes"] if n["trust_boundary"] == boundary["unique-id"]]
        if members:
            relationships.append({
                "unique-id": f"{boundary['unique-id']}-boundary",
                "description": f"Nodes inside the {boundary['unique-id']} trust boundary",
                "relationship-type": {"deployed-in": {"container": boundary["unique-id"], "nodes": members}},
            })
    return {
        "$schema": "https://calm.finos.org/release/1.2/meta/calm.json",
        "unique-id": f"{model['id']}-effective",
        "name": f"{model['name']} (effective design)",
        "description": design["notice"],
        "nodes": nodes,
        "relationships": relationships,
        "metadata": [{"generated_by": design["generated_by"], "model_sha256": design["model"]["sha256"]}],
    }


def evidence_page(design):
    cap = design["capability"]
    proof = cap["azure_proof"]
    proof_text = (
        f"Azure PASS on {proof['date']} for the capability as a whole: [{proof['evidence']}](../../../{proof['evidence']})"
        if proof else "None. No Azure test run has passed for this capability."
    )
    lines = [
        "<!-- Generated by scripts/check_overlay.py --write. Do not edit. -->",
        "",
        f"# Effective design evidence: {design['model']['id']} for {design['overlay']['organisation']}",
        "",
        f"> {design['notice']}",
        "",
        f"Review by {design['valid_until']}, the earliest review date among the standard and the applied exceptions.",
        "The check fails when an exception expires. The standard's date is informational here.",
        "",
        f"- Capability: {cap['name']}",
        f"- Latest Azure proof: {proof_text}",
        f"- Terraform root: `{cap['terraform_root']}`. Proposed inputs: `terraform.tfvars.json` (add `subscription_id` at run time).",
        "",
        "An Azure proof is for the capability's test kit at the time of the run. It does not cover this",
        "organisation's values or any later change to the module or root.",
        "",
        "| Requirement | Level | Applies to | Design check | Set by or proven by (offline) | Policy controls | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in design["requirements"]:
        controls = "<br>".join(f"`{c}`" for c in r["policy_controls"]) or "none"
        proof = [r["set_by"]] if r["set_by"] else r["proven_by"]
        proof = "<br>".join(f"`{p}`" for p in proof) or "none recorded"
        lines.append(
            f"| {r['id']} | {r['level']} | {', '.join(r['applies_to'])} | {r['design_check'] or 'none'} "
            f"| {proof} | {controls} | {r['status']} |"
        )
    lines += [
        "",
        "## Musts this model does not assign",
        "",
        "They still apply. The runbook or a workload pattern carries them.",
        "",
        "| Requirement | Reason |",
        "| --- | --- |",
    ] + [f"| {r['id']} | {r['reason']} |" for r in design["out_of_scope"]]
    lines += ["", "## What this does not prove", ""] + [f"- {t}" for t in design["not_enforced"]]
    return "\n".join(lines) + "\n"


def evaluate(overlay_dir, index, as_of):
    """Return (status, messages, generated files or None)."""
    overlay_path = Path(overlay_dir) / "organisation.yaml"
    overlay = load_yaml(overlay_path)
    fails = schema_errors(overlay, "organisation-overlay.schema.json", "overlay")
    if fails:
        return "FAIL", fails, None
    if not overlay.get("model"):
        return "BLOCKED", ["model: name the architecture model this overlay configures"], None
    model_path = MODELS / f"{overlay['model']}.yaml"
    if not model_path.exists():
        return "FAIL", [f"model: {overlay['model']} is not in architecture/models/"], None
    model = load_yaml(model_path)
    fails = check_model(model, index)
    if fails:
        return "FAIL", fails, None
    fails, blocks, active = check_overlay(model, overlay, index, as_of)
    if fails:
        return "FAIL", fails + blocks, None
    if blocks:
        return "BLOCKED", blocks, None
    rel = lambda p: p.resolve().relative_to(index.root).as_posix()  # noqa: E731
    return "VALID", [], effective(model, overlay, index, active, rel(model_path), rel(overlay_path))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("overlay", help="overlay directory, such as overlay/synthetic")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="write <overlay>/generated/ when valid")
    mode.add_argument("--check", action="store_true", help="fail if <overlay>/generated/ is out of date")
    parser.add_argument("--as-of", type=datetime.date.fromisoformat, default=datetime.date.today(),
                        help="date for exception expiry, default today")
    args = parser.parse_args(argv)

    overlay_dir = (Path.cwd() / args.overlay).resolve()
    status, messages, files = evaluate(overlay_dir, Index(), args.as_of)
    for message in messages:
        print(f"{'BLOCKED' if status == 'BLOCKED' else 'FAIL'}: {message}")
    target = overlay_dir / "generated"
    if status == "VALID" and args.write:
        target.mkdir(exist_ok=True)
        for name, text in files.items():
            (target / name).write_text(text, encoding="utf-8")
        print(f"wrote {len(files)} files to {target.relative_to(ROOT)}")
    elif status == "VALID" and args.check:
        stale = [n for n, t in files.items() if not (target / n).exists() or (target / n).read_text(encoding="utf-8") != t]
        extra = sorted(p.name for p in target.glob("*") if p.name not in files) if target.exists() else []
        for name in stale + extra:
            print(f"FAIL: {target.relative_to(ROOT)}/{name} is out of date. Run with --write")
        if stale or extra:
            status = "FAIL"
    print(f"overlay {Path(args.overlay).as_posix()}: {status}")
    return {"VALID": 0, "FAIL": 1, "BLOCKED": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
