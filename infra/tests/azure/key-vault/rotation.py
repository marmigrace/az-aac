"""Rehearse a certificate rotation in a throwaway Key Vault (KV-REQ-009).

    export AZURE_CONFIG_DIR=<your profile directory for the test subscription>
    python3 infra/tests/azure/key-vault/rotation.py "<subscription name or ID>"

It makes its own group and vault, serves TLS with a certificate from the vault,
rotates the certificate, reloads the consumer and disables the old version. It
deletes the group at the end, also after a failure or Ctrl-C. README.md in this
folder has the limits and the cost.

Exit codes: 0 all steps passed. 1 a step failed or something remains.
2 refused to start, and nothing was created.
"""

import hashlib
import json
import os
import re
import secrets
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from string import Template

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
from run_evidence import AZURE_ID  # noqa: E402

CERT = "rotation-test"
HOST = "rotation.example.com"
DISABLED = re.compile("disabled secret|SecretDisabled")
ROLES = ("Key Vault Certificates Officer", "Key Vault Secrets User")
# Azure can take several minutes to apply a new role assignment.
ROLE_WAIT = int(os.environ.get("ROLE_WAIT", "900"))
ROLE_POLL = int(os.environ.get("ROLE_POLL", "20"))
POLICY = {
    "issuerParameters": {"name": "Self"},
    "keyProperties": {"exportable": True, "keySize": 2048, "keyType": "RSA", "reuseKey": False},
    "secretProperties": {"contentType": "application/x-pem-file"},
    "x509CertificateProperties": {
        "subject": f"CN={HOST}",
        "subjectAlternativeNames": {"dnsNames": [HOST]},
        "ekus": ["1.3.6.1.5.5.7.3.1"],
        "keyUsage": ["digitalSignature", "keyEncipherment"],
        "validityInMonths": 1,
    },
}


class StepFailed(Exception):
    """A step did not do what it had to."""


class AzError(StepFailed):
    """The Azure CLI returned an error. IDs are removed from the text."""


def scrub(text):
    """Remove Azure IDs and sign-in names."""
    return re.sub(r"[^\s'\"]+@[^\s'\"]+", "[redacted]", AZURE_ID.sub("[redacted]", text))


def passed(step, note):
    print(f"STEP {step}: PASS - {note}", flush=True)


def az(*args, subscription=None):
    command = ["az", *args, "--only-show-errors"]
    if subscription:
        command += ["--subscription", subscription]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        raise AzError(scrub(done.stderr.strip())[:600] or "the Azure CLI failed")
    return done.stdout.strip()


class Consumer:
    """A TLS server that takes its certificate from the vault and can reload it."""

    def __init__(self, pem):
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        self.load(pem)
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self._serve, daemon=True).start()

    def load(self, pem):
        # New connections use the new certificate. The listener never closes.
        self.context.load_cert_chain(pem)

    def _serve(self):
        while True:
            try:
                raw, _ = self.listener.accept()
            except OSError:
                return
            try:
                raw.settimeout(10)
                with self.context.wrap_socket(raw, server_side=True) as connection:
                    connection.sendall(b"ok")
            except OSError:
                raw.close()

    def close(self):
        self.listener.close()


def public_part(pem):
    return re.search(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", pem.read_text(), re.S).group(0) + "\n"


def thumbprint(pem):
    return hashlib.sha256(ssl.PEM_cert_to_DER_cert(public_part(pem))).hexdigest()


def served(port, *trusted):
    """Connect as a client that trusts only these certificates. Returns the served thumbprint."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cadata="".join(public_part(pem) for pem in trusted))
    with socket.create_connection(("127.0.0.1", port), timeout=10) as raw:
        with context.wrap_socket(raw, server_hostname=HOST) as connection:
            if connection.recv(2) != b"ok":
                raise StepFailed("the consumer did not answer.")
            return hashlib.sha256(connection.getpeercert(binary_form=True)).hexdigest()


def expect(condition, message):
    if not condition:
        raise StepFailed(message)


class Rehearsal:
    def __init__(self, subscription, location, group, vault, run, work):
        self.subscription = subscription
        self.location = location
        self.group = group
        self.vault = vault
        self.run = run
        self.work = Path(work)

    def az(self, *args):
        return az(*args, subscription=self.subscription)

    def vault_az(self, kind, verb, *args):
        """Call the vault, waiting while Azure applies the new roles. A disabled version is not waited for."""
        deadline = time.monotonic() + ROLE_WAIT
        while True:
            try:
                return self.az("keyvault", kind, verb, "--vault-name", self.vault, "--name", CERT, *args)
            except AzError as error:
                if "Forbidden" not in str(error) or DISABLED.search(str(error)) or time.monotonic() >= deadline:
                    raise
                time.sleep(ROLE_POLL)

    def new_version(self):
        """Create a version. Returns the version part of its ID."""
        policy = self.work / "policy.json"
        policy.write_text(json.dumps(POLICY))
        self.vault_az("certificate", "create", "--policy", f"@{policy}",
                      "--tags", "owner=test", "rotation_interval_days=30", "-o", "none")
        shown = json.loads(self.vault_az("certificate", "show", "-o", "json"))
        expect(shown["attributes"]["enabled"], "the new certificate version is not enabled.")
        expect((shown.get("tags") or {}).get("owner") == "test" and shown["tags"].get("rotation_interval_days") == "30",
               "the certificate does not carry its owner and rotation interval.")
        return shown["id"].rsplit("/", 1)[1]

    def download(self, name, version=None):
        path = self.work / name
        chosen = ["--version", version] if version else []
        self.vault_az("secret", "download", "--file", str(path), *chosen)
        return path

    def build(self):
        self.az("group", "create", "--name", self.group, "--location", self.location, "--tags", "cost_centre=test",
                "owner=test", "environment=test", "data_classification=public", "created-by=aac-key-vault-rotation-test",
                f"aac_run={self.run}", "-o", "none")
        scope = self.az("keyvault", "create", "--resource-group", self.group, "--name", self.vault,
                        "--location", self.location, "--sku", "standard", "--retention-days", "7",
                        "--enable-rbac-authorization", "true", "--public-network-access", "Enabled",
                        "--query", "id", "-o", "tsv")
        person = az("ad", "signed-in-user", "show", "--query", "id", "-o", "tsv")
        for role in ROLES:
            self.az("role", "assignment", "create", "--assignee-object-id", person, "--assignee-principal-type", "User",
                    "--role", role, "--scope", scope, "-o", "none")
        passed("1 build", "one group, one vault and two data roles on that vault only.")

    def rehearse(self):
        first = self.new_version()
        old = self.download("old.pem")
        consumer = Consumer(old)
        try:
            expect(served(consumer.port, old) == thumbprint(old), "the consumer does not serve the first version.")
            passed("2 first-version", "the consumer serves the first version. It has an owner and a rotation interval.")

            second = self.new_version()
            expect(second != first, "the rotation made no new version.")
            new = self.download("new.pem")
            expect(thumbprint(new) != thumbprint(old), "the vault still returns the old certificate.")
            expect(served(consumer.port, old) == thumbprint(old), "the consumer stopped before it reloaded.")
            passed("3 rotate", "the vault returns a new version, and the consumer still works on the old one.")

            consumer.load(new)
            expect(served(consumer.port, new, old) == thumbprint(new), "the consumer does not serve the new version.")
            passed("4 reload", "the consumer serves the new version to a client that trusts both.")

            self.vault_az("certificate", "set-attributes", "--version", first, "--enabled", "false", "-o", "none")
            try:
                self.download("refused.pem", first)
            except AzError as error:
                expect(DISABLED.search(str(error)), f"the old version was refused for another reason: {error}")
            else:
                raise StepFailed("the vault still hands out the old version after it was disabled.")
            consumer.load(self.download("again.pem"))
            expect(served(consumer.port, new) == thumbprint(new), "the consumer fails without the old version.")
            passed("5 retire", "the old version is refused, and the consumer works for a client that trusts only the new one.")
        finally:
            consumer.close()

    def clean(self):
        """Delete the group this run made. Returns False if anything may remain."""
        try:
            if self.az("group", "exists", "--name", self.group) != "false":
                owner = self.az("group", "show", "--name", self.group, "--query", "tags.aac_run", "-o", "tsv")
                expect(owner == self.run, "the group does not carry this run's tag, so it was not deleted.")
                self.az("group", "delete", "--name", self.group, "--yes")
                expect(self.az("group", "exists", "--name", self.group) == "false", "the group still exists.")
        except StepFailed as error:
            print(f"STEP 6 clean-up: FAIL - {error}\nWARNING: {self.group} may still exist. Check it by hand.", flush=True)
            return False
        passed("6 clean-up", "the group is gone. The vault stays soft-deleted for 7 days, at no cost.")
        return True


def settings():
    """Region, region code and instance from config.sh, the one place that sets them."""
    script = '. "$1"; printf "%s\\n" "$TEST_LOCATION" "$TEST_REGION_CODE" "$TEST_SUFFIX"'
    # A shell that sourced config.sh may have exported its load guard.
    env = {k: v for k, v in os.environ.items() if k != "AAC_TEST_CONFIG_LOADED"}
    done = subprocess.run(["bash", "-c", script, "_", str(KIT / "config.sh")], capture_output=True, text=True, check=True, env=env)
    return done.stdout.split("\n")[:3]


def refuse(reason):
    print(f"Refusing to start: {reason}", file=sys.stderr)
    return 2


def main(argv):
    if len(argv) != 1 or not argv[0].strip():
        return refuse('usage: rotation.py "<subscription name or ID>"')
    if not os.environ.get("AZURE_CONFIG_DIR"):
        return refuse("AZURE_CONFIG_DIR is not set. Point it at the profile for the test subscription.")
    location, code, suffix = settings()
    if not code:
        return refuse("config.sh has no region code for TEST_LOCATION.")
    group = Template("rg-aactest-kvrot-test-$code-$suffix").substitute(code=code, suffix=suffix)
    try:
        account = json.loads(az("account", "show", "-o", "json"))
        if argv[0] not in (account["name"], account["id"]):
            return refuse("the signed-in subscription is not the one you named.")
        if account["user"]["type"] != "user":
            return refuse("sign in as yourself, not as a service principal or managed identity.")
        if az("group", "exists", "--name", group, subscription=account["id"]) != "false":
            return refuse(f"{group} already exists. Nothing was changed.")
    except AzError as error:
        return refuse(str(error))

    def stop(*_):
        raise KeyboardInterrupt

    for name in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(name, stop)
    os.umask(0o077)
    ok = False
    # The private keys are in this directory only. It goes when the block ends.
    with tempfile.TemporaryDirectory() as work:
        token = secrets.token_hex(4)
        run = Rehearsal(account["id"], location, group, "kv-%s-test-%s" % (f"aac{token}", suffix), token, work)
        try:
            run.build()
            run.rehearse()
            ok = True
        except KeyboardInterrupt:
            print("Interrupted. Cleaning up.", flush=True)
        except (StepFailed, OSError, KeyError, ValueError) as error:
            print(f"STEP failed: {scrub(str(error))}", flush=True)
        finally:
            for name in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                signal.signal(name, signal.SIG_IGN)
            ok = run.clean() and ok
    print(f"RESULT: {'PASS' if ok else 'FAIL'} on {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
