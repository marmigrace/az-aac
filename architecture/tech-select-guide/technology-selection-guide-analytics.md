---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Analytics

## 1. Business Context

### 1.1 Drivers & Objectives

Choose services by analysis pattern, data volume, latency, query needs, and operational requirements.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| Azure Databricks and Azure Data Explorer | Operational databases, which the Databases guide covers |
| New builds and migrations | Platform monitoring in Log Analytics workspaces |
|  | Detailed design for a chosen technology is covered by its Reference Architecture ([Databricks](../reference-architectures/data/azure-databricks-platform.md), [Data Explorer](../reference-architectures/data/azure-data-explorer-platform.md)) and Cloud Patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Choose a service by analysis pattern, data volume, latency, query needs, and
operational requirements.

### 2.2 Decision Tree

Apply the decision tree separately to each analytics need, including distinct preparation, batch-serving or streaming/low-latency query needs. The result is a starting candidate, confirmed by the selection validation checks.

### 2.3 Alternatives and Exceptions

| What the defaults can't provide | Use instead |
| --- | --- |
| None of the above fits, such as one SaaS platform for all analytics | A architecture review. Candidates include Microsoft Fabric |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Databricks | PaaS | Apache Spark-based analytics platform for large-scale data processing and machine learning | [Microsoft Learn](https://learn.microsoft.com/azure/databricks/introduction/) |
| Azure Data Explorer | PaaS | Analytics over large volumes of streaming and log data, queried with KQL | [Microsoft Learn](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview) |

### 3.2 Data and Query

| Technology | Data | Query language | Network isolation | Suits |
| --- | --- | --- | --- | --- |
| Data Explorer | Time-stamped events and telemetry | Kusto Query Language (KQL) | Private endpoints. Virtual network injection is retired | Near real-time analysis of high-volume event data |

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
| A data set built from several source systems for reporting | Azure Databricks | Data engineering in a lakehouse; apply the selection guide separately to any distinct low-latency or streaming-serving need |
| Analysis of high-volume business events streamed from Event Hubs | Azure Data Explorer | Time-series analytics on event data |

## 5. References

| Reference | What it supports |
| --- | --- |
| [What is Azure Databricks?](https://learn.microsoft.com/azure/databricks/introduction/) | Databricks features |
| [What is Azure Data Explorer?](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview) | Data Explorer features |
