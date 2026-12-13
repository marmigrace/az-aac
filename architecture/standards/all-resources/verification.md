# Verify mandatory guardrails

The release owner must assess [all twelve platform outcomes](../README.md#for-every-resource) across the workload and its dependencies. Include the [nine AI outcomes](ai-profile.md) for AI use. This is a release review, separate from permission to run an isolated validation exercise. Each service owner provides the evidence they control. The workload owner accounts for shared services and external providers. An independent reviewer checks the result.

Stop release if an outcome fails, the scope is uncertain or the evidence is missing, expired or incomplete. A control can be satisfied by an alternative only if its effectiveness is demonstrated. Where an exception is permitted, the authorised risk owner records the affected scope, rationale, compensating measures, expiry, remediation owner and retest date outside this repository. An exception never earns a pass here. Escalate unresolved decisions. Do not override a binding obligation.

## Interpret the coverage

- The [module register](coverage.yaml) records the configuration tests available for each module. A partial entry names the tested settings and remaining gaps. Resource, workload, release and operations scopes show where to obtain the remaining evidence.
- Entries marked `none` or `not_implemented` receive no configuration credit. Neither do `not_assessed` or `not_applicable`. A missing feature still needs proof of the boundary. For a stateless component, for example, show that no authoritative data lives there and demonstrate a rebuild from the protected source.
- A policy implementation cannot establish that Azure enforces it. The [coverage table](../../../COVERAGE.md#guardrail-checks) counts each module and guardrail pair once. Separate checks can examine the same flag. Never add the counts together to estimate compliance.
- Use the [control mapping pilot](../control-mappings/guide.md) for its selected aspects. Each new platform guardrail explains its contribution to NIST and Microsoft objectives. These mappings support decisions about evidence. They do not establish certification or set an organisation's risk appetite.
- For Event Hubs and Service Bus count the local authentication flag once under GR-004. Retain the GR-002 checks during transition and use only their transport settings as encryption evidence. Keep the [separate registry checks](../control-mappings/acr-handover.md) for administrator access and anonymous pull. The legacy registry GR-002 path contributes no encryption evidence. Count overlapping Key Vault requirement checks only once.

## Check the repository and plan

From the repository root, run the offline suites with the documented dependencies.

```sh
python3 scripts/check_control_mappings.py
python3 scripts/check_guardrail_coverage.py
python3 scripts/check.py
```

The synthetic overlay and release example cover selected requirements. A valid manifest or passing unit test does not assess a proposed release. The [saved plan guard](../../../scripts/plan_guard.py) has its own approved operations and checks. Do not assume it invokes all new rules or either standalone checker. No new workflow, policy assignment or automatic apply is enabled here.

For each proposed plan, use the register to select the matching service directories and expected check IDs. Evaluate the exact JSON from the reviewed saved plan. For example, these commands select the new AI Search authentication rule and evaluate the service's Open Policy Agent (OPA) policies. Keep plans and reports in restricted storage.

```sh
EVAL_TF_PLAN_AFTER_UNKNOWN=true python3 -m checkov.main \
  -f "$PLAN_JSON" --framework terraform_plan --skip-download \
  --external-checks-dir infra/policy-as-code/checkov/ai-search/checks \
  --check CKV_AAC_SEA_004 -o json
opa eval --input "$PLAN_JSON" --data infra/policy-as-code/opa/ai-search \
  --fail-defined 'data.aisearch.guardrails.deny[_]'
```

Reconcile expected addresses, settings, executed checks and outcomes with the plan. Stop for missing targets, unsupported providers, skipped checks, unknown decisions or errors. An empty denial list can also mean no matching resources. Authorise deletions separately. For [locations](GR-010-data-protection-and-approved-locations.md) and [images](GR-011-change-and-deployment-integrity.md) supply the same independent approval lists to both engines. Run the additional [Foundry scope check](ai-profile.md#check-the-foundry-example-offline) where it applies.

## Check the review packet

Use one protected directory per module, revision and target. The target digest is the SHA-256 of the independently reviewed deployment scope record. Include the environment, workload inventory, intended operation, saved plan digest, policy versions and approved input digests in that record. Recreate the packet if any of them changes. Keep customer data, identifiers, credentials, raw plans and operational evidence out of Git.

1. Get the full Git revision and target digest from the trusted review process. Set `LAB` to a new private directory. Generate a blank packet. This example automatically selects the AI profile for the `ai/` module. Supply `--ai` to both commands for AI use in another module.

   ```sh
   python3 scripts/check_guardrail_evidence.py --module ai/microsoft-foundry \
     --revision "$REVISION" --target-sha256 "$TARGET" --template > "$LAB/packet.json"
   ```

2. For each control create a neighbouring file named for the ID, such as `GR-004.json`. Supply exactly `control`, `module`, `revision`, `target_sha256`, `status`, `observed` and `observations`. The last is an object keyed by the [required checks](assessment.yaml). For each key give a non-empty, redacted observation or reference to retained results. Match the packet scope, date and evidence level. Do not reuse a file across controls.
3. Complete each packet record with the independent reviewer, SHA-256 of that file, observed date and exclusive expiry in UTC using `YYYY-MM-DD`. Set each check to JSON `true` only after verification. The minimum levels increase from `passed_offline` for reviewed change evidence to `observed_in_azure` for live configuration and `verified_end_to_end` for tested behaviour. Templates start at `not_tested`.
4. Obtain the reviewed packet digest independently of the submitted files. Run the checker using that value. A non-zero result blocks the review. Never calculate the expected digest from an untrusted submission.

   ```sh
   python3 scripts/check_guardrail_evidence.py "$LAB/packet.json" \
     --module ai/microsoft-foundry --revision "$REVISION" \
     --target-sha256 "$TARGET" --packet-sha256 "$REVIEWED_PACKET_DIGEST"
   ```

The checker verifies completeness, dates, scope and hashes. It cannot authenticate reviewers, interpret observations, discover undeclared AI use or grant permission to deploy. The independent reviewer must verify those facts against the trusted records. Recheck after a change, incident, expiry or loss of coverage.

## Azure verification handover

Live verification is outstanding. An authorised operator or assistant can run the following steps only after the relevant owners authorise the specific test environment, actions and cost.

1. Confirm the revision, identities, approved values, quotas, budget, recovery path and authorised cleanup scope. Start with synthetic data. Stop if the target or accountability is uncertain.
2. Follow each guardrail's evidence steps. Check the Terraform provider shape and both policy engines on a real saved plan. Validate the Azure resource types, aliases, parameter handling and audit effects against the intended API versions. Keep definitions unassigned unless a separate decision authorises a scoped audit.
3. For an authorised test, capture both allowed and denied paths, grants, credential retirement, key recovery, event delivery, restore time, patch state, location, image digests and detection of controlled drift. For AI, test the nine outcomes with role-separated synthetic users. Check that revocation takes effect. Stop on unexpected access, disclosure, cost or routing.
4. Record the independent observations and unresolved gaps. Restore the approved configuration, retest it and confirm cost has stopped. Use the existing authorised teardown process only for resources owned by the run. Escalate uncertain ownership or failed recovery. Leave a failing outcome blocked until reviewed evidence supports a new assessment.
