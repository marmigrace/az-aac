# Checks, Azure tests and drift

Use this page to find where a requirement, its code and the deployed resource stop agreeing, and to decide what to do about it. The [README](../../README.md#follow-one-requirement-through-the-chain) follows one requirement through the whole chain.

## Checks that keep the pieces in step

Run `python scripts/check.py` to run the offline checks together.
[CLAUDE.md](../../CLAUDE.md) lists every command. These scripts check the links:

| Check | What it compares |
| --- | --- |
| `scripts/check_pattern_standards.py` | Each pattern records every requirement of its standard. It flags a missing line and a reworded one. It cannot establish that an inherited setting works in Azure |
| `scripts/check_traceability.py` | A requirement a module sets has a test named after it that reads the planned value. Other requirements are cited in the runbook or pattern. The [DNS component](../../infra/terraform/modules/networking/private-dns-zone/README.md) checks a prerequisite. Client resolution still needs a live test |
| `scripts/check_guardrail_coverage.py` | Each module states, for each guardrail, whether controls exist. Where it says some do, the Checkov check, the OPA policy with tests and the Azure Policy definition must exist and match the guardrail ID |
| `scripts/check_as_built.py` | A deployed resource against its standard, one pass or fail per requirement. It is not part of the offline checks. The Azure test runs it |
| `scripts/check_as_built_by_id.py` | The same comparison for a deployed resource named by its ID, read-only. It is not part of the offline checks. Its unit tests are |

## What an Azure test does

**A run creates real resources, then deletes them and their resource group.**
Use a test subscription only. You pay for the resources until teardown
finishes, so check afterwards that the group is gone. Teardown runs after a
failure and after Ctrl-C, but a forced kill (SIGKILL) cannot run it.

A run deletes only inside a group that carries the kit's `created-by` tag, holds
only the resource types the kit creates, and is in the subscription you named.
Offline checks examine the plan. The Azure test reads back specific settings after deployment.

`infra/tests/azure/run.sh <service> <location> <suffix> <subscription> <work-dir>`
takes the suffix (a three-digit instance number) and the work directory (a
folder outside the repository for state, plans and logs). A one-time setup
creates the test groups and the identity's roles. The
[Azure tests README](../../infra/tests/azure/README.md) covers setup, what each run
deletes and which services have a kit. It also describes the evidence report,
JUnit results and the Azure Activity Log and cost queries. Each kit's own README
says whether it has run in Azure.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../diagrams/what-an-azure-test-does-dark.drawio.svg">
  <img src="../diagrams/what-an-azure-test-does-light.drawio.svg" width="100%" alt="Before deployment the kit checks the test group, plan and policies. A failed check stops deployment. After a deployment, the kit tests the settings and cleans up. Confirm that no test resources remain.">
</picture>

*Figure 4. A failed plan check stops deployment. After a live test, confirm cleanup in the subscription before closing the run.*

## Drift: keeping the code and the cloud true

**Drift is when two links in the chain stop agreeing.** The design says one
thing and something else is true. It starts at either end:

- **Below the chain.** A deployed resource changes, for example someone edits a
  setting in the portal. Azure no longer matches the Terraform or the standard.
- **Above the chain.** The guidance changes. Microsoft retires a feature or
  changes a default, or someone rewords a requirement. The pattern, module,
  policy and runbook no longer match it.

The code and the standard are the source of truth. Drift is a defect in
whichever side is wrong, and a person decides which side that is.

### How we detect it

| Drift | Signal | Detector | Status |
| --- | --- | --- | --- |
| Azure differs from the code | `terraform plan` shows a change | The operator, or the Azure test | Proven in the Azure test (step 7). Not scheduled for a long-lived deployment |
| Azure differs from the standard | A requirement fails | `scripts/check_as_built.py` for a resource a Terraform run just made, `scripts/check_as_built_by_id.py` for a deployed resource read by its ID | Run by hand, or by the Azure test. The by-ID script is read-only and tested offline. A weekly [drift workflow](../../.github/workflows/drift.yml) runs it once an owner [sets it up](../standards/set-up-the-drift-check.md). It is off here and has not run against Azure |
| A resource breaks a rule at runtime | Resource is non-compliant | [Azure Policy compliance](https://learn.microsoft.com/azure/governance/policy/how-to/get-compliance-data) | Definitions exist. This repository does not assign them and has not proved they flag drift |
| A requirement is reworded | A check fails until someone reviews again | `check_pattern_standards.py`, `check_traceability.py` | Built, in the offline checks |
| A Microsoft page changes | The cited page no longer supports the claim | A source review, and `check_claims.py` | A weekly workflow runs `check_claims.py` and opens one issue for each document whose page changed. A person updates the document. `sources_checked` gives the date |
| The Azure proof is out of date | A standard, module or kit changed after the proof date | `check_stale_proof.py` | Warns about changes on later dates. Changes on the test date do not trigger a warning |

Reading live state is only partly built. `check_as_built.py` reads resources a
Terraform run just created. `check_as_built_by_id.py` reads one deployed
resource by its ID with `az rest` GET calls, so the Reader role is enough. Both
use the same mapping, which holds the values of the test deployment. For a
long-lived deployment, copy the mapping, put your own values in and pass it
with `--as-built`. The scheduled workflow runs the script under a read-only
identity, so it does not depend on an agent session. It takes your own mapping
from a secret, and it does not support a mapping with a private DNS check.

### The drift lifecycle

First establish what changed. A difference in Azure and a revised requirement call for different responses.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../diagrams/the-drift-lifecycle-dark.drawio.svg">
  <img src="../diagrams/the-drift-lifecycle-light.drawio.svg" width="100%" alt="Review the difference. Restore a resource that has drifted from the intended design, or review a changed requirement and update affected files. Repeat the checks and record the evidence.">
</picture>

*Figure 5. Review the difference before restoring a setting. If the intended design has changed, update the requirement and the affected files together.*

1. **Detect.** Use the table above. Today a person runs most detectors.
2. **Classify.** Decide the direction. A resource that differs from the code is
   below the chain. A reworded requirement or a changed Microsoft page is above.
3. **Decide.** The default is that the code and the standard are right. If a
   manual change was right, change the standard first, with a review, then the
   code. If the choice is debatable, write a decision record. If a requirement
   cannot be met, record an exception that your organisation approves.
4. **Act.** Below the chain, restore with the code. Above it, change each piece
   in order from the standard down. The failing check lists what is stale.
5. **Prove.** The plan is clean, the as-built check passes and the offline
   checks pass. For a service change, run the Azure test again.
6. **Record.** Use a pull request. Update `sources_checked` and the date of the
   Azure evidence.

The [stale evidence check](../../scripts/check_stale_proof.py) warns when tracked files change after the Azure test date. It cannot detect a change made directly in Azure. The service owner still needs to schedule checks for long-lived resources.
