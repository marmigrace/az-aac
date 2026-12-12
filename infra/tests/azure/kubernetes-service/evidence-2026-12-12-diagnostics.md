# Kubernetes Service diagnostics proof, 12 December 2026

Issue #118. One full run of `infra/tests/azure/run.sh kubernetes-service` against a
personal test subscription (not recorded here), in East US, with the shared
Log Analytics workspace as the sink. The subscription and tenant are not recorded.

## Result

`PASS`. Every step passed, including the new step 5b.

| Step | Result |
| --- | --- |
| 1 prerequisites | PASS, including the shared workspace being readable |
| 2 plan | PASS, 8 resources added |
| 3 policy checks | PASS, Checkov passed 6 checks and failed 0, OPA denied nothing |
| 4 apply | PASS, 8 resources |
| 5 as-built | PASS |
| 5b diagnostics | PASS, 908 `AKSAuditAdmin` rows for this cluster |
| 6 local administrator refused | PASS |
| 7 drift | PASS |
| 8 teardown | PASS, `az group exists` printed `false` and the node resource group was gone |

## Ingestion delay

Azure's own delay, from the generation time of the first row to the time Azure
ingested it, was 68 seconds. Step 5b polls every 30 seconds. Its first poll already
found rows, so the "seconds after the setting was applied" figure is 0 and says
only that rows were there when the step first looked. Use 68 seconds as the delay.

## Why the kit makes no event

The cluster is private and local accounts are off, so nothing from the test machine
reaches the API server. The cluster's own controllers write to the API server all the
time, so the table fills without a client. No data-plane action is needed and
nothing in the kit was weakened.

## What was checked

Read on 12 December 2026.

| Claim | Source |
| --- | --- |
| `kube-audit-admin` is a category of `Microsoft.ContainerService/managedClusters`, and it leaves out `get` and `list` requests | [Monitor AKS data reference](https://learn.microsoft.com/azure/aks/monitor-aks-reference) |
| With resource-specific tables the rows go to `AKSAuditAdmin`, otherwise to `AzureDiagnostics` | [Supported logs for Microsoft.ContainerService/managedClusters](https://learn.microsoft.com/azure/azure-monitor/reference/supported-logs/microsoft-containerservice-managedclusters-logs) |

## What this does not prove

The setting sends the admin audit log only. It does not prove `kube-audit` (which
includes reads), the other categories, or the cluster's metrics.

## Attempts and cost

Attempt 1 was started while another kit's teardown was still running, which broke the
one-run-at-a-time rule. It was stopped within about a minute, before anything was
built, and its teardown ran. It is counted as an attempt. Attempt 2 is the run above.
The cluster lived for about 40 minutes at roughly US$0.6 an hour, so the cost was
about US$0.50, an estimate and not read from a bill.
