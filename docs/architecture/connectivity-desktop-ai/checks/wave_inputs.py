"""Run provider-free input checks only, without touching service roots.

Pass the checkout as argv[1] and a log directory as argv[2]. Run with Terraform 1.17.3.
Copy variables.tf byte-for-byte. Use the baseline synthetic fixture, distinct positive
input overrides and variable rejection cases. These tests make no assertion
on resources or outputs and must never replace full validate and mock-provider tests.
"""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

services = {
    "hybrid-connectivity": "networking",
    "edge-traffic-management": "networking",
    "virtual-desktop": "compute",
    "microsoft-foundry": "ai",
    "ai-search": "ai",
    "ai-gateway": "ai",
}
repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
destination = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results1")
destination.mkdir(exist_ok=True, parents=True)
failed = False
for service, domain in services.items():
    log = destination / ("inputs-" + service + ".log")
    with log.open("w", encoding="utf-8") as fp:
        print("Variable validation only. Excludes resources, module calls and output assertions.", file=fp)
        for rel in [f"modules/{domain}/{service}", f"examples/{service}"]:
            src = repo / "infra/terraform" / rel
            print(rel, file=fp)
            with TemporaryDirectory() as tmp:
                work = Path(tmp)
                content = (src / "variables.tf").read_bytes()
                (work / "variables.tf").write_bytes(content)
                print("variables.tf sha256", sha256(content).hexdigest(), file=fp)
                tests = (src / "tests/baseline.tftest.hcl").read_text(encoding="utf-8")
                blocks = re.findall(r'^run [^\n]+\{\n.*?\n\}', tests, flags=re.M | re.S)
                if not blocks or len(blocks) != len(re.findall('^run "', tests, re.M)):
                    raise ValueError("Unexpected test layout in " + rel)
                fixture = tests[tests.index("variables {"):tests.index('run "')]
                cases = ['run "valid_baseline" { command = plan }']
                seen = set()
                for block in blocks:
                    if "command = plan" not in block:
                        raise ValueError("Only mock plans expected")
                    if "expect_failures" in block:
                        if re.search(r"expect_failures\s*=\s*\[var\.\w+\]", block):
                            cases.append(block)
                        else:
                            print("Native mock only:", block.splitlines()[0], file=fp)
                    elif "variables {" in block:
                        override = block[block.index("variables {"):block.index("  assert {")]
                        if override not in seen:
                            cases.append(block.split("  assert {")[0] + "}")
                            seen.add(override)
                (work / "contracts.tftest.hcl").write_text(fixture + "\n\n".join(cases) + "\n", encoding="utf-8")
                env = {key: value for key, value in os.environ.items() if key in ("PATH", "SystemRoot", "TEMP", "TMP")}
                config = work / "offline.tfrc"
                config.write_text("")
                env.update(HOME=str(work), CHECKPOINT_DISABLE="1", TF_CLI_CONFIG_FILE=str(config))
                for command in [["validate"], ["test"]]:
                    run = subprocess.run(["terraform", *command, "-no-color"], cwd=work, env=env, text=True,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    print("terraform", *command, "exit", run.returncode, file=fp)
                    if command[0] == "test" or run.returncode:
                        print(run.stdout, file=fp)
                    if run.returncode:
                        failed = True
    print(log, re.findall("Success! [^\n]+", log.read_text()))
sys.exit(int(failed))
