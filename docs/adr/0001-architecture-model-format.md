# Decision: Keep architecture models in this repository's YAML and JSON Schema, and export to FINOS CALM

- **Status:** accepted
- **Date:** 2026-12-12. The repository owner chose option B on 2026-12-12. Merging the pull request that set this status records it.
- **Decision owner:** Repository owner

## Context

Issue #143 asks for a machine-readable architecture model and an organisation
overlay that tooling reads. The overlay was advisory: no script loaded it.

The repository already holds the intent the model needs. Requirements live in
`architecture/standards/*.yaml`, guardrail coverage in
`architecture/standards/all-resources/coverage.yaml`, Azure proof in
`architecture/resource-coverage.yaml` and decisions in
`architecture/standards/decisions/`. The checks are Python with pinned
`jsonschema` and `pyyaml`. Any new format must link to these records and must
not copy their text into a second standard.

FINOS CALM (Common Architecture Language Model) is an open specification for
architecture as code. Checked on 2026-12-12:

- Repository `finos/architecture-as-code`, Apache-2.0, last commit 2026-12-11.
- `@finos/calm-cli` 1.74.4 on npm, Apache-2.0. It bundles schema releases 1.0
  to 1.3. Release 1.3 is a draft (`calm/draft/2026-03`).
- CALM has nodes, relationships (`connects`, `interacts`, `deployed-in`,
  `composed-of`, `options`), interfaces, flows and controls.
- A CALM control's `requirement-url` must resolve to a JSON Schema, and the
  CLI validates the control's `config` against it. A first export that pointed
  `requirement-url` at a standard row failed with "Could not load requirement
  schema".

## Options

| Option | Benefits | Costs and risks |
| --- | --- | --- |
| A. Author models in CALM JSON and validate with `calm-cli` | Standard vocabulary. CALM tooling for diagrams and pattern checks. | Adds Node.js and an npm dependency to the checks. CALM cannot express our checks (overlay precedence, exception expiry, address overlap, what the Terraform root can build). Controls need a JSON Schema per requirement, so the 267 requirement rows in the standards (counted 2026-12-12) would need a parallel schema set: a second standard. |
| B. Author models in this repository's YAML with a JSON Schema, using CALM's field names, and generate a CALM document | No new dependency. Reuses existing loaders and conventions. The checks that matter run in Python with tests. CALM tools can still read the export. | We maintain the export mapping. The model is not a full CALM document. Requirements travel as CALM `metadata`, not `controls`. |
| C. YAML model with no CALM alignment | Least work now. | Locks the model to this repository. Moving to CALM later means renaming fields. |
| D. Adopt Azure Landing Zones (ALZ) library archetypes as the model | Microsoft-maintained. | The ALZ library models management groups and policy archetypes, not workload network topology, trust boundaries or requirement IDs. It complements this model and does not replace it. |

## Decision

Option B.

- Models live in `architecture/models/<id>.yaml`, shape
  `schemas/architecture-model.schema.json`. Field names follow CALM 1.2
  (`unique-id`, `node-type`, `relationship-type`).
- `scripts/check_overlay.py` combines a model with an overlay and writes
  `architecture.calm.json` with the other generated files. The YAML is the
  source. The export is generated and never edited.
- `calm-cli` is not a repository dependency. A person can run it on the export
  by hand. A one-off manual run on 2026-12-12 with `@finos/calm-cli` 1.74.4,
  `calm validate -a overlay/synthetic/generated/architecture.calm.json --strict`,
  reported 0 errors and 0 warnings. The same command rejected a copy with a
  relationship to a missing node. No CI step repeats it.

## Consequences and follow-up

- Ownership: the solution architect owns models. The overlay belongs to the
  adopting organisation.
- Cost: no new paid service or runtime. The check adds about two seconds of
  Python to `scripts/check.py`.
- Security: the model and overlay hold no credentials. The schema rejects
  unknown keys and resource IDs as names. The check fails an overlay that
  holds a GUID or a `/subscriptions/` path, so none reaches the generated
  files. Tests cover both. It cannot find a secret written as free text.
- Limitations: one model exists (hub-spoke foundation). Requirements appear as
  CALM metadata, so CALM's own control checks do not see them. Only one
  Terraform root is supported, and the script states which relationships it
  can build.
- Revisit if CALM adds a way to reference external requirements without a
  schema per control, or if CALM pattern validation becomes useful enough to
  justify adding the CLI to CI. Adding `@finos/calm-cli` to CI needs owner
  approval as a new dependency.
