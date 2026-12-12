# Claude Code pilot handoff

Act as the existing `architecture-delivery-coordinator` for AZ-AAC. Read `AGENTS.md`, the approved resource standards delivery plan, the current resource register and the existing resource-standard skill, template, schema and tests. Confirm that the preparation changes have been accepted and merged and that the RS-01 issue has passed intake. If not, stop and report the gate rather than inventing approval.

Validate the proposed resource-standard workflow in the installed Claude Code runtime with a small controlled test before using it on live repository documents. Check agent discovery, permissions, workflow APIs, structured outputs, separate reviewer invocations, generator behaviour and reporting. Do not install new dependencies or change runtime/settings without owner approval. Run the mocked tests and existing repository checks. Report actual commands, exact revision and any failure. A simulated agent response does not establish product accuracy or real agent independence.

Once the owner authorises the pilot, run RS-01 with the exact registry names:

```json
{
  "resources": [
    "Virtual Network (hub-spoke landing zone)",
    "Hub-spoke platform",
    "Identity and access (incl. managed identities)",
    "Secrets and keys (Key Vault)"
  ],
  "register": false
}
```

Start with one resource as a runtime smoke test if necessary, then complete the approved pilot without parallel writes. Research current Microsoft sources before authoring. Existing V1 requirements must be converted without weakening intent and existing V2 standards should be re-reviewed, not rewritten for its own sake. Open the actual pages and record precise evidence. Use fresh specialist fact, domain, security and engineering reviews, then repair once and repeat the full independent review. Fail closed on missing or unsupported evidence, unapproved scope, failed checks and missing results. Do not invent regulatory mappings or local targets.

Return the pilot's verified candidates, explicit scope dispositions, before/after quality assessment, evidence and unresolved gaps. Do not call `READY_TO_REGISTER` complete. Only after the full approved delivery set is verified, invoke the serial registrar with all verified pairs and approved dispositions, then run full repository checks. Keep owner acceptance and live evidence separate. Review the proposed cuts and cost before scaling. Create one consolidated draft PR only under the approved issue/bundle, never merge automatically. No Azure deploy, policy assignment, workflow/settings or billing change.
