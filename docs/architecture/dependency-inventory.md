# Check the dependencies behind a Terraform run

Hold the run if a required dependency is missing, has changed unexpectedly or lacks provenance.
Keep the previous inventory and review evidence. Regenerating a lock or accepting a new digest can hide the difference you need to investigate.

This offline review supports [issue 224](https://github.com/marmigrace/az-aac/issues/224).
It reads declarations in a clean checkout. It never signs in, initialises Terraform, installs packages or authorises a deployment.

## Reproduce the inventory

Use a reviewed verifier revision and independently prepared [Python environment](../../scripts/requirements.txt) on an isolated, unprivileged host.
Review changes to the verifier before running it. A digest cannot protect against a verifier that lies about its inputs.
Run this Bash example from the repository root. Record the revision alongside the report.

```bash
(
  set -eu
  git rev-parse HEAD
  changes=$(git status --porcelain)
  test -z "$changes"
  work=$(mktemp -d)
  first=0
  python3 scripts/dependency_inventory.py > "$work/first.json" || first=$?
  second=0
  python3 scripts/dependency_inventory.py > "$work/second.json" || second=$?
  printf 'Exit codes %s and %s\n' "$first" "$second"
  test "$first" = "$second"
  test "$first" = 0 || test "$first" = 2
  python3 -m json.tool "$work/first.json" >/dev/null
  cmp "$work/first.json" "$work/second.json"
  sha256sum "$work/"*.json
  exit "$first"
)
```

Both outputs must parse, agree byte for byte and have the same status. Matching outputs can still contain gaps.
Use a clean, stable checkout. Include the same optional evidence in both commands.

| Exit | Meaning | Reviewer action |
| --- | --- | --- |
| 1 | Invalid inputs, structural error, evidence mismatch or unexpected report digest | Stop. Inspect errors and the change against the last reviewed input. A read failure may produce no report. |
| 2 | The report says `incomplete` | Hold for missing evidence. A command usage error can also exit 2 without a report. |
| 0 | Reserved for a complete inventory | Still require an independent decision. The current static checks leave runtime provenance open. |

Run the tests separately. They check structural errors and exercise negative cases. They can pass while the inventory remains incomplete.

```bash
python3 -m pytest -q scripts/tests/test_provider_lock_files.py scripts/tests/test_dependency_inventory.py
```

The verifier recognises the repository's literal Terraform and workflow forms.
It rejects unsupported dependency forms such as JSON Terraform configuration, dynamic module versions and job containers.
It cannot interpret arbitrary shell, templates or every Terraform expression. Review changed code and the resolved dependency graph separately.

## Read the evidence

The schema is `az-aac/dependency-inventory/v1`. The digest is SHA-256 of the exact standard output, including its final line feed.
The [writer](../../scripts/dependency_inventory.py) emits compact UTF-8 JSON with escaped non-ASCII characters and sorted object keys.
It writes the status and digest to standard error. No clock, absolute checkout path or Git revision enters the report.

| Field | What it records | What still needs evidence |
| --- | --- | --- |
| `inputs` | Relative paths and byte hashes of Terraform files, tests, locks, workflows, Python requirements and Azure test shell scripts | Bind the revision separately. Local caches, plans, `.tfvars` and state are outside the scan. |
| `terraform.roots` | Runnable examples and environments, their lock digests, local requirements, provider sources, versions and platform results | Check archives and signers independently. A provider with no local constraint may come from a remote module. |
| `terraform.module_locks`, `terraform.unlocked_modules` | Reusable modules that validation initialises separately, with or without test locks | Capture what the tests actually resolve. These locks cannot satisfy an execution root. |
| `terraform.modules` | Direct Azure Verified Module calls, source, exact version, reviewed and observed archive digests | Confirm the archive used, unpacked contents and each nested dependency. A matching parent archive leaves `nested` unresolved. |
| `jobs`, `actions` | Workflow, job, versioned Ubuntu label when literal, action path and full commit. Steps start at one. | Check each commit in the publisher's repository, audit the code and trace its nested actions and downloads. |
| `tools`, `runner_tools` | Requested versions, declared download checksums and candidate commands referenced in shell text | Record actual runner image, executable versions, package sources and verified bytes. A command name can also occur in text. |
| `python`, `extensions` | Direct pins, declared hashes, install flags and Azure command-line interface extension selection | Verify index, wheel, version and transitive dependencies. The Application Insights extension has no fixed version or explicit source. |
| `errors`, `gaps`, `status`, `evidence_sha256` | Structural failures, unresolved evidence, overall state and the canonical review document digest when supplied | Authenticate the review record separately. The inventory cannot establish who approved it. |

## Verify suppliers in a separate connected review

Use an isolated review host with no cloud credentials or shared plugin cache. Work on disposable copies.
Keep the original locks unchanged. Stop on an unexpected signer, version, hash or source.

1. Check current vendor advice and the scope of each affected product. Start with the [incident bulletin](https://discuss.hashicorp.com/t/78844) and the references in [issue 224](https://github.com/marmigrace/az-aac/issues/224).
   A supplier announcement alone establishes no exposure here. Review each provider publisher separately.
2. Confirm the Terraform binary against the publisher's signed checksum list and independently confirm the signing fingerprint.
   For each source and selected version, use an isolated configuration pinned to that exact release. Exclude backends and remote modules.
3. Check the registry's signed package checksums and signer against the owner's accepted publisher evidence.
   Run `terraform providers lock -platform=linux_amd64 -platform=linux_arm64 -platform=darwin_amd64 -platform=darwin_arm64` in the isolated copy.
   Repeat for each platform in a fresh, exact-version configuration without a pre-existing lock. Associate each authenticated package with its `h1:` value.
   Record the authenticated archive hashes, platform mappings, signer and review record. Never infer a mapping from list order or hash count.
4. Compare each original lock with those results. Check the example and environment requirements and follow local children.
   The [environment guide](../../infra/terraform/environments/reference-landing-zone/README.md) also mentions Windows. Ask the owner which processor architecture needs proof before adding a platform.
5. Resolve each module release to its publisher and immutable source revision. Verify the distribution archive independently and record its exact byte digest.
   Trace nested modules and providers in the reviewed contents. Compare the files actually used at runtime. Repackaging can change archive bytes.
6. Review action publishers and downloaded tools, including architecture-specific checksums. Confirm the actual Python package index and the full set of wheels.
   Verify each command-line extension's effective index, publisher, selected version and wheel before use.

### Compare separately reviewed evidence

Keep the review file outside the source change. Pass it explicitly using `--evidence /path/to/review.json`.
A supplier or owner must supply authentic evidence independently. Never build trusted data from the lock under test.
The optional JSON objects have these shapes.

| Object | Key | Value |
| --- | --- | --- |
| `providers` | Full registry address followed by `@` and the selected version | An object with `hashes`, a list of reviewed `h1:` and `zh:` values, and `platforms`, a map from platform to reviewed `h1:` value |
| `modules` | Exact module source followed by `@` and the exact version | An object with `sha256`, the 64 lowercase hexadecimal digits of the reviewed archive hash |

Each provider lock may contain a subset of the reviewed release hashes. Any extra hash fails.
The [Terraform reader](../../scripts/terraform_inventory.py) marks a platform `matched` only if its reviewed hash occurs in that lock.
A missing mapping or absent platform hash stays `unverified`. Examples and environments require at least three distinct, well-formed content hashes as a structural check.

Supply evidence only for selected releases. The verifier rejects unused entries.
With `--archives /path/to/archives`, supply every reviewed module file. Name each file by its reviewed digest without a suffix.
The verifier hashes the supplied bytes without extracting them. A review digest alone leaves content unverified.
A matching archive still leaves a gap. Nothing compares it with the files that `terraform init` unpacks and runs.
The [synthetic fixtures](../../scripts/tests/test_provider_lock_files.py) demonstrate both formats. Their values are unsuitable for real decisions.

## Exercise a supplier alert

Run `python3 -m pytest -q scripts/tests/test_dependency_inventory.py -k fictitious_vendor_advisory`.
The fictional alert DRILL-001 concerns the direct package `sample-widget` at version `1.2.3`.

| Revision | Direct declaration | Decision for this alert |
| --- | --- | --- |
| demo-a | `sample-widget==1.2.3` | Hold this revision and its derived plans and builds. |
| demo-b | `sample-widget==1.2.4` | No direct match. Verify the version actually installed and check transitive use. |
| demo-c | `another-widget==1.2.3` | Different package. Check transitive use before ruling out impact. |
| demo-d | `sample-widget>=1` | Hold because resolution is unknown. |

For a real alert, preserve the advisory, revision, inventory digest, affected jobs, artefact hashes and review history in a restricted incident record.
Trace the affected source, version, platform and exposure window across releases, caches and downstream builds.
Hold any unresolved matches. Have the incident owner review relevant access and build logs privately.
Do not post logs, state, raw plans or credentials in an issue.

Resume only after the owner records an unaffected or remediated version, verified origin and bytes, and a clean rebuild with passing checks.
Record the approver, time and scope. Recreate the plan and policy decision. A new digest alone cannot clear a hold.

## Hand over to the plan verifier

[Issue 227](https://github.com/marmigrace/az-aac/issues/227) needs a merged contract and separate authority for changes to the protected harness.

1. Record the full checked revision, clean working tree, inventory schema and report digest alongside each saved plan decision.
   Bind the plan digest, operation, scope, inputs, policy versions, target platform and resolved dependency evidence separately.
2. Check the actual temporary working copy. The [harness](../../infra/tests/azure/run.sh) copies selected modules and may remove a backend.
   Verify those changes and the effective modules, plugins and executable bytes before trusting a plan.
3. Regenerate immediately before each apply with the same evidence and `--expect-sha256` followed by the recorded digest.
   A digest mismatch exits 1 even when the report describes the new inputs correctly.
   Refuse missing or invalid reports, any inventory error, an unfamiliar schema, digest drift or a changed binding.
   Refuse any gap that the owner has not [accepted by exact name](#accept-gaps-for-a-test-kit-run).
   Re-evaluate every retry, repair and cleanup plan. Never reuse a prior decision.

## Accept gaps for a test kit run

**Accepted gaps mean unverified code runs on your machine, with your Azure sign-in.**
This includes Python packages, command-line tools and all code in Azure Verified Modules.
That code can change or delete anything your sign-in can reach. Use a test subscription that holds nothing else.
Accepting a gap does not verify it.

The repository owner approved this choice for [issue 342](https://github.com/marmigrace/az-aac/issues/342).
The [plan verifier](../../scripts/plan_guard.py) allows a kit only when all these are true:

- The private scope file's `accepted_gaps` list equals the report's `gaps` list, name for name and in order.
  A new, changed, removed or unlisted gap holds the run. Patterns and wildcards match nothing.
- The report has no errors, and its digest matches `inventory_sha256`.
- Every provider in the kit's Terraform root is `matched` on all four platforms.
- The scope file expires within 24 hours of each decision.

The verifier reads the kit's root and modules from the kit's own `service.sh`.
It holds the run if a setting there is written in any form it does not recognise.
A test fails if the root calls a local module that `service.sh` does not copy.

What the verifier checks about providers:

- `matched` means your reviewed hash occurs in the repository's lock file.
- Terraform checks downloaded providers against the lock file during `terraform init`.
- The verifier does not inspect installed provider files.

What it does not check about modules:

- A module archive digest never clears a module gap. Every remote module stays a gap, even with a matching archive.
- Nothing compares an archive with the files that `terraform init` unpacks and runs.
  Registry module files are not covered by the lock file.
- Accept a module's gaps only if you accept running code that nothing has compared with a review.

List every hash that any lock records for a provider release, including Windows hashes, after you verify it.
A hash missing from your list is an error, and errors always hold.
The [Azure test workflow](../../.github/workflows/azure-test.yml) supplies no scope file, so its runs stay held.

To prepare a scope file:

1. Activate the Python environment that has the [requirements](../../scripts/requirements.txt). Use a clean checkout.
2. Set `AAC_PLAN_EVIDENCE` to the absolute path of your review file. Set `AAC_PLAN_ARCHIVES` too if you supply module archives.
3. Run `python3 scripts/plan_scope_template.py <kit> > /private/path/scope.json`, with a path outside the repository.
   Exit 0 means the kit's providers are matched. Exit 2 lists what still holds the kit. Exit 1 writes no template.
4. The template leaves `accepted_gaps` empty. It lists every gap under `review_these`, in four groups:
   `repository-wide`, `workflows`, `this-kit` and `other-terraform`. Read each group. If you do not accept one, stop.
5. For each group you accept, run `python3 scripts/plan_scope_template.py <kit> --accept <group>`. Name every group in one run.
   It prints the exact list to paste into `accepted_gaps`. The guard needs all four groups, in report order.
6. Delete `review_these`. The guard refuses a file that still has it.
7. Fill every blank field, including `approved_by`, yourself. The script approves nothing.
   Set `expires` to a Unix time within 24 hours.
8. Set `AAC_PLAN_SCOPE` to the file and `AAC_PLAN_SCOPE_SHA256` to its SHA-256.

It worked when the harness passes preflight. After any change to the checkout or evidence, make a new template.
Every decision in `decisions.jsonl` records the inventory digest and a digest of the accepted gaps.
Both come from your scope file. A hold record written early holds claimed values, not verified ones.
Only an allow record means the guard compared the digest with the real inventory.
An unexpected error holds the run and writes a hold record. It never allows it.

## Pipeline changes

[Issue 38](https://github.com/marmigrace/az-aac/issues/38) owns pipeline changes.
The [validation workflow](../../.github/workflows/validate.yml) conditionally uses read-only locks for examples and omits environments.
The [Azure test job](../../.github/workflows/azure-test.yml) restricts Python installation to wheels.
The [setup job](../../.github/workflows/azure-setup.yml) installs the extension after login.
Preserve existing protections. Seek approval for mandatory root checks, locked transitive packages, verified tool and extension installation before sign-in, and runtime evidence collection.
