"""The Key Vault certificate rotation test, run against a stand-in for the Azure CLI.

The stand-in makes real certificates with openssl, so the TLS half is real. It
shows nothing about Azure itself.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "infra/tests/azure/key-vault/rotation.py"
GUID = "11111111-2222-3333-4444-555555555555"

STUB = r'''#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
state = pathlib.Path(os.environ["STUB_STATE"])
fault = os.environ.get("STUB_FAULT", "")
a = sys.argv[1:]
open(state / "calls", "a").write(" ".join(a) + "\n")
def opt(name, default=None):
    return a[a.index(name) + 1] if name in a else default
def fail(text):
    sys.exit(text)
versions = sorted(state.glob("v*.pem"))
verb = " ".join(x for x in a[:3] if not x.startswith("-"))
if verb == "account show":
    print(json.dumps({"name": "test-sub", "id": "GUID", "user": {"type": os.environ.get("STUB_USER", "user")}}))
elif verb == "group exists":
    print("true" if (state / "group").exists() else "false")
elif verb == "group create":
    (state / "group").write_text("other" if fault == "foreign-group" else next(x for x in a if x.startswith("aac_run=")).split("=")[1])
elif verb == "group show":
    print((state / "group").read_text())
elif verb == "group delete":
    if fault != "stuck-group":
        (state / "group").unlink()
elif verb == "keyvault create":
    if fault == "no-vault":
        fail("The client 'person@example.com' could not create /subscriptions/GUID/x")
    print("/subscriptions/GUID/vault")
elif verb == "ad signed-in-user show":
    print("GUID")
elif verb == "role assignment create":
    pass
elif verb == "keyvault certificate create":
    if fault == "never-allowed" or (fault == "slow-role" and not (state / "tried").exists()):
        (state / "tried").touch()
        fail("(Forbidden) Caller is not authorized. oid=GUID")
    if fault == "hang":
        (state / "hanging").touch()
        import time; time.sleep(30)
    if fault == "no-rotation" and versions:
        sys.exit(0)
    policy = json.load(open(opt("--policy")[1:]))["x509CertificateProperties"]
    n = state / f"v{len(versions) + 1}"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30", "-subj", "/" + policy["subject"],
        "-keyout", f"{n}.key", "-out", f"{n}.crt", "-addext", "subjectAltName=DNS:" + policy["subjectAlternativeNames"]["dnsNames"][0],
        "-addext", "keyUsage=" + ",".join(policy["keyUsage"]), "-addext", "extendedKeyUsage=" + policy["ekus"][0]],
        check=True, capture_output=True)
    pathlib.Path(f"{n}.pem").write_text(open(f"{n}.key").read() + open(f"{n}.crt").read())
elif verb == "keyvault certificate show":
    tags = {} if fault == "no-owner" else {"owner": "test", "rotation_interval_days": "30"}
    print(json.dumps({"id": "https://x/certificates/c/" + versions[-1].stem, "attributes": {"enabled": True}, "tags": tags}))
elif verb == "keyvault certificate set-attributes":
    if fault != "still-enabled":
        (state / (opt("--version") + ".disabled")).touch()
elif verb == "keyvault secret download":
    v = opt("--version", versions[-1].stem)
    if fault == "slow-read-role" and not (state / "read").exists():
        (state / "read").touch()
        fail("(Forbidden) Caller is not authorized. oid=GUID")
    if fault == "stale-vault":
        v = "v1"
    if (state / (v + ".disabled")).exists():
        fail("(Forbidden) Operation get is not allowed on a disabled secret.")
    pathlib.Path(opt("--file")).write_text((state / (v + ".pem")).read_text())
else:
    fail("unexpected call: " + " ".join(a))
'''.replace("GUID", GUID)


@pytest.fixture
def kit(tmp_path):
    if not shutil.which("openssl"):
        pytest.skip("openssl is not installed")
    (tmp_path / "bin").mkdir()
    (tmp_path / "state").mkdir()
    (tmp_path / "tmp").mkdir()
    stub = tmp_path / "bin/az"
    stub.write_text(STUB)
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}", "STUB_STATE": str(tmp_path / "state"),
           "AZURE_CONFIG_DIR": str(tmp_path), "TMPDIR": str(tmp_path / "tmp"), "ROLE_WAIT": "2", "ROLE_POLL": "0"}

    def run(fault="", subscription="test-sub", **extra):
        done = subprocess.run([sys.executable, str(SCRIPT), subscription], capture_output=True, text=True, timeout=60,
                              env={**env, "STUB_FAULT": fault, **extra})
        assert GUID not in done.stdout + done.stderr
        assert "@" not in done.stdout + done.stderr
        assert list((tmp_path / "tmp").iterdir()) == [], "a private key was left behind"
        return done

    run.state = tmp_path / "state"
    run.env = env
    return run


def calls(kit):
    path = kit.state / "calls"
    return path.read_text() if path.exists() else ""


@pytest.mark.parametrize("fault", ["", "slow-role", "slow-read-role"])
def test_a_rotation_passes_and_leaves_no_group(kit, fault):
    done = kit(fault)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.count("PASS - ") == 6
    assert re.search(r"RESULT: PASS on \d{4}-\d\d-\d\d", done.stdout)
    assert not (kit.state / "group").exists()
    # The roles stay on the one vault, and nothing is purged.
    assert calls(kit).count("--scope /subscriptions/" + GUID + "/vault") == 2
    assert "purge" not in calls(kit)


@pytest.mark.parametrize("fault, message", [
    ("no-vault", "could not create"),
    ("never-allowed", "Forbidden"),
    ("no-owner", "owner and rotation interval"),
    ("no-rotation", "made no new version"),
    ("stale-vault", "still returns the old certificate"),
    ("still-enabled", "still hands out the old version"),
])
def test_a_failed_step_fails_the_run_and_still_cleans_up(kit, fault, message):
    done = kit(fault)
    assert done.returncode == 1
    assert message in done.stdout
    assert "STEP 6 clean-up: PASS" in done.stdout
    assert "RESULT: FAIL" in done.stdout


def test_a_group_that_stays_fails_the_run(kit):
    done = kit("stuck-group")
    assert done.returncode == 1
    assert "may still exist" in done.stdout


def test_a_group_without_this_runs_tag_is_not_deleted(kit):
    done = kit("foreign-group")
    assert done.returncode == 1
    assert "group delete" not in calls(kit)


def test_an_interrupted_run_cleans_up(kit):
    process = subprocess.Popen([sys.executable, str(SCRIPT), "test-sub"], stdout=subprocess.PIPE, text=True,
                               env={**kit.env, "STUB_FAULT": "hang"})
    for _ in range(300):
        if (kit.state / "hanging").exists():
            break
        time.sleep(0.05)
    process.send_signal(signal.SIGTERM)
    output, _ = process.communicate(timeout=30)
    assert process.returncode == 1
    assert "STEP 6 clean-up: PASS" in output


@pytest.mark.parametrize("extra", [
    {"subscription": "another"},
    {"STUB_USER": "servicePrincipal"},
    {"AZURE_CONFIG_DIR": ""},
    {"TEST_LOCATION": "nowhere"},
])
def test_it_refuses_before_it_creates_anything(kit, extra):
    done = kit(**extra)
    assert done.returncode == 2
    assert "Refusing to start" in done.stderr
    assert " create " not in calls(kit)


def test_it_refuses_a_group_that_already_exists(kit):
    (kit.state / "group").write_text("someone")
    assert kit().returncode == 2
    assert (kit.state / "group").exists()
