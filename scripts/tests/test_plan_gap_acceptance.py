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


@pytest.mark.parametrize("fault", [*terraform_inventory.PLATFORMS, "mismatch", "no providers", "no root", "two roots"])
def test_unverified_providers_hold_even_when_every_gap_is_listed(monkeypatch, fault):
    data = report()
    roots = data["terraform"]["roots"]
    platforms = roots[0]["providers"][0]["platforms"]
    if fault in terraform_inventory.PLATFORMS:
        platforms[fault] = "unverified"
    elif fault == "mismatch":
        roots[0]["providers"][0]["platforms"] = dict.fromkeys(platforms, "mismatch")
    elif fault == "no providers":
        roots[0]["providers"] = []
    elif fault == "no root":
        roots.clear()
    else:
        roots.append(roots[0])
    with pytest.raises(ValueError):
        check(monkeypatch, data, list(GAPS))


def test_another_kits_unverified_providers_can_be_accepted(monkeypatch):
    data = report()
    data["terraform"]["roots"].append({"path": "infra/terraform/examples/event-hubs", "providers": []})
    assert check(monkeypatch, data, list(GAPS))


def local_modules(folder, seen):
    """Every local module reachable from a Terraform folder, read the way the inventory reads it."""
    for file in sorted(folder.glob("*.tf")):
        for header, body in terraform_inventory._blocks(file.read_text()):
            if header[0] == "module":
                source = terraform_inventory._literal(body, "source")
                if source.startswith(("./", "../")):
                    child = (folder / source).resolve()
                    if child not in seen:
                        seen.add(child)
                        local_modules(child, seen)
    return seen


@pytest.mark.parametrize("service", sorted(g.DRIFT))
def test_kit_code_comes_from_the_kits_own_harness_and_covers_every_local_module(service):
    root, modules = g.kit_code(service)
    assert (ROOT / root).is_dir() and all((ROOT / m).is_dir() for m in modules)
    reached = {p.relative_to(ROOT).as_posix() for p in local_modules(ROOT / root, set())}
    assert reached == set(modules), (service, reached ^ set(modules))


def test_the_harness_file_must_name_one_module_and_one_root(tmp_path, monkeypatch):
    kit = tmp_path / "infra/tests/azure/key-vault"
    kit.mkdir(parents=True)
    monkeypatch.setattr(g, "ROOT", tmp_path)
    for text in ("", "SVC_MODULE=a/b\nSVC_MODULE=c/d\n", "SVC_MODULE=$other\n", "SVC_MODULE=../x\n",
                 "SVC_MODULE=a/b\nSVC_TF_SOURCE=/etc\n", "SVC_MODULE=a/b\nSVC_EXTRA_MODULES=x/y|z\n",
                 # A setting in a form the strict pattern skips must hold, never fall back to a default.
                 "SVC_MODULE=a/b\nexport SVC_TF_SOURCE=environments/x\n",
                 "SVC_MODULE=a/b\n  SVC_TF_SOURCE=environments/x\n",
                 "SVC_MODULE=a/b\nif true; then SVC_TF_SOURCE=environments/x; fi\n",
                 "SVC_MODULE=a/b\nSVC_TF_SOURCE+=x\n", 'SVC_MODULE=a/b\nSVC_EXTRA_MODULES+=" c/d"\n',
                 "SVC_MODULE=a/b\nSVC_TF_SOURCE=environments/x # why\n", "export SVC_MODULE=a/b\n"):
        (kit / "service.sh").write_text(text)
        with pytest.raises(ValueError):
            g.kit_code("key-vault")
    (kit / "service.sh").write_text("# SVC_TF_SOURCE is optional here.\nSVC_MODULE=a/b\n")
    assert g.kit_code("key-vault") == ("infra/terraform/examples/key-vault", ["infra/terraform/modules/a/b"])
    (kit / "service.sh").write_text('SVC_MODULE=a/b\nSVC_EXTRA_MODULES="c/d e/f"\nSVC_TF_SOURCE=environments/x\n')
    assert g.kit_code("key-vault") == (
        "infra/terraform/environments/x", ["infra/terraform/modules/" + m for m in ("a/b", "c/d", "e/f")])


def synthetic_review(directory, service):
    """Invented review material for this checkout. It proves the mechanics, not any package."""
    hashes, root = {}, ROOT / g.kit_code(service)[0]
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


def test_a_matching_archive_is_not_verification_of_the_files_terraform_runs(tmp_path, monkeypatch):
    review, archives = synthetic_review(tmp_path.resolve(), "key-vault")
    monkeypatch.setenv("AAC_PLAN_EVIDENCE", str(review))
    monkeypatch.setenv("AAC_PLAN_ARCHIVES", str(archives))
    data = dependency_inventory.build(ROOT, dependency_inventory.read_evidence(review, archives))
    modules, digest = data["terraform"]["modules"], g.sha256(g.canonical(data))
    assert modules and {m["content"] for m in modules} == {"matched"}
    for module in modules:
        gap, = [x for x in data["gaps"] if x.startswith(f"{module['path']}: {module['name']} module archive")]
        with pytest.raises(ValueError):
            g.inventory(digest, [x for x in data["gaps"] if x != gap], "key-vault")


def template(monkeypatch, capsys, service, *options):
    monkeypatch.setattr(g, "revision", lambda: "a" * 40)
    code = plan_scope_template.main([service, *options])
    out, err = capsys.readouterr()
    return code, out, err


def test_template_accepts_nothing_and_approves_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("AAC_PLAN_EVIDENCE", raising=False)
    monkeypatch.delenv("AAC_PLAN_ARCHIVES", raising=False)
    code, out, err = template(monkeypatch, capsys, "container-registry")
    assert code == 2  # No review material yet.
    scope = json.loads(out)
    gaps, digest = current_gaps()
    groups = scope["review_these"]
    assert scope["accepted_gaps"] == [] and scope["inventory_sha256"] == digest
    assert sorted(x for names in groups.values() for x in names) == gaps
    assert set(groups) <= {"repository-wide", "workflows", "this-kit", "other-terraform"}
    assert any("examples/container-registry" in x for x in groups["this-kit"])
    assert scope["approved_by"] == "" and scope["expires"] == 0 and scope["operations"] == []
    assert "hashicorp/azurerm@4.81.0" in err and "verified" not in err.replace("unverified", "")
    path = tmp_path.resolve() / "scope.json"
    path.write_text(out)
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(path))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(path.read_bytes()))
    with pytest.raises(ValueError):
        g.authority(tmp_path / "work", "container-registry", "", "training", "a" * 40)


def test_the_helper_prints_the_exact_edit_for_the_groups_you_name(monkeypatch, capsys):
    monkeypatch.delenv("AAC_PLAN_EVIDENCE", raising=False)
    monkeypatch.delenv("AAC_PLAN_ARCHIVES", raising=False)
    _, out, _ = template(monkeypatch, capsys, "container-registry")
    groups = json.loads(out)["review_these"]
    gaps, _ = current_gaps()
    code, edit, err = template(monkeypatch, capsys, "container-registry", "--accept", *groups)
    assert code == 0 and json.loads(edit) == gaps  # Every group, in the order the guard compares.
    code, edit, _ = template(monkeypatch, capsys, "container-registry", "--accept", "workflows")
    assert json.loads(edit) == groups["workflows"] and groups["workflows"] != gaps
    for options in (["--accept"], ["--accept", "nope"], ["--accept", "workflows", "workflows"], ["--other"]):
        code, edit, _ = template(monkeypatch, capsys, "container-registry", *options)
        assert code == 1 and edit == ""


@pytest.mark.parametrize("fault", ["service", "git", "inventory", "shape"])
def test_the_template_script_never_prints_json_then_fails(monkeypatch, capsys, fault):
    monkeypatch.delenv("AAC_PLAN_EVIDENCE", raising=False)
    monkeypatch.delenv("AAC_PLAN_ARCHIVES", raising=False)
    monkeypatch.setattr(g, "revision", lambda: "a" * 40)
    if fault == "service":
        assert plan_scope_template.main(["service-bus"]) == 1
    elif fault == "git":
        monkeypatch.setattr(g, "revision", lambda: (_ for _ in ()).throw(RuntimeError("boom")))
        assert plan_scope_template.main(["container-registry"]) == 1
    elif fault == "inventory":
        monkeypatch.setattr(g, "inventory_command", lambda: [sys.executable, "-c", "print('{')"])
        assert plan_scope_template.main(["container-registry"]) == 1
    else:
        monkeypatch.setattr(g, "unverified", lambda *a: 1 / 0)
        assert plan_scope_template.main(["container-registry"]) == 1
    assert capsys.readouterr().out == ""


def test_the_document_claims_no_module_verification():
    text = (ROOT / "docs/architecture/dependency-inventory.md").read_text()
    for claim in ("has `matched` content", "kit's own code is verified", "module content verified"):
        assert claim not in text
    assert "Nothing compares it with the files that `terraform init` unpacks" in text
