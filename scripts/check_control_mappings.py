"""Validate the advisory pilot offline. Print views only after validation."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from check_guardrail_coverage import CONTROLS, REGISTER, control_errors
from check_pattern_standards import requirements
from repo_docs import ROOT, load_yaml, schema_errors

FOLDER = ROOT / "architecture/standards"
PILOT = FOLDER / "control-mappings/pilot.yaml"
SCHEMA = "control-mappings.schema.json"
NETWORK = {"public-access", "endpoint", "dns", "reachability"}
LOGS = {"diagnostics", "delivery"}
# The scope is a completeness check, independent of the links under review.
SCOPE = {
    "ACR-STD-002": {"endpoint", "reachability"}, "ACR-REQ-012": {"dns"},
    "ACR-STD-003": {"public-access"}, "ACR-STD-004": {"local-admin"},
    "ACR-STD-005": {"anonymous-pull"}, "ACR-STD-006": LOGS,
    "KV-STD-002": NETWORK, "KV-STD-004": {"rbac"}, "KV-STD-005": {"purge"},
    "KV-STD-011": LOGS, "BLOB-STD-001": NETWORK,
    "BLOB-STD-002": {"shared-key", "anonymous-read"},
    "BLOB-STD-003": {"secure-transfer", "tls-floor"},
}
SERVICES = {
    "ACR": ("containers/container-registry", "azurerm_container_registry"),
    "KV": ("security/key-vault", "azapi_resource"),
    "BLOB": ("data/blob-storage", "azurerm_storage_account"),
}
GUARDRAILS = {
    "public-access": "GR-001",
    "secure-transfer": "GR-002", "tls-floor": "GR-002",
}
BENCHMARK = "https://learn.microsoft.com/security/benchmark/azure/mcsb-"
PUBLICATIONS = {
    "csf": "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf",
    "sp": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf",
    "NS-2": BENCHMARK + "network-security",
    "IM-1": BENCHMARK + "identity-management",
    "LT-5": BENCHMARK + "logging-threat-detection",
}
# Reject common assertions in prose as well as invalid structured outcomes.
CLAIM = re.compile(
    r"\b(?:complian(?:t|ce)|certifi(?:ed|cation)|fully (?:met|satisfie[sd]|covered)|"
    r"(?:proves?|meets?|satisfies?) (?:every|all) (?:NIST )?controls?|(?:fully|completely) implements?|100% coverage|all controls (?:met|passed))\b", re.I
)


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate keys before PyYAML can silently discard a decision."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(node.value) != len(result):
            raise ValueError(f"duplicate YAML key near line {node.start_mark.line + 1}")
        return result


def read(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)


def standards():
    return {p.stem: load_yaml(p) for p in sorted(FOLDER.glob("*.yaml"))}


def coverage():
    return load_yaml(ROOT / REGISTER)["services"]


def index(standards):
    names = {}
    for slug, standard in standards.items():
        if standard.get("version") not in (1, 2):
            raise ValueError(f"{slug}: unsupported standard version")
        field = "requirements" if standard["version"] == 2 else "musts"
        if not standard.get(field):
            raise ValueError(f"{slug}: expected {field} for version {standard['version']}")
        for row in requirements(standard):
            for name in [row["id"], *row.get("replaces", [])]:
                if name in names:
                    raise ValueError(f"ambiguous requirement or alias {name}")
                names[name] = (slug, row)
    return names


def aligns(data, standards):
    """Optional v2 projection by canonical ID. Keep rejected and CSF links out."""
    names = index(standards)
    output = defaultdict(set)
    for mapping in data["mappings"]:
        key = names[mapping["requirement"]][1]["id"]
        values = output[key]
        for code, link in mapping["links"].items():
            framework = data["controls"][code]["framework"]
            if framework in ("sp", "mcsb") and link["contribution"] == "partial":
                prefix = "MCSB" if framework == "mcsb" else "NIST SP 800-53"
                values.add(f"{prefix} {data['frameworks'][framework]['version']} {code}")
    return {k: sorted(v) for k, v in sorted(output.items()) if v}


def catalogue_errors(data):
    expected = load_yaml(ROOT / "schemas" / SCHEMA)["properties"]["controls"]["required"]
    errors = []
    for code, item in data["controls"].items():
        if code not in expected:
            errors.append(f"unknown control {code}")
            continue
        framework = "mcsb" if code in PUBLICATIONS else "csf" if code.startswith("PR.") else "sp"
        if item["framework"] != framework or item["source"] != PUBLICATIONS.get(code, PUBLICATIONS.get(framework)):
            errors.append(f"{code}: wrong framework or source")
        clause = {"AC-2": "AC-2(f)", "SC-7": "SC-7(a)", "AU-12": "AU-12(c)"}.get(code, code)
        prefix = {"csf": "Appendix A, Protect, ", "sp": "Chapter 3, ", "mcsb": ""}
        if not (item["section"] + ",").startswith(prefix[framework] + clause + ","):
            errors.append(f"{code}: wrong source section")
        if CLAIM.search(item["section"]):
            errors.append(f"{code}: unsupported claim in source section")
    return errors


def record_errors(key, aspect, live, module):
    """Match bounded statements to the historical kit record, never to a tenant."""
    if live["status"] == "unverified":
        return []
    path = live["record"]
    if not path.startswith(f"infra/tests/azure/{module.split('/')[1]}/evidence-") or not (ROOT / path).is_file():
        return ["missing or unrelated historical record"]
    text = (ROOT / path).read_text(encoding="utf-8")
    if aspect == "delivery":
        if not path.endswith("-diagnostics.md"):
            return ["expected a diagnostics record"]
        if "`BLOCKED`" in text:
            if live["status"] != "blocked" or "inconclusive" not in live["observation"].lower():
                return ["blocked record cannot establish delivery"]
        elif live["status"] != "historical" or "| 5b | diagnostics | PASS |" not in text:
            return ["unrecognised diagnostic record"]
    elif (aspect in {"dns", "reachability", "diagnostics"} or live["status"] != "historical"
          or f"| {key} | passed" not in text):
        return ["historical record does not support this aspect"]
    return []


def guardrail_errors(services, prefix, guardrail, status):
    """The legacy registry admin check stays registered with zero encryption coverage."""
    module = SERVICES[prefix][0]
    entry = services.get(module, {}).get(guardrail, {})
    folder = "acr" if prefix == "ACR" else module.split("/")[1]
    if entry.get("status") != status or any(
        not entry.get(k, "").startswith(f"infra/policy-as-code/{directory}/{folder}/")
        or not (ROOT / entry[k]).is_file() for k, directory in CONTROLS.items()
    ):
        return [f"expected coverage status {status} and files for {module} {guardrail}"]
    errors = ["guardrail " + e for e in control_errors(guardrail, entry)]
    check_id = f"CKV_AAC_{prefix}_{guardrail[-3:]}"
    if check_id not in (ROOT / entry["checkov"]).read_text(encoding="utf-8"):
        errors.append(f"missing guardrail check {check_id}")
    return errors


def identity_files(key):
    """Bind the standard's proven_by entries to the requirement, never the old guardrail."""
    stem = key.replace("-", "_")
    suffix = {"ACR-STD-004": "admin", "ACR-STD-005": "anonymous-pull"}[key]
    policy = "infra/policy-as-code"
    return {
        "checkov": f"{policy}/checkov/acr/{stem}.py",
        "opa": f"{policy}/opa/acr/{stem}.rego",
        "opa_test": f"{policy}/opa/acr/{stem}_test.rego",
        "azure_policy": f"{policy}/azure-policy-requirements/acr/{key}-{suffix}.json",
    }


def identity_errors(key, requirement, assessment):
    errors = []
    if requirement.get("checked_by") is not None or assessment.get("check") != key:
        errors.append(f"expected {key} instead of a guardrail or another requirement")
    proofs = requirement.get("proven_by", [])
    if assessment.get("proof") not in proofs:
        errors.append("missing identity mock in proven_by")
    for engine, path in identity_files(key).items():
        if path not in proofs or not (ROOT / path).is_file():
            errors.append(f"missing identity proof {path}")
            continue
        text = (ROOT / path).read_text(encoding="utf-8")
        if engine == "azure_policy":
            try:
                if json.loads(text)["properties"]["metadata"]["requirementIds"] != [key]:
                    errors.append(f"wrong requirement in {path}")
            except (ValueError, TypeError, KeyError):
                errors.append(f"invalid requirement metadata in {path}")
        else:
            marker = "CKV_AAC_" + key.replace("-", "_") if engine == "checkov" else key
            if not re.search(rf"\b{re.escape(marker)}\b", text):
                errors.append(f"missing {marker} in {path}")
    return errors


def assessment_errors(key, row, services, requirement):
    """Check evidence bindings, never execute or infer the result of a policy."""
    prefix = key.split("-")[0]
    module, resource = SERVICES[prefix]
    aspect = row["aspect"]
    a = row["assessment"]
    impl = row["implementation"]
    live = row["live"]
    errors = record_errors(key, aspect, live, module)
    for path in (impl.get("path"), a.get("proof")):
        if path and not (ROOT / path).is_file():
            errors.append(f"missing evidence {path}")
    base = f"infra/terraform/modules/{module}"
    method = "mock"
    if aspect in GUARDRAILS:
        method = "guardrail"
        guardrail = GUARDRAILS[aspect]
        allowed = (guardrail,) if prefix == "ACR" else (None, guardrail)
        if a.get("check") != guardrail or requirement.get("checked_by") not in allowed:
            errors.append(f"expected guardrail {guardrail}")
        errors.extend(guardrail_errors(services, prefix, guardrail, "partial"))
    elif aspect in ("local-admin", "anonymous-pull"):
        method = "requirement"
        errors.extend(identity_errors(key, requirement, a))
        if aspect == "local-admin":
            errors.extend(guardrail_errors(services, prefix, "GR-002", "none"))
    elif aspect in ("rbac", "purge"):
        method = "opa"
        proof = "infra/policy-as-code/opa/key-vault/" + key.replace("-", "_") + ".rego"
        if a.get("check") != key or a.get("proof") != proof:
            errors.append("wrong requirement policy")
    elif aspect in ("reachability", "delivery") or key == "ACR-STD-006":
        method, resource, base = "none", "none", None
    elif aspect in ("endpoint", "dns"):
        if prefix != "KV":
            resource = "azurerm_private_endpoint"
        if prefix == "ACR":
            base = "infra/terraform/modules/networking/private-endpoint"
    elif aspect == "diagnostics":
        resource, base = "azurerm_monitor_diagnostic_setting", "infra/terraform/examples/key-vault"

    if a["method"] != method:
        errors.append(f"expected assessment method {method}")
    if (a["provider"], a["resource"]) != (resource.split("_")[0], resource):
        errors.append(f"unsupported provider or resource, expected {resource}")
    if impl.get("path") != (f"{base}/main.tf" if base else None):
        errors.append("wrong implementation path")
    if method in ("mock", "requirement"):
        tests = "infra/terraform/modules/management/diagnostic-setting" if aspect == "diagnostics" else base
        if a.get("proof") != f"{tests}/tests/baseline.tftest.hcl":
            errors.append("wrong mock test")
    return errors


def errors(data, standards, services):
    problems = schema_errors(data, SCHEMA, "mappings")
    if problems:
        return problems
    problems = catalogue_errors(data)
    names = index(standards)
    scope = defaultdict(set)
    for key, aspects in SCOPE.items():
        canonical = names[key][1]["id"] if key in names else key
        scope[canonical].update(aspects)
    seen, cited = set(), set()
    for row in data["mappings"]:
        ref, aspect = row["requirement"], row["aspect"]
        if ref not in names:
            problems.append(f"unknown requirement {ref}")
            continue
        slug, requirement = names[ref]
        key = requirement["id"]
        label = f"{key}/{aspect}"
        if aspect not in scope.get(key, set()):
            problems.append(f"{label}: outside pilot scope")
            continue
        if slug != SERVICES[key.split("-")[0]][0].split("/")[1]:
            problems.append(f"{label}: requirement belongs to another service")
        if (key, aspect) in seen:
            problems.append(f"{label}: duplicate aspect")
        seen.add((key, aspect))
        if CLAIM.search(str(row)):
            problems.append(f"{label}: unsupported claim")
        problems += [f"{label}: {p}" for p in assessment_errors(key, row, services, requirement)]
        if aspect == "local-admin" and "SC-8" not in row["links"]:
            problems.append(f"{label}: record the SC-8 rejection")
        for code, link in row["links"].items():
            cited.add(code)
            if code not in data["controls"]:
                problems.append(f"{label}: unknown control {code}")
            if link["contribution"] == "partial" and (
                aspect in {"dns", "reachability", "purge"}
                or (code in {"LT-5", "PR.PS-04"} and aspect not in LOGS)
                or (code in {"PR.IR-01", "NS-2", "SC-7"} and aspect not in NETWORK)
                or (code in {"AC-2", "IM-1"} and aspect not in {"local-admin", "shared-key"})
                or (code in {"AC-3", "PR.AA-05"} and aspect not in {"rbac", "anonymous-pull", "anonymous-read", "shared-key"})
                or (code == "SC-8" and aspect not in {"tls-floor", "secure-transfer"})
                or (code == "AU-12" and aspect != "delivery")
            ):
                problems.append(f"{label}: unsupported contribution to {code}")
    for key, aspects in scope.items():
        for aspect in sorted(aspects):
            if (key, aspect) not in seen:
                problems.append(f"{key}: missing aspect {aspect}")
    for code in sorted(data["controls"].keys() - cited):
        problems.append(f"{code}: missing decision")
    if problems:
        return problems
    projection = aligns(data, standards)
    for key in sorted(scope):
        values = projection.get(key, [])
        slug, requirement = names[key]
        if "aligns" in requirement and (
            standards[slug]["version"] != 2 or not values or sorted(requirement["aligns"]) != values
        ):
            problems.append(f"{key}: aligns differs from the advisory projection")
    return problems


def report(data, standards, services):
    names = index(standards)
    rows = sorted(data["mappings"], key=lambda r: (names[r["requirement"]][1]["id"], r["aspect"]))
    counts = Counter(link["contribution"] for r in rows for link in r["links"].values())
    lines = [
        "# Control mappings and gaps", "",
        f"{len(rows)} aspects with {counts['partial']} partial contributions and {counts['rejected']} rejected links.",
        f"Sources checked {data['checked_on']}. Independent human review pending.", "",
        "Partial means a conditional contribution to an objective. No current live result or approval follows.",
        "Historical records apply only to their recorded run. Azure Policy definitions have no evaluation here.",
        "", "| Requirement | Aspect | Assessment | Live evidence | Conditional links |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        key = names[row["requirement"]][1]["id"]
        a = row["assessment"]
        links = [k for k, v in sorted(row["links"].items()) if v["contribution"] == "partial"]
        lines.append(f"| {key} | {row['aspect']} | {a.get('check', a['method'])} | "
                     f"{row['live']['status']} | {', '.join(links) or 'None'} |")
    lines.extend(["", "## Publications", ""])
    for code, item in sorted(data["controls"].items()):
        f = data["frameworks"][item["framework"]]
        release = f" (catalogue {f['release']})" if "release" in f else ""
        title = f["title"] if f["title"].startswith(f["publisher"]) else f"{f['publisher']} {f['title']}"
        lines.append(f"- [{code}]({item['source']}) {title} "
                     f"{f['version']}{release}, {item['section']}")
    for row in rows:
        _, req = names[row["requirement"]]
        key = req["id"]
        a, impl, live = row["assessment"], row["implementation"], row["live"]
        check = a.get("check", a["method"])
        scope = f"{check} on `{a['resource']}`. " if check != "none" else ""
        lines += ["", f"## {key} / {row['aspect']}", "", row["objective"], "",
                  f"- **Conditions** {row['conditions']}",
                  f"- **Implementation** {impl['detail']} {impl.get('path', '')}".rstrip(),
                  f"- **Assessment** {scope}{a['detail']} {a.get('proof', '')}".rstrip()]
        if req.get("replaces"):
            lines.append("- **Aliases** " + ", ".join(req["replaces"]))
        if a["method"] == "guardrail":
            module = SERVICES[key.split("-")[0]][0]
            entry = services[module][a["check"]]
            lines.append(f"- **Coverage gaps** {entry['gaps']}")
            lines.extend(f"  - {k} `{entry[k]}`" for k in CONTROLS)
        elif a["method"] == "requirement":
            lines.append("- **Identity check** `CKV_AAC_" + key.replace("-", "_") + "`")
            lines.extend(f"  - {engine} `{path}`" for engine, path in identity_files(key).items())
            if row["aspect"] == "local-admin":
                legacy = services[SERVICES["ACR"][0]]["GR-002"]
                lines.append(f"- **Legacy administrator check** `CKV_AAC_ACR_002`. {legacy['gaps']}")
                lines.extend(f"  - {k} `{legacy[k]}`" for k in CONTROLS)
        lines += [f"- **Live evidence** {live['status']}. {live['observation']} {live.get('record', '')}".rstrip(),
                  f"- **Owner and remaining evidence** {row['owner']}. {row['remaining']}",
                  f"- **Independent review** {row['review']}", ""]
        for code, link in sorted(row["links"].items()):
            lines.append(f"- **{code}** ({link['contribution']}) {link['rationale']}")
    return "\n".join(lines) + "\n"


def proposals(data, registry):
    """Print a possible integration diff without assigning any trust state."""
    known = {r["url"] for group in ("sources", "candidates") for r in registry[group]}
    urls = {v["source"] for v in [*data["controls"].values(), *data["references"]]}
    result = defaultdict(list)
    for url in sorted(urls):
        if url in known:
            group = "check_cited_in"
        elif url.split("/")[2] in registry["source_domains"]:
            group = "proposed_candidates"
        else:
            group = "external_references"
        result[group].append({"url": url, "checked_on": data["checked_on"],
                              "cited_in": [PILOT.relative_to(ROOT).as_posix()]})
    return dict(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", default=PILOT)
    views = parser.add_mutually_exclusive_group()
    for option in ("report", "aligns", "sources"):
        views.add_argument("--" + option, action="store_true")
    args = parser.parse_args()
    try:
        inputs = read(args.file), standards(), coverage()
        problems = errors(*inputs)
        if problems:
            print("\n".join(problems), file=sys.stderr)
            return 1
        if args.report:
            print(report(*inputs), end="")
        elif args.aligns:
            print(yaml.safe_dump(aligns(*inputs[:2])), end="")
        elif args.sources:
            print(yaml.safe_dump(proposals(inputs[0], load_yaml(ROOT / "sources/registry.yaml"))), end="")
        else:
            print(f"Control mappings OK: {len(inputs[0]['mappings'])} aspects. Advisory only.")
    except (OSError, ValueError, yaml.YAMLError, KeyError, TypeError) as exc:
        print(f"Invalid mapping input: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
