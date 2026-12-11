# Record a review from your phone

Use the `accept-review` workflow to record a review you have already made. It
does not check or judge anything. You must read the pattern, module or runbook
against its standard first.

## Before you start

- You must be the repository owner. The workflow fails for anyone else.
- You need an open issue for the review. The pull request closes it.
- Allow GitHub Actions to create pull requests in the repository settings.
  Without this the last step fails after the branch is pushed.

## Steps

1. Open the repository in the GitHub app, then Actions, then `accept-review`,
   then Run workflow. Keep the branch as the default branch.
2. Enter the target. Use one of these forms:
   - a pattern file, such as `architecture/patterns/<group>/<name>.md`
   - a module folder, such as `infra/terraform/modules/<domain>/<service>`
   - a runbook, such as `architecture/runbooks/<name>.md`
3. Enter the issue number.
4. Tick "I have read it against its standard".
5. Run the workflow. It succeeds when it opens a draft pull request.
6. Review the draft pull request. It changes only
   `scripts/requirements_reviewed.json`. Mark it ready and merge it yourself.

## What it does

1. Stops unless the actor is the owner, the run is on the default branch, the
   box is ticked, the issue is a number and the target matches the allowed forms.
2. Runs `check_pattern_standards.py --accept` for a pattern, or
   `check_traceability.py --accept` for a module or runbook, on that one target.
3. Stops unless `scripts/requirements_reviewed.json` is the only changed file
   and it holds an entry for your target. `--accept` saves the review and then
   checks the whole repository. If other modules fail that check, the workflow
   still goes on and shows a warning. If `--accept` stopped before it saved, the
   file is unchanged and the run fails with the script's last output.
4. Commits that file to a new branch named `review/accept-<run id>`. It never
   pushes to `main`.
5. Opens a draft pull request that starts with `Closes #<issue>`. The commit
   message and body name you and the target.

## Limits

- The box and the owner check cannot prove you read the item. The workflow
  records your decision and nothing more.
- If the target fails its own checks, `--accept` stops before it saves and no
  branch is made. Fix the target first.
- Pull requests opened with the workflow token do not start the usual checks.
  Run `python3 scripts/check.py` on the branch, or push an empty commit from a
  clone, before you merge.
