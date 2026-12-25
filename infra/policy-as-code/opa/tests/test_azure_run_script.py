"""Tests for the shared runner in infra/tests/azure, for all nine services, and
for setup-groups.sh. Stub az, terraform, opa, checkov and as-built commands
stand in for the real ones. Nothing here calls Azure.

test_event_hubs_run_script.py covers the Event Hubs behaviour in detail. The
stubs here keep three lessons from real runs: Terraform colours its output
unless told not to, GitHub sets CI=true, and Azure can store a different value
from the one sent.
"""

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

import pytest
import yaml

from plan_guard_stub import install_guard_stub

REPO = Path(__file__).resolve().parents[4]
KIT = REPO / "infra/tests/azure"
sys.path.insert(0, str(REPO / "scripts"))
import check_as_built  # noqa: E402
import check_names  # noqa: E402

pytestmark = pytest.mark.skipif(
    not all(shutil.which(t) for t in ("jq", "rsync", "git", "bash")), reason="needs bash, jq, rsync and git"
)

ANY_GUID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
AKS = "kubernetes-service"
PG = "postgresql-flexible-server"
LAW = "log-analytics-workspace"
HUB = "hub-spoke-platform"
MI = "managed-identity"
SERVICES = ["event-hubs", "virtual-network", "container-registry", "key-vault", AKS, PG, MI, LAW, HUB]
# Built, not written out: a literal "key-vault": "<name>" pair reads as a secret to the scanner.
# The AKS group name is shorter, so the node group name that Azure builds from it fits 80 characters.
PREFIX = ["aactest-evh", "aactest-network", "aactest-acr", "aactest-kv", "aacaks", "aactest-postgresql", "aactest-mi", "aactest-lawkit", "aactest-hubspoke"]
GROUP = {s: f"rg-{short}-test-eus-001" for s, short in zip(SERVICES, PREFIX)}
NODE_GROUP = f"MC_{GROUP[AKS]}_aks-aac-test-eus-001_eastus"
MARKER = {s: "aac-%s-test" % s for s in SERVICES} | {PG: "aac-postgresql-test"}
LOCKING = ["event-hubs", "key-vault", MI, LAW]
# Resources with no kit yet. setup-groups.sh still makes their groups and grants access.
# service: (short name in the group, whether the test makes a delete lock)
ACCESS_ONLY = {
    "log-analytics": ("law", False),
    "blob-storage": ("blob", True), "service-bus": ("sb", True), "container-apps": ("ca", True),
    "azure-sql": ("sql", True), "app-service": ("app", True), "functions": ("fn", True),
    "api-management": ("apim", True),
}
ACCESS_GROUP = {s: f"rg-aactest-{short}-test-eus-001" for s, (short, _) in ACCESS_ONLY.items()}
ACCESS_MARKER = {s: f"aac-{s}-test" for s in ACCESS_ONLY}
ACCESS_LOCKING = [s for s, (_, lock) in ACCESS_ONLY.items() if lock]
# Register test group codes that no kit or access-only service covers. setup-groups.sh makes an empty group for each.
EXTRA_CODES = [line.split()[0] for line in (KIT / "test-groups.txt").read_text().splitlines()
               if line.strip() and not line.startswith("#") and len(line.split()) == 1]
EXTRA_GROUP = {c: f"rg-aactest-{c}-test-eus-001" for c in EXTRA_CODES}

COMMON = '''
import json, os, re, sys, time
D = os.environ["STUB_DIR"]
GUID = "00000000-0000-0000-0000-000000000001"
a = sys.argv[1:]
def log(name):
    with open(os.path.join(D, "calls.log"), "a") as f:
        f.write(name + " " + " ".join(a) + "\\n")
def load():
    p = os.path.join(D, "state.json")
    return json.load(open(p)) if os.path.exists(p) else {"group": False, "tag": "", "res": [], "locks": [], "drift": False}
def save(st):
    json.dump(st, open(os.path.join(D, "state.json"), "w"))
def opt(name):
    return a[a.index(name) + 1] if name in a else None
'''

AZ = '''
from common import *
log("az")
st = load()
TYPES = {"vnet": "Microsoft.Network/virtualNetworks", "nsg": "Microsoft.Network/networkSecurityGroups",
         "acr": "Microsoft.ContainerRegistry/registries", "acr2": "Microsoft.ContainerRegistry/registries", "ns": "Microsoft.EventHub/namespaces",
         "zone": "Microsoft.Network/privateDnsZones", "link": "Microsoft.Network/privateDnsZones/virtualNetworkLinks",
         "pe": "Microsoft.Network/privateEndpoints", "kv": "Microsoft.KeyVault/vaults",
         "aks": "Microsoft.ContainerService/managedClusters", "pg": "Microsoft.DBforPostgreSQL/flexibleServers",
         "law": "Microsoft.OperationalInsights/workspaces", "mi": "Microsoft.ManagedIdentity/userAssignedIdentities"}
q = opt("--query")
# AKS makes its own node group and removes it with the cluster.
def drop_node_group():
    if not os.environ.get("SC_NODE_GROUP_STAYS"): st["node"] = False
if a[:2] == ["group", "exists"] and opt("--name").startswith("MC_"):
    if os.environ.get("SC_NODE_FORBIDDEN"):
        sys.stderr.write("(AuthorizationFailed)\\n"); sys.exit(1)
    print("true" if st.get("node") else "false"); sys.exit(0)
if a[:2] == ["identity", "show"] and q == "location":
    print("eastus"); sys.exit(0)
if a[:2] == ["identity", "show"] and q == "name":
    print(opt("--name")); sys.exit(0)
if a[:2] == ["identity", "show"]:
    print("/subscriptions/" + GUID + "/resourceGroups/p/providers/Microsoft.ManagedIdentity/userAssignedIdentities/" + (opt("-n") or opt("--name"))); sys.exit(0)
if a[:2] == ["aks", "get-credentials"]:
    if os.environ.get("SC_ADMIN_ALLOWED"): print("kubeconfig"); sys.exit(0)
    if os.environ.get("SC_ADMIN_OTHER_ERROR"): sys.stderr.write("(AuthorizationFailed) not allowed to do this.\\n"); sys.exit(1)
    sys.stderr.write("(BadRequest) Getting static credential is not allowed because this cluster is set to disable local accounts.\\n"); sys.exit(1)
if a[:2] == ["resource", "show"] and q == "name":
    print("name-under-test"); sys.exit(0)
if a[:2] == ["resource", "show"]:
    tags = {k: "test" for k in ("cost_centre", "owner", "environment", "data_classification")}
    second = {} if os.environ.get("SC_UNTAGGED_POOL") else tags
    pools = [{"enableNodePublicIP": False, "tags": tags}, {"enableNodePublicIP": bool(os.environ.get("SC_PUBLIC_NODE")), "tags": second}]
    print(json.dumps({"properties": {"agentPoolProfiles": pools}})); sys.exit(0)
def stored(sent):
    # Azure may accept a change and keep another value.
    if os.environ.get("SC_AZURE_KEEPS_VALUE"):
        print("false" if sent == "true" else "true")
    else:
        st["drift"] = True; save(st); print(sent)
    sys.exit(0)
if a[:2] == ["account", "show"]:
    print("stub-subscription" if q == "name" else GUID); sys.exit(0)
if a[:2] == ["provider", "show"]:
    print("Registered"); sys.exit(0)
if a[:3] == ["rest", "--method", "get"] and "/eventtypes/management/values?" in (opt("--url") or ""):
    if os.environ.get("SC_EVIDENCE_DENIED"):
        sys.stderr.write("AuthorizationFailed: " + GUID)
        sys.exit(1)
    page = {"value": [{"eventTimestamp": "2026-12-15T11:20:00Z",
                       "operationName": {"value": "Microsoft.Network/virtualNetworks/delete"},
                       "level": "Informational", "status": {"value": "Succeeded"},
                       "resourceId": "/subscriptions/" + GUID, "caller": "private@example.test"}]}
    if os.environ.get("SC_ACTIVITY_HAS_MORE"):
        page["nextLink"] = "https://next-page.invalid/private-token"
    print(json.dumps(page))
    sys.exit(0)
if a[:1] == ["rest"] and "Microsoft.CostManagement/query" in (opt("--url") or ""):
    if os.environ.get("SC_EVIDENCE_DENIED"):
        sys.stderr.write("AuthorizationFailed: " + GUID)
        sys.exit(1)
    rows = [] if os.environ.get("SC_NO_COST_ROWS") else [[0, "AUD"]]
    print(json.dumps({"properties": {"columns": [{"name": "PreTaxCost"}, {"name": "Currency"}], "rows": rows}}))
    sys.exit(0)
if a[:2] == ["group", "exists"]:
    print("true" if st["group"] else "false"); sys.exit(0)
if a[:2] == ["group", "show"]:
    if not st["group"]: sys.exit(1)
    print(st["tag"]); sys.exit(0)
if a[:2] == ["group", "create"]:
    st["group"] = True; st["tag"] = next(x.split("=", 1)[1] for x in a if x.startswith("created-by=")); save(st); sys.exit(0)
if a[:2] == ["group", "delete"]:
    st.update(group=False, tag="", res=[], locks=[]); save(st); sys.exit(0)
if a[:4] == ["network", "vnet", "subnet", "list"]:
    ordinary = {"defaultOutboundAccess": False, "networkSecurityGroup": {"id": "nsg"}}
    extra = [{"defaultOutboundAccess": True}] if os.environ.get("SC_SECOND_SUBNET") else []
    print(json.dumps([ordinary] + extra)); sys.exit(0)
if a[:4] == ["network", "vnet", "subnet", "update"]:
    stored("true")
if a[:4] == ["network", "vnet", "peering", "update"]:
    stored("true")
if a[:4] == ["network", "vnet", "peering", "list"]:
    # The hub holds one peering for each spoke. A spoke holds one, to the hub.
    hub = "vnet-aactest-hub-test-eus-001"
    mine = opt("--vnet-name")
    remote = "/subscriptions/" + GUID + "/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/"
    ordinary = {"peeringState": "Connected", "allowVirtualNetworkAccess": True, "allowForwardedTraffic": False,
                "allowGatewayTransit": False, "useRemoteGateways": False}
    peerings = [dict(ordinary, remoteVirtualNetwork={"id": remote + "spoke" + n}) for n in "12"] if mine == hub else [
        dict(ordinary, remoteVirtualNetwork={"id": remote + hub})]
    if os.environ.get("SC_PEERING_DISCONNECTED") and mine != hub: peerings[0]["peeringState"] = "Disconnected"
    print(json.dumps(peerings)); sys.exit(0)
if a[:2] == ["acr", "update"]:
    stored("true")
if a[:2] == ["resource", "update"]:
    stored("false")
if a[:3] == ["eventhubs", "namespace", "update"]:
    stored("false")
if a[:3] == ["eventhubs", "namespace", "delete"]:
    sys.stderr.write("(ScopeLocked) locked\\n"); sys.exit(1)
if a[:3] == ["eventhubs", "namespace", "show"]:
    print(opt("--name")); sys.exit(0)
if a[:2] == ["acr", "login"]:
    # The registry is private, so the data plane refuses the kit.
    sys.stderr.write("denied: client with IP is not allowed access.\\n"); sys.exit(1)
if a[:2] == ["keyvault", "update"]:
    # Setting the bypass to the value it already has (None) changes nothing.
    if opt("--bypass") == "None": sys.exit(0)
    stored(opt("--bypass"))
SINK_ID = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-law-test-eus-001/providers/Microsoft.OperationalInsights/workspaces/law-aactest-test-eus-001"
if a[:4] == ["monitor", "log-analytics", "workspace", "show"]:
    if os.environ.get("SC_SINK_MISSING"):
        sys.stderr.write("(ResourceNotFound) The Resource was not found.\\n"); sys.exit(1)
    print(SINK_ID if q == "id" else GUID); sys.exit(0)
# SC_AUDIT_ROWS_AFTER=N: rows show on the Nth query. SC_NO_AUDIT_ROWS: they never do.
if a[:3] == ["rest", "--method", "post"] and "api.loganalytics.io" in opt("--url"):
    st["queries"] = st.get("queries", 0) + 1; save(st)
    ready = not os.environ.get("SC_NO_AUDIT_ROWS") and st["queries"] >= int(os.environ.get("SC_AUDIT_ROWS_AFTER", "1"))
    row = [3, 240] if ready else [0, None]
    print(json.dumps({"tables": [{"columns": [{"name": "rows"}, {"name": "ingest_seconds"}], "rows": [row]}]})); sys.exit(0)
# Policy step. SC_POLICY_DEF_REFUSED, SC_POLICY_DELETE_FAILS, SC_NO_POLICY_STATE,
# SC_POLICY_AFTER=N (rows show on the Nth read), SC_POLICY_NONCOMPLIANT, SC_POLICY_STATE_VALUE=<text>,
# SC_POLICY_PREEXISTS (a definition of any name already exists), SC_POLICY_FOREIGN (the metadata is another run's)
# and SC_POLICY_SCAN_HANGS (the scan never returns) change the answer.
if a[:3] in (["policy", "definition", "list"], ["policy", "assignment", "list"]):
    if os.environ.get("SC_POLICY_DEFLIST_FAILS") and a[1] == "definition": sys.exit(1)
    pre = "def:" if a[1] == "definition" else "asg:"
    names = [x[4:] for x in st.get("policy", []) if x.startswith(pre)]
    if os.environ.get("SC_POLICY_LIST_LEAK"): names.append("aactest-leak")
    print("\\n".join(names)); sys.exit(0)
if a[:2] == ["policy", "definition"] or a[:2] == ["policy", "assignment"]:
    kind = "def:" if a[1] == "definition" else "asg:"
    name = opt("--name")
    meta = st.setdefault("pmeta", {})
    if a[2] == "show":
        if os.environ.get("SC_POLICY_PREEXISTS") and kind == "def:" and not st.get("policy"): sys.exit(0)
        if os.environ.get("SC_POLICY_THROTTLE_CHECK") and not st.get("policy"):
            sys.stderr.write("(TooManyRequests) throttled\\n"); sys.exit(1)
        if os.environ.get("SC_POLICY_THROTTLE_CLEANUP") and st.get("scanned"):
            sys.stderr.write("(TooManyRequests) throttled\\n"); sys.exit(1)
        if kind + name not in st.get("policy", []):
            sys.stderr.write("(%s) not found\\n" % ("PolicyDefinitionNotFound" if kind == "def:" else "PolicyAssignmentNotFound")); sys.exit(1)
        if q == "metadata.aac_run": print("another-run" if os.environ.get("SC_POLICY_FOREIGN") else meta.get(kind + name, ""))
        sys.exit(0)
    if a[2] == "create":
        if os.environ.get("SC_POLICY_DEF_REFUSED"):
            sys.stderr.write("(AuthorizationFailed) not allowed to write policy\\n"); sys.exit(1)
        if kind == "asg:" and "/resourceGroups/" not in opt("--scope"): sys.exit(98)
        if kind == "def:" and not (os.path.exists(opt("--rules")) and os.path.exists(opt("--params"))): sys.exit(97)
        token = next((x.split("=", 1)[1] for x in a if x.startswith("aac_run=")), "")
        if not token: sys.exit(95)
        meta[kind + name] = token
        st.setdefault("policy", []).append(kind + name); save(st)
        if os.environ.get("SC_POLICY_WRITES_THEN_FAILS") and kind == "def:":
            sys.stderr.write("(GatewayTimeout) the write may or may not have happened\\n"); sys.exit(1)
        sys.exit(0)
    if os.environ.get("SC_POLICY_DELETE_FAILS"): sys.exit(1)
    st["policy"] = [x for x in st.get("policy", []) if x != kind + name]; save(st); sys.exit(0)
if a[:3] == ["policy", "state", "trigger-scan"]:
    if "--no-wait" in a: sys.exit(96)
    if os.environ.get("SC_POLICY_SCAN_HANGS"):
        open(os.path.join(D, "scan.pid"), "w").write(str(os.getpid()))
        if os.environ.get("SC_POLICY_SCAN_IGNORES_TERM"):
            import signal
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
        time.sleep(60)
    st["scanned"] = True; save(st); sys.exit(0)
if a[:3] == ["policy", "state", "list"]:
    if os.environ.get("SC_POLICY_LIST_DENIED"):
        sys.stderr.write("(AuthorizationFailed) not allowed to read policy states\\n"); sys.exit(1)
    if os.environ.get("SC_POLICY_LIST_FAILS"):
        sys.stderr.write("(InternalServerError) try later\\n"); sys.exit(1)
    who = re.search(r"'([^']+)'", opt("--filter")).group(1)
    reads = st.setdefault("policy_reads", {})
    reads[who] = reads.get(who, 0) + 1; save(st)
    never = os.environ.get("SC_POLICY_NEVER_FIRST")
    if never and who.startswith("aactest-") and "-" + never + "-" in who: sys.exit(0)
    if st.get("scanned") and not os.environ.get("SC_NO_POLICY_STATE") and reads[who] >= int(os.environ.get("SC_POLICY_AFTER", "1")):
        word = os.environ.get("SC_POLICY_STATE_VALUE") or ("NonCompliant" if os.environ.get("SC_POLICY_NONCOMPLIANT") else "Compliant")
        rows = [word] * 2
        if os.environ.get("SC_POLICY_PARTIAL") and reads[who] == 1: rows = ["Compliant"]
        elif os.environ.get("SC_POLICY_PARTIAL"): rows = ["Compliant", "NonCompliant"]
        print("\\n".join(rows))
    sys.exit(0)
if a[:2] == ["tag", "update"]:
    stored(next(x.split("=", 1)[1] for x in a if x.startswith("owner=")))
if a[:2] == ["identity", "delete"]:
    sys.stderr.write("(ScopeLocked) locked\\n"); sys.exit(1)
if a[:2] == ["aks", "update"]:
    stored(opt("--auto-upgrade-channel"))
# SC_PG_RESTART_FAILS, SC_PG_RESTART_HANGS, and SC_PG_BUSY_AT_RESTART_2=N (N busy reads after the second restart).
if a[:3] == ["postgres", "flexible-server", "restart"]:
    st["restarts"] = st.get("restarts", 0) + 1
    if st["restarts"] == 2: st["busy"] = int(os.environ.get("SC_PG_BUSY_AT_RESTART_2", "0"))
    save(st)
    if os.environ.get("SC_PG_RESTART_HANGS"): import time; time.sleep(30)
    if os.environ.get("SC_PG_RESTART_FAILS"): sys.stderr.write("(InternalServerError) restart failed\\n"); sys.exit(1)
    sys.exit(0)
if a[:3] == ["postgres", "flexible-server", "parameter"]:
    stored(opt("--value"))
# SC_PG_BUSY=N: the server reports Updating for N reads, then Ready. While it is
# busy, the firewall list and the destroy fail as Azure does.
if a[:3] == ["postgres", "flexible-server", "show"] and q == "network.publicNetworkAccess":
    print(os.environ.get("SC_PUBLIC_ACCESS", "Disabled")); sys.exit(0)
if a[:3] == ["postgres", "flexible-server", "show"]:
    left = st.setdefault("busy", int(os.environ.get("SC_PG_BUSY", "0")))
    if left > 0:
        st["busy"] = left - 1; save(st); print("Updating"); sys.exit(0)
    print("Ready"); sys.exit(0)
if a[:3] == ["postgres", "flexible-server", "firewall-rule"]:
    if os.environ.get("SC_FIREWALL_LIST_FAILS") or st.get("busy", int(os.environ.get("SC_PG_BUSY", "0"))) > 0:
        sys.stderr.write("(ServerIsBusy) Cannot complete operation while server is busy processing another operation.\\n"); sys.exit(1)
    # Real Azure refuses the list on a server without public access. SC_FIREWALL_LIST_OK lets it answer.
    if not (os.environ.get("SC_FIREWALL_LIST_OK") or os.environ.get("SC_FIREWALL_RULE")):
        sys.stderr.write("ERROR: Firewall rule operations are not supported for a server without public access enabled.\\n"); sys.exit(1)
    print(1 if os.environ.get("SC_FIREWALL_RULE") else 0); sys.exit(0)
if a[:2] == ["ad", "signed-in-user"]:
    upn = os.environ.get("SC_UPN") or "stub-user@example.test"
    print(upn if q == "userPrincipalName" else GUID); sys.exit(0)
if a[:2] == ["keyvault", "delete"]:
    sys.stderr.write("(ScopeLocked) locked\\n"); sys.exit(1)
if a[:2] == ["keyvault", "show"]:
    print(opt("--name")); sys.exit(0)
if a[0] == "network":
    # Event Hubs prerequisites: show fails until the matching create has run.
    words = [w for w in a[1:] if w in ("vnet", "subnet", "private-dns", "zone", "link", "nsg")]
    kind = {"vnet": "vnet", "vnet subnet": "subnet", "private-dns zone": "zone", "private-dns link vnet": "link", "nsg": "nsg"}[" ".join(words)]
    if "create" in a:
        if kind not in st["res"]: st["res"].append(kind)
        save(st); sys.exit(0)
    if kind not in st["res"]: sys.exit(1)
    tail = {"subnet": "virtualNetworks/v/subnets/", "zone": "privateDnsZones/", "nsg": "networkSecurityGroups/"}.get(kind, "x/")
    if q == "id": print("/subscriptions/" + GUID + "/resourceGroups/rg/providers/Microsoft.Network/" + tail + opt("-n"))
    sys.exit(0)
if a[:2] == ["resource", "list"]:
    rt = opt("--resource-type")
    held = [k for k in st["res"] if k in TYPES and (rt is None or TYPES[k] == rt)]
    if q == "length(@)": print(len(held))
    elif q == "[].type": [print(TYPES[k].lower() if os.environ.get("SC_LOWER_TYPES") else TYPES[k]) for k in held]
    elif q == "[].[id,name]": [print("id:%s\\tname-%s" % (k, k)) for k in held]
    elif q == "[].id": [print("id:" + k) for k in held]
    else: [print(TYPES[k] + "\\tname") for k in held]
    sys.exit(0)
if a[:3] == ["rest", "--method", "delete"]:
    kind = opt("--url").split("?", 1)[0].split(":", 1)[1]
    # Azure's error body, as az rest prints it.
    if kind == "law" and os.environ.get("SC_DELETE_REFUSED_OTHER"):
        sys.stderr.write('Forbidden({"error":{"code":"AuthorizationFailed"}})\\n'); sys.exit(1)
    if kind == "law" and st["locks"] and not os.environ.get("SC_LOCK_DOES_NOT_HOLD"):
        sys.stderr.write('Conflict({"error":{"code":"ScopeLocked"}})\\n'); sys.exit(1)
    st["res"] = [r for r in st["res"] if r != kind]; save(st); sys.exit(0)
if a[:2] == ["resource", "delete"]:
    kind = opt("--ids").split(":", 1)[1]
    # A locked workspace refuses the delete, as Azure does.
    if kind == "law" and os.environ.get("SC_DELETE_REFUSED_OTHER"):
        sys.stderr.write("(AuthorizationFailed) not allowed\\n"); sys.exit(1)
    if kind == "law" and st["locks"] and not os.environ.get("SC_LOCK_DOES_NOT_HOLD"):
        sys.stderr.write("(ScopeLocked) locked\\n"); sys.exit(1)
    if kind == "aks" and not os.environ.get("SC_NODE_GROUP_STAYS"): st["node"] = False
    st["res"] = [r for r in st["res"] if r != kind and not (kind == "vnet" and r == "subnet")]; save(st); sys.exit(0)
if a[:2] == ["lock", "list"]:
    if q == "[].[id,name]": [print(i + "\\t" + i.rsplit("/", 1)[1]) for i in st["locks"]]
    elif q == "length(@)": print(len(st["locks"]))
    elif st["locks"]: print("CanNotDelete")
    sys.exit(0)
if a[:2] == ["lock", "delete"]:
    st["locks"] = [i for i in st["locks"] if i != opt("--ids")]; save(st); sys.exit(0)
sys.stderr.write("unexpected az call: %s\\n" % a); sys.exit(99)
'''

TERRAFORM = '''
from common import *
chdir = next(x for x in a if x.startswith("-chdir=")).split("=", 1)[1]
a = [x for x in a if not x.startswith("-chdir=")]
# Log without -chdir, so a test can look for "terraform apply".
import common
common.a = a
log("terraform")
st = load()
service = os.path.basename(chdir)
sub = a[0]
MADE = {"event-hubs": ["ns", "pe"], "virtual-network": ["vnet", "nsg"], "container-registry": ["acr"], "key-vault": ["kv", "pe"],
        "kubernetes-service": ["aks"], "postgresql-flexible-server": ["pg", "pe"], "log-analytics-workspace": ["law"],
        "managed-identity": ["mi"], "hub-spoke-platform": ["vnet"]}[service]
TYPES = {"event-hubs": [("azurerm_eventhub_namespace", ""), ("azurerm_eventhub", ""), ("azurerm_private_endpoint", ""), ("azurerm_management_lock", "")],
         "virtual-network": [("azapi_resource", "Microsoft.Network/virtualNetworks@2024-07-01"),
                             ("azapi_resource", "Microsoft.Network/virtualNetworks/subnets@2024-07-01"),
                             ("azurerm_network_security_group", "")],
         "container-registry": [("azurerm_container_registry", "")],
         "hub-spoke-platform": [("azapi_resource", "Microsoft.Network/virtualNetworks@2024-07-01"),
                                ("azapi_resource", "Microsoft.Network/virtualNetworks/subnets@2024-07-01"),
                                ("azurerm_virtual_network_peering", "")],
         "key-vault": [("azapi_resource", "Microsoft.KeyVault/vaults@2026-02-01"),
                       ("azapi_resource", "Microsoft.Network/privateEndpoints@2025-05-01"),
                       ("azapi_resource", "Microsoft.Authorization/locks@2020-05-01"),
                       ("azurerm_monitor_diagnostic_setting", "")],
         "kubernetes-service": [("azapi_resource", "Microsoft.ContainerService/managedClusters@2026-03-01"),
                                ("azapi_resource", "Microsoft.ContainerService/managedClusters/agentPools@2026-01-02-preview"),
                                ("azapi_update_resource", ""), ("azurerm_monitor_diagnostic_setting", "")],
         "postgresql-flexible-server": [("azurerm_postgresql_flexible_server", ""), ("azurerm_postgresql_flexible_server_configuration", ""),
                        ("azurerm_postgresql_flexible_server_active_directory_administrator", ""), ("azurerm_private_endpoint", ""),
                        ("azurerm_management_lock", ""), ("azurerm_monitor_diagnostic_setting", "")],
         "log-analytics-workspace": [("azapi_resource", "Microsoft.OperationalInsights/workspaces@2025-07-01"),
                                     ("azapi_resource", "Microsoft.Authorization/locks@2020-05-01")],
         "managed-identity": [("azurerm_user_assigned_identity", ""), ("azurerm_federated_identity_credential", ""),
                              ("azurerm_management_lock", "")]}[service]
ATTRIBUTE = {"event-hubs": "local_authentication_enabled", "virtual-network": "defaultOutboundAccess",
             "container-registry": "anonymous_pull_enabled", "key-vault": "bypass", "kubernetes-service": "upgradeChannel",
             "postgresql-flexible-server": "require_secure_transport", "managed-identity": "tags",
             "log-analytics-workspace": "disableLocalAuth", "hub-spoke-platform": "allow_forwarded_traffic"}[service]
LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-evh-test-eus-001/providers/Microsoft.EventHub/namespaces/ns/providers/Microsoft.Authorization/locks/lock-ns"
MI_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-mi-test-eus-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/mi/providers/Microsoft.Authorization/locks/lock-mi"
KV_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-kv-test-eus-001/providers/Microsoft.KeyVault/vaults/kv/providers/Microsoft.Authorization/locks/lock-kv"
PG_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-postgresql-test-eus-001/providers/Microsoft.DBforPostgreSQL/flexibleServers/pg/providers/Microsoft.Authorization/locks/lock-pg"
LAW_LOCK = "/subscriptions/" + GUID + "/resourceGroups/rg-aactest-lawkit-test-eus-001/providers/Microsoft.OperationalInsights/workspaces/law/providers/Microsoft.Authorization/locks/lock-law"
AZAPI_LOCKED = ("key-vault", "log-analytics-workspace")
def say(text, command):
    # Real Terraform colours its output unless told not to.
    if "-no-color" not in a and "-no-color" not in os.environ.get("TF_CLI_ARGS_" + command, ""):
        text = "\\x1b[0m\\x1b[1m" + text.replace(": ", ":\\x1b[0m ", 1)
    print(text)
def owned(): return st.get("owner") == chdir
if sub == "init":
    print("Terraform has been successfully initialized!"); sys.exit(0)
if sub == "plan":
    if "-detailed-exitcode" in a:
        if st["drift"]: say("~ %s\\nPlan: 0 to add, 1 to change, 0 to destroy." % ATTRIBUTE, "plan"); sys.exit(2)
        print("No changes."); sys.exit(0)
    out = next((x.split("=", 1)[1] for x in a if x.startswith("-out=")), None)
    if "-destroy" in a:
        module = os.path.join(chdir, "../../modules/containers/container-registry/main.tf")
        if (service == "container-registry" and owned() and not os.environ.get("SC_NO_PREVENT_DESTROY")
                and "prevent_destroy = true" in open(module).read()):
            sys.stderr.write("Error: Instance cannot be destroyed\\n"); sys.exit(1)
        kind, message = "destroy", "Plan: 0 to add, 0 to change, 3 to destroy."
    elif "lock=null" in a: kind, message = "unlock", "Plan: 0 to add, 0 to change, 1 to destroy."
    elif st["drift"]: kind, message = "fix", "Plan: 0 to add, 1 to change, 0 to destroy."
    else: kind, message = "create", "Plan: %d to add, 0 to change, 0 to destroy." % len(TYPES)
    if out: open(out, "w").write(kind)
    say(message, "plan"); sys.exit(0)
if sub == "show":
    if a[-1] == "-json":
        mine = [{"mode": "managed", "type": TYPES[0][0], "values": {"id": "id:" + MADE[0]}}] if owned() and MADE[0] in st["res"] else []
        if service == "log-analytics-workspace" and mine:
            mismatch = os.environ.get("SC_LAW_MISMATCH", "")
            mine += [{"mode": "managed", "type": "azapi_resource", "name": "lock", "values": {"parent_id": "id:other" if mismatch == "lock" else "id:law"}},
                     {"mode": "managed", "type": "azapi_resource_action", "name": "shared_keys", "values": {"resource_id": "id:other" if mismatch == "keys" else "id:law"}}]
            mine[0]["name"] = "this"
            # noprimary: no workspace, lock parent and keys id null. emptyid: all three empty. twoprimaries: workspace twice.
            if mismatch == "noprimary":
                mine = [dict(mine[1], values={"parent_id": None}), dict(mine[2], values={"resource_id": None})]
            if mismatch == "emptyid":
                for item in mine:
                    item["values"] = {k: "" for k in item["values"]}
            if mismatch == "twoprimaries":
                mine.append(dict(mine[0]))
        print(json.dumps({"values": {"root_module": {"child_modules": [{"resources": mine}]}}})); sys.exit(0)
    kind = open(a[-1]).read()
    action = ["delete"] if kind == "destroy" else ["create"]
    wanted = TYPES[1:] if os.environ.get("SC_PLAN_MISSING") else TYPES
    print(json.dumps({"resource_changes": [
        {"address": "%s.this%d" % (t, i), "mode": "managed", "type": t, "change": {"actions": action, "after": {"type": arm} if arm else {}}}
        for i, (t, arm) in enumerate(wanted)]})); sys.exit(0)
if sub == "apply":
    kind = open(a[-1]).read()
    if kind == "create":
        if os.environ.get("SC_APPLY_BUSY_ONCE") and not st.get("apply_failed_once"):
            st["apply_failed_once"] = True; save(st)
            sys.stderr.write("Error: ServerIsBusy: Cannot complete operation while server is busy processing another operation.\\n"); sys.exit(1)
        if os.environ.get("SC_APPLY_BUSY"):
            sys.stderr.write("Error: ServerIsBusy: Cannot complete operation while server is busy processing another operation.\\n"); sys.exit(1)
        if set(MADE) & set(st["res"]):
            sys.stderr.write("Error: a resource with this ID already exists\\n"); sys.exit(1)
        st["res"] += MADE; st["owner"] = chdir
        # Someone else's registry appears in the group while the test runs.
        if os.environ.get("SC_SECOND_REGISTRY"): st["res"].append("acr2")
        if service == "event-hubs": st["locks"] = [LOCK]
        if service == "key-vault": st["locks"] = [KV_LOCK]
        if service == "log-analytics-workspace": st["locks"] = [LAW_LOCK]
        if service == "managed-identity": st["locks"] = [MI_LOCK]
        if service == "postgresql-flexible-server": st["locks"] = [PG_LOCK]
        if service == "kubernetes-service": st["node"] = True
        save(st)
        if os.environ.get("SC_SLEEP_IN_APPLY"):
            open(os.path.join(D, "ready"), "w").write("x"); time.sleep(60)
        say("Apply complete! Resources: %d added, 0 changed, 0 destroyed." % len(TYPES), "apply"); sys.exit(0)
    if kind == "fix":
        st["drift"] = False; save(st); say("Apply complete! Resources: 0 added, 1 changed, 0 destroyed.", "apply"); sys.exit(0)
    if kind == "unlock":
        st["locks"] = []; save(st); say("Apply complete! Resources: 0 added, 0 changed, 1 destroyed.", "apply"); sys.exit(0)
    if kind == "destroy":
        if os.environ.get("SC_DESTROY_FAILS_ONCE") and not st.get("failed_once"):
            st["failed_once"] = True; save(st)
            sys.stderr.write("Error: ServerIsBusy: Cannot complete operation while server is busy processing another operation.\\n"); sys.exit(1)
        if os.environ.get("SC_DESTROY_FAILS"):
            sys.stderr.write("Error: the delete timed out\\n"); sys.exit(1)
        # The Key Vault module removes its lock before anything else.
        if service in AZAPI_LOCKED and owned(): st["locks"] = []
        if st["locks"]:
            sys.stderr.write("Error: ScopeLocked\\n"); sys.exit(1)
        if owned():
            st["res"] = [r for r in st["res"] if r not in MADE]; st["locks"] = []
            if service == "kubernetes-service" and not os.environ.get("SC_NODE_GROUP_STAYS"): st["node"] = False
            save(st)
        say("Destroy complete! Resources: 3 destroyed.", "apply"); sys.exit(0)
if sub == "output":
    if "-raw" in a:
        ids = {"log-analytics-workspace": "id:law", "postgresql-flexible-server": "id:pg-server-under-test"}
        print(ids.get(service, "name-under-test") if a[-1] == "id" else "name-under-test"); sys.exit(0)
    names = {"event-hubs": ["event_hub_ids", "id", "name"], "virtual-network": ["id", "name", "subnet_ids"],
             "container-registry": ["login_server", "registry_id"], "key-vault": ["id", "name", "uri"],
             "kubernetes-service": ["id", "private_fqdn"], "postgresql-flexible-server": ["id", "name", "fqdn"],
             "managed-identity": ["id", "name", "principal_id", "client_id", "tenant_id"],
             "log-analytics-workspace": ["id", "name", "workspace_id"],
             "hub-spoke-platform": ["hub_id", "hub_subnet_ids", "spoke_ids", "spoke_subnet_ids", "hub_to_spoke_peering_ids", "spoke_to_hub_peering_ids"]}[service]
    for n in names:
        if "-no-color" in os.environ.get("TF_CLI_ARGS_output", ""): print('%s = "x"' % n)
        else: print('\\x1b[0m%s = "x"' % n)
    sys.exit(0)
if sub == "state":
    if owned() and MADE[0] in st["res"]:
        print("module.m.%s.this" % TYPES[0][0])
        if st["locks"]: print("module.m.azapi_resource.lock[0]" if service in AZAPI_LOCKED else "module.m.azurerm_management_lock.this")
    sys.exit(0)
sys.stderr.write("unexpected terraform call: %s\\n" % a); sys.exit(99)
'''

OPA = '''
from common import *
log("opa")
if (opt("--input") or "").endswith("destroy.json") and not any(x.endswith("approved.json") for x in a):
    print('"EH-STD-011 a: deletes"\\n"EH-STD-011 b: deletes"'); sys.exit(1)
print("{}")
'''

CHECKOV = '''
from common import *
log("checkov")
print("Passed checks: 3, Failed checks: 0, Skipped checks: 0")
'''

AS_BUILT = '''
from common import *
log("as_built")
requirement = {"event-hubs": "EH-STD-004", "virtual-network": "VNET-STD-003", "container-registry": "ACR-STD-005", "key-vault": "KV-STD-003",
               "kubernetes-service": "AKS-STD-005", "postgresql-flexible-server": "PG-STD-003",
               "log-analytics-workspace": "LAW-STD-003", "managed-identity": "MI-STD-019", "hub-spoke-platform": "HUB-STD-007"}[a[0]]
drift = load()["drift"]
text = "| %s | %s |\\n" % (requirement, "failed: changed by hand" if drift else "passed")
open(opt("--evidence"), "w").write(text)
print(text)
sys.exit(1 if drift else 0)
'''


def stubs_in(directory, programs):
    directory.mkdir()
    (directory / "common.py").write_text(COMMON)
    for name, body in programs.items():
        path = directory / name
        path.write_text("#!%s\nimport os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n%s" % (sys.executable, body))
        path.chmod(0o755)


def base_env(tmp_path, stubs):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SC_")}
    env.update(PATH="%s:%s" % (stubs, env["PATH"]), STUB_DIR=str(stubs), AZURE_CONFIG_DIR=str(tmp_path / "profile"))
    # GitHub sets CI=true. Tests that want that behaviour set it themselves.
    env.pop("CI", None)
    return env


@pytest.fixture
def kit(tmp_path):
    stubs = tmp_path / "stubs"
    stubs_in(stubs, {"az": AZ, "terraform": TERRAFORM, "opa": OPA, "checkov": CHECKOV, "as_built": AS_BUILT})
    install_guard_stub(stubs)
    env = base_env(tmp_path, stubs)
    env["AS_BUILT_COMMAND"] = str(stubs / "as_built")
    return type("Kit", (), {"stubs": stubs, "work": tmp_path / "work", "env": env})


def command(kit, service, *extra, work=None):
    return ["bash", str(KIT / "run.sh"), service, "eastus", "001", "stub-subscription", str(work or kit.work), *extra]


def run(kit, service, *extra, work=None):
    return subprocess.run(command(kit, service, *extra, work=work), env=kit.env, capture_output=True, text=True, timeout=180)


def teardown(kit, service, *flags):
    return subprocess.run(
        ["bash", str(KIT / "teardown.sh"), service, "eastus", "001", "stub-subscription", *flags],
        env=kit.env, capture_output=True, text=True, timeout=120,
    )


def calls(kit):
    path = kit.stubs / "calls.log"
    return path.read_text().splitlines() if path.exists() else []


def state(kit):
    return json.loads((kit.stubs / "state.json").read_text())


def given(kit, service, **changes):
    start = {"group": True, "tag": MARKER[service], "res": [], "locks": [], "drift": False}
    (kit.stubs / "state.json").write_text(json.dumps(dict(start, **changes)))


def deleted_anything(kit):
    return any(line.startswith(("az lock delete", "az resource delete", "az group delete", "az rest --method delete")) for line in calls(kit))


STEPS = {
    "event-hubs": ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "5c SKIP", "6 PASS", "7 PASS", "8a PASS", "8b PASS", "8c PASS", "8d PASS"],
    "virtual-network": ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "6 SKIP", "7 PASS", "8c PASS", "8d PASS"],
    "container-registry": ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "5c SKIP", "6 PASS", "7 PASS", "8c SKIP", "8d PASS"],
    "key-vault": ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "5b PASS", "5c SKIP", "6 PASS", "7 PASS", "8c PASS", "8d PASS"],
    AKS: ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "5b PASS", "5c SKIP", "6 PASS", "7 PASS", "8c PASS", "8d PASS", "8e PASS"],
    PG: ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "5b PASS", "5c SKIP", "6 PASS", "7 PASS", "8c PASS", "8d PASS"],
    LAW: ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "6 PASS", "7 PASS", "8c PASS", "8d PASS"],
    HUB: ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "6 SKIP", "7 PASS", "8c PASS", "8d PASS"],
    MI: ["1 PASS", "2 PASS", "3 PASS", "4 PASS", "5 PASS", "6 PASS", "7 PASS", "8c PASS", "8d PASS"],
}


APPLY_PURPOSES = {
    "plan.tfplan": "create",
    "apply-retry.tfplan": "retry",
    "fix.tfplan": "repair",
    "unlock.tfplan": "unlock",
    "destroy.tfplan": "destroy",
    "destroy-unlocked.tfplan": "destroy",
    "destroy-retry.tfplan": "destroy-retry",
}


def assert_guarded_applies(kit, expected):
    """Check the exact path and immediately preceding decision for every apply."""
    log = calls(kit)
    seen = []
    for i, line in enumerate(log):
        if line.startswith("terraform apply "):
            name = Path(line).name
            plan = kit.work / name
            assert line.endswith(f" {plan}")
            assert i > 0 and log[i - 1] == f"guard {APPLY_PURPOSES[name]} {plan}"
            seen.append(name)
    assert seen == expected


def test_real_preflight_refuses_missing_authority_before_creating_anything(kit):
    """Exercise the actual CLI with no scope, while retaining every cloud and Terraform stub."""
    (kit.stubs / "python3").unlink()
    kit.env = {k: v for k, v in kit.env.items() if k in ("PATH", "STUB_DIR", "AZURE_CONFIG_DIR", "LD_LIBRARY_PATH")}
    # Reach the missing authority check even in a developer's dirty checkout.
    git = kit.stubs / "git"
    git.write_text(f"""#!/bin/sh
case "$3" in
    rev-parse) echo {"a" * 40} ;;
    status) exit 0 ;;
    *) exit 1 ;;
esac
""")
    git.chmod(0o755)
    done = run(kit, PG)
    assert done.returncode == 1 and "STEP 0 preflight: FAIL" in done.stdout
    record = (kit.work / "decisions.jsonl").read_text()
    decision = json.loads(record)
    assert decision["operation"] == "preflight" and decision["outcome"] == "hold"
    assert decision["revision"] == "a" * 40 and decision["checks"] == []
    assert "00000000-0000" not in record and "stub-subscription" not in record
    assert all(line.startswith(("az account show ", "az group exists ")) for line in calls(kit))


@pytest.mark.parametrize("service,hold,earlier", [
    (PG, "preflight", []),
    (PG, "prepare", []),
    (PG, "create", []),
    (PG, "retry", ["plan.tfplan"]),
    ("event-hubs", "before-proof", ["plan.tfplan"]),
    ("event-hubs", "before-drift", ["plan.tfplan"]),
    (PG, "repair", ["plan.tfplan"]),
    ("event-hubs", "unlock", ["plan.tfplan", "fix.tfplan"]),
    ("event-hubs", "destroy", ["plan.tfplan", "fix.tfplan", "unlock.tfplan"]),
    (PG, "unlock", ["plan.tfplan", "fix.tfplan"]),
    (PG, "destroy", ["plan.tfplan", "fix.tfplan", "unlock.tfplan"]),
    (PG, "destroy-retry", ["plan.tfplan", "fix.tfplan", "unlock.tfplan", "destroy-unlocked.tfplan"]),
    ("container-registry", "group-cleanup", ["plan.tfplan", "fix.tfplan"]),
])
def test_plan_hold_stops_apply_and_fallback_deletion(kit, service, hold, earlier):
    kit.env.update(SC_HOLD=hold, PG_WAIT_INTERVAL="0")
    if hold == "retry":
        kit.env["SC_APPLY_BUSY_ONCE"] = "1"
    if hold == "destroy-retry":
        kit.env["SC_DESTROY_FAILS_ONCE"] = "1"
    done = run(kit, service)
    assert done.returncode != 0, done.stdout + done.stderr
    log = calls(kit)
    held = [i for i, line in enumerate(log) if line.split()[:2] == ["guard", hold]]
    assert len(held) == 1
    assert_guarded_applies(kit, earlier)
    later = log[held[0] + 1:]
    assert not any(line.startswith(("terraform apply", "terraform destroy", "guard ")) for line in later)
    assert not any(line.startswith("az ") and " delete " in line for line in later)
    assert not any("/eventtypes/management/values?" in line or "Microsoft.CostManagement/query" in line for line in later)
    report = ElementTree.parse(kit.work / "junit.xml").getroot()
    assert int(report.get("failures")) > 0
    if hold in ("before-proof", "before-drift"):
        assert all(line.startswith("az group exists ") for line in later)
        assert sum("namespace delete " in line for line in log) == (1 if hold == "before-drift" else 0)
        assert not any("namespace update " in line for line in log)
    if hold == "preflight":
        assert not any(" create " in line or line.startswith("terraform ") for line in log)
    else:
        assert "Recovery hold" in done.stderr
        assert "STEP 8d delete-group: FAIL" in done.stdout
        assert state(kit)["group"] is True


@pytest.mark.parametrize("service,operation,remaining", [
    ("virtual-network", "delete-empty-group", []),
    ("container-registry", "delete-member", ["acr"]),
])
def test_cli_delete_rechecks_authority_after_cleanup_approval(kit, service, operation, remaining):
    kit.env["SC_HOLD"] = operation
    done = run(kit, service)
    assert done.returncode != 0 and "STEP 8d delete-group: FAIL" in done.stdout
    guards = [line.split()[1] for line in calls(kit) if line.startswith("guard ")]
    assert guards[-2:] == ["group-cleanup", operation]
    assert not deleted_anything(kit)
    assert state(kit)["group"] is True and state(kit)["res"] == remaining


def test_registry_endpoint_mode_stops_before_network_setup_on_scope_hold(kit):
    kit.env.update(AAC_ACR_PRIVATE_ENDPOINT="1", SC_HOLD="preflight")
    done = run(kit, "container-registry")
    assert done.returncode != 0 and "Nothing created" in done.stdout
    log = calls(kit)
    assert any(line.startswith("guard preflight ") for line in log)
    assert not any(" create " in line or line.startswith("terraform ") for line in log)


def test_changed_saved_plan_after_guard_stops_apply_retry_and_cleanup(kit):
    kit.env.update(SC_SWAP_AFTER_CHECK="create", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert (kit.work / "plan.tfplan").read_bytes() == b"swapped"
    assert done.returncode != 0 and "Recovery hold" in done.stderr
    assert_guarded_applies(kit, [])
    log = calls(kit)
    assert [line.split()[1] for line in log if line.startswith("guard ")][-1] == "create"
    assert not any("apply-retry.tfplan" in line for line in log)
    assert not deleted_anything(kit) and state(kit)["group"] is True


@pytest.mark.parametrize("operation", ["create", "group-cleanup"])
def test_empty_guard_result_does_not_authorise_mutation(kit, operation):
    kit.env["SC_EMPTY_REPLY"] = operation
    done = run(kit, "container-registry")
    assert done.returncode != 0 and "Recovery hold" in done.stderr
    assert_guarded_applies(kit, [] if operation == "create" else ["plan.tfplan", "fix.tfplan"])
    assert not deleted_anything(kit)
    assert state(kit)["group"] is True


def test_prior_run_material_is_never_reused_or_removed(kit):
    kit.work.mkdir()
    prior = kit.work / "plan.tfplan"
    prior.write_text("stale synthetic plan")
    done = run(kit, PG)
    assert done.returncode == 2 and "fresh, empty work directory" in done.stderr
    assert list(kit.work.iterdir()) == [prior] and prior.read_text() == "stale synthetic plan"
    assert not any(" create " in line or line.startswith(("terraform ", "guard ")) for line in calls(kit))
    assert not deleted_anything(kit)


def test_failed_directory_listing_does_not_prove_a_fresh_work_directory(kit):
    listing = kit.stubs / "ls"
    listing.write_text("#!/bin/sh\nexit 1\n")
    listing.chmod(0o755)
    done = run(kit, PG)
    assert done.returncode == 2 and "cannot verify work directory contents" in done.stderr
    assert not any(" create " in line or line.startswith(("terraform ", "guard ")) for line in calls(kit))
    assert not deleted_anything(kit)


def test_retry_and_destroy_retry_check_their_own_saved_plans(kit):
    kit.env.update(SC_APPLY_BUSY_ONCE="1", SC_DESTROY_FAILS_ONCE="1", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert_guarded_applies(kit, ["plan.tfplan", "apply-retry.tfplan", "fix.tfplan", "unlock.tfplan",
                                 "destroy-unlocked.tfplan", "destroy-retry.tfplan"])


def test_existing_group_is_kept_even_without_keep_flag(kit):
    given(kit, PG)
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert state(kit)["group"] is True and state(kit)["res"] == []
    assert not any(line.startswith("az group delete") for line in calls(kit))


@pytest.mark.parametrize("ci", ["true", None])
@pytest.mark.parametrize("service", SERVICES)
def test_each_service_passes_every_step_and_leaves_nothing(kit, service, ci):
    if ci:
        kit.env["CI"] = ci
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    steps = ["%s %s" % m for m in re.findall(r"^STEP (\w+) [\w-]+: (\w+)", done.stdout, re.M)]
    assert steps == STEPS[service]
    plans = ["plan.tfplan", "fix.tfplan"]
    if service in ("event-hubs", MI, PG):
        plans.extend(["unlock.tfplan", "destroy-unlocked.tfplan"])
    elif service != "container-registry":
        plans.append("destroy.tfplan")
    assert_guarded_applies(kit, plans)
    assert state(kit)["group"] is False
    assert state(kit).get("policy", []) == []
    assert not any(x.startswith("az policy") for x in calls(kit))
    evidence = (kit.work / "evidence.md").read_text()
    assert "Service: %s" % service in evidence
    assert not ANY_GUID.search(evidence) and "/subscriptions/" not in evidence
    assert ("stub-subscription" in done.stderr) is (ci is None)


@pytest.mark.parametrize("service", SERVICES)
def test_keep_group_empties_the_pre_made_group(kit, service):
    given(kit, service)
    done = run(kit, service, "--keep-group")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 8d empty-group: PASS" in done.stdout
    assert state(kit)["group"] is True and state(kit)["res"] == []
    assert not any("group delete" in line or "group create" in line for line in calls(kit))


@pytest.mark.parametrize("service", SERVICES)
def test_a_plan_without_an_expected_type_is_never_applied(kit, service):
    kit.env["SC_PLAN_MISSING"] = "1"
    done = run(kit, service)
    assert done.returncode == 1
    assert "STEP 3 policy-checks: FAIL" in done.stdout
    assert not any(line.startswith("terraform apply") for line in calls(kit))
    assert state(kit)["group"] is False


@pytest.mark.parametrize("service", SERVICES)
def test_azure_storing_another_value_fails_the_drift_step_and_still_tears_down(kit, service):
    kit.env["SC_AZURE_KEEPS_VALUE"] = "1"
    done = run(kit, service)
    assert done.returncode == 1
    assert "STEP 7 drift: FAIL" in done.stdout and "did not take" in done.stdout
    assert state(kit)["group"] is False


def interrupted(kit, service, sig):
    kit.env["SC_SLEEP_IN_APPLY"] = "1"
    process = subprocess.Popen(
        command(kit, service), env=kit.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
    )
    deadline = time.time() + 90
    while not (kit.stubs / "ready").exists() and time.time() < deadline:
        time.sleep(0.2)
    assert (kit.stubs / "ready").exists()
    os.killpg(process.pid, sig)
    stdout, stderr = process.communicate(timeout=120)
    del kit.env["SC_SLEEP_IN_APPLY"]
    return process.returncode, stdout, stderr


@pytest.mark.parametrize("sig", [signal.SIGINT, signal.SIGTERM, signal.SIGHUP])
@pytest.mark.parametrize("service", ["virtual-network", "container-registry", "key-vault", AKS, MI, LAW, HUB])
def test_a_signal_during_apply_still_tears_down(kit, service, sig):
    code, stdout, stderr = interrupted(kit, service, sig)
    assert code != 0
    assert "STEP 8d delete-group: PASS" in stdout, stdout + stderr
    assert state(kit)["group"] is False


@pytest.mark.parametrize("service", ["virtual-network", "container-registry", "key-vault", AKS, MI, LAW, HUB])
def test_a_run_after_a_kill_does_not_delete_what_it_did_not_make(kit, service):
    interrupted(kit, service, signal.SIGKILL)
    left, before = state(kit)["res"], len(calls(kit))
    second = run(kit, service, work=kit.work.parent / "work2")
    assert second.returncode == 2 and "already holds" in second.stderr
    assert not any("delete" in line or line.startswith("terraform") for line in calls(kit)[before:])
    assert state(kit)["res"] == left
    recovered = teardown(kit, service, "--keep-group", "--remove-leftovers")
    assert recovered.returncode == 0, recovered.stderr
    assert state(kit)["group"] is True and state(kit)["res"] == []
    recovered = teardown(kit, service, "--remove-leftovers")
    assert recovered.returncode == 0, recovered.stderr
    assert state(kit)["group"] is False


def fast_diagnostics(kit, wait="3", poll="1"):
    kit.env.update(DIAG_WAIT_SECONDS=wait, DIAG_POLL_SECONDS=poll, DIAG_RESEND_SECONDS="2")


# The kits that prove their logs reach the shared workspace, and the table each one reads.
# Key Vault makes an event. AKS writes logs on its own.
DIAGNOSTICS = {"key-vault": "AZKVAuditLogs", AKS: "AKSAuditAdmin", PG: "PGSQLServerLogs"}
LOGGED = pytest.mark.parametrize("service", list(DIAGNOSTICS))


@LOGGED
def test_a_logging_kit_waits_for_rows_and_reports_the_delay(kit, service):
    fast_diagnostics(kit)
    kit.env["SC_AUDIT_ROWS_AFTER"] = "2"
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    line = next(x for x in done.stdout.splitlines() if x.startswith("STEP 5b diagnostics: PASS"))
    assert DIAGNOSTICS[service] in line and re.search(r"First row seen \d+ seconds after", line), line
    assert "ingestion delay was 240 seconds" in line
    queries = [x for x in calls(kit) if x.startswith("az rest --method post --url https://api.loganalytics.io/")]
    assert len(queries) == 2 and all(DIAGNOSTICS[service] in x for x in queries)
    evidence = (kit.work / "evidence.md").read_text()
    assert "5b | diagnostics | PASS" in evidence and not ANY_GUID.search(evidence)
    assert state(kit)["group"] is False


@LOGGED
def test_a_logging_kit_fails_when_no_row_arrives_and_still_tears_down(kit, service):
    fast_diagnostics(kit)
    kit.env["SC_NO_AUDIT_ROWS"] = "1"
    done = run(kit, service)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5b diagnostics: FAIL" in done.stdout and re.search(r"no [^\n]*\b%s\b[^\n]* row" % DIAGNOSTICS[service], done.stdout)
    assert "STEP 6 " not in done.stdout and "STEP 7 " not in done.stdout
    assert "STEP 8d delete-group: PASS" in done.stdout and state(kit)["group"] is False


@LOGGED
def test_a_logging_kit_stops_in_step_1_when_the_shared_workspace_cannot_be_read(kit, service):
    kit.env["SC_SINK_MISSING"] = "1"
    done = run(kit, service)
    assert done.returncode == 1
    assert "STEP 1 prerequisites: FAIL" in done.stdout and "workspace" in done.stdout
    assert not any(x.startswith("terraform apply") for x in calls(kit))
    assert state(kit)["group"] is False


@LOGGED
def test_a_logging_kit_keeps_the_workspace_id_out_of_command_lines_and_evidence(kit, service):
    fast_diagnostics(kit)
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    assert not any("Microsoft.OperationalInsights" in x for x in calls(kit) if x.startswith("terraform"))
    assert not ANY_GUID.search((kit.work / "evidence.md").read_text())


@pytest.mark.parametrize("service", ["key-vault", AKS])
def test_a_logging_kit_copies_the_diagnostic_setting_module_for_the_example(kit, service):
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    assert (kit.work / "terraform/modules/management/diagnostic-setting/main.tf").is_file()


def test_the_key_vault_kit_makes_an_audit_event_without_a_data_role_or_a_change(kit):
    fast_diagnostics(kit)
    done = run(kit, "key-vault")
    assert done.returncode == 0, done.stdout + done.stderr
    used = [x for x in calls(kit) if x.startswith("az keyvault update")]
    # A management-plane update that sets the bypass to the value it has: it logs, it changes nothing.
    assert used and all("--bypass None" in x for x in used[:1])
    assert not any(re.search(r"keyvault (secret|key|certificate)|role assignment", x) for x in calls(kit))
    assert state(kit)["drift"] is False


def test_the_aks_kit_makes_no_event_because_the_cluster_logs_on_its_own(kit):
    fast_diagnostics(kit)
    done = run(kit, AKS)
    assert done.returncode == 0, done.stdout + done.stderr
    line = next(x for x in done.stdout.splitlines() if x.startswith("STEP 5b diagnostics: PASS"))
    assert "audit event" not in line


def test_the_registry_kit_has_no_diagnostics_step_because_a_refused_login_is_not_logged(kit):
    # Run on 12 December 2026: the registry is private, the kit has no path in, and a refused
    # `az acr login --expose-token` left no ContainerRegistryLoginEvents row in 15 minutes.
    done = run(kit, "container-registry")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 5b" not in done.stdout
    assert not any("api.loganalytics.io" in x or x.startswith("az acr login") for x in calls(kit))


def test_the_postgresql_kit_restarts_the_server_after_the_setting_exists_and_makes_no_client_or_role(kit):
    # An idle server wrote no PostgreSQLLogs row on 12 or 15 December 2026. The owner approved one more
    # restart-only run: no client, no database role, no firewall rule.
    fast_diagnostics(kit)
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    log = calls(kit)
    restart = next(i for i, x in enumerate(log) if x.startswith("az postgres flexible-server restart"))
    first_query = next(i for i, x in enumerate(log) if "api.loganalytics.io" in x)
    applied = max(i for i, x in enumerate(log) if x.startswith("terraform apply") and x.endswith("/plan.tfplan"))
    assert applied < restart < first_query
    assert not any(re.search(r"role assignment|firewall-rule (create|update)|psql|execute", x) for x in log)
    assert "restart" in next(x for x in done.stdout.splitlines() if x.startswith("STEP 5b diagnostics: PASS"))


def test_the_postgresql_kit_reads_both_log_tables_for_this_server_only(kit):
    fast_diagnostics(kit)
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    query = next(x for x in calls(kit) if "api.loganalytics.io" in x)
    assert "PGSQLServerLogs" in query and "AzureDiagnostics" in query and "PostgreSQLLogs" in query
    assert "_ResourceId =~ 'id:pg-server-under-test'" in query


def test_the_postgresql_kit_waits_for_the_server_to_be_ready_after_the_restart(kit):
    fast_diagnostics(kit)
    kit.env.update(SC_PG_BUSY="2", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    log = calls(kit)
    restart = next(i for i, x in enumerate(log) if x.startswith("az postgres flexible-server restart"))
    assert any(x.startswith("az postgres flexible-server show") for x in log[restart + 1:log.index(next(x for x in log if "api.loganalytics.io" in x))])


def test_the_postgresql_kit_sets_a_delete_lock_and_removes_it_with_its_own_plan_before_the_destroy(kit):
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    applies = [Path(x).name for x in calls(kit) if x.startswith("terraform apply ")]
    assert applies == ["plan.tfplan", "fix.tfplan", "unlock.tfplan", "destroy-unlocked.tfplan"]
    assert "removed the lock, then terraform destroyed everything." in (kit.work / "evidence.md").read_text() + done.stdout
    assert not any(x.startswith("az lock delete") for x in calls(kit))
    assert json.loads((KIT / PG / "postgresql-flexible-server.tfvars.json").read_text())["lock"] == {}


def test_a_refused_postgresql_unlock_stops_teardown_and_deletes_nothing(kit):
    # The guard refuses the unlock plan. Nothing is destroyed or removed by hand, and the lock stays.
    kit.env["SC_HOLD"] = "unlock"
    done = run(kit, PG)
    assert done.returncode != 0
    assert not any(x.startswith("terraform apply") and x.endswith("destroy-unlocked.tfplan") for x in calls(kit))
    assert not deleted_anything(kit)
    assert state(kit)["locks"] != []


def test_postgresql_teardown_removes_the_kit_lock_before_the_server(kit):
    lock = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/%s/providers/Microsoft.DBforPostgreSQL/flexibleServers/pg/providers/Microsoft.Authorization/locks/lock-pg" % GROUP[PG]
    given(kit, PG, res=["pg"], locks=[lock])
    done = teardown(kit, PG, "--keep-group", "--remove-leftovers")
    assert done.returncode == 0, done.stdout + done.stderr
    log = calls(kit)
    unlock = next(i for i, x in enumerate(log) if x.startswith("az lock delete"))
    server = next(i for i, x in enumerate(log) if x.startswith("az resource delete --ids id:pg "))
    assert unlock < server and state(kit)["locks"] == []


def diagnostics_lines(done):
    return [x for x in done.stdout.splitlines() if x.startswith("STEP 5b diagnostics:")]


def restarts(kit):
    return sum(x.startswith("az postgres flexible-server restart") for x in calls(kit))


def test_the_postgresql_kit_does_not_restart_a_server_that_is_not_ready(kit):
    fast_diagnostics(kit)
    kit.env.update(SC_PG_BUSY="100000", PG_WAIT_INTERVAL="0", PG_WAIT_SECONDS="1")
    done = run(kit, PG)
    assert restarts(kit) == 0
    assert len(diagnostics_lines(done)) == 1 and "FAIL - the server was not Ready" in diagnostics_lines(done)[0]


def test_a_postgresql_restart_that_fails_is_one_fail_record_with_no_audit_wording(kit):
    fast_diagnostics(kit)
    kit.env["SC_PG_RESTART_FAILS"] = "1"
    done = run(kit, PG)
    assert done.returncode == 1
    assert diagnostics_lines(done) == ["STEP 5b diagnostics: FAIL - the event could not be made."]


def test_a_later_postgresql_restart_that_never_gets_ready_does_not_add_a_fail_to_a_pass(kit):
    fast_diagnostics(kit, wait="20")
    kit.env.update(DIAG_RESEND_SECONDS="0", SC_AUDIT_ROWS_AFTER="3", SC_PG_BUSY_AT_RESTART_2="1",
                   PG_WAIT_INTERVAL="0", PG_WAIT_SECONDS="0")
    done = run(kit, PG)
    assert restarts(kit) == 2
    assert len(diagnostics_lines(done)) == 1 and "PASS" in diagnostics_lines(done)[0]
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_postgresql_kit_restarts_at_most_twice(kit):
    fast_diagnostics(kit, wait="5")
    kit.env.update(DIAG_RESEND_SECONDS="0", SC_NO_AUDIT_ROWS="1")
    done = run(kit, PG)
    assert restarts(kit) == 2
    assert "(2 events sent)" in diagnostics_lines(done)[0] and "audit" not in diagnostics_lines(done)[0]


def test_the_postgresql_kit_does_not_restart_after_the_deadline(kit):
    fast_diagnostics(kit, wait="1", poll="2")
    kit.env.update(DIAG_RESEND_SECONDS="0", SC_NO_AUDIT_ROWS="1")
    run(kit, PG)
    assert restarts(kit) == 1


def test_a_postgresql_restart_that_hangs_is_cut_off(kit):
    fast_diagnostics(kit)
    kit.env.update(SC_PG_RESTART_HANGS="1", PG_AZ_TIMEOUT="1")
    started = time.monotonic()
    done = run(kit, PG)
    assert time.monotonic() - started < 25
    assert len(diagnostics_lines(done)) == 1 and "FAIL" in diagnostics_lines(done)[0]


def test_the_postgresql_query_has_a_start_time_from_this_run(kit):
    fast_diagnostics(kit)
    before = datetime.now(timezone.utc).replace(microsecond=0)
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    query = next(x for x in calls(kit) if "api.loganalytics.io" in x)
    stamp = re.search(r"TimeGenerated >= datetime\((\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\)", query).group(1)
    assert before <= datetime.fromisoformat(stamp.replace("Z", "+00:00")) <= datetime.now(timezone.utc)


def test_the_log_query_lives_in_lib_sh_only():
    # PR 117 added the hooks. Each kit supplies a table and a query and shares one wait loop.
    for service in SERVICES:
        text = (KIT / service / "service.sh").read_text()
        assert "api.loganalytics.io" not in text, service


def test_the_registry_kit_runs_on_local_state_because_its_root_declares_a_remote_backend(kit):
    # The registry root declares an empty azurerm backend, so terraform init asks for storage
    # settings the kit does not have. The kit's copy drops that block. The repository file keeps it.
    done = run(kit, "container-registry")
    assert done.returncode == 0, done.stdout + done.stderr
    assert 'backend "azurerm"' in (REPO / "infra/terraform/examples/container-registry/main.tf").read_text()
    assert 'backend "' not in (kit.work / "terraform/examples/container-registry/main.tf").read_text()
    assert "module \"registry\"" in (kit.work / "terraform/examples/container-registry/main.tf").read_text()


def test_the_registry_kit_never_switches_off_prevent_destroy(kit):
    done = run(kit, "container-registry")
    assert done.returncode == 0, done.stdout + done.stderr
    copy = kit.work / "terraform/modules/containers/container-registry/main.tf"
    assert "prevent_destroy = true" in copy.read_text()
    log = calls(kit)
    assert [line for line in log if line.startswith("az resource delete")] == ["az resource delete --ids id:acr --only-show-errors"]
    assert not any(line.startswith("terraform apply") and "destroy" in line for line in log)


def test_each_key_vault_run_uses_a_new_name_that_follows_the_convention(kit):
    # A destroyed vault keeps its name for 7 days, so a repeat run must not reuse it.
    names = []
    for work in ("work1", "work2"):
        done = run(kit, "key-vault", work=kit.work.parent / work)
        assert done.returncode == 0, done.stdout + done.stderr
        used = {m for line in calls(kit) if line.startswith("terraform plan") for m in re.findall(r"-var name=(\S+)", line)}
        names.extend(sorted(used - set(names)))
    assert len(names) == 2, names
    for name in names:
        assert len(name) <= 24 and check_names.TOKEN.fullmatch(name) and check_names.wrong(name) == [], name


def test_the_key_vault_kit_never_purges_or_recovers_a_vault(kit):
    done = run(kit, "key-vault")
    assert done.returncode == 0, done.stdout + done.stderr
    given(kit, "key-vault", res=["kv"])
    assert teardown(kit, "key-vault", "--remove-leftovers", "--keep-group").returncode == 0
    used = [line for line in calls(kit) if line.startswith("az keyvault")]
    assert sorted({line.split()[2] for line in used}) == ["delete", "show", "update"]
    # The one delete is of the vault this run named, and the lock refused it.
    (named,) = {m for line in calls(kit) for m in re.findall(r"-var name=(\S+)", line)}
    assert all("--name %s" % named in line for line in used), used
    scripts = "".join(p.read_text() for p in KIT.rglob("*.sh"))
    assert not re.search(r"keyvault\s+(purge|recover|list-deleted)|deletedVaults|--recover", scripts)


def test_aks_node_group_left_behind_fails_and_is_never_deleted(kit):
    kit.env["SC_NODE_GROUP_STAYS"] = "1"
    done = run(kit, AKS)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 8e node-group: FAIL" in done.stdout and "RESULT: PASS" not in done.stderr
    assert state(kit)["node"] is True
    assert not any(NODE_GROUP in line and "group delete" in line for line in calls(kit))


@pytest.mark.parametrize("node,extra,message", [
    (True, {}, "already exists"),
    (False, {"SC_NODE_FORBIDDEN": "1"}, "cannot check"),
])
def test_aks_will_not_start_unless_the_node_group_is_known_to_be_absent(kit, node, extra, message):
    # A node group that is already there was not made by this run, and a run
    # that cannot read it could never confirm that it had gone.
    given(kit, AKS, node=node)
    kit.env.update(extra)
    done = run(kit, AKS, "--keep-group")
    assert done.returncode == 2, done.stdout + done.stderr
    assert message in done.stderr and "Teardown starts" not in done.stderr
    assert not deleted_anything(kit)
    assert not any(line.startswith("terraform") or " create " in line for line in calls(kit))


@pytest.mark.parametrize("group", [True, False])
def test_aks_teardown_fails_while_the_node_group_remains(kit, group):
    # Also when the test group itself is already gone.
    (kit.stubs / "state.json").write_text(json.dumps(
        {"group": group, "tag": MARKER[AKS], "res": [], "locks": [], "drift": False, "node": True}))
    done = teardown(kit, AKS, "--keep-group", "--remove-leftovers")
    assert done.returncode == 1, done.stdout + done.stderr
    assert NODE_GROUP in done.stderr
    assert not any(NODE_GROUP in line and "delete" in line for line in calls(kit))


def test_aks_local_admin_credentials_being_issued_is_a_finding(kit):
    kit.env["SC_ADMIN_ALLOWED"] = "1"
    done = run(kit, AKS)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 6 local-admin-refused: FINDING" in done.stdout
    assert "kubeconfig" not in done.stdout + done.stderr
    assert state(kit)["group"] is False
    cost = next(call for call in calls(kit) if "Microsoft.CostManagement/query" in call)
    assert "/subscriptions/00000000-0000-0000-0000-000000000001/providers/Microsoft.CostManagement/query" in cost
    assert '"name": "ResourceGroup"' in cost and GROUP[AKS] in cost
    suite = ElementTree.parse(kit.work / "junit.xml").getroot()
    failure = suite.find("./testcase[@name='6 local-admin-refused']/failure")
    assert failure is not None and failure.get("type") == "FINDING"


def test_postgresql_a_firewall_rule_is_a_finding(kit):
    kit.env["SC_FIREWALL_RULE"] = "1"
    done = run(kit, PG)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: FINDING - PG-STD-001 failed on real Azure: the server has 1 firewall rule(s)." in done.stdout
    assert state(kit)["group"] is False


def test_postgresql_step_6_passes_on_disabled_public_access_and_says_the_list_was_refused(kit):
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    line = next(x for x in done.stdout.splitlines() if x.startswith("STEP 6 "))
    assert line.startswith("STEP 6 public-access-disabled: PASS")
    assert "refused to list the firewall rules" in line and "not proven empty" in line


def test_postgresql_public_access_not_disabled_is_a_finding_and_the_refusal_is_not_accepted(kit):
    kit.env["SC_PUBLIC_ACCESS"] = "Enabled"
    done = run(kit, PG)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: FINDING - PG-STD-001 failed on real Azure: public network access reads Enabled, not Disabled." in done.stdout
    assert "firewall-rule" not in " ".join(calls(kit))
    assert state(kit)["group"] is False


def test_postgresql_an_empty_firewall_list_is_a_plain_pass(kit):
    kit.env["SC_FIREWALL_LIST_OK"] = "1"
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: PASS - public network access reads Disabled and the CLI lists no firewall rules." in done.stdout


def test_postgresql_an_unreadable_public_access_setting_is_a_fail(kit):
    kit.env["SC_PUBLIC_ACCESS"] = ""
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: FAIL - the CLI could not read the public network access setting." in done.stdout
    assert "firewall-rule" not in " ".join(calls(kit))


GUID_FOR_TEST = "00000000-0000-0000-0000-000000000002"
LONG_UPN = "guest.person_example.test#EXT#@exampletenantname.onmicrosoft.test"


def test_postgresql_an_administrator_name_over_63_characters_stops_in_prerequisites(kit):
    assert len(LONG_UPN) > 63
    kit.env["SC_UPN"] = LONG_UPN
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 1 prerequisites: FAIL" in done.stdout
    for name in ("PG_ENTRA_ADMIN_NAME", "PG_ENTRA_ADMIN_OBJECT_ID", "PG_ENTRA_ADMIN_TYPE"):
        assert name in done.stdout + done.stderr
    assert not any(line.startswith("terraform apply") for line in calls(kit))
    assert state(kit)["group"] is False


def test_postgresql_an_administrator_name_of_exactly_63_characters_is_left_alone(kit):
    kit.env["SC_UPN"] = "a" * 63
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 1 prerequisites: PASS" in done.stdout


def test_postgresql_a_long_name_set_by_the_operator_is_refused_too(kit):
    kit.env.update(PG_ENTRA_ADMIN_OBJECT_ID=GUID_FOR_TEST, PG_ENTRA_ADMIN_NAME="g" * 64, PG_ENTRA_ADMIN_TYPE="Group")
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 1 prerequisites: FAIL" in done.stdout


def test_postgresql_step_6_waits_for_a_busy_server_to_be_ready(kit):
    kit.env.update(SC_PG_BUSY="2", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: PASS" in done.stdout


def test_postgresql_step_6_fails_clearly_when_the_server_never_gets_ready(kit):
    kit.env.update(SC_PG_BUSY="100000", PG_WAIT_INTERVAL="0", PG_WAIT_SECONDS="1")
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    # The restart in step 5b is the first step that waits for Ready.
    assert "STEP 5b diagnostics: FAIL - the server was not Ready after 1 seconds" in done.stdout
    assert "STEP 6 " not in done.stdout
    # Still busy at teardown, so the destroy fails too and the group is kept, loudly.
    assert "STEP 8c destroy: FAIL - the server was not Ready after 1 seconds" in done.stdout
    assert "STILL EXISTS" in done.stderr


def test_postgresql_step_6_shows_why_the_cli_failed(kit):
    kit.env.update(SC_FIREWALL_LIST_FAILS="1", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 6 public-access-disabled: FAIL - public network access reads Disabled, but the firewall rule list failed" in done.stdout
    assert "ServerIsBusy" in done.stdout + done.stderr


def test_postgresql_destroy_is_retried_once_after_the_server_is_ready_again(kit):
    kit.env.update(SC_DESTROY_FAILS_ONCE="1", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 8c destroy: PASS" in done.stdout
    destroys = [c for c in calls(kit) if c.startswith("terraform apply ") and c.endswith(("/destroy-unlocked.tfplan", "/destroy-retry.tfplan"))]
    assert len(destroys) == 2
    assert state(kit)["group"] is False


def test_postgresql_destroy_that_fails_twice_is_a_fail_and_names_the_recovery_command(kit):
    kit.env.update(SC_DESTROY_FAILS="1", PG_WAIT_INTERVAL="0")
    given(kit, PG)
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 8c destroy: FAIL - terraform destroy failed, and failed again on one retry." in done.stdout
    assert "teardown.sh %s eastus 001 <subscription> --keep-group --remove-leftovers" % PG in done.stderr
    assert not deleted_anything(kit)


@pytest.mark.parametrize("service", SERVICES)
def test_only_the_postgresql_kit_applies_one_resource_at_a_time(kit, service):
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    first = [c for c in calls(kit) if c.startswith("terraform apply ") and c.endswith("/plan.tfplan")]
    assert len(first) == 1
    assert ("-parallelism=1" in first[0]) == (service == PG)


def test_postgresql_apply_that_hits_a_busy_server_is_retried_once_when_ready(kit):
    kit.env.update(SC_APPLY_BUSY_ONCE="1", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 4 apply: PASS" in done.stdout
    applies = [c for c in calls(kit) if c.startswith("terraform apply ") and c.endswith(("/plan.tfplan", "/apply-retry.tfplan"))]
    assert len(applies) == 2 and all("-parallelism=1" in c for c in applies)
    assert state(kit)["group"] is False


def test_postgresql_apply_that_stays_busy_is_a_clear_fail_and_still_tears_down(kit):
    kit.env.update(SC_APPLY_BUSY="1", PG_WAIT_INTERVAL="0")
    done = run(kit, PG)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 4 apply: FAIL - terraform apply failed, and failed again on one retry." in done.stdout
    assert state(kit)["group"] is False


def test_the_postgresql_kit_never_handles_a_database_password():
    kit_files = "".join(p.read_text() for p in (KIT / PG).iterdir()) + (KIT / "lib.sh").read_text()
    assert not re.search(r"admin[-_]password|administrator_login|PGPASSWORD|--password|random_password", kit_files, re.I)
    values = json.loads((KIT / PG / f"{PG}.tfvars.json").read_text())
    assert values["high_availability_mode"] is None and values["storage_mb"] == 32768
    assert values["sku_name"].startswith("GP_")


def test_aks_a_public_node_in_any_pool_fails_as_built(kit):
    kit.env["SC_PUBLIC_NODE"] = "1"
    done = run(kit, AKS)
    assert done.returncode == 1
    assert "STEP 5 as-built: FAIL - AKS-STD-008 or 009" in done.stdout
    assert state(kit)["group"] is False


def test_aks_an_untagged_node_pool_fails_as_built(kit):
    kit.env["SC_UNTAGGED_POOL"] = "1"
    done = run(kit, AKS)
    assert done.returncode == 1
    assert "STEP 5 as-built: FAIL - AKS-STD-008 or 009" in done.stdout
    assert state(kit)["group"] is False


def test_aks_another_refusal_does_not_prove_local_accounts_are_off(kit):
    kit.env["SC_ADMIN_OTHER_ERROR"] = "1"
    done = run(kit, AKS)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 6 local-admin-refused: FAIL - the request failed, but not because local accounts" in done.stdout
    assert "STEP 6 local-admin-refused: PASS" not in done.stdout
    assert state(kit)["group"] is False


def test_aks_test_fits_the_quota_and_the_node_group_name_limit():
    values = json.loads((KIT / AKS / "kubernetes-service.tfvars.json").read_text())
    system, user = values["system_node_pool"], values["user_node_pool"]
    # Both are 2 vCPU sizes and neither pool can grow: 5 nodes, 10 vCPUs.
    assert {system["vm_size"], user["vm_size"]} == {"Standard_D2as_v4"}
    assert (system["min_count"], system["max_count"], user["min_count"], user["max_count"]) == (3, 3, 2, 2)
    assert len(NODE_GROUP) <= 80
    assert check_names.wrong(GROUP[AKS]) == []


def test_aks_test_network_avoids_ranges_aks_refuses():
    # A test run on 11 December 2026 failed because AKS refuses a node subnet that
    # overlaps 192.0.2.0/24 (SubnetCidrOverlapping), though it is a documentation range.
    script = (KIT / AKS / "service.sh").read_text()
    assert "192.0.2." not in script
    assert script.count("198.51.100.") == 2


@pytest.mark.parametrize("extra,flags", [(["--keep-group"], "--keep-group --remove-leftovers"), ([], "--remove-leftovers")])
def test_a_failed_destroy_names_the_command_that_removes_what_is_left(kit, extra, flags):
    kit.env["SC_DESTROY_FAILS"] = "1"
    if extra:
        given(kit, AKS)
    done = run(kit, AKS, *extra)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "infra/tests/azure/teardown.sh %s eastus 001 <subscription> %s" % (AKS, flags) in done.stderr
    assert "stub-subscription %s" % flags not in done.stderr
    assert not deleted_anything(kit)


def test_a_second_registry_stops_the_run_deleting_anything(kit):
    kit.env["SC_SECOND_REGISTRY"] = "1"
    done = run(kit, "container-registry")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "Refusing to delete anything" in done.stderr
    assert not deleted_anything(kit)
    assert state(kit)["res"] == ["acr", "acr2"]


def test_a_registry_terraform_would_destroy_is_a_finding(kit):
    kit.env["SC_NO_PREVENT_DESTROY"] = "1"
    done = run(kit, "container-registry")
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 6 destroy-refused: FINDING" in done.stdout
    assert state(kit)["group"] is False


@pytest.mark.parametrize("extra", [[], ["--keep-group"]])
@pytest.mark.parametrize("service,held", [("event-hubs", "vnet"), ("virtual-network", "nsg"), ("container-registry", "acr"), ("key-vault", "kv"), (AKS, "aks"), (MI, "mi"), (LAW, "law"), (HUB, "vnet")])
def test_a_group_that_already_holds_something_is_refused_and_left_alone(kit, service, held, extra):
    given(kit, service, res=[held])
    done = run(kit, service, *extra)
    assert done.returncode == 2
    assert "already holds 1 resource" in done.stderr and "Teardown starts" not in done.stderr
    assert state(kit)["res"] == [held] and state(kit)["group"] is True
    assert not deleted_anything(kit)
    assert not any(line.startswith("terraform") or "create" in line for line in calls(kit))


PRIMARY = {"virtual-network": "vnet", HUB: "vnet", "container-registry": "acr", "key-vault": "kv", AKS: "aks", PG: "pg", MI: "mi", LAW: "law"}
OWNER_LOCK = "/subscriptions/x/resourceGroups/g/providers/Microsoft.Authorization/locks/owner-lock"


@pytest.mark.parametrize("service", PRIMARY)
@pytest.mark.parametrize("changes,flags,message", [
    ({"tag": ""}, ["--remove-leftovers"], "lacks the tag"),
    ({"tag": "aac-event-hubs-test"}, ["--remove-leftovers"], "lacks the tag"),
    ({"res": ["FOREIGN"]}, ["--remove-leftovers"], "does not create"),
    ({"res": ["PRIMARY"]}, [], "Run terraform destroy first"),
    ({"res": ["PRIMARY"], "locks": [OWNER_LOCK]}, ["--remove-leftovers"], "lock the kit did not create"),
])
def test_teardown_refuses_before_any_delete(kit, service, changes, flags, message):
    changes = dict(changes)
    names = {"PRIMARY": PRIMARY[service], "FOREIGN": "acr" if service == "key-vault" else "kv"}
    changes["res"] = [names.get(r, r) for r in changes.get("res", [])]
    given(kit, service, **changes)
    done = teardown(kit, service, *flags)
    assert done.returncode == 1
    assert message in done.stderr
    assert not deleted_anything(kit)


@pytest.mark.parametrize("script", ["run.sh", "teardown.sh", "prerequisites.sh"])
@pytest.mark.parametrize("service", ["storage-account", "../event-hubs", "event-hubs virtual-network", *ACCESS_ONLY])
def test_an_unknown_service_is_refused_before_any_az_call(kit, script, service):
    args = ["eastus", "001", "stub-subscription"]
    if script == "run.sh":
        args.append(str(kit.work))
    done = subprocess.run(["bash", str(KIT / script), service, *args], env=kit.env, capture_output=True, text=True, timeout=60)
    assert done.returncode == 2
    assert "nknown service" in done.stderr
    assert calls(kit) == []


@pytest.mark.parametrize("script", ["run.sh", "teardown.sh", "prerequisites.sh"])
def test_a_location_missing_from_config_is_refused_before_any_az_call(kit, script):
    args = ["marsnorth", "001", "stub-subscription"]
    if script == "run.sh":
        args.append(str(kit.work))
    done = subprocess.run(["bash", str(KIT / script), "key-vault", *args], env=kit.env, capture_output=True, text=True, timeout=60)
    assert done.returncode == 2
    assert "marsnorth is not in config.sh" in done.stderr
    assert calls(kit) == []


SINK = ("rg-aactest-law-", "law-aactest-", "appi-aactest-", "az monitor")


@pytest.mark.parametrize("service", SERVICES)
def test_no_run_or_teardown_touches_the_shared_sink(kit, service):
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    given(kit, service)
    cleared = teardown(kit, service, "--keep-group", "--remove-leftovers")
    assert cleared.returncode == 0, cleared.stdout + cleared.stderr
    # The kits that prove their logs read the sink to send diagnostics to it and to query it.
    # Those are the only calls it may make there: two reads, never a write or delete.
    # The query goes through az rest to the Log Analytics API, so no CLI extension is needed.
    reads = ("az monitor log-analytics workspace show ", "az rest --method post --url https://api.loganalytics.io/")
    touched = [line for line in calls(kit) if any(word in line for word in SINK) or "api.loganalytics.io" in line]
    assert all(line.startswith(reads) for line in touched) if service in DIAGNOSTICS else not touched
    # Nothing in the three scripts a run uses can name the sink or delete a workspace.
    for script in ("run.sh", "teardown.sh", "prerequisites.sh"):
        # The Checkov directory of the workspace kit is a policy folder, not the sink.
        text = (KIT / script).read_text().replace("checkov/log-analytics/checks", "")
        assert not any(word in text for word in ("LAW_", "log-analytics", "workspace delete", "workspace_id"))


def kit_values(service, loader, *show):
    """Source lib.sh as the scripts do, load one entry, and print the named variables."""
    script = (
        f'KIT="{KIT}"; . "$KIT/lib.sh"; service={service}; location=eastus; suffix=001; code=eus; {loader}; '
        + "".join(f'echo "${name}"; ' for name in show)
    )
    done = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=30, env={**os.environ, "AAC_TEST_CONFIG_LOADED": ""})
    assert done.returncode == 0, done.stderr
    return done.stdout.splitlines()


def test_the_workspace_kit_has_its_own_group_marker_and_names_apart_from_the_shared_sink():
    # Teardown deletes the kit's group, so it must never be the sink's group.
    group, marker, workspace = kit_values(LAW, "load_service; SVC_RG_=$SVC_RG; WS=$(law_new_name)", "SVC_RG", "SVC_MARKER", "WS")
    sink_group, sink_marker, sink, appi, sink_declared = kit_values(
        "log-analytics", "load_access_only", "SVC_RG", "SVC_MARKER", "LAW_NAME", "LAW_APPINSIGHTS_NAME", "LAW_GROUP")
    assert sink_group == sink_declared == ACCESS_GROUP["log-analytics"]
    assert group == GROUP[LAW] != sink_group
    assert marker == MARKER[LAW] != sink_marker
    assert workspace not in (sink, appi) and check_names.wrong(workspace) == [] and len(workspace) <= 63
    # log-analytics stays an access-only name, so setup-groups.sh still makes the sink's group.
    assert "log-analytics" in kit_values(LAW, "true", "ACCESS_ONLY")[0].split()
    assert "log-analytics" not in kit_values(LAW, "true", "SERVICES")[0].split()


def workspace_vars(fixed):
    """Run the kit's svc_vars with AAC_WORKSPACE_NAME set to `fixed` (None leaves it unset). Returns (status, name, stderr)."""
    script = (
        f'KIT="{KIT}"; . "$KIT/lib.sh"; service={LAW}; location=eastus; suffix=001; code=eus; RG_NAME=rg; '
        'load_service; if svc_vars; then echo "$WS_NAME"; else exit 3; fi'
    )
    env = {k: v for k, v in os.environ.items() if k != "AAC_WORKSPACE_NAME"}
    env["AAC_TEST_CONFIG_LOADED"] = ""
    if fixed is not None:
        env["AAC_WORKSPACE_NAME"] = fixed
    done = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=30, env=env)
    return done.returncode, done.stdout.strip(), done.stderr


def postgresql_vars(fixed=None, workspace="/workspace"):
    """Run the PostgreSQL kit's svc_vars. Returns (status, name, diagnostic settings, stderr)."""
    script = (
        f'KIT="{KIT}"; . "$KIT/lib.sh"; service={PG}; location=eastus; suffix=001; code=eus; RG_NAME=rg; '
        'load_service; pg_entra_administrator() { echo "{}"; }; '
        'if svc_vars; then echo "$PG_NAME"; echo "$TF_VAR_diagnostic_settings"; else exit 3; fi'
    )
    env = {k: v for k, v in os.environ.items() if k != "AAC_PG_SERVER_NAME"}
    env.update(AAC_TEST_CONFIG_LOADED="", WORKSPACE_ID=workspace, SUBNET_ID="subnet", DNS_ZONE_ID="zone")
    if fixed is not None:
        env["AAC_PG_SERVER_NAME"] = fixed
    done = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=30, env=env)
    name, settings = (done.stdout.splitlines() + ["", ""])[:2]
    return done.returncode, name, settings, done.stderr


def test_the_postgresql_server_name_is_random_unless_a_fixed_name_is_set():
    assert re.fullmatch(r"pg-aac[0-9a-f]{8}-test-001", postgresql_vars()[1])
    status, name, settings, _ = postgresql_vars("pg-aactest-review1-test-001")
    assert (status, name) == (0, "pg-aactest-review1-test-001")
    assert json.loads(settings) == {"server_logs": {
        "name": "diag-" + name, "log_categories": ["PostgreSQLLogs"], "log_groups": [], "metric_categories": [],
        "workspace_resource_id": "/workspace"}}
    assert json.loads(postgresql_vars(workspace="")[2]) == {}


def test_the_postgresql_kit_keeps_the_workspace_id_off_the_jq_command_line():
    source = (KIT / PG / "service.sh").read_text()
    assert "env.WORKSPACE_ID" in source and "$WORKSPACE_ID" not in source and "${WORKSPACE_ID" not in source


@pytest.mark.parametrize("bad", [
    "pg-review1-test-001", "pg-aac1a2b3c4d-test-001", "xpg-aactest-a-test-001", "pg-aactest-A-test-001",
    "pg-aactest-a-prod-001", "pg-aactest-a-test-002", "pg-aactest-a-test-001\nx", "pg-aactest-" + "a" * 40 + "-test-001",
])
def test_an_invalid_postgresql_server_name_is_refused(bad):
    status, name, _, err = postgresql_vars(bad)
    assert status == 3 and name == "" and "AAC_PG_SERVER_NAME" in err


def test_the_workspace_name_is_random_unless_a_fixed_name_is_set():
    first, second = workspace_vars(None)[1], workspace_vars("")[1]
    assert re.fullmatch(r"log-aac[0-9a-f]{8}-test-eus-001", first)
    assert re.fullmatch(r"log-aac[0-9a-f]{8}-test-eus-001", second) and first != second


def test_a_fixed_workspace_name_is_used_as_given():
    name = "log-aactest-lawkit-test-eus-001"
    assert workspace_vars(name)[:2] == (0, name)
    assert len(LONG) == 63 and workspace_vars(LONG)[:2] == (0, LONG)
    assert check_names.wrong(name) == []


LONG = "log-aactest-" + "a" * 38 + "-test-eus-001"  # 63 characters


@pytest.mark.parametrize("bad", [
    "log-lawkit-test-eus-001",                 # not aactest
    "log-aacprod-lawkit-test-eus-001",         # aac prefix, not aactest
    "xlog-aactest-lawkit-test-eus-001",        # bad prefix, valid tail
    "log-aac1a2b3c4d-test-eus-001",            # the random shape
    "log-aactest-lawkit-test-wus-001",         # wrong region code
    "log-aactest-lawkit-test-eus-002",         # wrong suffix
    "log-aactest-lawkit-prod-eus-001",         # wrong environment
    "log-aactest-LawKit-test-eus-001",         # upper case
    "log-aactest--test-eus-001",               # empty workload
    "log-aactest-lawkit-test-eus-001\nx",      # trailing line
    LONG.replace("-test-", "a-test-"),         # 64 characters
])
def test_an_invalid_or_non_aactest_workspace_name_is_refused(bad):
    status, name, err = workspace_vars(bad)
    assert status == 3 and name == "" and "AAC_WORKSPACE_NAME" in err


def test_the_workspace_kit_files_never_name_the_shared_sink():
    text = "".join(p.read_text() for p in (KIT / LAW).iterdir())
    assert not re.search(r"LAW_(NAME|GROUP|APPINSIGHTS|RETENTION|DAILY)|appi-aactest|law-aactest|rg-aactest-law-|export_workspace_id|workspace_id\)", text)
    assert not re.search(r"az monitor|workspace (delete|purge|recover|list-deleted)|--force", text)


def test_the_workspace_delete_goes_through_az_rest_so_the_azure_error_code_is_kept(kit):
    # On real Azure, az resource delete --ids hid ScopeLocked behind "Some resources
    # failed to be deleted". az rest prints the error body Azure returns.
    done = run(kit, LAW)
    assert "STEP 6 lock-refuses-delete: PASS" in done.stdout, done.stdout + done.stderr
    deletes = [c for c in calls(kit) if c.startswith("az rest --method delete")]
    assert len(deletes) == 1 and "id:law?api-version=" in deletes[0]
    assert not any(c.startswith("az resource delete --ids id:law") for c in calls(kit))


def test_a_lock_whose_real_parent_is_not_the_workspace_fails_the_run_and_still_tears_down(kit):
    kit.env["SC_LAW_MISMATCH"] = "lock"
    done = run(kit, LAW)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5 as-built: FAIL - the lock or the workspace keys are not tied to the workspace that was made." in done.stdout
    assert state(kit)["group"] is False


def test_keys_for_another_resource_fail_the_run_and_still_tear_down(kit):
    kit.env["SC_LAW_MISMATCH"] = "keys"
    done = run(kit, LAW)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5 as-built: FAIL - the lock or the workspace keys are not tied to the workspace that was made." in done.stdout
    assert state(kit)["group"] is False


@pytest.mark.parametrize("mode", ["noprimary", "emptyid", "twoprimaries"])
def test_a_missing_empty_or_doubled_workspace_fails_the_run_and_still_tears_down(kit, mode):
    kit.env["SC_LAW_MISMATCH"] = mode
    done = run(kit, LAW)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5 as-built: FAIL - the lock or the workspace keys are not tied to the workspace that was made." in done.stdout
    assert state(kit)["group"] is False


def test_a_lock_and_keys_tied_to_the_workspace_pass_step_5(kit):
    done = run(kit, LAW)
    assert "STEP 5 as-built: PASS" in done.stdout, done.stdout + done.stderr
    assert any(c.startswith("terraform show -json") or " show -json" in c for c in calls(kit))


def test_a_workspace_delete_that_the_lock_does_not_refuse_is_a_finding(kit):
    kit.env["SC_LOCK_DOES_NOT_HOLD"] = "1"
    done = run(kit, LAW)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 6 lock-refuses-delete: FINDING" in done.stdout
    assert state(kit)["group"] is False


def test_a_workspace_delete_refused_for_another_reason_is_a_fail(kit):
    kit.env["SC_DELETE_REFUSED_OTHER"] = "1"
    done = run(kit, LAW)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 6 lock-refuses-delete: FAIL - the CLI delete failed, but not with ScopeLocked." in done.stdout
    assert state(kit)["group"] is False


def test_each_workspace_run_uses_a_new_name_that_follows_the_convention(kit):
    # A deleted workspace is soft-deleted for 14 days and its name stays taken.
    names = []
    for work in ("work1", "work2"):
        done = run(kit, LAW, work=kit.work.parent / work)
        assert done.returncode == 0, done.stdout + done.stderr
        used = {m for line in calls(kit) if line.startswith("terraform plan") for m in re.findall(r"-var name=(\S+)", line)}
        names.extend(sorted(used - set(names)))
    assert len(names) == 2, names
    for name in names:
        assert len(name) <= 63 and check_names.TOKEN.fullmatch(name) and check_names.wrong(name) == [], name


def test_a_second_subnet_that_does_not_comply_fails_as_built(kit):
    kit.env["SC_SECOND_SUBNET"] = "1"
    done = run(kit, "virtual-network")
    assert done.returncode == 1
    assert "STEP 5 as-built: FAIL - VNET-STD-002 or 003: not every subnet" in done.stdout
    assert state(kit)["group"] is False


def test_a_peering_that_is_not_connected_fails_as_built_and_still_tears_down(kit):
    kit.env["SC_PEERING_DISCONNECTED"] = "1"
    done = run(kit, HUB)
    assert done.returncode == 1
    assert "STEP 5 as-built: FAIL - HUB-STD-002, 007 or 008: not every peering" in done.stdout
    assert state(kit)["group"] is False


def test_the_hub_spoke_kit_runs_the_environment_not_an_example(kit):
    done = run(kit, HUB)
    assert done.returncode == 0, done.stdout + done.stderr
    assert (kit.work / "terraform/environments/hub-spoke-platform/main.tf").exists()
    assert (kit.work / "terraform/modules/networking/virtual-network/main.tf").exists()
    assert not (kit.work / "terraform/examples").exists()


def mapping(service):
    spec = yaml.safe_load((KIT / service / "as-built.yaml").read_text())
    return spec, yaml.safe_load((REPO / spec["standard"]).read_text())


@pytest.mark.parametrize("service", SERVICES)
def test_every_requirement_is_checked_or_has_a_reason(service):
    assert check_as_built.uncovered(*mapping(service)) == []


TAGS = {k: "test" for k in ("cost_centre", "owner", "environment", "data_classification")}
BUILT = {
    "event-hubs": {
        "": {"tags": TAGS, "sku": {"name": "Standard"}, "properties": {
            "publicNetworkAccess": "Disabled", "disableLocalAuth": True, "minimumTlsVersion": "1.2"}},
        "/networkRuleSets/default": {"properties": {
            "publicNetworkAccess": "Disabled", "trustedServiceAccessEnabled": False}},
        "/providers/Microsoft.Authorization/locks": {"value": [
            {"id": "{resource}/providers/Microsoft.Authorization/locks/lock", "properties": {"level": "CanNotDelete"}}]},
    },
    "virtual-network": {"tags": TAGS, "properties": {"subnets": [{"properties": {
        "defaultOutboundAccess": False, "networkSecurityGroup": {"id": "/subscriptions/x/nsg"}}}]}},
    "container-registry": {"tags": TAGS, "sku": {"name": "Premium"}, "properties": {
        "publicNetworkAccess": "Disabled", "adminUserEnabled": False, "anonymousPullEnabled": False}},
    "key-vault": {"tags": TAGS, "value": [{"id": "{resource}/providers/Microsoft.Authorization/locks/lock",
                                           "properties": {"level": "CanNotDelete"}}],
                  "properties": {"publicNetworkAccess": "Disabled", "enableRbacAuthorization": True,
                                 "enablePurgeProtection": True, "softDeleteRetentionInDays": 7,
                                 "networkAcls": {"bypass": "None", "defaultAction": "Deny"},
                                 "privateEndpointConnections": [
                                     {"properties": {"privateLinkServiceConnectionState": {"status": "Approved"}}}]}},
    HUB: {"value": [{"properties": {"peeringState": "Connected", "allowVirtualNetworkAccess": True, "allowForwardedTraffic": False,
                                    "allowGatewayTransit": False, "useRemoteGateways": False}} for _ in range(2)]},
    LAW: {"tags": TAGS, "value": [{"id": "{resource}/providers/Microsoft.Authorization/locks/lock",
                                   "properties": {"level": "CanNotDelete"}}],
          "properties": {"publicNetworkAccessForQuery": "Disabled", "publicNetworkAccessForIngestion": "Disabled",
                         "retentionInDays": 30, "workspaceCapping": {"dailyQuotaGb": 1.0},
                         "features": {"disableLocalAuth": True, "enableLogAccessUsingOnlyResourcePermissions": False}}},
    AKS: {"tags": TAGS, "sku": {"tier": "Standard"}, "properties": {
        "apiServerAccessProfile": {"enablePrivateCluster": True},
        "aadProfile": {"managed": True, "enableAzureRBAC": True}, "disableLocalAccounts": True,
        "autoUpgradeProfile": {"upgradeChannel": "stable", "nodeOSUpgradeChannel": "NodeImage"},
        "agentPoolProfiles": [
            {"mode": mode, "minCount": count, "availabilityZones": ["1", "2", "3"], "enableNodePublicIP": False}
            for mode, count in (("System", 3), ("User", 2))]}},
    # One document for each read in as-built.yaml, keyed by the read.
    MI: {
        "": {"tags": TAGS},
        "/federatedIdentityCredentials": {"value": [
            {"name": f"fic-aactest-{n}", "properties": {"issuer": "https://issuer.example.test", "subject": subject,
                                                       "audiences": ["api://AzureADTokenExchange"]}}
            for n, subject in (("001", "repo:example/example:environment:test"), ("002", "repo:example/example:environment:test2"))]},
        "/providers/Microsoft.Authorization/locks": {"value": [
            {"id": "{resource}/providers/Microsoft.Authorization/locks/lock", "properties": {"level": "CanNotDelete"}}]},
    },
    PG: {
        "": {"tags": TAGS, "properties": {"network": {"publicNetworkAccess": "Disabled"},
                                          "authConfig": {"activeDirectoryAuth": "Enabled", "passwordAuth": "Disabled"},
                                          "backup": {"backupRetentionDays": 7}}},
        "/firewallRules": {"value": []},
        "/configurations/require_secure_transport": {"properties": {"value": "on"}},
        "/configurations/ssl_min_protocol_version": {"properties": {"value": "TLSv1.2"}},
        "/providers/Microsoft.Authorization/locks": {"value": [
            {"id": "{resource}/providers/Microsoft.Authorization/locks/lock", "properties": {"level": "CanNotDelete"}}]},
    },
}

DNS_CASES = {
    "event-hubs": ("Microsoft.EventHub/namespaces", "servicebus.windows.net", ["example"]),
    "key-vault": ("Microsoft.KeyVault/vaults", "vaultcore.azure.net", ["example"]),
    PG: ("Microsoft.DBforPostgreSQL/flexibleServers", "postgres.database.azure.com", ["example"]),
    "container-registry": ("Microsoft.ContainerRegistry/registries", "azurecr.io", ["example", "example.eastus.data"]),
}


def dns_documents(service, built):
    kind, suffix, records = DNS_CASES[service]
    group = f"/subscriptions/example/resourceGroups/{GROUP[service]}"
    primary = f"{group}/providers/{kind}/example"
    network = f"{group}/providers/Microsoft.Network"
    endpoint, nic = f"{network}/privateEndpoints/pep-example", f"{network}/networkInterfaces/nic"
    hostname_suffix = "vault.azure.net" if service == "key-vault" else suffix
    zone = f"{network}/privateDnsZones/privatelink.{suffix}"
    connections = [{"properties": {
        "privateLinkServiceConnectionState": {"status": "Approved"}, "privateEndpoint": {"id": endpoint},
    }}]
    if service == "key-vault":
        built["properties"]["privateEndpointConnections"] = connections
    if service == PG:
        built["/privateEndpointConnections"] = {"value": connections}
    if service == "container-registry":
        built["location"] = "eastus"

    pages = {
        endpoint: {"id": endpoint, "properties": {
            "networkInterfaces": [{"id": nic}],
            "privateLinkServiceConnections": [{"properties": {"privateLinkServiceId": primary}}],
        }},
        nic: {"id": nic, "properties": {
            "privateEndpoint": {"id": endpoint},
            "ipConfigurations": [
                {"properties": {
                    "privateIPAddress": f"192.0.2.{index}",
                    "privateLinkConnectionProperties": {"fqdns": [f"{record}.{hostname_suffix}"]},
                }}
                for index, record in enumerate(records, start=4)
            ],
        }},
    }
    if service in ("event-hubs", "container-registry"):
        pages["/privateEndpointConnections"] = {"value": connections}
    for index, record in enumerate(records, start=4):
        pages[f"{zone}/A/{record}"] = {"properties": {"aRecords": [{"ipv4Address": f"192.0.2.{index}"}]}}
    # The fixture uses a placeholder for the lock ID in the root and child reads.
    if service == "event-hubs":
        built["/providers/Microsoft.Authorization/locks"]["value"][0]["id"] = f"{primary}/providers/Microsoft.Authorization/locks/lock"
    if service == "key-vault":
        built["value"][0]["id"] = f"{primary}/providers/Microsoft.Authorization/locks/lock"
    if service == PG:
        built["/providers/Microsoft.Authorization/locks"]["value"][0]["id"] = f"{primary}/providers/Microsoft.Authorization/locks/lock"
    return primary, pages


def mapped_results(service, spec, standard, built, resource=None, dns_pages=None):
    def get(path, version):
        if dns_pages and path in dns_pages:
            return dns_pages[path]
        if service in (PG, MI, "event-hubs"):
            return built[path]
        return built

    return check_as_built.results(spec, standard, get, resource=resource)


@pytest.mark.parametrize("service,change,requirement", [
    ("virtual-network", lambda d: d["properties"]["subnets"][0]["properties"].update(defaultOutboundAccess=True), "VNET-STD-003"),
    ("virtual-network", lambda d: d["properties"]["subnets"][0]["properties"].pop("networkSecurityGroup"), "VNET-STD-002"),
    ("container-registry", lambda d: d["properties"].update(anonymousPullEnabled=True), "ACR-STD-005"),
    ("container-registry", lambda d: d["sku"].update(name="Basic"), "ACR-STD-001"),
    ("key-vault", lambda d: d["properties"].update(publicNetworkAccess="Enabled"), "KV-STD-002"),
    ("key-vault", lambda d: d["properties"]["networkAcls"].update(bypass="AzureServices"), "KV-STD-003"),
    ("key-vault", lambda d: d["properties"].update(enableRbacAuthorization=False), "KV-STD-004"),
    ("key-vault", lambda d: d["properties"].pop("enablePurgeProtection"), "KV-STD-005"),
    ("key-vault", lambda d: d["tags"].pop("owner"), "KV-STD-007"),
    ("key-vault", lambda d: d["value"].clear(), "KV-STD-008"),
    ("key-vault", lambda d: d["properties"].update(softDeleteRetentionInDays=90), "KV-STD-009"),
    (HUB, lambda d: d["value"][1]["properties"].update(peeringState="Disconnected"), "HUB-STD-002"),
    (HUB, lambda d: d["value"][1]["properties"].update(allowVirtualNetworkAccess=False), "HUB-STD-002"),
    (HUB, lambda d: d["value"][1]["properties"].update(allowForwardedTraffic=True), "HUB-STD-007"),
    (HUB, lambda d: d["value"][1]["properties"].update(allowGatewayTransit=True), "HUB-STD-008"),
    (HUB, lambda d: d["value"][1]["properties"].update(useRemoteGateways=True), "HUB-STD-008"),
    (LAW, lambda d: d["properties"]["features"].update(enableLogAccessUsingOnlyResourcePermissions=True), "LAW-STD-002"),
    (LAW, lambda d: d["properties"]["features"].update(disableLocalAuth=False), "LAW-STD-003"),
    (LAW, lambda d: d["properties"].update(publicNetworkAccessForQuery="Enabled"), "LAW-STD-005"),
    (LAW, lambda d: d["properties"].update(publicNetworkAccessForIngestion="Enabled"), "LAW-STD-006"),
    (LAW, lambda d: d["value"].clear(), "LAW-STD-016"),
    (LAW, lambda d: d["properties"].update(retentionInDays=90), "LAW-STD-017"),
    (LAW, lambda d: d["properties"]["workspaceCapping"].update(dailyQuotaGb=-1), "LAW-STD-023"),
    (LAW, lambda d: d["tags"].pop("owner"), "LAW-STD-027"),
    (AKS, lambda d: d["properties"]["apiServerAccessProfile"].update(enablePrivateCluster=False), "AKS-STD-001"),
    (AKS, lambda d: d["properties"].update(disableLocalAccounts=False), "AKS-STD-002"),
    (AKS, lambda d: d["sku"].update(tier="Free"), "AKS-STD-003"),
    (AKS, lambda d: d["properties"]["agentPoolProfiles"].pop(), "AKS-STD-004"),
    (AKS, lambda d: d["properties"]["autoUpgradeProfile"].update(upgradeChannel="none"), "AKS-STD-005"),
    (AKS, lambda d: d["tags"].pop("owner"), "AKS-STD-008"),
    (AKS, lambda d: [p.update(enableNodePublicIP=True) for p in d["properties"]["agentPoolProfiles"]], "AKS-STD-009"),
    (PG, lambda d: d[""]["properties"]["network"].update(publicNetworkAccess="Enabled"), "PG-STD-001"),
    (PG, lambda d: d["/firewallRules"]["value"].append({"name": "rule"}), ["PG-STD-001", "PG-STD-012"]),
    (PG, lambda d: d["/privateEndpointConnections"]["value"].clear(), "PG-STD-002"),
    (PG, lambda d: d["/configurations/require_secure_transport"]["properties"].update(value="off"), "PG-STD-003"),
    (PG, lambda d: d["/configurations/ssl_min_protocol_version"]["properties"].update(value="TLSv1.1"), ["PG-STD-003", "PG-STD-013"]),
    (PG, lambda d: d[""]["properties"]["authConfig"].update(passwordAuth="Enabled"), ["PG-STD-004", "PG-STD-014"]),
    (PG, lambda d: d[""]["tags"].pop("owner"), "PG-STD-008"),
    (PG, lambda d: d[""]["properties"]["backup"].update(backupRetentionDays=35), "PG-STD-010"),
    (PG, lambda d: d["/providers/Microsoft.Authorization/locks"]["value"].clear(), "PG-STD-007"),
    (PG, lambda d: d["/providers/Microsoft.Authorization/locks"]["value"][0]["properties"].update(level="ReadOnly"), "PG-STD-007"),
    (MI, lambda d: d[""]["tags"].pop("owner"), "MI-STD-019"),
    (MI, lambda d: d[""]["tags"].update(owner="drifted"), "MI-STD-019"),
    (MI, lambda d: d["/providers/Microsoft.Authorization/locks"]["value"].clear(), "MI-STD-014"),
    (MI, lambda d: d["/federatedIdentityCredentials"]["value"][0]["properties"].update(issuer="https://other.example.test"), "MI-STD-005"),
    (MI, lambda d: d["/federatedIdentityCredentials"]["value"][1]["properties"].update(audiences=["api://other"]), "MI-STD-005"),
    (MI, lambda d: d["/federatedIdentityCredentials"]["value"][1]["properties"].update(subject="repo:example/*:environment:test2"), "MI-STD-006"),
])
def test_as_built_passes_the_baseline_and_fails_a_change(service, change, requirement):
    spec, standard = mapping(service)
    built = json.loads(json.dumps(BUILT[service]))
    resource, dns_pages = dns_documents(service, built) if service in DNS_CASES else (None, None)
    if resource:
        spec = check_as_built.fill(spec, resource)

    def failed():
        outcomes = mapped_results(service, spec, standard, built, resource, dns_pages)
        return [r for r, o in outcomes.items() if o.startswith("failed")]

    assert failed() == []
    change(built)
    # PG-STD-012 to 014 repeat the reads under PG-STD-001, 003 and 004, so those changes fail both.
    assert failed() == ([requirement] if isinstance(requirement, str) else requirement)


@pytest.mark.parametrize("service,requirement", [
    ("event-hubs", "EH-STD-002"), ("key-vault", "KV-STD-002"),
    (PG, "PG-STD-002"), ("container-registry", "ACR-STD-002"),
])
def test_as_built_dns_mapping_detects_a_wrong_address(service, requirement):
    spec, standard = mapping(service)
    built = json.loads(json.dumps(BUILT[service]))
    resource, pages = dns_documents(service, built)
    spec = check_as_built.fill(spec, resource)
    assert mapped_results(service, spec, standard, built, resource, pages)[requirement].startswith("passed")

    # For ACR, point the regional data hostname at the registry NIC IP.
    name = "example.eastus.data" if service == "container-registry" else "example"
    record = next(path for path in pages if path.endswith(f"/A/{name}"))
    pages[record]["properties"]["aRecords"][0]["ipv4Address"] = (
        "192.0.2.4" if service == "container-registry" else "192.0.2.5"
    )
    assert mapped_results(service, spec, standard, built, resource, pages)[requirement].startswith("failed:")


# ---------------------------------------------------------------- setup-groups.sh
SETUP_AZ = '''
from common import *
log("az")
st = json.load(open(os.path.join(D, "state.json")))
q = opt("--query")
def name_of(scope): return "subscription" if scope == "/subscriptions/" + GUID else scope.rsplit("/", 1)[1]
def marker(): return next(x.split("=", 1)[1] for x in a if x.startswith("created-by="))
if a[:2] == ["account", "show"]: print(GUID if q == "id" else "stub-subscription"); sys.exit(0)
if a[:3] == ["role", "definition", "list"] and opt("--name") == "AAC test group reader":
    print(json.dumps([st["reader"]] if st.get("reader") else [])); sys.exit(0)
if a[:3] == ["role", "definition", "create"]:
    made = json.loads(opt("--role-definition"))
    st["reader"] = {"roleName": made["Name"], "assignableScopes": made["AssignableScopes"], "permissions": [{
        "actions": made["Actions"], "notActions": [], "dataActions": [], "notDataActions": []}]}
    save(st); sys.exit(0)
if a[:2] == ["identity", "show"]:
    name = opt("-n")
    if "aks" in name and name not in st.get("identities", []): sys.exit(1)
    if q == "id": print("/subscriptions/" + GUID + "/resourceGroups/p/providers/Microsoft.ManagedIdentity/userAssignedIdentities/" + name)
    else: print("cluster-principal" if "aks" in name else "principal-under-test")
    sys.exit(0)
if a[:2] == ["identity", "create"]:
    st.setdefault("identities", []).append(opt("-n")); save(st); sys.exit(0)
if a[:2] == ["provider", "show"]: print("Registered"); sys.exit(0)
if a[:2] == ["extension", "show"]: sys.exit(1 if st.get("no_extension") else 0)
if a[:4] == ["monitor", "log-analytics", "workspace", "show"]:
    if "law" not in st:
        sys.stderr.write("ResourceNotFound: /subscriptions/" + GUID + "/resourceGroups/g, caller " + GUID + "\\n"); sys.exit(1)
    print(st["law"]["id"] if q == "id" else json.dumps(st["law"])); sys.exit(0)
if a[:4] == ["monitor", "log-analytics", "workspace", "create"]:
    st["law"] = {"id": "/subscriptions/" + GUID + "/resourceGroups/" + opt("-g") + "/providers/Microsoft.OperationalInsights/workspaces/" + opt("-n"),
                 "retentionInDays": int(st.get("law_keeps", opt("--retention-time"))),
                 "workspaceCapping": {"dailyQuotaGb": float(opt("--quota"))}}
    save(st); sys.exit(0)
if a[:2] == ["lock", "list"]:
    assert opt("--resource") == st["law"]["id"]
    if st.get("no_lock_read"):
        sys.stderr.write("AuthorizationFailed: " + GUID)
        sys.exit(1)
    stored_lock = st.get("law_lock")
    lock_id = st["law"]["id"] + "/providers/Microsoft.Authorization/locks/aac-test-workspace-delete-lock"
    print(json.dumps([{"id": lock_id, "level": stored_lock}] if stored_lock else [])); sys.exit(0)
if a[:2] == ["lock", "create"]:
    assert opt("--resource") == st["law"]["id"]
    st["law_lock"] = opt("--lock-type"); save(st); sys.exit(0)
if a[:4] == ["monitor", "app-insights", "component", "show"]:
    if "appi" not in st: sys.exit(1)
    print(json.dumps(st["appi"])); sys.exit(0)
if a[:4] == ["monitor", "app-insights", "component", "create"]:
    st["appi"] = {"id": "/subscriptions/" + GUID + "/resourceGroups/" + opt("-g") + "/providers/microsoft.insights/components/" + opt("-a"),
                  "workspaceResourceId": opt("--workspace")}
    save(st); sys.exit(0)
if a[:2] == ["group", "exists"]: print("true" if opt("--name") in st["groups"] else "false"); sys.exit(0)
if a[:2] == ["group", "show"]:
    if opt("--name") not in st["groups"]: sys.exit(1)
    print("/subscriptions/" + GUID + "/resourceGroups/" + opt("--name") if q == "id" else st["groups"][opt("--name")]["tag"]); sys.exit(0)
if a[:2] == ["resource", "list"]: print(st["groups"][opt("-g")]["count"]); sys.exit(0)
if a[:2] == ["group", "create"]:
    st["groups"][opt("--name")] = {"tag": marker(), "count": 0}; save(st); sys.exit(0)
if a[:2] == ["tag", "update"]:
    st["groups"][name_of(opt("--resource-id"))]["tag"] = marker(); save(st); sys.exit(0)
if a[:3] == ["role", "definition", "list"]:
    print(json.dumps([{"roleName": "AAC test lock operator", "assignableScopes": st["scopes"]}])); sys.exit(0)
if a[:3] == ["role", "definition", "update"]:
    st["scopes"] = json.loads(opt("--role-definition"))["assignableScopes"]; save(st); sys.exit(0)
if a[:3] == ["role", "assignment", "list"]:
    if st.get("role_lag"):
        st["role_lag"] -= 1; save(st); sys.stderr.write("ERROR: role not found.\\n"); sys.exit(1)
    who = q.split("principalId=='", 1)[1].split("'", 1)[0]
    print(1 if [opt("--role"), name_of(opt("--scope")), who] in st["roles"] else 0); sys.exit(0)
if a[:3] == ["role", "assignment", "create"]:
    st["roles"].append([opt("--role"), name_of(opt("--scope")), opt("--assignee-object-id")]); save(st); sys.exit(0)
sys.stderr.write("unexpected az call: %s\\n" % a); sys.exit(99)
'''


@pytest.fixture
def setup(tmp_path):
    stubs = tmp_path / "stubs"
    stubs_in(stubs, {"az": SETUP_AZ})
    env = base_env(tmp_path, stubs)
    env["RETRY_SECONDS"] = "0"
    start = {"scopes": [], "roles": [], "groups": {
        GROUP["event-hubs"]: {"tag": MARKER["event-hubs"], "count": 0},
        GROUP["virtual-network"]: {"tag": "", "count": 0},
    }}
    (stubs / "state.json").write_text(json.dumps(start))
    return type("Setup", (), {"stubs": stubs, "env": env})


def run_setup(setup, name="stub-subscription"):
    return subprocess.run(["bash", str(KIT / "setup-groups.sh"), name], env=setup.env, capture_output=True, text=True, timeout=120)


def changes(setup):
    kinds = ("az group create", "az tag update", "az identity create", "az role assignment create", "az role definition update",
             "az role definition create")
    return [line for line in calls(setup) if line.startswith(kinds)]


def test_setup_waits_when_azure_has_not_caught_up_with_a_role_change(setup):
    """A real run stopped here: the role had just been updated and the lookup said it did not exist."""
    state = json.loads((setup.stubs / "state.json").read_text())
    (setup.stubs / "state.json").write_text(json.dumps({**state, "role_lag": 3}))
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr


def test_setup_makes_the_groups_and_roles_once(setup):
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr
    found = state(setup)
    assert {n: g["tag"] for n, g in found["groups"].items()} == {
        **{GROUP[s]: MARKER[s] for s in SERVICES}, **{ACCESS_GROUP[s]: ACCESS_MARKER[s] for s in ACCESS_ONLY},
        **{EXTRA_GROUP[c]: f"aac-{c}-test" for c in EXTRA_CODES}}
    cluster_identity = "id-aactest-aks-test-australiaeast-001"  # an exception that already exists, set in config.sh
    assert found["identities"] == [cluster_identity]
    tester, cluster = "principal-under-test", "cluster-principal"
    assert sorted(found["roles"]) == sorted(
        [["Contributor", GROUP[s], tester] for s in SERVICES]
        + [["Contributor", ACCESS_GROUP[s], tester] for s in ACCESS_ONLY]
        + [["Contributor", EXTRA_GROUP[c], tester] for c in EXTRA_CODES]
        + [["AAC test lock operator", "subscription", tester]]
        + [["Network Contributor", GROUP[AKS], cluster], ["Managed Identity Operator", cluster_identity, tester],
           ["AAC test group reader", "subscription", tester]]
    )
    # The lock role is assigned once, on the subscription, and no group has its own lock assignment.
    assert found["scopes"] == ["/subscriptions/00000000-0000-0000-0000-000000000001"]
    assert not [r for r in found["roles"] if r[0] == "AAC test lock operator" and r[1] != "subscription"]
    assert not ANY_GUID.search(done.stdout) and "It worked" in done.stdout
    before = len(changes(setup))
    again = run_setup(setup)
    assert again.returncode == 0, again.stdout + again.stderr
    assert len(changes(setup)) == before


def test_setup_counts_its_ok_lines_from_the_groups_it_checks(setup):
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr
    ok_lines = [line for line in done.stdout.splitlines() if line.startswith("  OK  ")]
    assert "It worked: %d lines above start with OK." % len(ok_lines) in done.stdout
    # One per group, one each for the reader and lock roles, and two for the workspace and its Application Insights component.
    assert len(ok_lines) == len(SERVICES) + len(ACCESS_ONLY) + len(EXTRA_CODES) + 2 + 2


def test_setup_covers_seventeen_distinct_valid_group_names():
    names = list(GROUP.values()) + list(ACCESS_GROUP.values())
    assert len(set(names)) == 17
    assert all(check_names.wrong(n) == [] and len(n) <= 90 for n in names)


def test_setup_makes_a_valid_group_for_every_register_test_group_code_without_a_kit():
    names = list(EXTRA_GROUP.values())
    assert len(EXTRA_CODES) == 41 and len(set(names)) == 41
    assert not set(names) & (set(GROUP.values()) | set(ACCESS_GROUP.values()))
    assert all(check_names.wrong(n) == [] and len(n) <= 90 for n in names)


def test_setup_refuses_a_region_that_config_does_not_list_before_any_az_call(setup):
    done = subprocess.run(["bash", str(KIT / "setup-groups.sh"), "stub-subscription", "marsnorth"],
                          env=setup.env, capture_output=True, text=True, timeout=60)
    assert done.returncode == 1
    assert "Location marsnorth is not in config.sh. Add its Microsoft Cloud Adoption Framework region code there. Nothing was changed." in done.stderr
    assert calls(setup) == []


def test_setup_gives_the_test_identity_read_of_resource_groups_and_nothing_more(setup):
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr
    found = state(setup)
    at_subscription = [r for r in found["roles"] if r[1] == "subscription"]
    assert at_subscription == [["AAC test group reader", "subscription", "principal-under-test"],
                               ["AAC test lock operator", "subscription", "principal-under-test"]]
    (permissions,) = found["reader"]["permissions"]
    assert permissions["actions"] == ["Microsoft.Resources/subscriptions/resourceGroups/read"]
    assert found["reader"]["assignableScopes"] == ["/subscriptions/00000000-0000-0000-0000-000000000001"]
    assert "OK  subscription  AAC test group reader" in done.stdout
    assert not ANY_GUID.search(done.stdout + done.stderr)
    before = len(changes(setup))
    assert run_setup(setup).returncode == 0
    assert len(changes(setup)) == before


def test_setup_refuses_a_reader_role_that_allows_more_before_changing_anything(setup):
    found = state(setup)
    found["reader"] = {"roleName": "AAC test group reader", "assignableScopes": [], "permissions": [{
        "actions": ["*/read"], "notActions": [], "dataActions": [], "notDataActions": []}]}
    (setup.stubs / "state.json").write_text(json.dumps(found))
    done = run_setup(setup)
    assert done.returncode == 1
    assert "Nothing changed" in done.stderr
    assert changes(setup) == []


def test_setup_refuses_another_subscription(setup):
    done = run_setup(setup, "some-other-subscription")
    assert done.returncode == 1
    assert "Nothing changed" in done.stderr
    assert changes(setup) == []


def test_setup_takes_the_identity_and_its_group_from_the_environment(setup):
    setup.env["IDENTITY"] = "id-other-test-region-009"
    setup.env["IDENTITY_GROUP"] = "rg-other-platform-test-009"
    run_setup(setup)
    shown = [line for line in calls(setup) if line.startswith("az identity show")]
    assert shown and all("-g rg-other-platform-test-009" in line for line in shown)
    assert any("-n id-other-test-region-009" in line for line in shown)


def test_setup_takes_the_test_identity_and_its_group_from_config_by_default(setup):
    run_setup(setup)
    shown = [line for line in calls(setup) if line.startswith("az identity show")]
    assert shown and all("-g rg-aactest-platform-test-001 " in line for line in shown)
    assert any("-n id-aactest-github-test-australiaeast-001" in line for line in shown)


def test_config_is_the_only_file_with_a_region_word_for_the_kits():
    words = re.findall(r"^\s*([a-z0-9]+)\) echo [a-z0-9]+ ;;", (KIT / "config.sh").read_text(), re.M)
    assert "eastus" in words and "australiaeast" in words
    word = re.compile(r"(?<![A-Za-z0-9])(%s)(?![A-Za-z0-9])" % "|".join(words))
    # Names that already exist in Azure with the region word. The exceptions in check_names.
    existing = [n for n in check_names.EXCEPTIONS if word.search(n) and n.startswith("id-aactest")]
    assert len(existing) == 3
    files = [p for p in KIT.rglob("*") if p.is_file() and p.name != "config.sh" and ".terraform" not in p.parts]
    files += (REPO / ".github/workflows").glob("azure-*.yml")
    found = []
    for path in files:
        for number, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
            for name in existing:
                line = line.replace(name, "")
            # A dated record of a reading or a run may say where it was taken.
            if word.search(line) and not re.search(r"\b\d{1,2} \w+ 20\d\d\b", line):
                found.append("%s:%d: %s" % (path.relative_to(REPO), number, line.strip()))
    assert found == []


def test_setup_makes_the_shared_sink_once_with_the_cap_the_retention_and_the_tags(setup):
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr
    found = state(setup)
    law, appi = found["law"], found["appi"]
    assert law["id"].endswith("/resourceGroups/rg-aactest-law-test-eus-001/providers/Microsoft.OperationalInsights/workspaces/law-aactest-test-eus-001")
    assert (law["retentionInDays"], law["workspaceCapping"]["dailyQuotaGb"]) == (30, 1.0)
    assert appi["id"].endswith("/resourceGroups/rg-aactest-law-test-eus-001/providers/microsoft.insights/components/appi-aactest-test-eus-001")
    assert appi["workspaceResourceId"] == law["id"]
    made = [line for line in calls(setup) if line.startswith("az monitor ") and " create " in line]
    assert len(made) == 2
    for line in made:
        assert all(tag in line for tag in ("cost_centre=test", "owner=test", "environment=test", "data_classification=public"))
        assert "--location eastus" in line or "-l eastus" in line
        # Public network access stays at Azure's default for a test sink.
        assert "access" not in line.replace("--tags", "")
    assert not ANY_GUID.search(done.stdout + done.stderr)
    before = len(changes(setup)), len([c for c in calls(setup) if " create " in c])
    assert run_setup(setup).returncode == 0
    assert (len(changes(setup)), len([c for c in calls(setup) if " create " in c])) == before


def test_setup_fails_loudly_when_azure_stores_a_different_retention(setup):
    found = state(setup)
    (setup.stubs / "state.json").write_text(json.dumps({**found, "law_keeps": 45}))
    done = run_setup(setup)
    assert done.returncode == 1
    assert "RETENTION IS 45 DAYS, NOT 30" in done.stdout
    assert "It worked" not in done.stdout


def test_setup_stops_before_any_change_when_the_application_insights_extension_is_missing(setup):
    found = state(setup)
    (setup.stubs / "state.json").write_text(json.dumps({**found, "no_extension": True}))
    done = run_setup(setup)
    assert done.returncode == 1
    assert "az extension add --name application-insights" in done.stderr
    assert changes(setup) == []
    assert not any(line.startswith(("az extension add", "az monitor")) for line in calls(setup))


def test_setup_refuses_a_sink_group_that_is_not_the_log_analytics_group(setup):
    setup.env["LAW_GROUP"] = "rg-other-test-001"
    done = run_setup(setup)
    assert done.returncode == 1
    assert "LAW_GROUP is rg-other-test-001" in done.stderr
    assert changes(setup) == []


def lib_call(setup, body):
    script = '. "%s/lib.sh"; %s' % (KIT, body)
    return subprocess.run(["bash", "-c", script], env=setup.env, capture_output=True, text=True, timeout=60)


def test_workspace_id_prints_the_shared_workspace_id(setup):
    assert run_setup(setup).returncode == 0
    shown = lib_call(setup, "workspace_id")
    assert shown.returncode == 0, shown.stderr
    assert shown.stdout.strip() == state(setup)["law"]["id"]
    assert shown.stdout.strip().endswith("/workspaces/law-aactest-test-eus-001")


def test_workspace_id_fails_with_a_scrubbed_error_when_the_workspace_is_missing(setup):
    missing = lib_call(setup, "workspace_id")
    assert missing.returncode == 1 and missing.stdout == ""
    assert "/subscriptions/<sub>" in missing.stderr and not ANY_GUID.search(missing.stderr)
    assert "Run setup-groups.sh first" in missing.stderr


def test_export_workspace_id_gives_a_kit_the_environment_variable_workspace_id(setup):
    assert run_setup(setup).returncode == 0
    found = lib_call(setup, "export_workspace_id && bash -c 'printf %s \"$WORKSPACE_ID\"'")
    assert found.returncode == 0, found.stderr
    assert found.stdout == state(setup)["law"]["id"]
    gone = lib_call(setup, "unset WORKSPACE_ID; export_workspace_id; echo \"rc=$?\"; echo \"[${WORKSPACE_ID:-}]\"")
    assert "rc=0" in gone.stdout  # the sink exists, so this succeeds again
    (setup.stubs / "state.json").write_text(json.dumps({k: v for k, v in state(setup).items() if k != "law"}))
    missing = lib_call(setup, "export_workspace_id; echo \"rc=$?\"; echo \"[${WORKSPACE_ID:-}]\"")
    assert "rc=1" in missing.stdout and "[]" in missing.stdout


def test_changing_test_location_in_the_environment_changes_every_group_name(setup):
    setup.env["TEST_LOCATION"] = "westus2"
    done = run_setup(setup)
    assert done.returncode == 0, done.stdout + done.stderr
    groups = set(state(setup)["groups"])
    assert groups >= {GROUP[s].replace("-eus-", "-wus2-") for s in SERVICES}
    assert groups >= {ACCESS_GROUP[s].replace("-eus-", "-wus2-") for s in ACCESS_ONLY}
    created = [line for line in calls(setup) if line.startswith("az group create")]
    assert created and all("--location westus2" in line and "-wus2-001" in line for line in created)


def from_config(variables, **env):
    """Source config.sh with the given environment and print the named variables."""
    script = '. "%s/config.sh" && printf "%%s\\n" %s' % (KIT, " ".join('"${%s}"' % v for v in variables))
    return subprocess.run(["bash", "-c", script], env={**os.environ, **env}, capture_output=True, text=True, timeout=30)


def test_config_defaults_to_east_us_with_the_code_eus():
    done = from_config(["TEST_LOCATION", "TEST_REGION_CODE", "TEST_SUFFIX", "TEST_ORG"])
    assert done.returncode == 0, done.stderr
    assert done.stdout.split() == ["eastus", "eus", "001", "aactest"]


def test_config_names_the_shared_observability_sink_from_the_region_code():
    names = ["LAW_NAME", "LAW_APPINSIGHTS_NAME", "LAW_GROUP", "LAW_RETENTION_DAYS", "LAW_DAILY_CAP_GB"]
    done = from_config(names)
    assert done.stdout.split() == ["law-aactest-test-eus-001", "appi-aactest-test-eus-001", "rg-aactest-law-test-eus-001", "30", "1"]
    done = from_config(names, TEST_LOCATION="westus2", TEST_SUFFIX="002", LAW_DAILY_CAP_GB="2")
    assert done.stdout.split() == ["law-aactest-test-wus2-002", "appi-aactest-test-wus2-002", "rg-aactest-law-test-wus2-002", "30", "2"]
    # The group is the one setup-groups.sh makes for log-analytics.
    assert ACCESS_GROUP["log-analytics"] == "rg-aactest-law-test-eus-001"


EXCEPTION_NAMES = {
    "IDENTITY_GROUP": "rg-aactest-platform-test-001",
    "IDENTITY": "id-aactest-github-test-australiaeast-001",
    "OWNER_IDENTITY": "id-aactest-owner-test-australiaeast-001",
    "CLUSTER_IDENTITY": "id-aactest-aks-test-australiaeast-001",
}


def test_config_keeps_the_four_names_that_already_exist_and_lets_the_environment_replace_them():
    done = from_config(list(EXCEPTION_NAMES), TEST_LOCATION="westus2")
    assert done.stdout.split() == list(EXCEPTION_NAMES.values())
    done = from_config(["IDENTITY", "TEST_REGION_CODE", "TEST_TAGS"], IDENTITY="id-other-test-eus-001", TEST_TAGS="a=b c=d")
    assert done.stdout.split() == ["id-other-test-eus-001", "eus", "a=b"]


@pytest.mark.parametrize("group", [{"tag": "", "count": 2}, {"tag": "someone-else", "count": 0}])
def test_setup_refuses_a_group_it_must_not_mark_before_changing_anything(setup, group):
    found = state(setup)
    found["groups"][GROUP["virtual-network"]] = group
    (setup.stubs / "state.json").write_text(json.dumps(found))
    done = run_setup(setup)
    assert done.returncode == 1
    assert "Nothing changed" in done.stderr
    assert changes(setup) == []


@pytest.mark.parametrize("lower", [False, True])
def test_postgresql_teardown_removes_the_server_by_id_then_the_group_whatever_the_type_case(kit, lower):
    if lower:
        kit.env["SC_LOWER_TYPES"] = "1"
    given(kit, PG, res=["pg", "pe", "link", "zone", "vnet"])
    done = teardown(kit, PG, "--remove-leftovers")
    assert done.returncode == 0, done.stdout + done.stderr
    assert any(line.startswith("az resource delete --ids id:pg ") for line in calls(kit))
    assert state(kit)["group"] is False


def test_run_writes_scoped_evidence_after_cleanup(kit):
    kit.env["SC_ACTIVITY_HAS_MORE"] = "1"
    given(kit, "virtual-network")
    done = run(kit, "virtual-network", "--keep-group")
    assert done.returncode == 0, done.stdout + done.stderr
    suite = ElementTree.parse(kit.work / "junit.xml").getroot()
    assert suite.tag == "testsuite" and suite.get("failures") == "0"
    assert any(case.get("name") == "8d empty-group" for case in suite.findall("testcase"))
    events = json.loads((kit.work / "activity-log.json").read_text())
    assert events == [{"timestamp": "2026-12-15T11:20:00Z",
                       "operation": "Microsoft.Network/virtualNetworks/delete",
                       "level": "Informational", "status": "Succeeded"}]
    assert "0 AUD" in done.stdout
    issued = calls(kit)
    activity, = [i for i, call in enumerate(issued) if "/eventtypes/management/values?" in call]
    cost = next(i for i, call in enumerate(issued) if "Microsoft.CostManagement/query" in call)
    assert issued[activity - 1].startswith("az resource list")
    assert issued[activity].startswith("az rest --method get --url ")
    url = urlsplit(issued[activity].split()[5])
    assert url.path == "/subscriptions/00000000-0000-0000-0000-000000000001/providers/Microsoft.Insights/eventtypes/management/values"
    params = parse_qs(url.query)
    assert params["api-version"] == ["2015-04-01"]
    assert params["$select"] == ["eventTimestamp,operationName,level,status"]
    timestamp = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"
    group = GROUP["virtual-network"]
    assert re.fullmatch(
        rf"eventTimestamp ge '{timestamp}' and eventTimestamp le '{timestamp}' and resourceGroupName eq '{group}'",
        params["$filter"][0],
    )
    assert "snapshot is truncated" in done.stdout
    assert "next-page.invalid" not in "\n".join(issued)
    assert "private-token" not in (kit.work / "evidence.md").read_text()
    assert f"/resourceGroups/{GROUP['virtual-network']}/providers/Microsoft.CostManagement/query" in issued[cost]
    assert '"name": "ResourceGroup"' in issued[cost]


@pytest.mark.parametrize("failure", ["SC_EVIDENCE_DENIED", "SC_NO_COST_ROWS"])
def test_run_reports_unavailable_cost_without_failing_a_green_test(kit, failure):
    kit.env[failure] = "1"
    given(kit, "virtual-network")
    done = run(kit, "virtual-network", "--keep-group")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "Cost unavailable" in (kit.work / "evidence.md").read_text()
    assert "00000000-0000" not in done.stdout + done.stderr
    assert "0 AUD" not in done.stdout


def test_workspace_lock_is_scoped_and_reused(setup):
    first = run_setup(setup)
    assert first.returncode == 0, first.stdout + first.stderr
    assert state(setup)["law_lock"] == "CanNotDelete"
    made = [call for call in calls(setup) if call.startswith("az lock create")]
    assert len(made) == 1 and "/providers/Microsoft.OperationalInsights/workspaces/" in made[0]
    second = run_setup(setup)
    assert second.returncode == 0, second.stdout + second.stderr
    assert [call for call in calls(setup) if call.startswith("az lock create")] == made


@pytest.mark.parametrize("refusal", [{"law_lock": "ReadOnly"}, {"no_lock_read": True}])
def test_setup_refuses_to_replace_a_wrong_or_unreadable_lock(setup, refusal):
    found = state(setup)
    found.update(refusal)
    (setup.stubs / "state.json").write_text(json.dumps(found))
    done = run_setup(setup)
    assert done.returncode == 1
    assert "delete lock" in done.stderr and "00000000-0000" not in done.stderr
    assert not any(call.startswith("az lock create") for call in calls(setup))


def test_junit_preserves_empty_notes_and_escapes_failure_text(tmp_path):
    result = subprocess.run(
        [sys.executable, str(KIT / "run_evidence.py"), "junit", str(tmp_path), "kit", "3"],
        input="1\0plan\0FAIL\0A & B <value>\0" "2\0apply\0SKIP\0\0", text=True, timeout=10,
    )
    assert result.returncode == 0
    suite = ElementTree.parse(tmp_path / "junit.xml").getroot()
    assert (suite.get("tests"), suite.get("failures"), suite.get("skipped")) == ("2", "1", "1")
    assert suite.find("./testcase/failure").get("message") == "A & B <value>"


# Kits that assign their Azure Policy definitions to their own group and read the result.
POLICY_DIR = {"event-hubs": "event-hubs", "container-registry": "acr", "key-vault": "key-vault", AKS: "aks", PG: "postgresql"}
POLICY_KITS = pytest.mark.parametrize("service", list(POLICY_DIR))


def definitions(service):
    return sorted((REPO / "infra/policy-as-code/azure-policy" / POLICY_DIR[service]).glob("GR-*.json"))


def fast_policy(kit, wait="30", poll="1"):
    # Step 5c is the owner's. These tests opt in the way the owner does.
    kit.env.update(AAC_POLICY_RUN="1", POLICY_WAIT=wait, POLICY_POLL=poll, POLICY_RETRY_PAUSE="0")


@POLICY_KITS
def test_a_policy_kit_assigns_each_definition_to_its_group_scans_reads_and_removes_all(kit, service):
    fast_policy(kit)
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    line = next(x for x in done.stdout.splitlines() if x.startswith("STEP 5c policy: PASS"))
    assert "Azure evaluated %d definitions" % len(definitions(service)) in line and "Compliant" in line
    assert "wrong-resource half is not run" in line and "on 2 resources" in line
    log = [x for x in calls(kit) if x.startswith("az policy")]
    made = [x for x in log if x.startswith("az policy definition create")]
    assert len(made) == len(definitions(service))
    modes = sorted(json.loads(f.read_text())["properties"]["mode"] for f in definitions(service))
    assert sorted(re.search(r"--mode (\S+)", x).group(1) for x in made) == modes
    assigned = [x for x in log if x.startswith("az policy assignment create")]
    assert len(assigned) == len(made) and all("/resourceGroups/%s" % GROUP[service] in x for x in assigned)
    scans = [x for x in log if x.startswith("az policy state trigger-scan")]
    assert scans == ["az policy state trigger-scan --subscription 00000000-0000-0000-0000-000000000001 --resource-group %s --only-show-errors" % GROUP[service]]
    assert all("--subscription 00000000-0000-0000-0000-000000000001" in x for x in log)
    # Names carry the region code and one per-run token, and ownership is stamped.
    names = {re.search(r"--name (\S+)", x).group(1) for x in made}
    tokens = {n.rsplit("-", 1)[1] for n in names}
    assert len(tokens) == 1 and re.fullmatch(r"[0-9a-f]{8}", tokens.pop())
    assert all(n.startswith("aactest-eus-%s-GR-" % service) for n in names)
    assert all("aac_run=" in x for x in made + assigned)
    # Assignments go before definitions, and Azure is read before anything is removed.
    log = [x for x in log if " show " not in x and not x.startswith(("az policy definition list", "az policy assignment list"))]
    first_delete = next(i for i, x in enumerate(log) if " delete " in x)
    assert all("state list" not in x for x in log[first_delete:])
    assert log.index(scans[0]) < next(i for i, x in enumerate(log) if x.startswith("az policy state list"))
    assert [x.split()[2] for x in log[first_delete:]] == ["assignment"] * len(made) + ["definition"] * len(made)
    assert state(kit)["policy"] == []
    evidence = (kit.work / "evidence.md").read_text()
    assert "5c | policy | PASS" in evidence and not ANY_GUID.search(evidence)


@POLICY_KITS
def test_a_policy_kit_waits_for_azure_and_reports_the_delay(kit, service):
    fast_policy(kit)
    kit.env["SC_POLICY_AFTER"] = "2"
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    assert re.search(r"STEP 5c policy: PASS .*Compliant \(\d+s\)", done.stdout)
    assert state(kit)["policy"] == []


@POLICY_KITS
def test_a_noncompliant_resource_is_a_finding_and_everything_is_still_removed(kit, service):
    fast_policy(kit)
    kit.env["SC_POLICY_NONCOMPLIANT"] = "1"
    done = run(kit, service)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 5c policy: FINDING" in done.stdout and "NonCompliant" in done.stdout
    assert "STEP 6 " in done.stdout and state(kit)["policy"] == [] and state(kit)["group"] is False


@POLICY_KITS
def test_no_result_from_azure_is_a_fail_and_stops_before_the_proof_steps(kit, service):
    fast_policy(kit)
    kit.env["SC_NO_POLICY_STATE"] = "1"
    done = run(kit, service)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL" in done.stdout and "no usable result (none)" in done.stdout
    assert "STEP 6 " not in done.stdout and "STEP 7 " not in done.stdout
    assert state(kit)["policy"] == [] and state(kit)["group"] is False


def test_a_refused_definition_is_a_fail_with_nothing_left_behind(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_DEF_REFUSED"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - GR-001 could not be defined. The owner needs Resource Policy Contributor at subscription scope." in done.stdout
    assert not any(x.startswith("az policy state") for x in calls(kit))
    assert state(kit)["group"] is False


def test_a_definition_that_cannot_be_removed_is_a_fail_and_is_reported_at_exit(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_DELETE_FAILS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - a policy assignment or definition could not be removed" in done.stdout
    assert "STEP 8f policy-cleanup: FAIL" in done.stdout
    assert state(kit)["group"] is False


@pytest.mark.parametrize("service", [s for s in SERVICES if s not in POLICY_DIR])
def test_a_kit_without_a_policy_folder_makes_no_policy_call(kit, service):
    done = run(kit, service)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 5c" not in done.stdout
    assert not any(x.startswith("az policy") for x in calls(kit))


@pytest.mark.parametrize("value", ["Unknown", "Exempt", "compliant", "Compliant,NonCompliant"])
def test_only_the_exact_states_are_understood_and_anything_else_is_a_fail(kit, value):
    fast_policy(kit)
    kit.env["SC_POLICY_STATE_VALUE"] = value
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL" in done.stdout and "no usable result" in done.stdout
    assert state(kit)["policy"] == [] and state(kit)["group"] is False


def test_a_scan_that_never_finishes_is_a_fail_and_nothing_is_read_or_left(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_SCAN_HANGS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - the policy scan did not finish" in done.stdout
    assert not any(x.startswith("az policy state list") for x in calls(kit))
    assert state(kit)["policy"] == []


def test_a_definition_name_that_already_exists_is_refused_before_anything_is_written(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_PREEXISTS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - GR-001: a definition of that name already exists" in done.stdout
    assert not any(x.startswith(("az policy definition create", "az policy definition delete")) for x in calls(kit))


def test_a_definition_that_carries_another_runs_token_is_never_deleted(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_FOREIGN"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL" in done.stdout and "not ours" in done.stdout
    assert not any(x.startswith(("az policy definition delete", "az policy assignment delete")) for x in calls(kit))


def test_the_guard_runs_again_between_the_policy_step_and_the_proof_step(kit):
    fast_policy(kit)
    done = run(kit, "key-vault")
    assert done.returncode == 0, done.stdout + done.stderr
    log = calls(kit)
    scan = next(i for i, x in enumerate(log) if x.startswith("az policy state trigger-scan"))
    after = [x for x in log[scan:] if x.startswith("guard before-proof")]
    assert len(after) == 1 and log.index(after[0], scan) < next(i for i, x in enumerate(log) if i > scan and "keyvault delete" in x)


def test_a_default_run_skips_the_policy_step_with_a_note_and_makes_no_policy_call(kit):
    done = run(kit, "key-vault")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "STEP 5c policy: SKIP - off by default. The owner runs it with AAC_POLICY_RUN=1" in done.stdout
    assert not any(x.startswith("az policy") for x in calls(kit))


@pytest.mark.parametrize("name, value", [("POLICY_WAIT", "abc"), ("POLICY_WAIT", "0"), ("POLICY_WAIT", "-5"), ("POLICY_WAIT", "1.5"),
                                          ("POLICY_WAIT", "7201"), ("POLICY_POLL", "301"), ("POLICY_POLL", "0")])
def test_the_policy_waits_must_be_whole_numbers_in_range_and_are_refused_at_the_start(kit, name, value):
    fast_policy(kit)
    kit.env[name] = value
    done = run(kit, "key-vault")
    assert done.returncode == 2, done.stdout + done.stderr
    assert "Refusing to start: %s must be a whole number" % name in done.stderr
    assert not any(x.startswith(("az policy", "az group create", "terraform")) for x in calls(kit))


def test_a_throttled_cleanup_read_keeps_the_items_and_fails_instead_of_calling_them_absent(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_THROTTLE_CLEANUP"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - a policy assignment or definition could not be removed" in done.stdout
    assert "STEP 8f policy-cleanup: FAIL" in done.stdout
    assert not any(" delete " in x for x in calls(kit) if x.startswith("az policy"))
    assert state(kit)["policy"] != []


def test_a_throttled_name_check_stops_before_any_write(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_THROTTLE_CHECK"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "could not say whether the definition name is free" in done.stdout and "Nothing further was changed" in done.stdout
    assert not any(x.startswith("az policy definition create") for x in calls(kit))


def test_a_create_that_fails_after_writing_is_still_cleaned_up(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_WRITES_THEN_FAILS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - GR-001 could not be defined" in done.stdout
    assert "Resource Policy Contributor" not in done.stdout
    assert state(kit)["policy"] == [] and state(kit)["group"] is False


def test_a_half_finished_scan_is_not_accepted_and_the_note_counts_resources(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_PARTIAL"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 3, done.stdout + done.stderr
    assert "STEP 5c policy: FINDING" in done.stdout and "on 2 resources" in done.stdout
    assert state(kit)["policy"] == []


def test_a_refused_state_read_fails_fast_with_its_text_and_cleans_up(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_LIST_DENIED"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - Azure refused to list the policy states" in done.stdout
    assert "AuthorizationFailed" in done.stdout + done.stderr
    assert len([x for x in calls(kit) if x.startswith("az policy state list")]) == 1
    assert state(kit)["policy"] == []


def test_a_failing_state_read_is_shown_not_hidden_and_ends_as_no_usable_result(kit):
    fast_policy(kit, wait="3")
    kit.env["SC_POLICY_LIST_FAILS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "InternalServerError" in done.stdout + done.stderr and "no usable result" in done.stdout
    assert state(kit)["policy"] == []


def test_one_assignment_that_never_answers_does_not_starve_the_others(kit):
    fast_policy(kit, wait="4")
    kit.env["SC_POLICY_NEVER_FIRST"] = "GR-001"
    start = time.time()
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert time.time() - start < 60
    line = next(x for x in done.stdout.splitlines() if x.startswith("STEP 5c policy: FAIL"))
    assert "-GR-001-" in line and "no usable result" in line
    assert re.search(r"-GR-003-[0-9a-f]{8}: 2 Compliant", line) and re.search(r"-GR-006-[0-9a-f]{8}: 2 Compliant", line)


def test_a_leftover_listed_by_this_runs_token_is_a_fail(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_LIST_LEAK"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - a policy assignment or definition could not be removed, is not ours, or is still listed" in done.stdout


def test_a_failing_definition_list_fails_the_sweep_even_when_the_assignment_list_works(kit):
    fast_policy(kit)
    kit.env["SC_POLICY_DEFLIST_FAILS"] = "1"
    done = run(kit, "key-vault")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "STEP 5c policy: FAIL - a policy assignment or definition could not be removed, is not ours, or is still listed" in done.stdout


@pytest.mark.parametrize("sig", [signal.SIGINT, signal.SIGTERM, signal.SIGHUP])
def test_a_signal_during_the_scan_kills_the_scan_and_cleanup_still_runs(kit, sig):
    fast_policy(kit, wait="120")
    kit.env["SC_POLICY_SCAN_HANGS"] = "1"
    process = subprocess.Popen(command(kit, "key-vault"), env=kit.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    pidfile = kit.stubs / "scan.pid"
    deadline = time.time() + 90
    while not pidfile.exists() and time.time() < deadline:
        time.sleep(0.2)
    assert pidfile.exists()
    scan = int(pidfile.read_text())
    # Only the runner is signalled, so the scan must be stopped by the runner itself.
    os.kill(process.pid, sig)
    process.communicate(timeout=120)
    gone = False
    for _ in range(25):
        try:
            os.kill(scan, 0)
        except ProcessLookupError:
            gone = True
            break
        time.sleep(0.2)
    assert gone
    assert state(kit)["policy"] == [] and state(kit)["group"] is False


def test_a_scan_that_ignores_sigterm_is_still_gone_after_cleanup(kit):
    fast_policy(kit, wait="3")
    kit.env.update(SC_POLICY_SCAN_HANGS="1", SC_POLICY_SCAN_IGNORES_TERM="1")
    start = time.time()
    done = run(kit, "key-vault")
    assert time.time() - start < 40
    assert done.returncode == 1, done.stdout + done.stderr
    scan = int((kit.stubs / "scan.pid").read_text())
    with pytest.raises(ProcessLookupError):
        os.kill(scan, 0)
    assert "had to be killed" in done.stderr
    assert state(kit)["policy"] == [] and state(kit)["group"] is False
