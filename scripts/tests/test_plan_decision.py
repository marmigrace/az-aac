"""Exercise complete one-use decisions with a private, synthetic ACR run."""

from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plan_guard as g  # noqa: E402

REAL_EVALUATOR = g.plan_targets.evaluate
SUB = "training"
GROUP = "rg-synthetic"
SERVICE = "container-registry"
ADDRESS = "azurerm_container_registry.example"
NAME = "syntheticregistry"
ID = f"/subscriptions/{SUB}/resourceGroups/{GROUP}/providers/Microsoft.ContainerRegistry/registries/{NAME}"
REV = "a" * 40
INVENTORY = "b" * 64
EXPIRES = 2_000_000_000
META = {"address": ADDRESS, "mode": "managed", "type": "azurerm_container_registry",
        "name": "example", "provider_name": "registry.terraform.io/hashicorp/azurerm"}
VALUES = {"name": NAME, "resource_group_name": GROUP, "anonymous_pull_enabled": False, "admin_enabled": False,
          "public_network_access_enabled": False, "tags": {"cost_centre": "test", "owner": "test",
                                                         "environment": "test", "data_classification": "public"}}


def document():
    change = {"before": None, "after": VALUES, "actions": ["create"], "after_unknown": {"id": True}}
    return {"format_version": "1.2", "terraform_version": "1.17.3", "applyable": True, "complete": True,
            "variables": {"subscription_id": {"value": SUB}},
            "errored": False, "configuration": {"root_module": {}}, "resource_changes": [dict(META, change=change)],
            "planned_values": {"root_module": {"resources": [dict(META, values=VALUES)]}}}


class Scenario:
    def __init__(self, directory, patch):
        self.root = directory / "repo"
        self.work = directory / "work"
        self.work.mkdir(mode=0o700)
        self.tfdir = self.work / "terraform/examples" / SERVICE
        self.policy = self.root / "infra/policy-as-code/opa/acr/GR_001.rego"
        self.variables = self.root / "infra/tests/azure/container-registry/inputs.json"
        self.tool = directory / "tool"
        for path in (self.policy, self.variables, self.tool):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("synthetic")
        self.binary = self.work / "plan.tfplan"
        self.json = self.work / "plan.json"
        self.state = self.tfdir / "terraform.tfstate"
        self.authority = directory / "scope.json"
        self.base = self.prepared = self.original = ""
        self.revision, self.inventory, self.sub = REV, INVENTORY, SUB
        self.resources, self.locks, self.owned = [], [], ""
        self.evaluations = 0
        self.change = lambda: None
        self.time = EXPIRES - 1
        self.scope = {
            "service": SERVICE, "group": GROUP, "revision": REV, "subscription_sha256": g.sha256(SUB.encode()),
            "inventory_sha256": INVENTORY, "accepted_gaps": [], "approved_by": "synthetic owner", "change": "fixture",
            "expires": EXPIRES, "operations": ["create", "drift-test", "repair", "group-cleanup", "delete-registry"],
            "targets": {ADDRESS: {"name": NAME, "id": ID, "type": META["type"]}},
            "temporary_ids": [ID], "prerequisites": [], "drift_address": ADDRESS,
        }
        self.authority.write_bytes(g.canonical(self.scope))
        for key in list(g.os.environ):
            if key.startswith(("TF_", "ARM_")):
                patch.delenv(key)
        patch.setenv("AAC_PLAN_SCOPE", str(self.authority))
        patch.setenv("AAC_PLAN_SCOPE_SHA256", g.file_hash(self.authority))
        patch.setattr(g, "ROOT", self.root)
        patch.setattr(g, "run", self.command)
        patch.setattr(g, "revision", lambda: self.revision)
        patch.setattr(g, "inventory", self.verify_inventory)
        patch.setattr(g, "time", SimpleNamespace(time=lambda: self.time))
        patch.setattr(g, "shutil", SimpleNamespace(which=lambda _: str(self.tool)))
        patch.setattr(g.plan_targets, "evaluate", self.evaluate)

    def command(self, *args):
        if args[:3] == ("az", "account", "show"):
            return (self.sub + "\n").encode()
        if args[:3] == ("az", "resource", "list"):
            assert GROUP in args
            return g.canonical(self.resources)
        if args[:3] == ("az", "lock", "list"):
            assert GROUP in args
            return g.canonical(self.locks)
        if args[:4] == ("terraform", f"-chdir={self.tfdir}", "show", "-json"):
            if len(args) == 5:
                assert Path(args[-1]) == self.binary
                return g.canonical(document())
            items = [dict(META, values=dict(VALUES, id=self.owned))] if self.owned else []
            return g.canonical({"values": {"root_module": {"resources": items}}})
        pytest.fail("unexpected external command")

    def verify_inventory(self, expected, accepted, service):
        assert (accepted, service) == (self.scope["accepted_gaps"], SERVICE)
        if expected != self.inventory:
            raise ValueError("inventory changed")
        return expected

    def evaluate(self, service, plan, snapshot, targets, checkov, *, helpers, derived_by_address):
        assert service == SERVICE and g.parse(snapshot.read_bytes()) == plan == document()
        assert targets == self.scope["targets"] and checkov == "checkov"
        self.evaluations += 1
        self.snapshot = snapshot
        self.change()
        return ["GR-001", "GR-002", "GR-003", "CKV_AAC_ACR_001", "CKV_AAC_ACR_002", "CKV_AAC_ACR_003"]

    def decide(self, op, own_id=""):
        args = [op, SERVICE, str(self.work), str(self.tfdir), GROUP, "checkov", self.base, self.prepared,
                self.original, "1", str(self.binary) if op == "create" else ""]
        values = [SUB, own_id]
        if op != "preflight":
            values.extend([f"-var-file={self.variables}", "-var", "private=synthetic-value"])
        self.evidence = {}
        return g.decide(args, values, self.evidence)

    def provision_stub(self):
        self.original = self.decide("create")
        self.state.write_text("synthetic state")
        self.resources = [ID]
        self.owned = ID


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    case = Scenario(tmp_path.resolve(), monkeypatch)
    case.base = case.decide("preflight")
    case.tfdir.mkdir(parents=True)
    (case.tfdir / ".terraform.lock.hcl").write_text("synthetic lock")
    (case.tfdir / "main.tf").write_text("synthetic input")
    monkeypatch.setenv("TF_VAR_subscription_id", SUB)
    case.prepared = case.decide("prepare")
    case.binary.write_bytes(b"synthetic saved binary")
    case.json.write_bytes(g.canonical(document()))
    return case


def test_acr_run_rechecks_before_proof_drift_and_cleanup(prepared):
    case = prepared
    case.provision_stub()
    assert case.original == g.file_hash(case.binary) and case.evaluations == 1
    assert case.evidence["revision"] == REV and "CKV_AAC_ACR_001" in case.evidence["checks"]
    assert case.evidence["inventory_sha256"] == INVENTORY
    assert case.evidence["accepted_gaps_sha256"] == g.sha256(g.canonical(case.scope["accepted_gaps"]))
    assert len(case.evidence["binding"]) == 64
    output = g.canonical(case.evidence)
    for private in (b"synthetic-value", b"synthetic saved binary", ID.encode(), NAME.encode()):
        assert private not in output
    for op in ("before-proof", "before-drift", "group-cleanup"):
        assert len(case.decide(op, ID if op == "group-cleanup" else "")) == 64


@pytest.mark.parametrize("fault", [
    "binary", "rendered", "snapshot", "copy", "variables", "environment", "tool", "policy",
    "inventory", "revision", "expiry", "approval", "state", "account",
])
def test_change_during_evaluation_blocks_decision(prepared, monkeypatch, fault):
    case = prepared
    effects = {
        "binary": lambda: case.binary.write_bytes(b"another plan"),
        "rendered": lambda: case.json.write_text("{}"),
        "snapshot": lambda: case.snapshot.write_text("{}"),
        "copy": lambda: (case.tfdir / "main.tf").write_text("changed"),
        "variables": lambda: case.variables.write_text("changed"),
        "environment": lambda: monkeypatch.setenv("TF_VAR_other", "changed"),
        "tool": lambda: case.tool.write_text("changed"),
        "policy": lambda: case.policy.write_text("changed"),
        "inventory": lambda: setattr(case, "inventory", "c" * 64),
        "revision": lambda: setattr(case, "revision", "d" * 40),
        "expiry": lambda: setattr(case, "time", EXPIRES),
        "approval": lambda: case.authority.write_text("{}"),
        "state": lambda: case.state.write_text("unrelated state"),
        "account": lambda: setattr(case, "sub", "another"),
    }
    case.change = effects[fault]
    with pytest.raises(ValueError):
        case.decide("create")
    assert case.evaluations == 1 and "binding" not in case.evidence


@pytest.mark.parametrize("operation", ["before-proof", "before-drift"])
@pytest.mark.parametrize("fault", ["changed plan", "foreign resource", "wrong state", "wrong subscription"])
def test_probe_and_drift_require_current_target_ownership(prepared, monkeypatch, operation, fault):
    case = prepared
    case.provision_stub()
    if fault == "changed plan":
        case.binary.write_bytes(b"replacement")
    elif fault == "foreign resource":
        case.resources.append(ID + "another")
    elif fault == "wrong state":
        case.owned = ID + "another"
    else:
        monkeypatch.setenv("TF_VAR_subscription_id", "other")
    with pytest.raises(ValueError):
        case.decide(operation)


@pytest.mark.parametrize("fault", ["extra", "lock", "state", "missing owner", "other owner", "original"])
def test_group_cleanup_rejects_unproven_ownership(prepared, fault):
    case = prepared
    case.provision_stub()
    owner = ID
    if fault == "extra":
        case.resources.append(ID + "another")
    elif fault == "lock":
        case.locks.append({"name": "other"})
    elif fault == "state":
        case.owned = ID + "another"
    elif fault == "missing owner":
        owner = ""
    elif fault == "other owner":
        owner = ID + "another"
    else:
        case.original = "c" * 64
    with pytest.raises(ValueError):
        case.decide("group-cleanup", owner)


TERRAFORM = {"modules": [], "roots": [{"path": "infra/terraform/examples/container-registry", "providers": [
    {"source": "example", "version": "1.0.0", "platforms": {"linux_amd64": "matched"}}]}]}


@pytest.mark.parametrize("fault", [
    None, "exit", "digest", "schema", "status", "gaps", "errors", "inputs", "not mapping",
    "missing name", "absolute path", "parent path", "invalid hash", "wrong case",
])
def test_inventory_cli_contract(monkeypatch, fault):
    report = {"schema": "az-aac/dependency-inventory/v1", "status": "complete",
              "gaps": [], "errors": [], "inputs": {"main.tf": "e" * 64}, "terraform": TERRAFORM}
    if fault in ("schema", "status"):
        report[fault] = "unknown"
    if fault in ("gaps", "errors"):
        report[fault] = ["unresolved"]
    inputs = {
        "inputs": {}, "not mapping": "opaque", "missing name": {"": INVENTORY},
        "absolute path": {"/source": INVENTORY}, "parent path": {"../source": INVENTORY},
        "invalid hash": {"example.tf": "bad"}, "wrong case": {"example.tf": INVENTORY.upper()},
    }
    if fault in inputs:
        report["inputs"] = inputs[fault]
    raw = g.canonical(report)
    expected = g.sha256(raw) if fault != "digest" else "a" * 64

    def cli(args, **kwargs):
        assert args[-2:] == ["--expect-sha256", expected]
        assert Path(args[1]).name == "dependency_inventory.py"
        return SimpleNamespace(stdout=raw, returncode=2 if fault == "exit" else 0)

    monkeypatch.setattr(g, "subprocess", SimpleNamespace(run=cli, DEVNULL=-1))
    if fault is None:
        assert g.inventory(expected, [], SERVICE) == expected
    else:
        with pytest.raises(ValueError):
            g.inventory(expected, [], SERVICE)


def test_recheck_resource_list_at_the_point_of_deletion(prepared):
    case = prepared
    case.provision_stub()
    assert case.decide("group-cleanup", ID) == case.base
    assert case.decide("delete-member", ID) == case.base
    case.resources.append(ID + "another")
    for member in case.resources:
        with pytest.raises(ValueError):
            case.decide("delete-member", member)
    case.resources = []
    with pytest.raises(ValueError):
        case.decide("delete-empty-group")  # A pre-existing group must be kept.


def test_new_group_must_still_be_empty_and_authorised(tmp_path, monkeypatch):
    case = Scenario(tmp_path.resolve(), monkeypatch)
    case.scope["operations"].append("delete-group")
    case.authority.write_bytes(g.canonical(case.scope))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.file_hash(case.authority))
    args = ["preflight", SERVICE, str(case.work), str(case.tfdir), GROUP, "checkov", "", "", "", "0", ""]
    args[6] = g.decide(args, [SUB, ""], {})
    args[0] = "delete-empty-group"
    assert g.decide(args, [SUB, ""], {}) == args[6]
    case.resources = [ID]
    with pytest.raises(ValueError):
        g.decide(args, [SUB, ""], {})


def test_changed_backend_metadata_is_an_input_change(prepared):
    folder = prepared.tfdir / ".terraform"
    folder.mkdir()
    (folder / "terraform.tfstate").write_text("different backend")
    with pytest.raises(ValueError):
        prepared.decide("create")


@pytest.mark.skipif(not (g.shutil.which("opa") and g.shutil.which("checkov")), reason="needs OPA and Checkov")
def test_create_decision_with_real_policy_engines(prepared, monkeypatch):
    monkeypatch.setattr(g.plan_targets, "evaluate", REAL_EVALUATOR)
    assert prepared.decide("create") == g.file_hash(prepared.binary)
    assert {"CKV_AAC_ACR_001", "CKV_AAC_ACR_002", "CKV_AAC_ACR_003", "GR-001", "GR-002", "GR-003"} <= set(
        prepared.evidence["checks"])


def test_inventory_replays_the_review_material(tmp_path, monkeypatch):
    evidence, archives = tmp_path / "review.json", tmp_path / "archives"
    monkeypatch.setenv("AAC_PLAN_EVIDENCE", str(evidence))
    monkeypatch.setenv("AAC_PLAN_ARCHIVES", str(archives))
    raw = g.canonical({"schema": "az-aac/dependency-inventory/v1", "status": "complete", "gaps": [], "errors": [],
                       "inputs": {"main.tf": INVENTORY}, "terraform": TERRAFORM})
    expected = g.sha256(raw)

    def cli(args, **kwargs):
        assert args[2:] == ["--evidence", str(evidence), "--archives", str(archives), "--expect-sha256", expected]
        return SimpleNamespace(stdout=raw, returncode=0)

    monkeypatch.setattr(g, "subprocess", SimpleNamespace(run=cli, DEVNULL=-1))
    assert g.inventory(expected, [], SERVICE) == expected
    monkeypatch.setenv("AAC_PLAN_EVIDENCE", "relative.json")
    with pytest.raises(ValueError):
        g.inventory(expected, [], SERVICE)


def test_linked_decision_file_cannot_overwrite_another_file(tmp_path, monkeypatch, capsys):
    import io
    outside = tmp_path / "untouched"
    outside.write_text("preserve")
    (tmp_path / "decisions.jsonl").symlink_to(outside)
    monkeypatch.setattr(g.sys, "argv", ["guard", "create", SERVICE, str(tmp_path)])
    monkeypatch.setattr(g.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"test\0")))
    monkeypatch.setattr(g, "decide", lambda *args: "a" * 64)
    assert g.main() == 1
    assert capsys.readouterr().out == "" and outside.read_text() == "preserve"
