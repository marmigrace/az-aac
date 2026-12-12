# AI policy on an existing API module

Attach a scoped policy to one isolated API on an existing internal Azure API Management service.

**Removing this child may leave a callable operation under inherited rules. Block the route independently before installation, replacement or removal. Never import an existing policy into this lab.**

## Overview

Use the single AzureRM API policy resource. A base gateway module would duplicate the service and its lifecycle. The policy cannot create or change the parent API, identity or network.

## Prerequisites

Use Terraform 1.11 or later within 1.x and the example lock for AzureRM 4.81.0. Check the [pattern](../../../../../architecture/patterns/ai/gateway-standard.md) before choosing this configuration.

- Supply `api_management_id` and `api_name` for an internal classic Premium service or Developer lab. Confirm one isolated HTTPS POST operation, no existing local policy and no other users.
- Bind the AzureRM provider to the subscription in the parent service ID. The module reads the provider configuration and rejects a mismatch before managing the policy. Protect the provider identifiers in state.
- Verify Microsoft.ApiManagement registration, permission to manage the child policy only and the base service's inherited locks. Reject conflicting inherited backend identifiers or operation overrides.
- Set `tenant_id`, `client_id` and `audience` to GUIDs. Require the application role `AI.Invoke` and the app-only token claim `idtyp=app`.
- Set `backend_host` to an owner-verified Azure OpenAI host, `deployment_name` to the approved deployment and `api_version` to a supported stable date. A suffix check cannot verify ownership.
- Supply positive whole `calls_per_minute` and `calls_per_day`. The daily quota must cover the minute limit. Set separate token budgets.
- Check system identity access, private DNS, approved TLS, operation inheritance and Application Insights custom dimensions. Block tracing and payload capture at every scope.

## Usage

Start from the [isolated example](../../../examples/ai-gateway/README.md). The [input definitions](variables.tf) are the contract.

Compare `api_name`, `policy_id` and `policy_sha256` with the reviewed target. XML normalisation can change the digest. Inspect the effective policy and check the actual backend.

Price gateway capacity, model tokens, logs and metrics. Stop on conflicting policies, unrestricted provider access or missing ownership. Never treat request counters as a spending cap.

## Testing

Run locally with the provider available and no cloud credentials.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
terraform test
python3 tests/check_policy.py
```

Test caller validation, backend routing, deletion of key and trace headers, counter windows and telemetry. The API owner must restrict payload features, logging and routing outside this child policy.
Check the [mock cases](tests/baseline.tftest.hcl) and [operating steps](../../../../../architecture/runbooks/ai-gateway.md) before changing defaults.

## Security

Use restricted, encrypted state. Review provider changes for replacements, network defaults, permissions and deletion behaviour before refreshing the lock.
Repeat the negative cases and inspect a saved plan before any authorised deployment.

Provider resources checked on 13 December 2026 include [api_management_api_policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management_api_policy).
