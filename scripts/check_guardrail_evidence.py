"""Check an independently reviewed release packet offline. Never authorise an apply."""
import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

from repo_docs import ROOT, load_unique_yaml, schema_errors

PROFILE = "architecture/standards/all-resources/assessment.yaml"
LEVELS = ("passed_offline", "observed_in_azure", "verified_end_to_end")


@lru_cache(maxsize=1)
def profile():
    data = load_unique_yaml(ROOT / PROFILE)
    errors = schema_errors(data, "guardrail-assessment.schema.json", PROFILE)
    if errors:
        raise ValueError("invalid guardrail profile: " + errors[0])
    return data


def scope(module, ai):
    if (not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", module)
            or not (ROOT / "infra/terraform/modules" / module / "main.tf").is_file()):
        raise ValueError("unknown module")
    p = profile()
    return {**p["platform"], **(p["ai"] if ai or module.startswith("ai/") else {})}


def template(module, revision, target, ai=False):
    if not re.fullmatch("[0-9a-f]{40}", revision) or not re.fullmatch("[0-9a-f]{64}", target):
        raise ValueError("supply the full revision and target SHA-256")
    records = {
        key: {"status": "not_tested", "observed": "", "expires": "", "reviewer": "",
              "sha256": "", "checks": dict.fromkeys(item["checks"])}
        for key, item in scope(module, ai).items()
    }
    return {"revision": revision, "module": module, "target_sha256": target, "records": records}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def invalid_number(value):
    raise ValueError("non-finite JSON number")


def read_packet(text):
    value = json.loads(text, object_pairs_hook=unique, parse_constant=invalid_number)
    if not isinstance(value, dict) or not value:
        raise ValueError("expected a non-empty JSON object")
    return value


def problems(report, root, module, revision, target, today, ai=False):
    expected = template(module, revision, target, ai)
    rules = scope(module, ai)
    if (not isinstance(report, dict) or report.keys() != expected.keys()
            or any(report[k] != expected[k] for k in ("revision", "module", "target_sha256"))):
        return ["packet does not match the requested scope"]
    records = report["records"]
    if not isinstance(records, dict) or records.keys() != rules.keys():
        return ["missing or extra controls"]
    errors = []
    for key, item in rules.items():
        record = records[key]
        if not isinstance(record, dict) or record.keys() != expected["records"][key].keys():
            errors.append(f"{key}: incomplete or extra fields")
            continue
        status = record["status"]
        if status not in LEVELS or LEVELS.index(status) < LEVELS.index(item["minimum"]):
            errors.append(f"{key}: requires {item['minimum']}")
        checks = record["checks"]
        if (not isinstance(checks, dict) or set(checks) != set(item["checks"])
                or not all(result is True for result in checks.values())):
            errors.append(f"{key}: missing, unexpected or unsuccessful check")
        if not isinstance(record["reviewer"], str) or not record["reviewer"].strip():
            errors.append(f"{key}: missing reviewer")
        try:
            observed, expires = (date.fromisoformat(record[k]) for k in ("observed", "expires"))
            if observed.isoformat() != record["observed"] or expires.isoformat() != record["expires"]:
                raise ValueError
            if not observed <= today < expires:
                errors.append(f"{key}: evidence expired or from the future")
        except (TypeError, ValueError):
            errors.append(f"{key}: invalid dates")
        path = root / (key + ".json")
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != record["sha256"]:
                raise ValueError
            proof = read_packet(content.decode("utf-8"))
            observations = proof.pop("observations", None)
            if proof != {"control": key, "revision": revision, "module": module,
                         "target_sha256": target, "status": status, "observed": record["observed"]}:
                raise ValueError
            if (not isinstance(observations, dict) or set(observations) != set(item["checks"])
                    or not all(isinstance(v, str) and v.strip() for v in observations.values())):
                raise ValueError
        except (OSError, ValueError):
            errors.append(f"{key}: missing, invalid or changed evidence file")
    return errors


def main(argv=None, today=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, nargs="?")
    parser.add_argument("--module", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--target-sha256", required=True)
    parser.add_argument("--ai", action="store_true", help="include AI checks for a non-AI module")
    parser.add_argument("--template", action="store_true")
    parser.add_argument("--packet-sha256", help="digest from the independent review record")
    args = parser.parse_args(argv)
    try:
        if args.template:
            if args.packet or args.packet_sha256:
                raise ValueError("choose template output or packet validation")
            print(json.dumps(template(args.module, args.revision, args.target_sha256, args.ai), indent=2))
            return 0
        if not args.packet or args.packet.is_symlink() or not args.packet.is_file():
            raise ValueError("supply a regular packet file")
        data = args.packet.read_bytes()
        if hashlib.sha256(data).hexdigest() != args.packet_sha256:
            raise ValueError("missing or mismatched independent packet digest")
        errors = problems(read_packet(data.decode("utf-8")), args.packet.parent, args.module,
                          args.revision, args.target_sha256, today or datetime.now(timezone.utc).date(), args.ai)
    except (ValueError, OSError) as exc:
        errors = [str(exc)]
    if errors:
        print("BLOCKED", *errors, sep="\n", file=sys.stderr)
        return 1
    print("Packet checks passed. Verify contents, reviewer authority and scope independently.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
