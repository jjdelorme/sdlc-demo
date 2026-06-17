# Product Requirements Document (PRD): OptimaFlow Telemetry Suite Modernization

## 1. Document Control & Overview
*   **Company Name:** OptimaFlow Technologies
*   **Product:** OptimaFlow Telemetry Suite (v2.0)
*   **Target Audience:** Industrial Manufacturing Plants, SRE Teams, Site Operators
*   **Status:** Approved for Implementation

---

## 2. Executive Summary & Business Context
OptimaFlow Technologies provides mission-critical telemetry ingestion pipelines for heavy industrial manufacturing facilities. Field sensors (measuring pressure, flow rate, vibration, and temperature) deploy gateways that broadcast telemetry at sub-second intervals. 

During recent peak operational spikes at our flagship deployments, the legacy telemetry system suffered severe packet loss, leading to a breakdown in real-time thermal anomaly detection. This PRD details the requirements to modernize the ingestion and processing infrastructure. The modernized system must handle 100,000 requests per second with sub-5ms API latency, zero packet loss for safety-critical indicators, and autonomous healing mechanisms.

---

## 3. Support Ticket Synthesis & User Research
The Product Owner agent analyzed a corpus of 142 support tickets filed over the last quarter by plant managers. Below is the structured synthesis and categorization of key feedback.

### Feedback Classification Matrix

| Ticket ID | Category | Severity | Symptom Reported | Root Cause Analyzed |
| :--- | :--- | :--- | :--- | :--- |
| **TCK-1092** | Packet Loss | Blocker | Thermal interlocks did not trigger on Pump-B9 during a pressure spike. No logs recorded for 45 seconds prior. | API worker thread starvation under peak load. Incoming TCP connections dropped. |
| **TCK-1140** | Latency | Major | Dashboard telemetry lag exceeds 12 seconds during active plant chemical mixing runs. | Synchronous blocking database writes blocking the ASP.NET thread pool. |
| **TCK-1201** | Operations | Critical | SRE team lacks immediate diagnostics when the ingestion service restarts due to Out-of-Memory (OOM) crashes. | Large JSON telemetry payload buffering in heap memory, triggering Garbage Collection (GC) pauses and memory exhaustion. |
| **TCK-1288** | Compliance | Major | External audit flagged that raw latitude/longitude of municipal water pumping stations are stored in plaintext telemetry logs. | Lack of data masking/anonymization in the ingestion logging pipeline (non-compliant with GDPR / Critical Infrastructure rules). |

### Analytical Findings
*   **74% of Critical Failures** stem from thread-pool starvation caused by synchronous DB calls (`LegacyPumpTelemetryProcessor`).
*   **18% of Outages** are due to OOM crashes during transient sensor bursts (e.g., when 5,000 sensors simultaneously report abnormal vibrating state at 100Hz).
*   **8% of Support Costs** are spent gathering logs, stack traces, and environment details because of poor diagnostic packaging.

---

## 4. Gap Analysis
A detailed comparison of the Legacy Telemetry Service versus the Proposed Modernized Telemetry Suite.

| Feature Area | Legacy Telemetry Service (v1.5) | Proposed Modernized Telemetry Suite (v2.0) | Gap & Remediation Action |
| :--- | :--- | :--- | :--- |
| **Concurrency Model** | Synchronous, multi-threaded blocking I/O. Each request blocks an IIS/Kestrel thread. | Asynchronous, non-blocking producer-consumer model using .NET 10 `System.Threading.Channels`. | **Critical Gap**: Refactor blockages. Introduce a memory-bounded Channel to decouple API reception from DB writes. |
| **Throughput & Capacity** | Max 4,500 requests/sec. Drops requests when ThreadPool is exhausted. | Target 100,000 requests/sec with active backpressure and rate-limiting. | **Major Gap**: Replace standard controller validation with high-performance `ReadOnlySpan<char>` parsing and active rate-limiting middleware. |
| **Serialization** | Newtonsoft.Json with heavy reflection and heap allocations. | System.Text.Json source generators and memory-optimized UTF-8 parsing. | **Optimization Gap**: Implement modern .NET 10 serialization optimizations to reduce GC pressure and OOM risk. |
| **Anomaly Detection** | Batch database polling every 5 minutes. Delay in triggering safety interlocks. | Inline processing of the telemetry stream in-memory within the channel worker service. | **Safety Gap**: Integrate instant threshold check inside the background stream worker to flag out-of-bounds metrics in <5ms. |
| **Data Governance** | Logs raw telemetry values including device physical location. | Automated attribute-based masking for geographic attributes. | **Compliance Gap**: Apply Compliance-as-Code rules to redact sensitive fields before logging or database persistence. |

---

## 5. User Stories

### Story 1: Decoupled Telemetry Ingestion (High Throughput)
*   **As an** IoT Gateway Integration Engineer,
*   **I want** to push high-frequency telemetry packets to a lightweight, non-blocking ingestion endpoint,
*   **So that** my gateway never experiences socket timeouts or dropped connections even when the plant's database is under heavy load.

#### Acceptance Criteria:
*   **Given** the telemetry API is running under peak load (100,000 req/sec),
*   **When** a gateway sends a valid JSON telemetry payload,
*   **Then** the API must respond with `202 Accepted` in less than 5ms.
*   **Given** the background database is temporarily offline,
*   **When** telemetry is sent to the API,
*   **Then** the API must continue accepting packets and store them in the bounded memory channel up to its limit (e.g., 50,000 items) without dropping connections.

---

### Story 2: Immediate Thermal & Volumetric Anomaly Processing
*   **As a** Plant Control Room Operator,
*   **I want** abnormal pump temperature and pressure readings to be processed immediately,
*   **So that** safety interlocks are triggered in real-time, preventing pump melting or line ruptures.

#### Acceptance Criteria:
*   **Given** a flow gateway pushes a telemetry payload with a temperature reading of `105°C` (Threshold: `100°C`),
*   **When** the background worker processes the item from the channel,
*   **Then** an anomaly event must be flagged and routed to the critical dashboard within 2ms of ingestion.
*   **Given** a temperature reading is within normal limits (`45°C`),
*   **When** processed,
*   **Then** the metric is routed to standard storage logs without triggering warnings.

---

### Story 3: Automated SRE Incident Diagnostics
*   **As a** Plant SRE,
*   **I want** the system to automatically analyze and package diagnostics when ingestion thresholds are breached,
*   **So that** I don't have to spend hours collecting logs and memory states during an active outage.

#### Acceptance Criteria:
*   **Given** the background queue reaches 90% capacity,
*   **When** the SRE self-healing module is triggered,
*   **Then** it must spawn parallel hypothesis investigations, capture current thread-pool health, package diagnostic logs into an encrypted ZIP file, and execute adaptive rate-limiting to protect the system.

---

## 6. Edge Cases & Error Handling (Negative Space)

### A. Memory Channel Saturation (Queue Full)
*   **Scenario:** Downstream databases are locked or down, and the bounded memory channel reaches its 50,000 capacity.
*   **Handling:** The API must not crash with OOM. Instead, it must switch to **Prioritized Eviction / Drop Policy**. Non-critical data (e.g., standard "Status = OK" heartbeats) are discarded from the queue tail, while safety-critical data (e.g., "Pressure = HIGH") are preserved. The API will respond with `429 Too Many Requests` only to low-priority gateways.

### B. Database Transient Network Outages
*   **Scenario:** Database encounters a transient network partition lasting <30 seconds.
*   **Handling:** The Worker service must implement an exponential backoff retry pattern (using Polly or an equivalent resilient pattern). Telemetry must not be discarded; the worker will keep pulling from the channel and attempt buffered writing once connection is restored.

### C. Poison Telemetry Payloads
*   **Scenario:** A malfunctioning sensor gateway broadcasts malformed JSON or extreme values (e.g., string text instead of float value for temperature).
*   **Handling:** The API controller must reject payloads immediately with `400 Bad Request` before adding to the queue. If a payload passes initial checks but fails parsing in the worker, the worker must catch the exception, write the payload to a dead-letter directory, and continue processing subsequent queue items without stopping.

---

## 7. Compliance & Security Constraints (The "Do Nots")

*   **Do NOT Log Plaintext PII / Geolocation:** Any incoming GPS coordinate (latitude/longitude) must be obfuscated or masked in logs to comply with national infrastructure security protocols and GDPR.
*   **Do NOT Introduce High-Allocation Libraries:** Do not use heavy reflection-based JSON parsers. Only high-performance System.Text.Json source generators are allowed.
*   **Do NOT Run Blocking Code (`.Result` or `.Wait()`):** The entire ingestion API and worker processing loop must be fully asynchronous (`async`/`await`) to prevent thread-pool starvation.
*   **Do NOT Deploy Without Secure Agent Traceability:** All code blocks and builds must have an associated signed **Agent ID** in comments and pipeline logs to comply with software supply chain security standards (IEC 62443).
