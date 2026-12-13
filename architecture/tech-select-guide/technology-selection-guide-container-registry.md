---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Container Registry

## 1. Business Context

### 1.1 Drivers & Objectives

Choose a registry based on deployment targets, identity, network access, image promotion, and operational needs.

Compare registry integrations with the build and deployment platforms.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| Azure Container Registry and GitHub Container Registry | Other registries, such as Docker Hub, which need an architecture review |
| Images for new builds, migrations and vendor products | Images on developer machines, which pull public upstream images only |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([Container Registry](../reference-architectures/containers/azure-container-registry-platform.md), [GitHub Container Registry](../reference-architectures/containers/github-container-registry-platform.md)) and patterns. The local-build path (no registry) has no platform Reference Architecture. |

## 2. Selection Guidance

### 2.1 Selection Principles

Compare registry options against the deployment environments, identity model,
network requirements, image provenance, promotion process, and expected pull
load. Select the registry that meets the workload's needs without adding
unnecessary operational complexity.

### 2.2 Decision Tree

Apply to each image use. Stop at the first yes. The result is a starting
candidate; confirm it with the [selection validation](#41-selection-validation)
checks.

1. Is a developer only building and running images locally? **No registry**.
   Anything kept goes through CI.
2. Is the image deployed to an Azure workload, including an unchanged vendor
   image? **Azure Container Registry**.
3. Is the image used only in development, build and tooling, where a
   GitHub-native home is wanted? **GitHub Container Registry**.
4. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the default can't provide | Use instead |
| --- | --- |
| A GitHub-native home for images used only in development, build and tooling | GitHub Container Registry |
| A developer building and running images locally | No registry. Local builds pull public upstream images, and anything kept goes through CI |
| None of the above fits | Architecture review |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | General fit | Documentation |
| --- | --- | --- | --- |
| Azure Container Registry | PaaS | Managed registry for container images used by Azure workloads. Validate access, image promotion, retention, and pull capacity. | [Microsoft Learn](https://learn.microsoft.com/azure/container-registry/container-registry-intro) |
| GitHub Container Registry | SaaS | Registry option for container images managed alongside GitHub development workflows. | [GitHub documentation](https://docs.github.com/packages/working-with-a-github-packages-registry/working-with-the-container-registry) |

This guide does not compare cost or billing drivers. Assess them for each
candidate before selecting.

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| The registry supports the workload's deployment targets and identity model | Registry and workload configuration |
| Image provenance and promotion requirements are met | Build and promotion records |
| Expected concurrent image pulls fit the selected service tier | Capacity estimate checked against provider limits |

### 4.2 Use Cases

These are illustrations.

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A container image deployed to an Azure workload | Azure Container Registry | Azure-hosted registry option; validate access and pull capacity |
| A vendor image used unchanged in an Azure workload | Azure Container Registry | Apply the same provenance, access, and promotion checks |
| A build tool image used only in GitHub Actions | GitHub Container Registry | It never runs in Azure |
| A developer building locally | No registry | Local builds pull public upstream images, and anything kept goes through CI |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Introduction to container registries in Azure](https://learn.microsoft.com/azure/container-registry/container-registry-intro) | Azure Container Registry features and limits |
| [Working with the Container registry](https://docs.github.com/packages/working-with-a-github-packages-registry/working-with-the-container-registry) | GitHub Container Registry capabilities |
