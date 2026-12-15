"""A kit runs only when its own code is verified and every other gap is accepted by exact name."""
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dependency_inventory  # noqa: E402
import plan_guard as g  # noqa: E402
import plan_scope_template  # noqa: E402
import terraform_inventory  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TERRAFORM = ROOT / "infra/terraform"
KIT = "key-vault"
GAPS = sorted([
    "Python index, resolved transitive versions and wheel provenance unverified",
    "infra/terraform/examples/key-vault: registry.terraform.io/hashicorp/time@0.14.2 dependency origin unresolved",
    "infra/terraform/modules/security/key-vault/main.tf: vault nested dependencies unresolved",
])


def report():
    matched = dict.fromkeys(terraform_inventory.PLATFORMS, "matched")
    return {
        "schema": "az-aac/dependency-inventory/v1", "status": "incomplete", "gaps": list(GAPS), "errors": [],
        "inputs": {"main.tf": "e" * 64},
        "terraform": {
            "roots": [{"path": "infra/terraform/examples/key-vault", "providers": [
                {"source": "registry.terraform.io/hashicorp/azurerm", "version": "4.81.0", "platforms": matched}]}],
            "modules": [{"path": "infra/terraform/modules/security/key-vault/main.tf", "name": "vault",
                         "content": "matched"}],
        },
    }


def check(monkeypatch, data, accepted, service=KIT, returncode=2, expected=None):
    raw = g.canonical(data)
    monkeypatch.setattr(g, "subprocess", SimpleNamespace(
        run=lambda *a, **k: SimpleNamespace(stdout=raw, returncode=returncode), DEVNULL=-1))
    return g.inventory(expected or g.sha256(raw), accepted, service)


def test_exact_acceptance_of_every_gap(monkeypatch):
    assert check(monkeypatch, report(), list(GAPS))


@pytest.mark.parametrize("accepted", [
    None, [], {}, "*", ["*"], GAPS[0], GAPS[1:], GAPS + ["a gap that has gone"], GAPS + GAPS[:1],
    [GAPS[0] + " "] + GAPS[1:], [g_.split(":")[0] for g_ in GAPS], [".*"] * len(GAPS), dict.fromkeys(GAPS, True),
])
def test_anything_but_the_exact_list_holds(monkeypatch, accepted):
    with pytest.raises(ValueError):
        check(monkeypatch, report(), accepted)


@pytest.mark.parametrize("change", ["new", "changed", "removed"])
def test_a_gap_that_moves_after_acceptance_holds(monkeypatch, change):
    data = report()
    if change == "new":
        data["gaps"] = sorted(GAPS + ["a new gap"])
    elif change == "changed":
        data["gaps"][0] += " again"
    else:
        data["gaps"].pop()
    with pytest.raises(ValueError):
        check(monkeypatch, data, list(GAPS))


@pytest.mark.parametrize("fault", ["errors", "invalid", "exit", "complete with gaps", "digest", "unknown kit"])
def test_acceptance_never_covers_other_failures(monkeypatch, fault):
    data, options = report(), {}
    if fault == "errors":
        data["errors"] = list(GAPS[:1])
    elif fault == "invalid":
        data["status"], options["returncode"] = "invalid", 1
    elif fault == "exit":
        options["returncode"] = 0
    elif fault == "complete with gaps":
        data["status"], options["returncode"] = "complete", 0
    elif fault == "digest":
        options["expected"] = "a" * 64
    else:
        options["service"] = "service-bus"
    with pytest.raises(ValueError):
        check(monkeypatch, data, list(GAPS), **options)


@pytest.mark.parametrize("fault", [
    *terraform_inventory.PLATFORMS, "mismatch", "no providers", "no root", "two roots",
    "module content", "module mismatch", "root module",
])
def test_unverified_kit_code_holds_even_when_every_gap_is_listed(monkeypatch, fault):
    data = report()
    roots, module = data["terraform"]["roots"], data["terraform"]["modules"][0]
    platforms = roots[0]["providers"][0]["platforms"]
    if fault in terraform_inventory.PLATFORMS:
        platforms[fault] = "unverified"
    elif fault == "mismatch":
        roots[0]["providers"][0]["platforms"] = dict.fromkeys(platforms, "mismatch")
    elif fault == "no providers":
        roots[0]["providers"] = []
    elif fault == "no root":
        roots.clear()
    elif fault == "two roots":
        roots.append(roots[0])
    elif fault == "module content":
        module["content"] = "unverified"
    elif fault == "module mismatch":
        module["content"] = "mismatch"
    else:
        module.update(path="infra/terraform/examples/key-vault/main.tf", content="unverified")
    with pytest.raises(ValueError):
        check(monkeypatch, data, list(GAPS))


def test_another_kits_unverified_code_can_be_accepted(monkeypatch):
    data = report()
    data["terraform"]["roots"].append({"path": "infra/terraform/examples/event-hubs", "providers": []})
    data["terraform"]["modules"].append({"path": "infra/terraform/modules/integration/event-hubs/main.tf",
                                         "name": "namespace", "content": "unverified"})
    assert check(monkeypatch, data, list(GAPS))


def test_kit_table_matches_the_harness_and_the_sources():
    services = re.search(r'^SERVICES="(.+)"$', (ROOT / "infra/tests/azure/lib.sh").read_text(), re.M)[1].split()
    assert set(g.KITS) == set(services) == set(g.DRIFT)
    for service, (root, *modules) in g.KITS.items():
        text = (ROOT / f"infra/tests/azure/{service}/service.sh").read_text()
        declared = {k: v.strip('"') for k, v in re.findall(r"^SVC_(TF_SOURCE|MODULE|EXTRA_MODULES)=(.+)$", text, re.M)}
        assert root == declared.get("TF_SOURCE", "examples/" + service)
        assert modules == [declared["MODULE"], *declared.get("EXTRA_MODULES", "").split()]
        for folder in [root, *("modules/" + m for m in modules)]:
            for file in (TERRAFORM / folder).glob("*.tf"):
                for source in re.findall(r'^\s*source\s*=\s*"(\.[^"]+)"', file.read_text(), re.M):
                    called = (file.parent / source).resolve().relative_to(TERRAFORM / "modules").as_posix()
                    assert called in modules, (service, file, called)


def synthetic_review(directory, service):
    """Invented review material for this checkout. It proves the mechanics, not any package."""
    hashes, root = {}, TERRAFORM / g.KITS[service][0]
    for lock in TERRAFORM.rglob(".terraform.lock.hcl"):
        for source, (version, found) in terraform_inventory._selections(lock.read_text(), 1).items():
            hashes.setdefault(f"{source}@{version}", set()).update(found)
    mapped = {f"{source}@{version}": dict(zip(terraform_inventory.PLATFORMS,
                                              sorted(h for h in found if h.startswith("h1:"))))
              for source, (version, found) in
              terraform_inventory._selections((root / ".terraform.lock.hcl").read_text(), 1).items()}
    review = {"providers": {k: {"hashes": sorted(v), "platforms": mapped.get(k, {})} for k, v in hashes.items()},
              "modules": {}}
    archives = directory / "archives"
    archives.mkdir()
    for row in dependency_inventory.build(ROOT)["terraform"]["modules"]:
        key = f"{row['source']}@{row['version']}"
        digest = g.sha256(key.encode())
        (archives / digest).write_bytes(key.encode())
        review["modules"][key] = {"sha256": digest}
    (directory / "review.json").write_text(json.dumps(review))
    return directory / "review.json", archives


def current_gaps(*args):
    data = dependency_inventory.build(ROOT, dependency_inventory.read_evidence(*args) if args else None)
    return data["gaps"], g.sha256(g.canonical(data))


@pytest.mark.parametrize("service", sorted(g.DRIFT))
def test_real_checkout_holds_without_review_of_the_kits_code(monkeypatch, service):
    monkeypatch.delenv("AAC_PLAN_EVIDENCE", raising=False)
    monkeypatch.delenv("AAC_PLAN_ARCHIVES", raising=False)
    gaps, digest = current_gaps()
    with pytest.raises(ValueError):
        g.inventory(digest, gaps, service)


@pytest.mark.parametrize("service", sorted(g.DRIFT))
def test_real_checkout_can_pass_with_review_and_exact_acceptance(tmp_path, monkeypatch, service):
    review, archives = synthetic_review(tmp_path.resolve(), service)
    monkeypatch.setenv("AAC_PLAN_EVIDENCE", str(review))
    monkeypatch.setenv("AAC_PLAN_ARCHIVES", str(archives))
    gaps, digest = current_gaps(review, archives)
    assert g.inventory(digest, gaps, service) == digest
    with pytest.raises(ValueError):
        g.inventory(digest, gaps[1:], service)


def test_template_lists_the_gaps_and_approves_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("AAC_PLAN_EVIDENCE", raising=False)
    monkeypatch.delenv("AAC_PLAN_ARCHIVES", raising=False)
    monkeypatch.setattr(g, "revision", lambda: "a" * 40)
    assert plan_scope_template.main(["container-registry"]) == 2  # No review material yet.
    out, err = capsys.readouterr()
    template = json.loads(out)
    gaps, digest = current_gaps()
    assert template["accepted_gaps"] == gaps and template["inventory_sha256"] == digest
    assert template["approved_by"] == "" and template["expires"] == 0 and template["operations"] == []
    assert "hashicorp/azurerm@4.81.0" in err
    scope = tmp_path.resolve() / "scope.json"
    scope.write_text(out)
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(scope))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(scope.read_bytes()))
    with pytest.raises(ValueError):
        g.authority(tmp_path / "work", "container-registry", "", "training", "a" * 40)
    assert plan_scope_template.main(["service-bus"]) == 1
