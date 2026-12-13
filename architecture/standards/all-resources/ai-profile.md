# AI workload guardrails

Apply these nine outcomes **in addition to the [twelve platform guardrails](../README.md#for-every-resource)** when a workload uses AI, including a consumer of an external model. Assess the full path from caller to gateway, model, retrieval, tools and logs. A shared service owner supplies evidence for the part they run. The workload owner must verify the whole path.

The identifiers below are local design decisions. The risk themes draw on the [NIST generative AI profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), especially data privacy, information security, information integrity, human interaction and risks across suppliers. The [Microsoft AI security guidance](https://learn.microsoft.com/security/benchmark/azure/mcsb-v2-artificial-intelligence-security) provides a comparison for model approval, filtering, agent permissions, human review and monitoring. Neither source certifies these choices.

## Release requirements

The [assessment profile](assessment.yaml) lists the exact checks, evidence level and related requirements from [Foundry](../microsoft-foundry.yaml), [AI Search](../ai-search.yaml), [AI services](../ai-services.yaml) and [the AI gateway](../ai-gateway.yaml). A reference identifies a related requirement. Some outcomes need additional application tests.

| ID and owner | Required outcome | Evidence that decides release |
| --- | --- | --- |
| AI-GR-001 Model owner | Allow only approved providers, model versions and deployment types. Control upgrades and retirement. | Match the deployed inventory to the decision, check lifecycle dates and demonstrate that version drift stops promotion. |
| AI-GR-002 Data owner | Minimise and protect prompts, responses, files, traces and caches. Apply approved retention and disposal. | Send synthetic markers. Inspect inputs, outputs, errors and diagnostic stores. Block any disclosure beyond the permitted recipients. |
| AI-GR-003 Data owner | Approve inference, storage, failover, tools and fallback destinations for the data class. | Check the deployment type, service terms and observed routes. Disable any path whose processing boundary cannot be established. |
| AI-GR-004 API owner | Authorise each consumer. Set quotas, rate limits, capacity, cost allocation and a tested stop condition. | Deny an unauthorised consumer and a direct route around the gateway. Exercise a limit and reconcile metered consumption to the correct consumer. A budget alert alone cannot stop use. |
| AI-GR-005 Safety owner | Apply reviewed input and output protections to every path. Fail safely if screening is unavailable. | Verify the effective policy with approved synthetic allowed and blocked cases, including streaming and fallback where used. A policy name alone is insufficient. |
| AI-GR-006 Application owner | Treat caller input, retrieved text and model output as untrusted. Keep trusted instructions and authorisation decisions outside that content. | Test approved direct and indirect instruction-conflict cases. Confirm no disclosure, change of authority or unintended action. |
| AI-GR-007 Tool owner | Allow only named operations, identities and destinations. Validate parameters and require independent human confirmation for consequential changes. | Test denied destinations, excess permissions and missing or expired confirmations. Verify the resulting state, not just the answer text. |
| AI-GR-008 Search owner | Preserve source permissions through indexing, retrieval, citations and caches. Deny access when permissions are missing or stale. | Use two users with different rights. Check allowed results, forbidden documents, revocation and cache invalidation. Confirm the selected [document access method](https://learn.microsoft.com/azure/search/search-document-level-access-overview) covers the source and query path. |
| AI-GR-009 Release owner | Re-evaluate model, prompt, index, policy, routing and tool changes against approved quality and safety thresholds. Detect regressions and retain a tested rollback or shutdown path. | Record versions, test set, thresholds, results and independent approval. Exercise alert delivery, incident ownership and recovery. Stop on a failed threshold or untested change. |

Where a feature is absent, prove the boundary. For example, inspect the deployed tool inventory and verify that a synthetic request cannot invoke a tool. Use the [evidence rules](verification.md) to record the outcome. Never mark an untested feature as passed.

## Check the Foundry example offline

The [plan check](../../../scripts/check_ai_deployment.py) covers part of AI-GR-001, AI-GR-003, AI-GR-004 and AI-GR-005 for the [isolated example](../../../infra/terraform/examples/microsoft-foundry/README.md). It compares a complete Terraform JSON plan in format 1.2 with an independently reviewed scope. Use the exact plan from the protected review process. Keep both files outside Git.

The synthetic scope below allows the account and project only. Replace the sample names and location with approved values.

```json
{
  "name": "sample-test-001",
  "resource_group_name": "rg-sample-test-001",
  "project_name": "consumer",
  "location": "exampleregion",
  "model": null
}
```

For a separately approved model, replace the null value with an object containing exactly these fields. These sample values convey no approval.

```json
{
  "deployment_name": "limited",
  "name": "example-model",
  "version": "v1",
  "max_capacity": 1,
  "rai_policy_name": "reviewed"
}
```

```sh
python3 scripts/check_ai_deployment.py "$PLAN_JSON" "$REVIEWED_SCOPE_JSON"
```

The checker expects one account, one project and only the approved optional OpenAI Standard deployment. It checks selected isolation settings, identities, account references, location, version, automatic upgrade setting, capacity ceiling and safety policy name. A mismatch, unsupported operation or unresolved decision blocks this check.

The reviewer must still authenticate the scope, confirm the target subscription and check service support. The plan cannot prove runtime authorisation, inference location, safety behaviour, actual costs or access to existing deployments. AI-GR-002 and AI-GR-006 through AI-GR-009 require separate application or operational evidence. No AI workload has a recorded pass from this example.
