import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_as_built_by_id as by_id  # noqa: E402

GUID = "00000000-0000-0000-0000-000000000000"
RID = f"/subscriptions/{GUID}/resourceGroups/rg-x/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-x"
SERVICE = "managed-identity"
GOOD = {"tags": {"cost_centre": "c", "owner": "test", "environment": "e", "data_classification": "d"}}


def fake_az(documents, calls):
    """Stand in for subprocess.run. documents maps a read suffix to a document."""

    def run(command, **_):
        calls.append(command)
        url = command[command.index("--url") + 1]
        for suffix, doc in documents.items():
            if suffix and url.split("?")[0].endswith(suffix):
                return SimpleNamespace(returncode=0, stdout=json.dumps(doc), stderr="")
        return SimpleNamespace(returncode=0, stdout=json.dumps(documents.get(None, {})), stderr="")

    return run


def test_id_must_be_a_full_resource_id():
    for bad in ["", "id-x", f"/subscriptions/{GUID}", f"/subscriptions/{GUID}/resourceGroups/rg-x"]:
        with pytest.raises(by_id.InputError):
            by_id.check(SERVICE, bad, None, lambda *_: {})


def test_unknown_service_is_refused():
    with pytest.raises(by_id.InputError, match="no as-built mapping"):
        by_id.check("no-such-service", RID, None, lambda *_: {})


def test_reads_use_get_only_and_fill_the_id():
    calls = []
    get = by_id.reader(RID, fake_az({None: GOOD}, calls))
    get("", "2023-01-31")
    assert calls[0][:4] == ["az", "rest", "--method", "get"]
    assert RID in calls[0][-1] and "api-version=2023-01-31" in calls[0][-1]


def test_a_missing_resource_is_drift_not_an_input_error():
    def gone(command, **_):
        return SimpleNamespace(returncode=1, stdout="", stderr="ERROR: Not Found(ResourceNotFound)")

    _, found = by_id.check(SERVICE, RID, None, by_id.reader(RID, gone))
    assert found["MI-STD-019"].startswith("failed")


def test_an_access_error_is_an_input_error():
    def denied(command, **_):
        return SimpleNamespace(returncode=1, stdout="", stderr="AuthorizationFailed")

    with pytest.raises(by_id.InputError):
        by_id.reader(RID, denied)("", "v")


def test_failed_read_message_holds_no_id():
    def broken(command, **_):
        return SimpleNamespace(returncode=1, stdout="", stderr=f"AuthorizationFailed {RID} in {GUID}")

    with pytest.raises(by_id.InputError) as err:
        by_id.reader(RID, broken)("", "v")
    assert RID not in str(err.value) and GUID not in str(err.value)


def test_check_reports_pass_and_drift():
    documents = {None: GOOD, "/federatedIdentityCredentials": {"value": []}}
    _, found = by_id.check(SERVICE, RID, None, by_id.reader(RID, fake_az(documents, [])))
    assert found["MI-STD-019"] == "passed" or found["MI-STD-019"].startswith("passed (")
    drifted = {"tags": {**GOOD["tags"], "owner": ""}}
    _, found = by_id.check(SERVICE, RID, None, by_id.reader(RID, fake_az({None: drifted, "/federatedIdentityCredentials": {"value": []}}, [])))
    assert found["MI-STD-019"].startswith("failed")


def test_outcomes_never_hold_a_found_or_expected_value():
    documents = {None: {"tags": {**GOOD["tags"], "owner": "person-not-to-publish"}}, "/federatedIdentityCredentials": {"value": []}}
    _, found = by_id.check(SERVICE, RID, None, by_id.reader(RID, fake_az(documents, [])))
    assert found["MI-STD-019"] == "failed"
    assert set(found.values()) <= {"passed", "failed", "not checked"}


@pytest.mark.parametrize("service", ["key-vault", "event-hubs", "postgresql-flexible-server", "container-registry"])
def test_a_mapping_with_a_private_dns_check_is_refused_before_any_read(service):
    def no_read(*_):
        raise AssertionError("read Azure")

    with pytest.raises(by_id.InputError, match="private DNS"):
        by_id.check(service, RID, None, no_read)


def test_failed_read_message_scrubs_the_id_and_its_names_in_any_case():
    def broken(command, **_):
        return SimpleNamespace(returncode=1, stdout="", stderr=f"AuthorizationFailed {RID.upper()} group RG-X name ID-X")

    with pytest.raises(by_id.InputError) as err:
        by_id.reader(RID, broken)("", "v")
    message = str(err.value).lower()
    assert "authorizationfailed" in message and "rg-x" not in message and "id-x" not in message


NO_TEST = "standard: architecture/standards/managed-identity.yaml\nchecks:\n  - {requirement: MI-STD-019, note: private-value}\n"


@pytest.mark.parametrize("mapping", ["a: [private-value", "private-value: 1\n", "- private-value\n", NO_TEST])
def test_an_unreadable_mapping_exits_2_without_quoting_it(monkeypatch, tmp_path, capsys, mapping):
    path = tmp_path / "mine.yaml"
    path.write_text(mapping)
    assert run_main(monkeypatch, tmp_path, {}, [SERVICE, "--resource-id", RID, "--as-built", str(path)]) == 2
    assert "private-value" not in capsys.readouterr().err


def run_main(monkeypatch, tmp_path, documents, args, env=None):
    monkeypatch.setattr(by_id.subprocess, "run", lambda c, **k: fake_az(documents, [])(c, **k) if c[0] == "az" else subprocess.CompletedProcess(c, 0, "abc1234\n", ""))
    monkeypatch.delenv(by_id.ID_ENV, raising=False)
    for key, val in (env or {}).items():
        monkeypatch.setenv(key, val)
    return by_id.main(args)


def test_main_exit_codes_and_evidence_holds_no_id(monkeypatch, tmp_path, capsys):
    out = tmp_path / "e.md"
    fics = {"value": []}
    code = run_main(monkeypatch, tmp_path, {None: GOOD, "/federatedIdentityCredentials": fics}, [SERVICE, "--evidence", str(out)], {by_id.ID_ENV: RID})
    text = out.read_text()
    assert code == 1  # the credential checks fail on an empty list, which is a drift result
    assert "| MI-STD-005 | failed" in text
    assert RID not in text and GUID not in text and "/subscriptions/" not in text
    assert "Drift check: managed-identity" in text


def test_main_without_an_id_exits_2(monkeypatch, tmp_path, capsys):
    assert run_main(monkeypatch, tmp_path, {}, [SERVICE]) == 2
    assert by_id.ID_ENV in capsys.readouterr().err


def test_main_with_a_bad_id_exits_2_and_does_not_echo_it(monkeypatch, tmp_path, capsys):
    assert run_main(monkeypatch, tmp_path, {}, [SERVICE, "--resource-id", f"/subscriptions/{GUID}/oops"]) == 2
    assert GUID not in capsys.readouterr().err
