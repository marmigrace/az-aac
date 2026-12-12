# Resource standard workflow evidence review

The coordinator must verify the original command transcripts and changed files before promoting any batch.
A reported hash or success message alone cannot prove what ran.

This follow-up addresses [issue #195](https://github.com/marmigrace/az-aac/issues/195) against revision `4405161`.
The [independent review](https://github.com/marmigrace/az-aac/pull/193#issuecomment-7657795310) identified five gaps in the activation change.

## Changes and checks

| Finding | Change | How to verify it |
| --- | --- | --- |
| Lost evidence | Each attempt keeps the author's changes and commands, four separate review responses and the reviewed file hashes. The registrar receives the complete batch evidence, including the research packet and access dates. | Compare both attempts in the repair test and inspect the handover with registration disabled. |
| Contradictory results | Require the exact command, exit code, status and expected summary. Reject extra commands, skips and partial results. | The regression tests include a reported pass with a failing claims summary and missing or altered snapshots. |
| Broken plan link | The workflow references the [delivery plan](../docs/architecture/resource-standards-delivery-plan.md) in the preparation pack. | The Python tests check that the path exists. |
| Inconsistent review instructions | The validation runner reports both lines of the one permitted index error with exit code 1. Low findings remain visible. | Tests reject one line, extra errors and unexpected exit codes. Unresolved high or medium findings block registration. |
| Overstated agent checks | The [activation record](activation-verification.md) identifies the original check's scope. A separate test compares each of the five project agents with its expected name, model and exact tool grants. | Run the focused Python tests. Actual runtime permissions still need verification. |

## Results

| Command | Observed result |
| --- | --- |
| `node --test scripts/tests/js/resource-standard-workflow.test.cjs` | Seven new cases failed on the original workflow. Two further tests caught lost partial research and incomplete low findings. A further six failures were reproduced during independent review. All 43 cases now pass with simulated agents. |
| `python3 -m pytest -q scripts/tests/test_resource_standard_snapshot.py scripts/tests/test_resource_standard_workflow.py` | All 11 tests passed, including the Node test wrapper. |
| `python3 scripts/resource_standard_snapshot.py private-connectivity ai-gateway` | Two ordered records returned. Each contained SHA-256 hashes for the standard, generated page and facts file. |
| `python3 scripts/check_assistant_files.py` | Passed for skill metadata and selected package pins. |

## Follow-up review

The second reviewer found six remaining cases. Each regression failed before the fix.

- Reject duplicate keys in a snapshot and dates that do not exist.
- Keep evidence from a blocked scope and its resolved siblings.
- Require a change record for a repair that changes any of the three files.
- Report the stage and reason whenever a whole batch stops.
- Recheck all files before handing off a batch of multiple standards with registration disabled.
  A writer working on a later resource could otherwise change a file that already passed review.

## Evidence required before promotion

1. Run the Key Vault smoke test with registration disabled in the supported project runtime. Verify agent discovery, permitted commands and independent reviewer invocations.
2. Keep the actual tool transcripts and reviewed revision. Check each reported command, output, exit code and changed path against the original run.
3. Run `python3 scripts/resource_standard_snapshot.py <slug> [<slug> ...]` from the repository root using the allocated order. Compare all three hashes per resource.
4. Compare the author snapshot with the independent post-review and validation snapshots. Repeat the comparison immediately before and after serial registration.
5. Stop on missing evidence or a mismatch. Inspect any writes already made. Repeat the review and checks for changed candidates.
6. Complete the separate source checks, independent acceptance review and owner decision under the delivery plan.

The tests simulated the agent calls. They did not run the project agents, verify live product claims, approve sources or accept the foundation pilot.
The workflow always returns `parentVerification: REQUIRED` and `promotionAllowed: false`.
Even a `COMPLETE` report requires the coordinator's independent checks and the owner's decision.
