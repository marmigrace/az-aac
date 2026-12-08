---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - App Communication

## 1. Business Context

### 1.1 Drivers & Objectives

Match communication services to the channel, interaction pattern, and delivery requirements.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| Azure SignalR Service | Staff email and Microsoft Teams, which are Microsoft 365 services |
| New builds and migrations | Azure Communication Services, which [retires as a standalone offering](https://learn.microsoft.com/en-us/azure/communication-services/acs-retirement-and-breaking-changes-guide) on 30 September 2028. Some capabilities remain only with Teams-aligned services. This guide's rule is no new workloads; it is not a product block. A Microsoft recommendation against onboarding new solutions was found only for ACS Email, so applying it to all of ACS is this guide's choice |
| | Detailed design for a chosen technology is covered by its [Reference Architecture](../reference-architectures/integration/azure-application-communication-platform.md) and Cloud Patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

The service is chosen by the channel the application needs.

### 2.2 Decision Tree

Apply to each channel the application needs. Stop at the first yes. The result
is a starting candidate; confirm it with the
[selection validation](#41-selection-validation) checks.

1. Is voice, video or chat needed in the application? Architecture review. No
   candidate is listed for voice or video.
2. Are mobile push notifications needed? Architecture review (candidate: Azure
   Notification Hubs).
3. Is publish and subscribe over WebSockets needed without the SignalR library?
   Architecture review (candidate: Azure Web PubSub).
4. Must the server push real-time updates to connected web or app clients?
   **Azure SignalR Service**.
5. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the default can't provide | Use instead |
| --- | --- |
| Voice, video or chat in an application, mobile push notifications, or publish and subscribe over WebSockets without the SignalR library | An architecture review. Candidates include Azure Notification Hubs and Azure Web PubSub |

No candidate is listed for voice or video. Notification Hubs [does not officially support VoIP push notifications](https://learn.microsoft.com/en-us/azure/notification-hubs/notification-hubs-push-notification-overview).

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure SignalR Service | PaaS | Pushes real-time updates from the server to connected web and app clients | [Microsoft Learn](https://learn.microsoft.com/azure/azure-signalr/signalr-overview) |
| Azure Communication Services, including Email | PaaS | Existing workloads only | [Microsoft Learn](https://learn.microsoft.com/azure/communication-services/overview) |

### 3.2 Channels and Direction

| Technology | Channel | Direction | Suits |
| --- | --- | --- | --- |
| SignalR Service | WebSockets, with fallbacks, to connected clients | Server to client. Client-to-server messaging depends on service mode. In Serverless mode it requires an upstream endpoint, which Microsoft currently documents as public preview. Verify the selected mode and release status before relying on this path. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode> and <https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-resource-faq> | Dashboards, notifications and live status in an app |

This guide does not compare cost or billing drivers. Assess them for each
candidate before selecting.

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| Every feature the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

These are illustrations.

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A staff dashboard shows live queue numbers | Azure SignalR Service | Live updates to web users |

## 5. References

| Reference | What it supports |
| --- | --- |
| [What is Azure SignalR Service?](https://learn.microsoft.com/azure/azure-signalr/signalr-overview) | SignalR Service features |
| [Azure Communication Services retirement guide](https://learn.microsoft.com/en-us/azure/communication-services/acs-retirement-and-breaking-changes-guide) | Retirement date and the ACS Email migration advice |
