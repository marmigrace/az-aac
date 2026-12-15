# Container Registry: private DNS read back as built, 15 December 2026

Issue #109. This was not a run of `run.sh`: that script needs a protected plan scope and digest, which this run did not have. It was a direct `terraform apply` of the example (with the kit's `private-endpoint.tf` for Container Registry), a run of `scripts/check_as_built.py container-registry`, and a teardown. Premium registry, East US. Subscription, tenant and object IDs are not recorded.

## Result

PASS for ACR-STD-002. The check read the approved private endpoint connection, the endpoint's network interface address and the A record set in the private DNS zone. It found the record address matched the endpoint address. The registry, its private endpoint and its DNS zone group were new in this run. The kit adds them through `private-endpoint.tf`.

| Step | Result |
| --- | --- |
| apply | exit 0 |
| `check_as_built.py` | ACR-STD-002 passed, with the DNS read back |
| teardown | resources deleted, group deleted, `az group exists` printed `false` |

Not shown: name resolution from a client inside the network, and the delete lock, drift and policy steps of the full kit. The cost was not read from a bill. It is expected to be well under US$1 for the time the resources existed.
