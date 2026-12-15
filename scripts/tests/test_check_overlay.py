import copy
import datetime
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_overlay as check  # noqa: E402
from repo_docs import ROOT, load_yaml  # noqa: E402

AS_OF = datetime.date(2026, 12, 12)
MODEL = load_yaml(ROOT / "architecture/models/hub-spoke-foundation.yaml")
SYNTHETIC = load_yaml(ROOT / "overlay/synthetic/organisation.yaml")


@pytest.fixture(scope="module")
def index():
    return check.Index()


def run(index, overlay=None, model=None, as_of=AS_OF):
    """(fails, blocks) for a changed copy of the synthetic overlay or model."""
    model = model or MODEL
    fails = check.check_model(model, index)
    if fails:
        return fails, []
    fails, blocks, _ = check.check_overlay(model, overlay or SYNTHETIC, index, as_of)
    return fails, blocks


def changed(edit, source=SYNTHETIC):
    data = copy.deepcopy(source)
    edit(data)
    return data


def has(messages, text):
    return any(text in m for m in messages)


def test_the_synthetic_overlay_is_valid_and_its_generated_files_are_current(index):
    status, messages, files = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    assert (status, messages) == ("VALID", [])
    _, _, again = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    assert files == again, "same inputs must give the same bytes"
    for name, text in files.items():
        assert (ROOT / "overlay/synthetic/generated" / name).read_text(encoding="utf-8") == text, name
    assert sorted(files) == sorted(check.GENERATED)


def test_generated_output_holds_no_subscription_or_tenant_id(index):
    _, _, files = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    guid = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
    assert not any(guid.search(text) for text in files.values())
    assert "subscription_id" not in files["terraform.tfvars.json"]
    assert all(check.NOTICE in text for name, text in files.items() if name != "terraform.tfvars.json")


def test_the_placeholder_example_blocks_and_writes_nothing(index):
    status, messages, files = check.evaluate(ROOT / "overlay/example", index, AS_OF)
    assert status == "BLOCKED" and files is None
    assert has(messages, "ADR-0001: pending")
    assert has(messages, "no allocation for hub")
    assert has(messages, "platform_tags.owner")


def test_the_required_tag_keys_match_the_example_catalogue():
    example = load_yaml(ROOT / "overlay/example/organisation.yaml")
    assert set(check.REQUIRED_TAGS) == set(example["tag_catalogue"]) == set(example["platform_tags"])


@pytest.mark.parametrize("edit, text", [
    (lambda o: o["platform_tags"].pop("owner"), "platform_tags.owner: needs a value"),
    (lambda o: o["regions"].update(primary="TBD"), "regions.primary"),
    (lambda o: o["address_plan"]["allocations"].pop(0), "no allocation for hub"),
    (lambda o: o["address_plan"]["allocations"][1].update(owner_role="TBD"), "allocations[spoke-a].owner_role"),
    (lambda o: o["address_plan"].update(status="draft"), "address_plan.status is 'draft'"),
    (lambda o: o["flow_matrix"].update(status="draft"), "flow_matrix: needs status approved"),
])
def test_a_missing_value_blocks_and_is_never_defaulted(index, edit, text):
    fails, blocks = run(index, changed(edit))
    assert fails == [] and has(blocks, text)


def test_an_unknown_requirement_in_the_model_fails(index):
    model = changed(lambda m: m["nodes"][0]["requirements"].append("HUB-STD-999"), MODEL)
    fails, _ = run(index, model=model)
    assert has(fails, "hub cites unknown requirement HUB-STD-999")


def test_an_exception_to_an_unknown_requirement_fails(index):
    fails, _ = run(index, changed(lambda o: o["exceptions"][0].update(applies_to="HUB-STD-999")))
    assert has(fails, "ORG-EXC-001 applies to unknown requirement HUB-STD-999")


def test_a_pending_mandatory_decision_blocks(index):
    fails, blocks = run(index, changed(lambda o: o["adr_decisions"][0].update(decision="pending")))
    assert fails == [] and has(blocks, "ADR-0001: pending")


def test_a_missing_mandatory_decision_blocks(index):
    fails, blocks = run(index, changed(lambda o: o.update(adr_decisions=[])))
    assert fails == [] and has(blocks, "ADR-0001: pending")


def test_an_accepted_decision_without_evidence_blocks(index):
    fails, blocks = run(index, changed(lambda o: o["adr_decisions"][0].update(evidence="TBD")))
    assert fails == [] and has(blocks, "ADR-0001: accepted, but")


def test_a_rejected_mandatory_decision_fails(index):
    fails, _ = run(index, changed(lambda o: o["adr_decisions"][0].update(decision="rejected")))
    assert has(fails, "ADR-0001: rejected")


def test_an_expired_exception_fails_and_the_requirement_applies_again(index):
    overlay = changed(lambda o: o["exceptions"][0].update(review_by="2026-12-11"))
    fails, _ = run(index, overlay)
    assert has(fails, "ORG-EXC-001 expired on 2026-12-11")


def test_an_exception_expires_by_date_alone(index):
    fails, _ = run(index, as_of=datetime.date(2027, 7, 1))
    assert has(fails, "ORG-EXC-001 expired on 2027-06-30")


def test_an_unapproved_exception_blocks_and_is_not_applied(index):
    overlay = changed(lambda o: o["exceptions"][0].update(approval_evidence="TBD"))
    fails, blocks, active = check.check_overlay(MODEL, overlay, index, AS_OF)
    assert fails == [] and has(blocks, "ORG-EXC-001 has no approval evidence")
    assert "HUB-STD-020" not in active


def test_an_exception_to_a_must_needs_a_compensating_control(index):
    def edit(o):
        o["exceptions"][0].update(applies_to="HUB-STD-002")
        o["exceptions"][0].pop("compensating_control")
    fails, _ = run(index, changed(edit))
    assert has(fails, "relaxes must requirement HUB-STD-002 with no compensating_control")


@pytest.mark.parametrize("edit, text", [
    (lambda o: o["address_plan"]["allocations"][2].update(address_space=["192.0.2.128/25"]), "overlaps"),
    (lambda o: o["platform_tags"].update(environment="dev"), "platform_tags.environment is 'dev'"),
    (lambda o: o["adr_decisions"].append(dict(o["adr_decisions"][0], decision="rejected")), "ADR-0001 is recorded more than once"),
    (lambda o: o["peering"].update(allow_gateway_transit=True), "has no hub gateway"),
    (lambda o: o["flow_matrix"]["flows"].append({"from": "spoke-a", "to": "spoke-b", "ports": ["443"]}), "is spoke to spoke"),
    (lambda o: o["address_plan"]["allocations"].append(dict(o["address_plan"]["allocations"][0], node="spoke-c")), "allocates spoke-c"),
    (lambda o: o["address_plan"]["allocations"][0].update(address_space=["192.0.2.1/24"]), "is not a valid network prefix"),
])
def test_a_contradictory_overlay_fails(index, edit, text):
    fails, _ = run(index, changed(edit))
    assert has(fails, text), fails


def test_turning_on_forwarded_traffic_without_an_exception_fails(index):
    fails, _ = run(index, changed(lambda o: o["peering"].update(allow_forwarded_traffic=True)))
    assert has(fails, "weakening: peering.allow_forwarded_traffic")


@pytest.mark.parametrize("requested", [False, True])
def test_recording_an_exception_cannot_enable_forwarding(index, monkeypatch, requested):
    def edit(o):
        o["peering"]["allow_forwarded_traffic"] = requested
        o["exceptions"].append(dict(o["exceptions"][0], id="ORG-EXC-002", applies_to="HUB-STD-007"))
    fixture = ROOT / "overlay/synthetic"
    monkeypatch.setattr(check, "load_yaml", lambda path: (
        changed(edit) if path == fixture / "organisation.yaml" else load_yaml(path)
    ))
    status, messages, files = check.evaluate(fixture, index, AS_OF)
    if requested:
        assert status == "BLOCKED" and files is None
        assert has(messages, "HUB-STD-007 exception ORG-EXC-002")
        assert has(messages, "plan policy requires false")
    else:
        assert (status, messages) == ("VALID", [])
        assert json.loads(files["terraform.tfvars.json"])["peering_allow_forwarded_traffic"] is False
        assert "ORG-EXC-002" in files["effective-design.json"]


@pytest.mark.skipif(not shutil.which("opa"), reason="The peering policy needs OPA")
def test_synthetic_peering_settings_match_the_plan_policy(index):
    """Check the settings against the real policy, using synthetic changes, not a live plan."""
    status, _, files = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    assert status == "VALID"
    inputs = json.loads(files["terraform.tfvars.json"])
    setting = inputs["peering_allow_forwarded_traffic"]
    assert setting is False
    changes = [
        {
            "mode": "managed", "type": "azurerm_virtual_network_peering",
            "address": f'azurerm_virtual_network_peering.{direction}["{spoke}"]',
            "change": {"actions": ["create"], "after": {"allow_forwarded_traffic": setting},
                       "after_unknown": {}},
        }
        for spoke in inputs["spokes"] for direction in ("hub_to_spoke", "spoke_to_hub")
    ]
    assert len(changes) == 4

    def denied():
        result = subprocess.run(
            ["opa", "eval", "--stdin-input", "--format=raw", "--data",
             str(ROOT / "infra/policy-as-code/opa/vnet/HUB_STD_007.rego"),
             "data.vnet.guardrails.deny"],
            input=json.dumps({"resource_changes": changes}), text=True, capture_output=True, check=True,
        )
        return json.loads(result.stdout)

    assert denied() == []
    for change in changes:
        change["change"]["after"]["allow_forwarded_traffic"] = True
        violations = denied()
        assert len(violations) == 1 and change["address"] in violations[0]
        change["change"]["after"]["allow_forwarded_traffic"] = False


def test_a_relationship_the_terraform_root_cannot_build_fails(index):
    model = changed(lambda m: m["relationships"].append(
        {"unique-id": "spoke-a-spoke-b", "relationship-type": "connects", "source": "spoke-a",
         "destination": "spoke-b", "requirements": ["HUB-STD-003"]}), MODEL)
    fails, _ = run(index, model=model)
    assert has(fails, "unsupported relationship spoke-a-spoke-b: connects from a spoke to a spoke")


def test_a_relationship_to_a_missing_node_fails(index):
    model = changed(lambda m: m["relationships"][0].update(destination="spoke-z"), MODEL)
    fails, _ = run(index, model=model)
    assert has(fails, "hub-spoke-a names a node that does not exist")


def test_an_extra_requirement_may_not_reuse_a_base_prefix(index):
    fails, _ = run(index, changed(lambda o: o["extra_requirements"][0].update(id="HUB-REQ-001")))
    assert has(fails, "HUB-REQ-001 reuses a base prefix")


def test_a_schema_error_fails_before_anything_else(index, tmp_path):
    (tmp_path / "organisation.yaml").write_text("version: 1\norganisation: x\nunknown_key: 1\n")
    status, messages, files = check.evaluate(tmp_path, index, AS_OF)
    assert status == "FAIL" and files is None and has(messages, "unknown_key")


def test_check_mode_fails_when_generated_files_are_stale(tmp_path, monkeypatch, index):
    overlay = tmp_path / "overlay"
    (overlay / "generated").mkdir(parents=True)
    (overlay / "organisation.yaml").write_text((ROOT / "overlay/synthetic/organisation.yaml").read_text())
    monkeypatch.setattr(check, "ROOT", tmp_path)
    _, _, files = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    monkeypatch.setattr(check, "evaluate", lambda *a: ("VALID", [], files))
    assert check.main([str(overlay), "--check"]) == 1
    assert check.main([str(overlay), "--write"]) == 0
    assert check.main([str(overlay), "--check"]) == 0


@pytest.mark.parametrize("edit, outcome, text", [
    (lambda o: o["exceptions"].append(dict(o["exceptions"][0], id="ORG-EXC-002", applies_to="HUB-STD-004",
                                           review_by="2020-01-01")), "fail", "ORG-EXC-002 expired on 2020-01-01"),
    (lambda o: o["exceptions"].append(dict(o["exceptions"][0], id="ORG-EXC-002", applies_to="HUB-STD-004",
                                           approval_evidence="TBD")), "block", "ORG-EXC-002 has no approval evidence"),
])
def test_an_exception_outside_the_model_is_still_checked(index, edit, outcome, text):
    fails, blocks = run(index, changed(edit))
    assert has(fails if outcome == "fail" else blocks, text)


def test_every_must_in_the_linked_standards_is_assigned_or_explained(index):
    model = changed(lambda m: m["out_of_scope"].pop("HUB-STD-004"), MODEL)
    fails, _ = run(index, model=model)
    assert has(fails, "must HUB-STD-004 in architecture/standards/hub-spoke-platform.yaml is neither assigned")
    model = changed(lambda m: m["out_of_scope"].pop("VNET-STD-004"), MODEL)
    fails, _ = run(index, model=model)
    assert has(fails, "must VNET-STD-004 in architecture/standards/virtual-network.yaml")


@pytest.mark.parametrize("edit, text", [
    (lambda m: m["out_of_scope"].update({"HUB-STD-999": "a reason long enough"}), "out_of_scope lists unknown requirement HUB-STD-999"),
    (lambda m: m["out_of_scope"].update({"HUB-STD-001": "a reason long enough"}), "HUB-STD-001 is both assigned and listed"),
    (lambda m: m["nodes"].append(dict(m["nodes"][1], **{"unique-id": "fw", "node-type": "service", "role": "firewall"})),
     "node fw is a service firewall"),
    (lambda m: m["nodes"].append(dict(m["nodes"][0], **{"unique-id": "hub-2"})), "needs 1 to 1 hub nodes, found 2"),
])
def test_a_model_the_root_cannot_render_fails(index, edit, text):
    fails, _ = run(index, model=changed(edit, MODEL))
    assert has(fails, text), fails


@pytest.mark.parametrize("edit, text", [
    (lambda o: o["platform_tags"].update(extra="value"), "platform_tags.extra has no tag_catalogue entry"),
    (lambda o: o["address_plan"]["allocations"][0].update(owner_role="0f1e2d3c-1111-2222-3333-444455556666"), "GUID"),
    (lambda o: o["flow_matrix"]["flows"][0].update(purpose="see /subscriptions/x"), "GUID or /subscriptions/"),
    (lambda o: o.update(synthetic=False), "says SYNTHETIC in a value"),
    (lambda o: o["adr_decisions"][0].update(date="2099-01-01"), "decision date 2099-01-01"),
    (lambda o: o["adr_decisions"][0].update(date="2026-02-30"), "decision date 2026-02-30"),
])
def test_ids_invented_evidence_and_impossible_dates_fail(index, edit, text):
    fails, _ = run(index, changed(edit))
    assert has(fails, text), fails


@pytest.mark.parametrize("edit, text", [
    (lambda o: o.update(organisation="tbd"), "organisation: name the organisation"),
    (lambda o: o["flow_matrix"]["flows"][0].update(ports=["TBD"]), "has TBD ports"),
])
def test_tbd_blocks_in_any_case_and_in_flows(index, edit, text):
    fails, blocks = run(index, changed(edit))
    assert fails == [] and has(blocks, text)


def test_the_schema_rejects_a_resource_id_as_a_name(index, tmp_path):
    overlay = changed(lambda o: o["address_plan"]["allocations"][0].update(
        resource_group="/subscriptions/x/resourceGroups/y"))
    assert check.schema_errors(overlay, "organisation-overlay.schema.json", "overlay")


def test_an_exception_that_changes_no_input_says_so(index):
    _, _, files = check.evaluate(ROOT / "overlay/synthetic", index, AS_OF)
    assert "excepted by ORG-EXC-001 until 2027-06-30. Recorded only" in files["evidence.md"]


def test_a_blocked_overlay_writes_nothing(tmp_path):
    overlay = tmp_path / "blocked"
    overlay.mkdir()
    (overlay / "organisation.yaml").write_text((ROOT / "overlay/example/organisation.yaml").read_text())
    assert check.main([str(overlay), "--write"]) == 2
    assert not (overlay / "generated").exists()


def test_acr_legacy_admin_paths_give_no_encryption_credit(index):
    model = {"nodes": [{"module": "containers/container-registry"}]}
    assert check.policy_controls("GR-002", model, index) == []
    assert "infra/policy-as-code/opa/acr/GR_001.rego" in check.policy_controls("GR-001", model, index)
    for rid in ("ACR-STD-004", "ACR-STD-005"):
        assert f"infra/policy-as-code/opa/acr/{rid.replace('-', '_')}.rego" in check.policy_controls(rid, model, index)


def test_acr_synthetic_exception_is_only_a_record_and_expires(index):
    # Same anonymous pull finding as the engine comparison. No approval or scanner skip.
    model = copy.deepcopy(MODEL)
    model["nodes"].append({"unique-id": "registry", "node-type": "service", "requirements": ["ACR-STD-005"]})
    overlay = copy.deepcopy(SYNTHETIC)
    exc = dict(overlay["exceptions"][0], id="ORG-EXC-002", applies_to="ACR-STD-005",
               scope="Synthetic registry only", owner_role="Registry operator",
               reason="Public test images", compensating_control="Only reviewed public content",
               review_by="2026-12-13")
    overlay["exceptions"].append(exc)
    fails, blocks, active = check.check_overlay(model, overlay, index, AS_OF)
    assert (fails, blocks) == ([], [])
    assert active["ACR-STD-005"] == exc
    assert "Recorded only" in check.exception_status("ACR-STD-005", exc, overlay)
    assert "ACR-STD-004" not in active
    assert "ACR-STD-005" not in check.check_overlay(MODEL, overlay, index, AS_OF)[2]
    exc["review_by"] = "2026-12-11"
    fails, _, active = check.check_overlay(model, overlay, index, AS_OF)
    assert has(fails, "ORG-EXC-002 expired")
    assert "ACR-STD-005" not in active
