"""Control one guard response at a time to test shell dispatch and recovery.

Only the runner tests install this stub, alongside their synthetic Azure and
Terraform commands. The plan evaluator has its own tests with real decisions.
"""

import sys


def install_guard_stub(directory):
    path = directory / "python3"
    path.write_text(f"#!{sys.executable}\n" + r'''
import hashlib
import os
from pathlib import Path
import sys

if len(sys.argv) < 3 or not sys.argv[1].endswith("/scripts/plan_guard.py"):
    os.execv(sys.executable, [sys.executable, *sys.argv[1:]])

sys.stdin.buffer.read()  # Drain the argument stream without recording its contents.
operation = sys.argv[2]
plan = sys.argv[-1] if sys.argv[-1].endswith(".tfplan") else ""
with open(os.path.join(os.environ["STUB_DIR"], "calls.log"), "a") as log:
    print("guard", operation, plan, file=log)
if operation == os.environ.get("SC_HOLD"):
    sys.exit(1)
if operation != os.environ.get("SC_EMPTY_REPLY"):
    digest = hashlib.sha256(Path(plan).read_bytes()).hexdigest() if plan else "a" * 64
    if plan and operation == os.environ.get("SC_SWAP_AFTER_CHECK"):
        Path(plan).write_bytes(b"swapped")
    print(digest)
''')
    path.chmod(0o755)
