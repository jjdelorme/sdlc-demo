# Intent-Driven Architecture & Technical Design: OptimaFlow Telemetry Suite

This document defines the high-performance architectural design, design patterns, technology stack, and security architecture of the **OptimaFlow Telemetry Suite**. It is designed with the principles of **Intent-Driven Architecture (IDA)**—where structural paths and optimizations are dictated by the underlying intent and priority of incoming telemetry.

---

## 1. Intent-Driven Architecture (IDA) Overview

Traditional IoT ingest architectures treat all data packets equally, sending them through generic message queues. Under high industrial stress, this leads to queue congestion, stalling critical safety alarms. 

Our **Intent-Driven Architecture** classifies telemetry packets at the edge or ingestion boundary based on their operational intent:
1.  **Safety-Critical Intent (Over-Temperature, Extreme Vibration):** Sent to an ultra-priority fast path with dedicated channel allocations, completely bypassing standard transactional locks.
2.  **Operational Performance Intent (Standard flow rates, status heartbeats):** Dispatched through memory-bounded channels with adaptive backpressure.
3.  **Diagnostic/Audit Intent (GPS coordinates, system versions):** Buffered with low priority and subjected to GDPR masking before pipeline ingestion.

---

## 2. Ingestion & Analytics Pipeline Architecture

The telemetry pipeline consists of a high-throughput **ASP.NET Core 10 Web API** decoupled from a multi-threaded **Worker Background Service** using an in-memory, thread-safe .NET Bounded Channel.

```mermaid
flowchart TD
    Gateway["IoT Device Gateway"] -->| "JSON HTTP POST" | Api["OptimaFlow Web API (ASP.NET Core 10)"]
    Api -->| "Rate Limit Shield" | RateLimit["Rate Limiting Middleware (System.Threading.RateLimiting)"]
    RateLimit -->| "Enqueue (Non-Blocking)" | Channel["Bounded In-Memory Channel (System.Threading.Channels)"]
    Channel -->| "Async Pull" | Worker["Telemetry Processing Worker (Background Service)"]
    Worker -->| "Check Threshold" | Anomaly["Anomaly Detection Engine"]
    Anomaly -->| "If Out-of-Bounds" | Alert["Alerting Dispatcher (High Priority)"]
    Anomaly -->| "Normal State" | Db["High-Throughput Storage (TimeSeries DB)"]
```

---

## 3. Operational Analytics and SRE Healing Architecture

Under peak loads or database lag, the system dynamically scales and self-heals. The **SRE Self-Healing Loop** performs parallel hypothesis testing to resolve channel congestion.

```mermaid
flowchart TD
    SreAgent["SRE Monitoring Agent"] -->| "Polls Queue Depth and CPU" | QueueMonitor["Queue Depth Monitor"]
    QueueMonitor -->| "If Depth > 90%" | AlertTrigger["Remediation Trigger"]
    
    subgraph "Parallel Hypothesis Engine"
        HypothesisA["Hypothesis A: System under DDoS Attack"]
        HypothesisB["Hypothesis B: DB Lock Escalation Backlog"]
        HypothesisC["Hypothesis C: High Allocation Garbage Collection Pause"]
    end
    
    AlertTrigger --> HypothesisA
    AlertTrigger --> HypothesisB
    AlertTrigger --> HypothesisC
    
    HypothesisB -->| "Detects DB lock duration > 500ms" | ConfirmB["Hypothesis B Confirmed"]
    ConfirmB -->| "Execute Actions" | SelfHeal["Self-Healing Actions"]
    
    SelfHeal -->| "1. Expand Bounded Channel Capacity" | ChannelAction["Channel Buffering Expansion"]
    SelfHeal -->| "2. Trigger Adaptive Rate Limiting" | RateLimitAction["Throttling Non-Critical Gateways (HTTP 429)"]
    SelfHeal -->| "3. Package Support Diagnostics" | DiagnosticsAction["ZIP Diagnostic Bundle Generation"]
```

---

## 4. Automated Technical Pattern Proposals

To achieve sub-5ms API response latency and process 100,000 requests/second on a single server node, we propose the following high-performance technical patterns:

### A. Lock-Free Buffering via .NET 10 Channels (Multi-Channel Ingestion)
*   **Pattern:** `System.Threading.Channels.CreateBounded<T>` with `BoundedChannelOptions`.
*   **Rationale:** Standard `ConcurrentQueue` suffers from CPU cache-line bouncing and lock-contention under extreme concurrency. .NET 10 Channels provide built-in lock-free, async producer-consumer patterns. By segregating flows based on operational intent, safety-critical data is protected from standard ingestion bottlenecks.
*   **Implementation Configuration:**
    ```csharp
    // Safety-Critical Queue: Always wait. Never drop critical alerts!
    var safetyOptions = new BoundedChannelOptions(1000)
    {
        SingleWriter = false,
        SingleReader = true,
        FullMode = BoundedChannelFullMode.Wait
    };
    _safetyChannel = Channel.CreateBounded<TelemetryPayload>(safetyOptions);

    // Operational Queue: Drop oldest to avoid OOM under severe backpressure.
    var operationalOptions = new BoundedChannelOptions(1000) // Scaled up to 5000 dynamically by SRE
    {
        SingleWriter = false,
        SingleReader = true,
        FullMode = BoundedChannelFullMode.DropOldest
    };
    _operationalChannel = Channel.CreateBounded<TelemetryPayload>(operationalOptions);

    // Diagnostic Queue: Drop new write if overwhelmed.
    var diagnosticOptions = new BoundedChannelOptions(1000)
    {
        SingleWriter = false,
        SingleReader = true,
        FullMode = BoundedChannelFullMode.DropWrite
    };
    _diagnosticChannel = Channel.CreateBounded<TelemetryPayload>(diagnosticOptions);
    ```

### B. Allocation-Free String & Payload Parsing
*   **Pattern:** Utilizing C# `ReadOnlySpan<char>` and JSON source generators.
*   **Rationale:** Deserializing millions of JSON strings triggers high heap allocation, causing frequent Garbage Collection (GC) pauses that degrade SRE performance. By utilizing `System.Text.Json` Source Generators, the JSON model parsing is compiled at build-time with zero runtime reflection.
*   **Source Generator Proposal:**
    ```csharp
    [JsonSerializable(typeof(TelemetryPayload))]
    internal partial class TelemetryJsonContext : JsonSerializerContext { }
    ```

### C. Attribute-Based Redaction (Compliance-as-Code)
*   **Pattern:** Custom C# reflection/attributes or source generators to scrub telemetry records of geographic data before writing logs.
*   **Rationale:** To prevent leaking location coordinates of critical municipal assets, logs must strip telemetry location values. By decorating coordinates with `[ComplianceRedacted]` and applying custom string serializers, compliance audits are passed programmatically.

---

## 5. Dependency Mapping & Ecosystem Architecture

The modernization plan replaces antiquated, bulky frameworks with lightweight, modern .NET 10 assemblies.

```
OptimaFlow.Telemetry.Suite (Micro-Architecture)
│
├── OptimaFlow.Telemetry.Api (Web API Service)
│   ├── .NET Core 10 Web Framework (Microsoft.AspNetCore.App)
│   ├── Microsoft.Extensions.Hosting (Dependency Injection & SRE Workers)
│   └── System.Threading.RateLimiting (Enterprise rate limiting middleware)
│
├── OptimaFlow.Telemetry.Worker (Processing Engine)
│   ├── System.Threading.Channels (High-throughput bounded channel queuing)
│   └── System.Text.Json (Source-generated high performance parser)
│
└── OptimaFlow.Telemetry.Tests (Self-Healing Verification)
    ├── xunit (Unit testing harness)
    ├── Moq (Mock database and network services)
    └── FluentAssertions (Readable fluid assertions)
```

### Security & Licensing Audit
*   **Licensing:** All libraries are MIT or Apache 2.0. No copyleft GPL dependencies are allowed in the workspace.
*   **Security Scanning:** AI-generated assemblies are automatically audited for CVEs using `dotnet list package --vulnerable` inside deployment pipelines.
