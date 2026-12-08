# Terraform service modules

This directory contains reusable Azure service modules. Place each
module at `modules/<domain>/<service>/`, using the domains in the
[Azure domain register](../../../architecture/capabilities/azure-domain-register.yaml).

Modules must use the `azurerm` provider and must not call sibling modules.
Document inputs, defaults, prerequisites, outputs, validation, and applicable
guardrails alongside each module. Keep examples public-safe and never commit
secrets or state files.

The [container registry module](containers/container-registry/README.md) is
the first service module. Its [single-service example](../examples/container-registry/README.md)
is a separate runnable root; the module alone is not a deployable root.
Private endpoint, DNS, networking and identity dependencies are managed
externally. The module and its ACR-scoped checks cover only parts of GR-001,
GR-002 and GR-003; see the [policy notes](../../policy-as-code/ACR.md) for
limitations and operational responsibilities. Other service modules remain
unimplemented.
