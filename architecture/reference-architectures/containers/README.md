# Containers reference architectures

The platform reference design and the older workload-oriented design are
separate; neither is verified end-to-end. ACR and networking work is partial
and not yet verified end to end.

| Document | Maturity | Scope |
| --- | --- | --- |
| [Azure Container Registry platform](azure-container-registry-platform.md) | Guidance | Reusable registry capability, interfaces and operating boundaries |
| [Private registry and controlled image release](private-acr-image-release.md) | Guidance; not verified end-to-end | One implemented registry component and externally provided build, connectivity, release and runtime capabilities |
| [Azure Kubernetes Service platform](azure-kubernetes-service-platform.md) | Guidance | Reusable Kubernetes platform service, including an unverified Automatic variant |
| [Azure Container Apps platform](azure-container-apps-platform.md) | Guidance | Reusable managed serverless container service and operating boundaries |
| [Azure Container Instances platform](azure-container-instances-platform.md) | Guidance | Reusable container execution capability and operating boundaries |
| [GitHub Container Registry platform](github-container-registry-platform.md) | Guidance | Non-Azure registry capability; provider and operating boundaries require verification |
