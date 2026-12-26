# Key Vault: certificate rotation rehearsed in Azure, 25 December 2026

Issue #41, KV-REQ-009. This was a run of [rotation.py](rotation.py), signed in as the subscription owner, from commit
`aad75bf`. It was not a run of `run.sh`. East US, 19:30:54 to 19:33:25 UTC, exit code 0. Subscription, tenant and
object IDs are not recorded.

| Step | Result | What it showed |
| --- | --- | --- |
| 1 build | PASS | One group, one vault, and two data roles on that vault only |
| 2 first-version | PASS | The consumer serves the first version, which has an owner and a rotation interval |
| 3 rotate | PASS | The vault returns a new version, and the consumer still works on the old one |
| 4 reload | PASS | The consumer serves the new version to a client that trusts both |
| 5 retire | PASS | The vault refuses the old version. The consumer works for a client that trusts only the new one |
| 6 clean-up | PASS | The group is gone. The vault stays soft-deleted for 7 days |

## Not shown

- How an Azure service or a real workload picks up a new version. The consumer was a small local server.
- Automatic renewal, a certificate authority, or rotating a secret or a key.
- The cost. The bill was not available on the day. The estimate is 3 US dollars if Azure bills one renewal, or 6 if it bills both versions.
