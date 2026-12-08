# ACR Microsoft guidance monitoring pilot

This pilot checks three Microsoft Learn articles already cited by the ACR
architecture, resource standard and pattern: private endpoints, image import and
customer-managed keys. Import is also linked to the ACR policy operating
guidance. The allowlist and potentially affected paths are in
`scripts/acr_guidance_monitor.py`. They are an impact starting point, not a
complete dependency inventory; other ACR sources are not monitored.

## Operation

The workflow runs at 02:23 UTC on Mondays and can be dispatched manually on the
repository's default branch. GitHub may delay scheduled runs, and schedules
may be disabled on inactive repositories. An operator must check workflow runs
and re-enable the schedule if needed. The workflow needs Actions and Issues
enabled and a `GITHUB_TOKEN` permitted to read contents and write issues.
Protect the default branch and restrict workflow modification and manual
dispatch to trusted maintainers; branch checks inside a workflow are not a
security boundary against someone who can modify that workflow.
It makes no deployment or pull request. It sends no repository code to
Microsoft; the Microsoft requests contain only the fixed public URLs and a
user-agent. GitHub receives the static source URLs, impact paths, status and
digest in an issue.

The script hashes normalised title and article-body text and link destinations,
excluding page chrome. It records no remote article text in a report or issue.
An HTTP redirect is not followed; unavailable, redirected and indeterminate
responses are reported separately and fail the run. Extraction checks cannot
prove that a returned page is complete or that every semantic change is
detected. Formatting-only changes may be ignored, and changes to code layout,
images or attributes other than links may be missed. Changes in markup may
instead cause a false alert or an indeterminate result. No retries are made.

Changed content creates or updates one open issue authored by GitHub Actions;
it lists all source statuses and possible impacts. Repeated identical results
do not update the issue. The automation replaces the issue body on updates;
keep review notes in comments instead. No issue is created for failures alone: investigate
the failed run and its summary. The monitor fails if multiple matching open
issues exist or it cannot list or write issues. Closing an unresolved issue
allows a new one to be created on the next run. Concurrent pilot runs are
serialised by the workflow.

## Review and baseline

`scripts/acr_guidance_baseline.json` contains the initial fingerprints captured
from the three public pages during implementation. They are **not evidence of
an architecture review or approval**. A reviewer should inspect the sources,
their affected artefacts and the initial fingerprints before accepting the
pilot. A digest identifies captured content but does not preserve the old
article, provide a textual diff, establish authorship, or prove that the
guidance is correct. Use Microsoft Learn's article history where available and
independently assess the impact.

Run a local read-only comparison from the repository root:

```sh
python3 scripts/acr_guidance_monitor.py check
python3 -m unittest discover -s scripts/tests -p 'test_acr_guidance_monitor.py'
```

After reviewing *all* monitored sources and resolving any failure or redirect,
generate a candidate, not an automatic baseline replacement:

```sh
python3 scripts/acr_guidance_monitor.py snapshot > acr-guidance-candidate.json
```

The command exits non-zero without a snapshot if any source fails; discard the
candidate in that case. Review its URLs and fingerprints and compare with the
sources and existing baseline. If accepted, replace
`scripts/acr_guidance_baseline.json` with the candidate in a reviewed pull
request, then remove the candidate. A reviewer must also handle any needed
guidance changes, tests and approvals through normal ownership boundaries.
Redirect targets are not trusted automatically: assess the target and change
the allowlist and baseline only through review. Never refresh the baseline to
hide a failed or incomplete check.
