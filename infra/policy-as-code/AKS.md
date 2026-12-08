# AKS guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/containers/kubernetes-service/README.md)
uses the Azure Verified Module
`Azure/avm-res-containerservice-managedcluster/azurerm` 0.9.0. The controls
match `azapi_resource` and `azapi_update_resource` of type
`Microsoft.ContainerService/managedClusters` and
`managedClusters/agentPools`.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_AKS_001`) | The cluster is private and node public IPs are disabled. | Public FQDN, private DNS, outbound path, subnet NSGs, network policies, ingress, Kubernetes services of type LoadBalancer and reachability. |
| GR-002 | Nothing. No check is supplied. | All encryption and TLS requirements. |
| GR-003 (`CKV_AAC_AKS_003`) | Four required tags on the cluster and each node pool. | Approved values, node resource group resources, load balancers and disks created by Kubernetes, and cost allocation. |

## Node pool tags

Microsoft states that tags set on a cluster
[do not apply to node pools](https://learn.microsoft.com/azure/aks/use-tags),
so the module sets `var.tags` on both node pools.

## Updates to AKS resources

The Checkov checks fail any `azapi_update_resource` on a cluster or node pool
that does not state the checked values, even if the update leaves them alone.
Checkov drops values that are unknown at plan time, so it cannot tell the two
apart. The OPA policies read `after_unknown` and judge only what an update sets
or cannot know.

## Why GR-002 has no check

The module configures no TLS or disk encryption setting for the cluster, so
there is no module setting to test. Encryption at host is a real control with
a Microsoft built-in
[policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Kubernetes/AKS_EncryptionAtHost_Deny.json),
but the module does not enable it and support depends on the VM size, which
the adopting organisation chooses. Decide that before adding a GR-002 check.
Ingress and service-to-service TLS are configured inside the cluster and are
outside these plan checks.

## Differences between the controls

- A full resource must set each checked value. An update resource is checked
  only for the values it sets. Checkov reports `UNKNOWN`, not a pass, for an
  update that sets none of them.
- Checkov cannot see which plan values are unknown. It can miss unknown inline
  node pools, or an unknown value in an update resource. OPA fails these. Run
  OPA on the plan; a Checkov run alone does not decide them.
- A resource whose type is unknown fails both, because it could be a cluster.
- Not matched: `azurerm_kubernetes_cluster`,
  `azurerm_kubernetes_cluster_node_pool`, `azapi_resource_action` and other
  templates or tools.
- OPA reads Terraform show plan JSON. An empty or malformed plan produces no
  denials, so confirm that the expected cluster and pools are in the plan.

## Azure Policy

`GR-001-aks-private-cluster.json` uses the alias in the Microsoft built-in
[private cluster policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/Kubernetes/AKS_PrivateCluster_Deny.json).
It does not check node public IPs. `GR-003-aks-tags.json` uses tag fields on
the cluster only. No Microsoft source was found for the node public IP or node
pool tag aliases, so neither is used. Neither definition has been evaluated in
Azure, and neither rejects whitespace-only tag values.

## Test fixtures and local checks

The three `plan-avm-*.json` fixtures are trimmed from real offline
`terraform show -json` plans (Terraform 1.17.3) of this module with placeholder
values. Nothing was deployed.

| Fixture | Module used |
| --- | --- |
| `plan-avm-module-asis.json` | Unchanged. Fails GR-003 on the user pool. |
| `plan-avm-pass.json` | Temporary copy with tags added to the user pool. |
| `plan-avm-fail.json` | Temporary copy with a public cluster, node public IPs and incomplete tags. |

```sh
opa test infra/policy-as-code/opa/aks -v
python -m pytest -q infra/policy-as-code/checkov/aks
checkov -f <plan.json> --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/aks/checks --check CKV_AAC_AKS_001,CKV_AAC_AKS_003 --skip-download
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/aks --fail-defined 'data.aks.guardrails.deny[_]'
```

The pytest plan tests for OPA are skipped unless `opa` is on `PATH` or `OPA`
names it. Protect plan files and plan JSON as sensitive.
