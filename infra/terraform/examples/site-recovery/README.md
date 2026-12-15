# Zone-to-zone Site Recovery example

Applying this root enables replication for an existing VM. Removing protection ends that service.
A later failover commit discards earlier recovery point choices. Review the [module's lifecycle limits](../../modules/management/site-recovery/README.md) first.

This root calls only the Site Recovery module. Other platform resources must already exist.
The adopter supplies every variable in `variables.tf`, including an approved region and complete dependency inventory.
There are no default subscription, region, zone, retention or approval values.

## Prepare and check

1. Read the [recovery pattern](../../../../architecture/patterns/management/management-siterecovery-standard.md) and resolve each prerequisite.
2. Configure the Azure state backend with an isolated state key and identity-based access. Do not commit backend identifiers, credentials or state.
3. Run `terraform init -backend=false`, `terraform validate` and `terraform test` for the offline fixture. The synthetic reviews in tests are not approvals.
4. Create private environment inputs outside version control. Run a separately authorised plan and inspect disk, zone, resource group and network placement.
5. Resolve support, cache/network exceptions, encryption, backup and authority reviews before supplying their references. A filled string does not prove that review.
6. Obtain separate deployment authority before initialising the real backend or applying the saved plan.

Authentication uses the adopting environment's federated or managed identity. The root disables automatic resource-provider registration.
It creates no source VM, cache, vault, network, role assignment or failover job.
Use the [runbook](../../../../architecture/runbooks/site-recovery-operations.md) for independently authorised recovery exercises.
Azure deployment and every recovery phase remain untested.
