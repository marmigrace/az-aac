# PostgreSQL: delete lock tested in Azure, 25 December 2026

Issue #41, PG-STD-007. A script ran these steps with Azure CLI 2.86.0, signed in as the subscription owner. It was not a
run of `run.sh`, and Terraform did not build the server. Australia East, 22:39:16 to 22:46:53 UTC. The repository was at commit
`37c2820`. Subscription, tenant and object IDs are not recorded.

The server was a throwaway `Standard_B1ms` with public access off and Microsoft Entra sign-in only. It existed for
about 7 minutes.

| Step | Result | What happened |
| --- | --- | --- |
| Lock the server | PASS | One `CanNotDelete` lock was put on the server itself |
| Read the lock | PASS | `az lock list`, the check PG-STD-007 names, showed exactly one lock at that level |
| Delete the locked server | PASS | Azure refused with `ScopeLocked` |
| Read the server again | PASS | It still existed and was `Ready` |
| Remove the lock, then delete | PASS | The same delete worked on the first try |
| Clean up | PASS | The group was gone. No lock or flexible server was left in the subscription |

## Not shown

- The lock made by the repository's Terraform module. Offline tests check only that the `lock` input is validated
  and passed on, not that a lock is planned.
- A complete run of the PostgreSQL test kit. See the [known faults](README.md#known-faults).
- Whether a lock on the private DNS zone interferes with private endpoint records.
- The cost. The bill was not available on the day.
