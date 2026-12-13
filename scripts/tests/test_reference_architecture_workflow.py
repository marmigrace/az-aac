"""Run the reference-architecture workflow control-flow tests with Node's test runner.

The tests use simulated agent replies. They check the workflow's decisions
(what blocks completion), not product facts or a real model's behaviour.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

TEST_FILE = Path(__file__).parent / "js" / "reference-architecture-workflow.test.cjs"


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_reference_architecture_workflow_control_flow():
    result = subprocess.run(
        ["node", "--test", str(TEST_FILE)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
