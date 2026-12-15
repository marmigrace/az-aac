# Read and maintain the security control mappings

Use the [pilot](pilot.yaml) to find what a resource setting can contribute and what the owner still needs to test.
Start with the requirement and aspect. A guardrail number alone can mislead.

For Azure Container Registry, use ACR-STD-004 for local administrator access and ACR-STD-005 for anonymous pulls.
The [standard](../container-registry.yaml) lists their Checkov, Open Policy Agent (OPA), test and proposed Azure Policy files under `proven_by`.
These checks use requirement IDs. The `checked_by` field stays empty because it accepts only global guardrails.

The legacy GR-002 administrator check runs alongside ACR-STD-004. Count the account flag once.
Neither check provides evidence for encryption or Transport Layer Security (TLS).
See the [policy handover](acr-handover.md) for the transition and outstanding live tests.

## Run the offline checks

1. Use the repository's [Python requirements](../../../scripts/requirements.txt) and run these commands from the root.

   ```sh
   python3 scripts/check_control_mappings.py
   python3 -m pytest -q scripts/tests/test_control_mappings.py
   python3 scripts/check_control_mappings.py --report
   ```

2. Check for exit code zero before using a view. An invalid input returns a failure and suppresses the report.
   To examine another copy of the pilot, pass its path as the positional argument.
3. Read each aspect's objective, conditions, implementation, assessment, historical observation and outstanding evidence.
   Use the cited section to challenge each proposed relationship. Keep rejected links visible.
4. Run the standard and guardrail validators and `python3 scripts/check.py` before proposing changes.
   The existing Python test discovery includes the pilot test. It validates the checked-in data without changing shared check registration.

## Interpret the result

| Field | Meaning and limit |
| --- | --- |
| Requirement and aspect | One testable part of the canonical requirement. Resolve retired IDs through the standard's `replaces` list before comparing. |
| Objective and conditions | The proposed outcome and its prerequisites. The standard remains authoritative for exceptions. An approved exception does not establish a pass. |
| Implementation | Where the code sets the value, or what the adopter must supply. A reusable module can exist without a caller. |
| Assessment | The provider, resource shape, check or mock and its boundary. A reference shows where to inspect a test. It never records a successful run. |
| Live | `historical` describes one recorded test. `blocked` means inconclusive. `unverified` credits no observation. None describes the current tenant. |
| Contribution | `partial` identifies a conditional design contribution, even if implementation or live evidence is missing. `rejected` means this evidence cannot support that relationship. |
| Owner and remaining evidence | The proposed role and outstanding work. The adopting organisation names the accountable person, operating targets and review dates. |
| Independent review | `pending-human` reserves acceptance for an independent person. The issue records specialist challenges and corrections separately. |

A policy result only describes the definitions evaluated at the specified scope, time and parameters.
It cannot establish full National Institute of Standards and Technology (NIST) compliance.
Check omitted resources, policy exemptions, stale results and unsupported providers before interpreting any outcome.

A blocked registry login gave no evidence of log delivery. The vault test reported 14 rows including setup activity.
Neither outcome establishes coverage of all selected events, alert operation or retention.
The owner must correlate specific test operations with the expected records.
Check the [registry record](../../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md)
and [vault record](../../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md).

## Maintain one mapping

The [schema](../../../schemas/control-mappings.schema.json) defines format version 1. Git records each revision.
The pilot contains the proposed links and rationale. The validator defines the pilot scope and checks compatibility.
The [standards](../README.md) own requirement text and aliases.
The [coverage register](../all-resources/coverage.yaml) owns guardrail file paths and gaps.

1. Use a stable requirement from version 1 `musts` or `also_required`, or version 2 `requirements`.
   Keep the original ID or declare its replacement. Ambiguous aliases and duplicate canonical aspects fail validation.
2. Split combined requirements by independently observable results.
   Keep evidence for public access, endpoint configuration, Domain Name System (DNS) resolution and client access separate.
3. Cite the publisher, edition and exact section through `frameworks` and `controls`.
   Record a reason for every partial or rejected link. Reassess each link when its source, provider, policy or requirement changes.
4. Extend the scope and provider checks with positive and negative fixtures when adding a service.
   Treat a new edition as a reviewed change to the catalogue and version constraints. Increment the format version for incompatible structure changes.
5. Run `python3 scripts/check_control_mappings.py --aligns` to preview the optional version 2 values.
   Use the union of partial SP 800-53 and Microsoft links by canonical ID. Preserve the detailed conditions in the pilot.
   Empty projections are omitted. If a mapped requirement already has `aligns`, the sorted entries must match exactly.
   Leave version 1 unchanged. No Cybersecurity Framework or software delivery IDs enter the resource schema.

The projection loses the aspect and the evidence state. For example, AU-12 can appear through a conditional delivery test even when configuration alone was rejected.
Never use the projection as an evidence register.

The validator checks known IDs, source bindings, scope, paths, selected historical markers, structured outcomes and common exaggerated assertions.
It cannot interpret every sentence, authenticate a historical run, detect every wording change or decide whether a control applies.
Review source meaning, exception scope and the actual test output separately.

## Source decisions for the integrator

The [publication catalogue and comparison references](pilot.yaml) record the pages checked on 13 December 2026.
Run `python3 scripts/check_control_mappings.py --sources` against the integrated [source register](../../../sources/README.md).
It prints proposals only.

- Extend `cited_in` for matching pages after checking the exact URL. Preserve all existing review fields.
- Add missing in-domain pages as candidates only. Leave external publications as references under the current domain rules.
- Keep the register and review records with the integrator for issue #222. A person decides whether to accept sources and mappings.

| Reference | Pilot treatment |
| --- | --- |
| NIST Cybersecurity Framework 2.0 | Use the three Protect outcomes in Appendix A. Outcome statements leave implementation choices to adopters. |
| NIST Special Publication (SP) 800-53 Revision 5 | Read the base clauses in chapter 3 alongside the 5.2.0 release note. A contribution to one clause leaves the other clauses and enhancements open. |
| Microsoft cloud security benchmark (MCSB) v1 | Proposed Azure reference. The NS-2, IM-1 and LT-5 tables cite NIST Revision 4 and CIS Controls v8. Check Revision 5 separately. |
| MCSB v2 | Microsoft describes v2 as superseding v1 and labels it preview. Keep it outside the pilot until the owner chooses a transition. |
| Azure Policy initiatives | Treat definition versions as a dated snapshot. The [handover](acr-handover.md) compares different NIST initiatives against the actual registry predicates. |
| NIST Secure Software Development Framework | Use final SP 800-218 version 1.1 for delivery practices. The publication list marks version 1.2 as draft. For PS.2.1, ask how recipients verify a release against published integrity evidence. |
| Center for Internet Security (CIS) Controls v8.1 | Compare selected safeguards and implementation groups separately. A central log destination still needs evidence of collection across the intended assets. Distinguish CIS Controls from product benchmarks. |

## Exercise the controls that need people

For a registry recovery exercise, use ACR-REQ-018. The recovery owner agrees the recovery objectives and selects a known release and independent copy.
An authorised operator rehearses recovery in an isolated environment and times a private pull.
A second person compares the digest and elapsed time with the approved targets, records failures and assigns corrective work.
No exercise ran for this mapping.

Keep jurisdiction-specific obligations in an optional adopter overlay. Record the authority, version, scope, interpretation, owner and review date there.
Ask the adopter's governance specialist to decide applicability and accept any residual risk.
