# External Azure skills: Event Hubs pilot

Use Microsoft Azure Skills as supplemental engineering guidance, not as authority to change an AAC requirement or deploy a resource. This is an offline candidate comparison. It is not a model evaluation, a source approval or a live Azure test.

## Source and scope

The [Microsoft azure-messaging skill](https://github.com/microsoft/azure-skills/blob/6ba8673946c3571c5b0dcf51fe0422cc26d2ada6/skills/azure-messaging/SKILL.md) was read on 14 December 2026. Its version is 1.2.1 and its package contains one skill file. Its diagnosis procedure includes Azure tool calls and remediation, and refers to a separate diagnostics skill. Do not execute those instructions. The public [Engineering Standards dependency lock](https://github.com/marmigrace/engineering-standards/blob/8bde2b50b270ca20aa5beac23d173f14fb35718a/capabilities/azure-skills.lock.json) pins the exact upstream tree and licence. Review and merge [standards PR #91](https://github.com/marmigrace/engineering-standards/pull/91) before adopting the expanded catalogue.

Keep the vendor package at its upstream home. The public repository does not need the private engineering guide, vendor plugin installation, APM, Azure MCP or an Azure subscription for this pilot.

## What the comparison found

The [candidate pilot record](../../architecture/assurance/external-skills/event-hubs.yaml) is the single machine-readable record of the findings and requirement fingerprints. It maps to the current [Event Hubs standard](../../architecture/standards/event-hubs.yaml), [private pattern](../../architecture/patterns/integration/private-event-hubs.md) and [runbook](../../architecture/runbooks/event-hubs.md). All eleven existing requirement fingerprints were reconciled against the reviewed source wording. No requirement, exception, approval, implementation or deployment evidence is changed.

Use the upstream SDK identification and error classification to improve fictional diagnostic cases. Where the upstream procedure suggests a connection string, preserve EH-STD-004 and diagnose Microsoft Entra authentication instead. Where it suggests resource health or log queries, use synthetic records and keep EH-STD-006 and EH-STD-010 intact. Treat missing diagnostic evidence as unknown. Never open a public path or remove locks to resolve a simulated incident. Service Bus queue-lock procedures are outside this Event Hubs pilot.

## Repeat the procedure for another service

1. Choose the relevant pinned vendor package in the public lock. Check the entire package, licence, tools, scripts, cross-skill links and permissions before use. A skill may depend on another package that is not approved.
2. Read the service reference architecture, YAML standard, pattern, module, policy and runbook. Treat every current requirement and exception as a constraint, not as a suggestion the vendor can override.
3. Map relevant vendor activities to existing requirements or workload responsibilities. Record conflicts, scope exclusions, missing sources and new candidate questions. A new product fact needs direct primary Microsoft Learn evidence under the existing source review procedure.
4. Store the candidate comparison and current requirement fingerprints using the existing wording contract. Validate the schema, requirement mapping and public dependency lock. Do not change the source register's approvals.
5. Evaluate the actual assistant in a separate disposable workspace with synthetic input, no Azure credentials or resource tools. Test success, missing evidence, unsafe vendor suggestions, permission refusal and service-specific routing. Record the exact client, model and package digest. Separate observed behaviour from synthetic validator fixtures.
6. Propose any actual architecture or requirement correction through its own approved issue and draft PR. Run the existing Terraform, policy and traceability checks. Live verification is a separate authorised task. Apply the procedure to hub-spoke next after the messaging pilot is reviewed.

## Offline checks

From the AAC repository root, with the existing Python test dependencies:

```sh
python3 -m pytest -q scripts/tests/test_external_azure_skills_pilot.py
python3 scripts/check_external_azure_skills_pilot.py \
  --lock ../engineering-standards/capabilities/azure-skills.lock.json
python3 scripts/check.py
```

The first test file includes the repository integration test, which checks the current standard with the existing wording function and the actual evidence paths. The CLI returns 2 if the public lock was not supplied, even when the local mapping matches. A changed requirement, missing path, changed lock or unsupported approval record must fail. Review the current source and update the candidate record before rerunning. Do not silence the check. The existing check harness discovers the added pytest file.

## Evidence and remaining work

Eight focused tests passed on the new schema, candidate record, verifier and synthetic refusal cases. The actual public lock comparison passed locally. The eleven current requirement fingerprints were recomputed from the retrieved source wording using the existing contract, and every referenced path was confirmed in the GitHub tree. The ninth test requires the complete AAC checkout and remains unexecuted locally. The full repository checks, actual assistant invocation, source approval, diagnostics dependency review and live Azure verification remain NOT RUN. A positive local mapping check does not approve the skill or authorise its tools.

Review the candidate findings and the public lock first. Do not treat the pilot as a release gate or change the existing resource standard until its owner approves a separate, evidence-backed change.
