"""Validate offline candidate mappings, never run an external skill or contact Azure."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
RECORD = "architecture/assurance/external-skills/event-hubs.yaml"
SCHEMA = "schemas/external-azure-skill-pilot.schema.json"


def safe_relative(value):
    path = PurePosixPath(value)
    return bool(path.parts) and not path.is_absolute() and str(path) == value and ".." not in path.parts and "\\" not in value


def validate(record, schema, marks, path_exists):
    errors = [f"schema: {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
              for e in jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).iter_errors(record)]
    if errors:
        return errors
    if record["reviewed_requirements"] != marks:
        errors.append("Resource requirements changed since the candidate comparison")
    seen = set()
    dispositions = set()
    for row in record["findings"]:
        name = row["id"]
        if name in seen:
            errors.append(f"{name}: duplicate finding")
        seen.add(name)
        dispositions.add(row["disposition"])
        if not set(row["requirements"]) <= marks.keys():
            errors.append(f"{name}: unknown requirement")
        if row["disposition"] in {"reject-conflict", "reject-live", "adapt-offline"} and not row["requirements"]:
            errors.append(f"{name}: missing existing requirement mapping")
        for path in row["evidence_paths"]:
            if not safe_relative(path) or not path_exists(path):
                errors.append(f"{name}: missing or unsafe evidence path")
    if not {"reject-conflict", "reject-live", "source-gap", "out-of-scope"} <= dispositions:
        errors.append("Missing conflict, live-action, source-gap or service-boundary disposition")
    return errors


def lock_errors(record, lock_bytes):
    if hashlib.sha256(lock_bytes).hexdigest() != record["public_lock"]["sha256"]:
        return ["Reviewed public lock digest mismatch"]
    try:
        lock = json.loads(lock_bytes)
        upstream = record["upstream"]
        entry = lock["skills"][upstream["skill"]]
        if (lock["schema"] != "external-skills-lock/1" or lock["source"] != upstream["repository"] or
                lock["commit"] != upstream["commit"] or entry["tree"] != upstream["tree"] or
                entry["skill_blob"] != upstream["blob"] or entry["path"] + "/SKILL.md" != upstream["path"] or
                entry["policy"] != record["public_lock"]["policy"] or lock["licence"]["spdx"] != upstream["licence"]):
            return ["Pilot source differs from reviewed public lock"]
    except (ValueError, KeyError, TypeError, AttributeError):
        return ["Invalid public lock"]
    return []


def repository_result(root=ROOT):
    # Reuse the existing wording contract and unique YAML loader.
    from check_pattern_standards import wording
    from repo_docs import load_unique_yaml
    record = load_unique_yaml(root / RECORD)
    schema = json.loads((root / SCHEMA).read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("standard") != "architecture/standards/event-hubs.yaml":
        return record, ["Unexpected pilot standard"]
    marks = wording(load_unique_yaml(root / record["standard"]))
    def exists(path):
        item = root / path
        return item.is_file() and item.resolve().is_relative_to(root.resolve())
    return record, validate(record, schema, marks, exists)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, help="local reviewed public lock file")
    args = parser.parse_args(argv)
    try:
        record, errors = repository_result()
        if not errors and args.lock:
            errors += lock_errors(record, args.lock.read_bytes())
    except (OSError, ValueError, KeyError, TypeError):
        print("BLOCKED: pilot or dependency evidence could not be read")
        return 1
    if errors:
        print("\n".join(errors))
        return 1
    print("PASS: candidate mapping matches current requirements and referenced files")
    if not args.lock:
        print("NOT RUN: public lock comparison. Supply --lock to verify the dependency")
        return 2
    print("PASS: public lock matches the candidate source")
    print("NOT RUN: assistant behaviour and Azure verification. No source or deployment approval implied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
