"""Tests for infra/tests/azure/event-hubs/run.sh, with stub az, terraform, opa,
checkov, jq and as-built commands. Nothing here calls Azure.

The test file lives here because CI collects only scripts/tests and
infra/policy-as-code. The stubs keep a small pretend subscription in
state.json and write every call to calls.log, in order. The real
prerequisites.sh and teardown.sh run against the stub az.
"""

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from plan_guard_stub import install_guard_stub

REPO = Path(__file__).resolve().parents[4]
RUN = REPO / "infra/tests/azure/event-hubs/run.sh"
REAL_JQ = shutil.which("jq")

pytestmark = pytest.mark.skipif(
    not (REAL_JQ and shutil.which("rsync") and shutil.which("git") and shutil.which("bash")),
    reason="needs bash, jq, rsync and git",
)

COMMON = '''
import json, os, sys
D = os.environ["STUB_DIR"]
def log(name, args):
    with open(os.path.join(D, "calls.log"), "a") as f:
        f.write(name + " " + " ".join(args) + "\\n")
def load():
    p = os.path.join(D, "state.json")
    if os.path.exists(p):
        return json.load(open(p))
    return {"group": False, "tag": False, "res": [], "lock": False, "drift": False}
def save(st):
    json.dump(st, open(os.path.join(D, "state.json"), "w"))
def opt(args, name):
    return args[args.index(name) + 1] if name in args else None
'''

AZ = '''
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[1:]
log("az", a)
st = load()
env = os.environ
GUID = "00000000-0000-0000-0000-000000000001"
TYPES = {"vnet": "Microsoft.Network/virtualNetworks", "zone": "Microsoft.Network/privateDnsZones",
         "link": "Microsoft.Network/privateDnsZones/virtualNetworkLinks", "ns": "Microsoft.EventHub/namespaces",
         "pe": "Microsoft.Network/privateEndpoints", "nic": "Microsoft.Network/networkInterfaces",
         "kv": "Microsoft.KeyVault/vaults"}
NS_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-evh-test-eus-001/providers/Microsoft.EventHub/namespaces/ns/providers/Microsoft.Authorization/locks/lock-ns"
OTHER_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-other/providers/Microsoft.EventHub/namespaces/ns/providers/Microsoft.Authorization/locks/lock-other"
GROUP_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-evh-test-eus-001/providers/Microsoft.Authorization/locks/owner-lock"
LEAK = "-".join(["11111111", "2222", "3333", "4444", "555555555555"])
if env.get("SC_ACCOUNT_ID_STDERR") and a[:2] == ["account", "show"] and "--only-show-errors" not in a:
    sys.stderr.write("WARNING: object " + LEAK + " in /subscriptions/" + LEAK + "\\n")
def out(text): print(text)
if a[:2] == ["account", "show"]:
    out(env.get("SC_SUB_NAME", "stub-subscription") if opt(a, "--query") == "name" else GUID); sys.exit(0)
if a[:2] == ["provider", "show"]:
    out("Registered"); sys.exit(0)
if a[:2] == ["group", "exists"]:
    out("true" if st["group"] else "false"); sys.exit(0)
if a[:2] == ["group", "show"]:
    if not st["group"]: sys.exit(1)
    out("aac-event-hubs-test" if st["tag"] and "created-by" in (opt(a, "--query") or "") else ""); sys.exit(0)
if a[:2] == ["group", "create"]:
    st["group"] = True; st["tag"] = "created-by=aac-event-hubs-test" in a; save(st)
    if env.get("SC_SLEEP_AFTER_GROUP_CREATE"):
        open(os.path.join(D, "ready"), "w").write("x"); time.sleep(60)
    sys.exit(0)
if a[:2] == ["group", "delete"]:
    if env.get("SC_GROUP_DELETE_FAILS"): sys.exit(1)
    st.update(group=False, tag=False, res=[], lock=False, glock=False); save(st); sys.exit(0)
if a[0] == "network":
    kind = {"vnet": "vnet", "zone": "zone"}.get(a[2])
    if a[2] == "vnet" and a[3] == "subnet": kind, verb, name = "subnet", a[4], opt(a, "-n")
    elif a[2] == "private-dns" and a[3] == "zone": kind, verb, name = "zone", a[4], opt(a, "-n")
    elif a[2] == "private-dns" and a[3] == "link": kind, verb, name = "link", a[5], opt(a, "-n")
    else: kind, verb, name = "vnet", a[3], opt(a, "-n")
    if a[1] == "vnet" and a[2] == "subnet": kind, verb, name = "subnet", a[3], opt(a, "-n")
    if a[1] == "vnet" and a[2] != "subnet": kind, verb, name = "vnet", a[2], opt(a, "-n")
    if a[1] == "private-dns" and a[2] == "zone": kind, verb, name = "zone", a[3], opt(a, "-n")
    if a[1] == "private-dns" and a[2] == "link": kind, verb, name = "link", a[4], opt(a, "-n")
    if verb == "create":
        if kind not in st["res"]: st["res"].append(kind)
        save(st); sys.exit(0)
    if kind not in st["res"]: sys.exit(1)
    if opt(a, "--query") == "id":
        base = "/subscriptions/" + GUID + "/resourceGroups/rg/providers/Microsoft.Network/"
        out(base + {"subnet": "virtualNetworks/v/subnets/", "zone": "privateDnsZones/", "vnet": "virtualNetworks/", "link": "x/"}[kind] + name)
    sys.exit(0)
if a[:2] == ["resource", "list"]:
    if env.get("SC_LEAK_ON_LIST"):
        sys.stderr.write("ERROR: denied on /subscriptions/" + LEAK + "/resourceGroups/x, correlation " + LEAK + "\\n"); sys.exit(1)
    if env.get("SC_TYPE_LIST_FAILS") and opt(a, "--query") == "[].type": sys.exit(1)
    present = [TYPES[k] for k in st["res"] if k in TYPES]
    q = opt(a, "--query")
    rt = opt(a, "--resource-type")
    if q == "length(@)":
        out(len([t for t in present if rt is None or t == rt])); sys.exit(0)
    if q == "[].type":
        [out(t) for t in present]; sys.exit(0)
    if q == "[].[id,name]":
        [out("id:%s\tname-%s" % (k, k)) for k in st["res"] if k in TYPES and (rt is None or TYPES[k] == rt)]; sys.exit(0)
    if q == "[].id":
        [out("id:" + k) for k in st["res"] if k in TYPES and (rt is None or TYPES[k] == rt)]; sys.exit(0)
    [out(t + "\\tname") for t in present]; sys.exit(0)
if a[:2] == ["resource", "delete"]:
    kind = opt(a, "--ids").split(":", 1)[1]
    st["res"] = [r for r in st["res"] if r != kind and not (kind == "vnet" and r == "subnet") and not (kind == "pe" and r == "nic")]; save(st); sys.exit(0)
if a[:2] == ["lock", "delete"]:
    if opt(a, "--ids") == NS_LOCK: st["lock"] = False
    elif opt(a, "--ids") == OTHER_LOCK: st["olock"] = False
    else: st["glock"] = False
    save(st); sys.exit(0)
if a[:2] == ["lock", "list"]:
    held = ([(NS_LOCK, "lock-ns")] if st["lock"] else []) + ([(GROUP_LOCK, "owner-lock")] if st.get("glock") else []) + ([(OTHER_LOCK, "lock-other")] if st.get("olock") else [])
    if opt(a, "--query") == "[].[id,name]":
        [out(i + "\\t" + n) for i, n in held]
    elif opt(a, "--query") == "length(@)": out(len(held))
    elif held: out("CanNotDelete")
    sys.exit(0)
if a[:3] == ["eventhubs", "namespace", "delete"]:
    if st["lock"] and not env.get("SC_LOCK_NOT_ENFORCED"):
        sys.stderr.write("(ScopeLocked) The scope cannot perform delete operation because following scope(s) are locked\\n"); sys.exit(1)
    st["res"] = [r for r in st["res"] if r not in ("ns", "pe", "nic")]; save(st); sys.exit(0)
if a[:3] == ["eventhubs", "namespace", "show"]:
    if "ns" not in st["res"]: sys.exit(1)
    out(opt(a, "--name")); sys.exit(0)
if a[:3] == ["eventhubs", "namespace", "update"]:
    st["drift"] = True; save(st); out("false"); sys.exit(0)
sys.stderr.write("unexpected az call: %s\\n" % a); sys.exit(99)
'''

TERRAFORM = '''
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
chdir = next((x for x in sys.argv[1:] if x.startswith("-chdir=")), "")
a = [x for x in sys.argv[1:] if not x.startswith("-chdir=")]
log("terraform", a)
st = load()
sub = a[0]
def planfile(): return next(x for x in a if x.startswith("-out=")).split("=", 1)[1]
if sub == "init":
    if "-lockfile=readonly" not in a:
        sys.stderr.write("Error: the dependency lock file would change\\n"); sys.exit(1)
    print("Terraform has been successfully initialized!"); sys.exit(0)
if sub == "plan":
    if "-detailed-exitcode" in a:
        if st["drift"]:
            print("~ local_authentication_enabled = true -> false\\nPlan: 0 to add, 1 to change, 0 to destroy."); sys.exit(2)
        print("No changes."); sys.exit(0)
    if "-destroy" in a: kind, msg = "destroy", "Plan: 0 to add, 0 to change, 7 to destroy."
    elif "lock=null" in a: kind, msg = "unlock", "Plan: 0 to add, 0 to change, 1 to destroy."
    elif st["drift"]: kind, msg = "fix", "Plan: 0 to add, 1 to change, 0 to destroy."
    else: kind, msg = "create", "Plan: 7 to add, 0 to change, 0 to destroy."
    # Real Terraform colours the summary line unless told not to.
    if "-no-color" not in a and "-no-color" not in os.environ.get("TF_CLI_ARGS_plan", ""):
        msg = msg.replace("Plan:", "\\x1b[1mPlan:\\x1b[0m \\x1b[0m").replace("\\x1b[0m ", "\\x1b[0m", 2)
    open(planfile(), "w").write(kind); print(msg); sys.exit(0)
if sub == "show":
    kind = open(a[-1]).read()
    types = ["azurerm_eventhub_namespace", "azurerm_eventhub", "azurerm_private_endpoint", "azurerm_management_lock"]
    action = ["delete"] if kind == "destroy" else ["create"]
    changes = [{"address": "module.eh.module.namespace.%s.this" % t, "mode": "managed", "type": t, "change": {"actions": action}} for t in types]
    print(json.dumps({"resource_changes": changes})); sys.exit(0)
if sub == "apply":
    kind = open(a[-1]).read()
    if kind == "create":
        if os.environ.get("SC_LEAK"):
            g = "-".join(["11111111", "2222", "3333", "4444", "555555555555"]); sys.stderr.write("Error: denied on /subscriptions/" + g + "/resourceGroups/x for " + g + "\\n"); sys.exit(1)
        if "ns" in st["res"]:
            sys.stderr.write("Error: the namespace already exists\\n"); sys.exit(1)
        st["tf_owner"] = chdir
        st["res"] += [r for r in ("ns", "pe", "nic") if r not in st["res"]]; st["lock"] = True; save(st)
        print("Apply complete! Resources: 7 added, 0 changed, 0 destroyed.")
        if os.environ.get("SC_SLEEP_IN_APPLY"):
            open(os.path.join(D, "ready"), "w").write("x"); time.sleep(60)
        sys.exit(0)
    if kind == "fix":
        st["drift"] = False; save(st); print("Apply complete! Resources: 0 added, 1 changed, 0 destroyed."); sys.exit(0)
    if kind == "unlock":
        if os.environ.get("SC_UNLOCK_FAILS"):
            sys.stderr.write("Error: lock removal failed\\n"); sys.exit(1)
        st["lock"] = False; save(st); print("Apply complete! Resources: 0 added, 0 changed, 1 destroyed."); sys.exit(0)
    if kind == "destroy":
        if st.get("tf_owner") != chdir:
            print("Destroy complete! Resources: 0 destroyed."); sys.exit(0)
        if st["lock"]:
            sys.stderr.write("Error: ScopeLocked: the scope is locked\\n"); sys.exit(1)
        if os.environ.get("SC_DESTROY_FAILS"):
            sys.stderr.write("Error: destroy failed\\n"); sys.exit(1)
        st["res"] = [r for r in st["res"] if r not in ("ns", "pe", "nic")]; st["lock"] = False; save(st)
        print("Destroy complete! Resources: 7 destroyed."); sys.exit(0)
if sub == "output":
    if "-raw" in a and os.environ.get("SC_OUTPUT_LEAK"):
        g = "-".join(["11111111", "2222", "3333", "4444", "555555555555"]); sys.stderr.write("Error: no state for /subscriptions/" + g + " " + g + "\\n"); sys.exit(1)
    if "-raw" in a: print("evhns-aactest-test-eus-001"); sys.exit(0)
    print('id = "x"\\nname = "evhns-aactest-test-eus-001"\\nevent_hub_ids = {}'); sys.exit(0)
if sub == "state":
    if "ns" in st["res"] and st.get("tf_owner") == chdir:
        print("module.eh.azurerm_eventhub_namespace.this")
        if st["lock"]: print("module.eh.azurerm_management_lock.this")
    sys.exit(0)
sys.stderr.write("unexpected terraform call: %s\\n" % a); sys.exit(99)
'''

OPA = '''
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[1:]
log("opa", a)
src = opt(a, "--input") or ""
if src.endswith("plan.json"):
    if os.environ.get("SC_OPA_DENY_PLAN"):
        print('{"result": [{"expressions": [{"value": "GR-001 x: public access"}]}]}'); sys.exit(1)
    print("{}"); sys.exit(0)
if any(x.endswith("approved.json") for x in a):
    if os.environ.get("SC_OPA_APPROVED_FAILS"): print('"EH-STD-011 x: still denied"'); sys.exit(1)
    print("{}"); sys.exit(0)
print('"EH-STD-011 a: deletes"\\n"EH-STD-011 b: deletes"'); sys.exit(1)
'''

CHECKOV = '''
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
log("checkov", sys.argv[1:])
print("Passed checks: 9, Failed checks: 0, Skipped checks: 0")
'''

AS_BUILT = '''
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[1:]
log("as_built", a)
st = load()
bad = st["drift"] or os.environ.get("SC_ASBUILT_FAIL")
text = "# As-built evidence: event-hubs\\n\\n| Requirement | Outcome |\\n| --- | --- |\\n| EH-STD-004 | %s |\\n" % ("failed: SAS keys are on" if bad else "passed")
open(opt(a, "--evidence"), "w").write(text)
print(text)
sys.exit(1 if bad else 0)
'''

JQ = '#!/bin/bash\necho "jq $*" >> "$STUB_DIR/calls.log"\nexec "%s" "$@"\n' % REAL_JQ


def make_stubs(directory):
    directory.mkdir()
    (directory / "common.py").write_text(COMMON)
    for name, body in {"az": AZ, "terraform": TERRAFORM, "opa": OPA, "checkov": CHECKOV, "as_built": AS_BUILT}.items():
        path = directory / name
        path.write_text("#!%s\n%s" % (sys.executable, body))
        path.chmod(0o755)
    jq = directory / "jq"
    jq.write_text(JQ)
    jq.chmod(0o755)


@pytest.fixture
def kit(tmp_path):
    stubs = tmp_path / "stubs"
    make_stubs(stubs)
    install_guard_stub(stubs)
    work = tmp_path / "work"
    env = dict(os.environ)
    env.update(
        PATH="%s:%s" % (stubs, env["PATH"]),
        STUB_DIR=str(stubs),
        AZURE_CONFIG_DIR=str(tmp_path / "azprofile"),
        AS_BUILT_COMMAND=str(stubs / "as_built"),
    )
    for key in [k for k in env if k.startswith("SC_")]:
        del env[key]
    # GitHub sets CI=true, which changes what the scripts print. Tests that want
    # that behaviour set it themselves.
    env.pop("CI", None)
    return type("Kit", (), {"stubs": stubs, "work": work, "env": env})


def run(kit, work=None, extra=(), **kwargs):
    return subprocess.run(
        ["bash", str(RUN), "eastus", "001", "stub-subscription", str(work or kit.work), *extra],
        env=kit.env, capture_output=True, text=True, timeout=180, **kwargs,
    )


def calls(kit):
    path = kit.stubs / "calls.log"
    return path.read_text().splitlines() if path.exists() else []


def group_exists(kit):
    path = kit.stubs / "state.json"
    return bool(path.exists() and json.loads(path.read_text())["group"])


def index_of(lines, text):
    return next(i for i, line in enumerate(lines) if text in line)


def test_happy_path_runs_every_step_in_order_and_tears_down_once(kit):
    done = run(kit)
    assert done.returncode == 0, done.stderr + done.stdout
    steps = [line.split(":")[0] for line in done.stdout.splitlines() if line.startswith("STEP")]
    assert steps == [
        "STEP 1 prerequisites", "STEP 2 plan", "STEP 3 policy-checks", "STEP 4 apply", "STEP 5 as-built",
        "STEP 5c policy",
        "STEP 6 lock-refuses-delete", "STEP 7 drift", "STEP 8a destroy-plan-denied", "STEP 8b approved-removal",
        "STEP 8c destroy", "STEP 8d delete-group",
    ]
    assert "FAIL" not in done.stdout and "FINDING" not in done.stdout
    assert "STEP 5c policy: SKIP" in done.stdout
    assert "removed the lock, then terraform destroyed everything" in done.stdout
    log = calls(kit)
    assert sum("group delete" in line for line in log) == 1
    assert done.stderr.count("Teardown starts.") == 1
    assert index_of(log, "terraform init") < index_of(log, "terraform apply") < index_of(log, "namespace delete")
    assert not group_exists(kit)
    evidence = (kit.work / "evidence.md").read_text()
    assert "/subscriptions/" not in evidence and "00000000-0000" not in evidence
    assert "EH-STD-004" in evidence and "Commit:" in evidence


def test_step_3_denial_means_no_apply_and_the_group_is_still_deleted(kit):
    kit.env["SC_OPA_DENY_PLAN"] = "1"
    done = run(kit)
    assert done.returncode == 1
    assert "STEP 3 policy-checks: FAIL" in done.stdout
    log = calls(kit)
    assert not any(line.startswith("terraform apply") for line in log)
    assert sum("group delete" in line for line in log) == 1
    assert not group_exists(kit)


def test_failure_after_apply_still_destroys_and_tears_down(kit):
    kit.env["SC_ASBUILT_FAIL"] = "1"
    done = run(kit)
    assert done.returncode == 1
    assert "STEP 5 as-built: FAIL" in done.stdout
    log = calls(kit)
    applies = [line for line in log if line.startswith("terraform apply")]
    assert len(applies) == 3  # the plan, the lock removal, then the destroy plan
    assert "STEP 8a" not in done.stdout  # the failure path skips the OPA proof
    assert "STEP 8c destroy: PASS" in done.stdout
    assert not group_exists(kit)


@pytest.mark.parametrize("sig,message", [
    (signal.SIGINT, "Interrupted"), (signal.SIGTERM, "Terminated"), (signal.SIGHUP, "Hung up"),
])
def test_signal_after_apply_still_tears_down(kit, sig, message):
    kit.env["SC_SLEEP_IN_APPLY"] = "1"
    process = subprocess.Popen(
        ["bash", str(RUN), "eastus", "001", "stub-subscription", str(kit.work)],
        env=kit.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
    )
    ready = kit.stubs / "ready"
    deadline = time.time() + 90
    while not ready.exists() and time.time() < deadline:
        time.sleep(0.2)
    assert ready.exists()
    os.killpg(process.pid, sig)
    stdout, stderr = process.communicate(timeout=120)
    assert process.returncode != 0
    assert message in stderr
    assert "STEP 8c destroy: PASS" in stdout
    assert not group_exists(kit)
    assert sum("group delete" in line for line in calls(kit)) == 1


def test_azure_config_dir_unset_is_refused_before_any_az_call(kit):
    del kit.env["AZURE_CONFIG_DIR"]
    done = run(kit)
    assert done.returncode == 2
    assert "AZURE_CONFIG_DIR" in done.stderr
    assert calls(kit) == []


def test_work_dir_inside_the_repository_is_refused(kit):
    inside = REPO / "zz-run-sh-test-work-dir"
    done = run(kit, work=inside)
    assert done.returncode == 2
    assert "inside the repository" in done.stderr
    assert not inside.exists()
    assert calls(kit) == []


def test_subscription_mismatch_is_refused_before_anything_is_created(kit):
    kit.env["SC_SUB_NAME"] = "some-other-subscription"
    done = run(kit)
    assert done.returncode == 2
    assert "not the one you named" in done.stderr
    assert not any("create" in line or "terraform" in line for line in calls(kit))
    assert not group_exists(kit)


def test_the_lock_is_removed_before_destroy(kit):
    done = run(kit)
    assert done.returncode == 0, done.stderr + done.stdout
    assert "STEP 8c destroy: PASS" in done.stdout
    log = calls(kit)
    unlock = index_of(log, "lock=null")
    assert index_of(log, "approved.json") < unlock < index_of(log, "unlock.tfplan") + 1
    assert any(line.startswith("terraform plan -destroy") and "lock=null" in line for line in log)
    assert not group_exists(kit)


@pytest.mark.parametrize("failure", ["SC_OPA_APPROVED_FAILS", "SC_UNLOCK_FAILS"])
def test_failed_removal_proof_or_unlock_stops_cleanup(kit, failure):
    kit.env[failure] = "1"
    done = run(kit)
    assert done.returncode == 1, done.stderr + done.stdout
    log = calls(kit)
    plans = ["plan.tfplan", "fix.tfplan"]
    if failure == "SC_UNLOCK_FAILS":
        plans.append("unlock.tfplan")
    else:
        assert "STEP 8b approved-removal: FAIL" in done.stdout
    assert [Path(line).name for line in log if line.startswith("terraform apply ")] == plans
    assert not any("lock=null" in line and " -destroy " in line for line in log)
    assert not any(line.startswith(("az group delete", "az lock delete", "az resource delete")) for line in log)
    assert group_exists(kit) and state_of(kit)["lock"] is True


def test_a_failed_destroy_holds_automatic_deletion_and_allows_manual_recovery(kit):
    kit.env["SC_DESTROY_FAILS"] = "1"
    done = run(kit)
    assert done.returncode == 1
    assert "STEP 8c destroy: FAIL" in done.stdout
    assert "STEP 8d delete-group: FAIL" in done.stdout and "STILL EXISTS" in done.stderr
    assert group_exists(kit)
    destroy = index_of(calls(kit), "terraform apply " + str(kit.work / "destroy-unlocked.tfplan"))
    assert not any(" delete " in line or line.startswith(("guard ", "terraform apply")) for line in calls(kit)[destroy + 1:])
    kit.env.pop("SC_DESTROY_FAILS")
    assert teardown(kit, "--remove-leftovers").returncode == 0
    assert not group_exists(kit)


def test_keep_group_empties_the_pre_made_group_and_does_not_delete_it(kit):
    # A pre-made group with the tag, as in the CI test subscription.
    (kit.stubs / "state.json").write_text(json.dumps({"group": True, "tag": True, "res": [], "lock": False, "drift": False}))
    done = run(kit, extra=["--keep-group"])
    assert done.returncode == 0, done.stderr + done.stdout
    assert "STEP 8d empty-group: PASS" in done.stdout
    log = calls(kit)
    assert not any("group delete" in line or "group create" in line for line in log)
    assert any(line.startswith("az resource delete") for line in log)
    state = json.loads((kit.stubs / "state.json").read_text())
    assert state["group"] is True and state["res"] == []


def state_of(kit):
    return json.loads((kit.stubs / "state.json").read_text())


LEFTOVERS = {
    "group": True, "tag": True, "lock": True, "drift": False,
    "res": ["vnet", "subnet", "zone", "link", "ns", "pe", "nic"],
}


def teardown(kit, *flags):
    return subprocess.run(
        ["bash", str(RUN.parent / "teardown.sh"), "eastus", "001", "stub-subscription", *flags],
        env=kit.env, capture_output=True, text=True, timeout=120,
    )


def test_backstop_removes_a_leftover_namespace_and_lock_and_keeps_an_empty_group(kit):
    (kit.stubs / "state.json").write_text(json.dumps(LEFTOVERS))
    refused = teardown(kit, "--keep-group")
    assert refused.returncode == 1  # without the option it still refuses
    done = teardown(kit, "--remove-leftovers", "--keep-group")
    assert done.returncode == 0, done.stderr
    assert "Removing lock" in done.stderr and "Removing Event Hubs namespace" in done.stderr
    state = state_of(kit)
    assert state["group"] is True and state["res"] == [] and state["lock"] is False
    log = calls(kit)
    assert not any("group delete" in line for line in log)
    assert index_of(log, "lock delete") < index_of(log, "resource delete --ids id:ns")


def no_delete_was_called(kit):
    return not any(
        line.startswith(("az lock delete", "az resource delete", "az group delete")) for line in calls(kit)
    )


def test_remove_leftovers_refuses_a_group_without_the_tag(kit):
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, tag=False)))
    done = teardown(kit, "--remove-leftovers")
    assert done.returncode == 1
    assert "lacks the tag" in done.stderr
    assert no_delete_was_called(kit)


def test_remove_leftovers_refuses_a_tagged_group_holding_a_foreign_type_before_any_delete(kit):
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, res=LEFTOVERS["res"] + ["kv"])))
    done = teardown(kit, "--remove-leftovers")
    assert done.returncode == 1
    assert "Microsoft.KeyVault/vaults" in done.stderr and "does not create" in done.stderr
    assert no_delete_was_called(kit)
    assert state_of(kit)["lock"] is True


def test_a_failed_resource_type_list_stops_teardown_before_any_delete(kit):
    # The type guard must not pass because the list failed and showed nothing.
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, res=["vnet", "kv"], lock=False)))
    kit.env["SC_TYPE_LIST_FAILS"] = "1"
    done = teardown(kit)
    assert done.returncode != 0
    assert no_delete_was_called(kit)
    assert group_exists(kit)


def test_remove_leftovers_deletes_only_the_namespace_lock_and_refuses_a_lock_on_the_group(kit):
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, glock=True)))
    done = teardown(kit, "--remove-leftovers", "--keep-group")
    assert done.returncode == 1
    assert "lock the kit did not create" in done.stderr and "owner-lock" in done.stderr
    assert no_delete_was_called(kit)  # nothing is removed before the refusal
    state = state_of(kit)
    assert state["glock"] is True and state["lock"] is True and state["group"] is True


def test_remove_leftovers_refuses_a_namespace_lock_from_another_group_before_any_delete(kit):
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, olock=True)))
    done = teardown(kit, "--remove-leftovers")
    assert done.returncode == 1
    assert "lock-other" in done.stderr and "Refusing to remove it" in done.stderr
    assert no_delete_was_called(kit)
    assert state_of(kit)["olock"] is True


def test_teardown_under_ci_never_loses_its_last_line_and_works_by_any_path(kit):
    # The old form lost the last line to a race, so repeat it.
    (kit.stubs / "state.json").write_text(json.dumps(dict(LEFTOVERS, glock=True)))
    kit.env["CI"] = "true"
    # A slow sed makes the old exec-with-process-substitution form lose the last
    # line every time. A pipeline waits for scrub, so the new form keeps it.
    slow = kit.stubs / "slow"
    slow.mkdir()
    (slow / "sed").write_text('#!/bin/bash\nsleep 0.3\nexec /usr/bin/sed "$@"\n')
    (slow / "sed").chmod(0o755)
    kit.env["PATH"] = "%s:%s" % (slow, kit.env["PATH"])
    for i in range(20):
        if i % 2:
            cmd = ["bash", str(RUN.parent / "teardown.sh")]
            cwd = None
        else:
            cmd = ["bash", "./teardown.sh"]
            cwd = str(RUN.parent)
        # Send output to a file and read it the moment the script exits. A pipe
        # held open by a scrub process would hide a lost last line.
        captured = kit.stubs / "captured.txt"
        with open(captured, "w") as handle:
            done = subprocess.run(
                cmd + ["eastus", "001", "stub-subscription", "--remove-leftovers"],
                env=kit.env, stdout=handle, stderr=handle, timeout=120, cwd=cwd,
            )
        text = captured.read_text()
        assert done.returncode == 1, text
        last = text.rstrip("\n").splitlines()[-1]
        assert "Refusing to remove it" in last, text
        assert "<guid>" not in last and not re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-", text)


def test_teardown_under_ci_scrubs_az_errors_and_keeps_its_exit_status(kit):
    (kit.stubs / "state.json").write_text(json.dumps(LEFTOVERS))
    kit.env["CI"] = "true"
    kit.env["SC_LEAK_ON_LIST"] = "1"
    done = teardown(kit)
    text = done.stdout + done.stderr
    assert done.returncode != 0
    assert "<guid>" in text and "/subscriptions/<sub>" in text
    assert not re.search(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", text)
    assert "stub-subscription" not in text


def test_a_signal_while_prerequisites_runs_still_runs_teardown(kit):
    kit.env["SC_SLEEP_AFTER_GROUP_CREATE"] = "1"
    process = subprocess.Popen(
        ["bash", str(RUN), "eastus", "001", "stub-subscription", str(kit.work)],
        env=kit.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
    )
    ready = kit.stubs / "ready"
    deadline = time.time() + 90
    while not ready.exists() and time.time() < deadline:
        time.sleep(0.2)
    assert ready.exists()
    os.killpg(process.pid, signal.SIGINT)
    stdout, stderr = process.communicate(timeout=120)
    assert process.returncode != 0
    assert "Teardown starts." in stderr
    assert any("group delete" in line for line in calls(kit))
    assert not group_exists(kit)


def test_an_untagged_group_that_prerequisites_refuses_is_left_alone_and_not_reported_as_ours(kit):
    (kit.stubs / "state.json").write_text(json.dumps({"group": True, "tag": False, "res": [], "lock": False, "drift": False}))
    done = run(kit)
    assert done.returncode == 1
    assert group_exists(kit)
    assert not any("group delete" in line for line in calls(kit))
    assert "STILL EXISTS" not in done.stderr


def test_az_and_terraform_errors_outside_the_log_tails_are_scrubbed_in_ci(kit):
    kit.env["CI"] = "true"
    kit.env["SC_ACCOUNT_ID_STDERR"] = "1"
    kit.env["SC_OUTPUT_LEAK"] = "1"
    done = run(kit)
    text = done.stdout + done.stderr
    assert not re.search(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", text)
    assert "/subscriptions/" not in text.replace("/subscriptions/<sub>", "")
    assert "STEP 6 lock-refuses-delete: FAIL" in done.stdout
    assert not group_exists(kit)


def test_rerun_after_sigkill_fails_cleanly_and_remove_leftovers_recovers(kit):
    kit.env["SC_SLEEP_IN_APPLY"] = "1"
    first = subprocess.Popen(
        ["bash", str(RUN), "eastus", "001", "stub-subscription", str(kit.work)],
        env=kit.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
    )
    ready = kit.stubs / "ready"
    deadline = time.time() + 90
    while not ready.exists() and time.time() < deadline:
        time.sleep(0.2)
    assert ready.exists()
    os.killpg(first.pid, signal.SIGKILL)
    first.communicate(timeout=60)
    assert group_exists(kit) and state_of(kit)["lock"] is True

    del kit.env["SC_SLEEP_IN_APPLY"]
    before = len(calls(kit))
    second = run(kit, work=kit.work.parent / "work2")
    assert second.returncode == 2
    assert "already holds" in second.stderr and "--remove-leftovers" in second.stderr
    assert not any("delete" in line or line.startswith("terraform") for line in calls(kit)[before:])
    assert group_exists(kit)

    recovered = teardown(kit, "--remove-leftovers")
    assert recovered.returncode == 0, recovered.stderr
    assert not group_exists(kit)


def test_log_tails_hide_guids_and_subscription_paths(kit):
    kit.env["SC_LEAK"] = "1"
    kit.env["CI"] = "true"
    done = run(kit)
    text = done.stdout + done.stderr
    assert "STEP 4 apply: FAIL" in text
    assert "<guid>" in text and "/subscriptions/<sub>" in text
    assert not re.search(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", text)
    assert "stub-subscription" not in text  # CI=true hides the subscription name


def test_the_subscription_name_is_shown_outside_ci(kit):
    kit.env.pop("CI", None)
    done = run(kit)
    assert "Subscription in use: stub-subscription" in done.stderr
