# Check offline evidence for the hub and spokes

Start with the [completion report](offline-completion.md). It covers the registered estate
and one synthetic hub and spoke design. The pilot does not authorise deployment.

## Run the checks

From a trusted checkout, use the repository Python environment, Terraform and Open Policy Agent.
Keep approval records and real deployment inputs outside the public repository.

- Run `python3 scripts/check.py` to check the repository, the saved report and test discovery.
  The Python tests compare the saved report and discover the landing zone cases.
  A green result here can coexist with missing evidence.
- Run `python3 scripts/check_landing_zone.py --inventory` to list both test suites.
  Discovery cannot prove a test ran.
- Run `python3 scripts/check_landing_zone.py` to validate and execute mocked cases.
  First prepare the [landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md#validation)
  in a clean workspace with the committed lock, backend disabled and verified local dependencies.
  The runner does not install anything. Run in isolation without Azure credentials or network access.
  The runner checks the root mocks. It cannot isolate child providers or provisioners.
- Run `python3 scripts/check_offline_completion.py` for a current JSON report.
  Without a reviewed run index, every scoped requirement lacks offline credit.
- Run `python3 scripts/check.py --pilot` for the strict check. It also requires native landing zone tests
  and reviewed offline evidence. The synthetic example cannot pass even with receipts.
  GR-001, VNET-STD-002 and VNET-STD-003 have no subnet targets. HUB-STD-020 has an exception.
  Resolve those gaps in a separately reviewed design.

For a reviewed run index, supply the path and its independently verified SHA-256 digest.

```sh
python3 scripts/check.py --pilot --runs "$REVIEWED_INDEX" --runs-sha256 "$REVIEWED_SHA256"
```

Use the same two evidence arguments with `scripts/check_offline_completion.py --require-evidence`
to isolate the evidence check. Exit code 2 means coverage is incomplete. Exit code 1 means the check failed.
The strict orchestration command returns a nonzero status for either outcome or a missing tool.

## How to read the result

The [release verifier](../../../scripts/release_manifest.py) compares requirement wording,
revision, inputs, checks, dependencies and target observations. Only current offline passes earn credit.
A skipped test, an exception or a historical Azure result cannot supply that credit.
The saved report uses the same fixed date as the existing synthetic matrix for reproducibility.
Regenerate it with `python3 scripts/check_offline_completion.py --write`. The live report uses today's date.

For HUB-STD-002, the engineer checks both peering directions for each spoke.
The reviewer matches those targets to the test evidence. An operator still needs to check connected state in Azure.
For GR-001, this design has no subnet targets. Add a representative subnet case before claiming coverage.
Keep HUB-STD-007 in force. An inspection design that needs forwarding remains blocked.

## Who does what

1. The orchestrator selects one issue, revision, design and requirement set. Assign separate files to each specialist.
2. The architect checks scope, exclusions and owner decisions. The Terraform engineer implements the selected controls.
3. The test engineer checks permitted and refused configurations. The policy reviewer challenges missing and conflicting controls.
4. A separate reviewer checks the actual change and evidence. The author fixes findings and the reviewer rechecks them.
5. The orchestrator runs the checks again, publishes the results and keeps unresolved work visible in the draft pull request.

The scripts coordinate checks. People or their authorised agents assign work and review it.
No script can grant a risk exception or verify a person's authority.
Keep [Azure verification](../azure-foundation-live-test-plan.md) separate.
