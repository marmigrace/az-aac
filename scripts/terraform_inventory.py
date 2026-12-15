"""Read the repository's literal Terraform dependencies offline without evaluating HCL."""

import base64
import graphlib
import hashlib
import operator
import re
from pathlib import Path

PLATFORMS = ("darwin_amd64", "darwin_arm64", "linux_amd64", "linux_arm64")
# Identities currently in the repository. Recognition grants no trust in bytes.
PROVIDERS = {
    "registry.terraform.io/" + name for name in
    ("azure/azapi", "hashicorp/azurerm", "hashicorp/random", "hashicorp/time")
}
MODULES = {
    f"Azure/avm-res-{name}/azurerm" for name in (
        "containerservice-managedcluster", "dbforpostgresql-flexibleserver",
        "eventhub-namespace", "keyvault-vault", "network-virtualnetwork",
        "operationalinsights-workspace", "servicebus-namespace",
    )
}
VERSION = r"(?:0|[1-9][0-9]{0,8})"
EXACT = rf"{VERSION}\.{VERSION}\.{VERSION}"
TOKEN = re.compile(r'#[^\n]*|//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|[\w-]+|<<|/\*|\S', re.S)


def _blocks(text):
    """Group braces and arrays, keeping comments and quoted braces out of scope."""
    stack = []
    items = []
    for token in TOKEN.findall(text):
        if token in ('"', "/*", "<<"):
            raise ValueError("unsupported HCL syntax")
        if token.startswith(("#", "//", "/*")):
            continue
        if token in ("{", "["):
            stack.append((items, token))
            items = []
        elif token in ("}", "]"):
            if not stack or stack[-1][1] != ("{" if token == "}" else "["):
                raise ValueError("unbalanced HCL")
            inner = items
            items, _ = stack.pop()
            items.append(inner if token == "}" else tuple(inner))
        else:
            items.append(token)
    if stack:
        raise ValueError("unbalanced HCL")
    start = 0
    for i, item in enumerate(items):
        if isinstance(item, list):
            header = items[start:i]
            if not header or not all(isinstance(t, str) for t in header):
                raise ValueError("unsupported block")
            yield header, item
            start = i + 1
    if start != len(items):
        raise ValueError("incomplete block")


def _literal(body, key):
    indices = [i for i, t in enumerate(body) if t == key and body[i+1:i+2] == ["="]]
    if len(indices) == 1:
        pos = indices[0] + 2
        tail = body[pos+1:pos+3]
        boundary = not tail or tail[0] == "," or (
            len(tail) == 2 and tail[1] == "=" and isinstance(tail[0], str)
            and re.fullmatch(r"[\w-]+", tail[0])
        )
        if boundary and pos < len(body) and isinstance(body[pos], str) and body[pos].startswith('"'):
            return body[pos][1:-1]
    raise ValueError(f"missing, duplicate or non-literal {key}")


def _requirements(body):
    for i, name in enumerate(body):
        if name != "required_providers":
            continue
        if i + 1 >= len(body) or not isinstance(body[i+1], list):
            raise ValueError("unsupported required_providers")
        items = body[i+1]
        for j in range(0, len(items), 3):
            alias, equal, attrs = items[j:j+3]
            if equal != "=" or not isinstance(attrs, list) or not isinstance(alias, str):
                raise ValueError("unsupported provider declaration")
            source = _literal(attrs, "source").lower()
            if source.count("/") == 1:
                source = "registry.terraform.io/" + source
            if source not in PROVIDERS or alias != source.rsplit("/", 1)[1]:
                raise ValueError("unrecognised provider source")
            yield alias, source, _literal(attrs, "version")


def _used_providers(header, body):
    kind = header[0]
    if kind == "check" and "data" in body:
        raise ValueError("unsupported nested check data source")
    if kind == "provider" and len(header) == 2:
        yield header[1].strip('"')
    if kind in ("resource", "data", "ephemeral", "action", "import"):
        if kind != "import" and len(header) >= 2:
            yield header[1].strip('"').split("_")[0]
        for i, name in enumerate(body):
            if name == "provider" and body[i+1:i+2] == ["="]:
                if i + 2 >= len(body) or not isinstance(body[i+2], str):
                    raise ValueError("unsupported provider reference")
                yield body[i+2]


def _matches(version, constraint):
    """Check stable releases against all comma-separated numeric constraints."""
    actual = tuple(map(int, version.split(".")))
    ops = {"=": operator.eq, "!=": operator.ne, ">=": operator.ge,
           "<=": operator.le, ">": operator.gt, "<": operator.lt}
    for part in constraint.split(","):
        match = re.fullmatch(rf"(=|!=|>=|<=|>|<|~>)?\s*({VERSION}(?:\.{VERSION}){{0,2}})", part.strip())
        if not match:
            return False
        op, value = match.groups()
        fields = tuple(map(int, value.split(".")))
        target = fields + (0,) * (3 - len(fields))
        if op == "~>":
            if len(fields) < 2 or actual < target or actual[:len(fields)-1] != fields[:-1]:
                return False
        elif not ops[op or "="](actual, target):
            return False
    return True


def _valid_hashes(hashes):
    if not isinstance(hashes, list) or not hashes:
        return False
    for h in hashes:
        if not isinstance(h, str):
            return False
        if re.fullmatch("h1:[A-Za-z0-9+/]{43}=", h):
            if base64.b64encode(base64.b64decode(h[3:])).decode() != h[3:]:
                return False
        elif not re.fullmatch("zh:[a-f0-9]{64}", h):
            return False
    return len(hashes) == len(set(hashes))


def _selections(text, minimum):
    selected = {}
    for header, body in _blocks(text):
        if len(header) != 2 or header[0] != "provider" or header[1][1:-1] not in PROVIDERS:
            raise ValueError("unrecognised lock entry")
        source = header[1][1:-1]
        version = _literal(body, "version")
        if source in selected or not re.fullmatch(EXACT, version):
            raise ValueError("duplicate provider or invalid selection")
        if body.count("hashes") != 1 or len(body) % 3:
            raise ValueError("malformed provider lock")
        fields = {}
        for i in range(0, len(body), 3):
            name, equal, value = body[i:i+3]
            if name not in ("version", "constraints", "hashes") or equal != "=" or name in fields:
                raise ValueError("malformed provider lock")
            fields[name] = value
        if "constraints" in fields and not _matches(version, _literal(body, "constraints")):
            raise ValueError("selection contradicts recorded lock constraints")
        values = fields.get("hashes")
        if (not isinstance(values, tuple) or any(v != "," for v in values[1::2])
                or not all(isinstance(v, str) and v.startswith('"') for v in values[::2])):
            raise ValueError("malformed lock hashes")
        hashes = [v[1:-1] for v in values[::2]]
        if not _valid_hashes(hashes) or sum(h.startswith("h1:") for h in hashes) < minimum:
            raise ValueError("invalid, duplicate or insufficient lock hashes")
        selected[source] = (version, hashes)
    if not selected:
        raise ValueError("empty lock")
    return selected


def _platforms(key, hashes, proofs):
    status = dict.fromkeys(PLATFORMS, "unverified")
    if key not in proofs:
        return status
    proof = proofs[key]
    if (not isinstance(proof, dict) or not _valid_hashes(proof.get("hashes"))
            or not isinstance(proof.get("platforms"), dict)):
        raise ValueError("invalid provider evidence")
    mapping = proof["platforms"]
    if (not set(mapping) <= set(PLATFORMS)
            or any(h not in proof["hashes"] or not h.startswith("h1:") for h in mapping.values())
            or len(set(mapping.values())) != len(mapping)):
        raise ValueError("invalid platform mapping")
    # Different roots retain different subsets of a release's checksums.
    # Every accepted hash must be reviewed, including extra zh: entries.
    if not set(hashes) <= set(proof["hashes"]):
        return dict.fromkeys(PLATFORMS, "mismatch")
    return {p: "matched" if mapping.get(p) in hashes else "unverified" for p in PLATFORMS}


def _remote(source, version, evidence):
    if source not in MODULES or not re.fullmatch(EXACT, version):
        raise ValueError("unrecognised or mutable module")
    key = f"{source}@{version}"
    proofs = evidence.get("modules", {})
    digest = observed = None
    if key in proofs:
        proof = proofs[key]
        digest = proof.get("sha256") if isinstance(proof, dict) else None
        if not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("invalid module evidence")
    archives = evidence.get("archives", {})
    if key in archives:
        if not isinstance(archives[key], bytes):
            raise ValueError("invalid module archive")
        observed = hashlib.sha256(archives[key]).hexdigest()
    content = "unverified"
    if digest and observed:
        content = "matched" if digest == observed else "mismatch"
    return dict(source=source, version=version, reviewed_sha256=digest, observed_sha256=observed,
                content=content, nested="unresolved")


def _local_requirements(directory, providers, children):
    """Follow each local child once. Remote packages have separate evidence gaps."""
    pending, seen, requirements = [directory], set(), {}
    while pending:
        config = pending.pop()
        if config in seen or config not in providers:
            continue
        seen.add(config)
        pending.extend(sorted(children.get(config, set())))
        for source, constraint in providers[config][0].values():
            requirements.setdefault(source, []).append(constraint)
    return requirements


def _test_modules(file, path, gaps):
    for header, body in _blocks(file.read_text(encoding="utf-8")):
        if header[0] != "run":
            continue
        for i, name in enumerate(body[:-1]):
            if name == "module" and isinstance(body[i+1], list):
                source = _literal(body[i+1], "source")
                if not source.startswith(("./", "../")):
                    raise ValueError("unsupported remote test module")
                gaps.append(f"{path}: local test module resolution unverified")


def collect(root: Path, evidence=None):
    """Inventory runnable roots separately from reusable module test directories."""
    evidence = {} if evidence is None else evidence
    roots, modules, module_locks, unlocked_modules, errors, gaps = [], [], [], [], [], []
    if not isinstance(evidence, dict) or any(
        key not in ("providers", "modules", "archives") or not isinstance(data, dict)
        for key, data in evidence.items()
    ):
        errors.append("invalid Terraform evidence structure")
        evidence = {}
    root = root.resolve()
    base = root / "infra/terraform"
    providers, children = {}, {}
    for file in sorted(base.rglob("*")):
        if ".terraform" in file.relative_to(base).parts:
            continue
        path = file.relative_to(root).as_posix()
        if file.is_symlink() or file.name.endswith((".tf.json", ".tftest.json")):
            errors.append(f"{path}: unsupported Terraform input")
            continue
        try:
            if file.name.endswith(".tftest.hcl"):
                _test_modules(file, path, gaps)
            if file.suffix != ".tf":
                continue
            directory = file.parent
            declared, used = providers.setdefault(directory, ({}, set()))
            for header, body in _blocks(file.read_text(encoding="utf-8")):
                kind = header[0]
                if kind == "terraform":
                    for alias, source, version in _requirements(body):
                        if alias in declared or not re.fullmatch(r"[0-9~><=,! .]+", version):
                            raise ValueError("duplicate or malformed provider declaration")
                        declared[alias] = (source, version)
                used.update(_used_providers(header, body))
                if kind == "module":
                    source = _literal(body, "source")
                    if source.startswith(("./", "../")):
                        child = (directory / source).resolve()
                        children.setdefault(directory, set()).add(child)
                    else:
                        name = header[1].strip('"') if len(header) == 2 else ""
                        if not re.fullmatch(r"[\w-]+", name):
                            raise ValueError("invalid module name")
                        record = _remote(source, _literal(body, "version"), evidence)
                        modules.append(dict(path=path, name=name, **record))
                        if record["content"] == "mismatch":
                            errors.append(f"{path}: {name} module digest mismatch")
                        elif record["content"] == "unverified":
                            gaps.append(f"{path}: {name} module content unverified")
                        else:
                            # Nothing binds the archive to what `terraform init` unpacks and runs.
                            gaps.append(f"{path}: {name} module archive matched, files Terraform unpacks unverified")
                        gaps.append(f"{path}: {name} nested dependencies unresolved")
        except ValueError as exc:
            errors.append(f"{path}: {exc}")

    try:
        graphlib.TopologicalSorter(children).prepare()
    except graphlib.CycleError:
        errors.append("cyclic local Terraform module reference")
    for directory, (declared, used) in providers.items():
        path = directory.relative_to(root).as_posix()
        if used - declared.keys():
            errors.append(f"{path}: undeclared provider")
        if children.get(directory, set()) - providers.keys():
            errors.append(f"{path}: missing or external local module")
        parts = directory.relative_to(base).parts
        runnable = parts and parts[0] in ("examples", "environments") and "tests" not in parts[2:]
        reusable = len(parts) == 3 and parts[0] == "modules"
        if not (runnable or reusable):
            continue
        requirements = _local_requirements(directory, providers, children)
        lock = directory / ".terraform.lock.hcl"
        if not runnable and not lock.exists():
            unlocked_modules.append(dict(path=path, requirements=requirements))
            gaps.append(f"{path}: module tests resolve providers dynamically")
            continue
        row = dict(path=path, lock_sha256=None, providers=[], requirements=requirements)
        (roots if runnable else module_locks).append(row)
        if path == "infra/terraform/environments/reference-landing-zone":
            gaps.append(f"{path}: Windows architecture and provenance unconfirmed")
        if not lock.is_file() or lock.is_symlink():
            errors.append(f"{path}: missing lock")
            continue
        try:
            data = lock.read_bytes()
            row["lock_sha256"] = hashlib.sha256(data).hexdigest()
            selected = _selections(data.decode(), 3 if runnable else 1)
            for source in requirements.keys() - selected.keys():
                errors.append(f"{path}: missing provider {source}")
            for source, (version, hashes) in sorted(selected.items()):
                constraints = requirements.get(source, [])
                key = f"{source}@{version}"
                if not all(_matches(version, c) for c in constraints):
                    errors.append(f"{path}: {key} outside declared constraints")
                if not constraints:
                    gaps.append(f"{path}: {key} dependency origin unresolved")
                platforms = _platforms(key, hashes, evidence.get("providers", {}))
                if "mismatch" in platforms.values():
                    errors.append(f"{path}: {key} lock hash mismatch")
                missing = [p for p, status in platforms.items() if status == "unverified"]
                if missing:
                    gaps.append(f"{path}: {key} unverified platforms {', '.join(missing)}")
                row["providers"].append(dict(source=source, version=version,
                                             constraints=constraints, platforms=platforms))
        except ValueError as exc:
            errors.append(f"{path}: {exc}")
    if not roots:
        errors.append("no runnable Terraform roots")
    return dict(roots=roots, modules=modules, module_locks=module_locks,
                unlocked_modules=unlocked_modules, platforms=list(PLATFORMS),
                errors=sorted(errors), gaps=sorted(gaps))
