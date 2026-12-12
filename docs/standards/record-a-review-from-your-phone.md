# Record a review from your phone

Use the `accept-review` workflow to record a review you have already made. It
does not check or judge anything. You must read the pattern, module or runbook
against its standard first.

## Before you start

- You must be the repository owner. The workflow fails for anyone else.
- You do not need an issue first. The workflow opens one for the run, and the
  pull request closes it.
- Allow GitHub Actions to create pull requests in the repository settings.
  Without this the last step fails after the branch is pushed.

## Steps

1. Open the repository in the GitHub app, then Actions, then `accept-review`,
   then Run workflow. Keep the branch as the default branch.
2. Pick the item from the list. It holds the patterns, modules and runbooks
   that still wait for a recorded review. Nothing is typed.
3. Tick "I have read it against its standard".
4. Run the workflow. It succeeds when it opens an issue and a draft pull request.
5. Review the draft pull request. It changes only
   `scripts/requirements_reviewed.json`. Mark it ready and merge it yourself.
   Merging closes the issue.

## What it does

1. Stops unless the actor is the owner, the run is on the default branch, the
   box is ticked and the target matches the allowed forms. The list is only a
   convenience. Someone can still send any value through the GitHub API, so the
   workflow checks it again.
2. Runs `check_pattern_standards.py --accept` for a pattern, or
   `check_traceability.py --accept` for a module or runbook, on that one target.
3. Stops unless `scripts/requirements_reviewed.json` is the only changed file
   and it holds an entry for your target. `--accept` saves the review and then
   checks the whole repository. If other modules fail that check, the workflow
   still goes on and shows a warning. If `--accept` stopped before it saved, the
   file is unchanged and the run fails with the script's last output.
4. Opens one issue titled `Record review of <target>`. It names you and links
   the run.
5. Commits that file to a new branch named `review/accept-<run id>`. It never
   pushes to `main`.
6. Opens a draft pull request that starts with `Closes #<issue>`. The commit
   message and body name you and the target.

## Keep the list current

The list is written into the workflow file. It can lag. After you merge a
review, the item stays in the list until someone refreshes it. The same happens
when a module, runbook or pattern is added or a standard is reworded.
`python3 scripts/check.py` prints a warning when the list lags. It does not
fail the check.

To refresh it:

1. Run `python3 scripts/pending_reviews.py --write`.
2. Open a pull request with the changed workflow file. You approve it, because
   it is a workflow file.

A stale entry is harmless. The first step of the workflow checks the target
against the allowed forms and stops anything else, whatever the list says. If
you pick an item that is already reviewed, the run stops at the "Record the
review" step because the register does not change, and it opens no issue. Items
on a `PENDING` list in `check_traceability.py` or `check_pattern_standards.py`
are left out, because a recorded review would not clear their other problems.

## Limits

- The box and the owner check cannot prove you read the item. The workflow
  records your decision and nothing more.
- Each run opens an issue before the draft pull request. If the push or the
  pull request then fails, close the issue by hand.
- If the target fails its own checks, `--accept` stops before it saves and no
  branch is made. Fix the target first.
- Pull requests opened with the workflow token do not start the usual checks.
  Run `python3 scripts/check.py` on the branch, or push an empty commit from a
  clone, before you merge.
