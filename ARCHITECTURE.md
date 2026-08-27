# 🏛️ AI SOC Platform Architecture & Technical Design

This document details the system design, data pipeline, database schema, security model, and AI integration powering the **AI SOC Platform**.

---

## 1. High-Level System Architecture

The AI SOC Platform is designed as an asynchronous, decoupled event triage and investigation platform.

```mermaid
flowchart TD
    subgraph Data Producers
        HostLogs[Host & Server Logs]
        Firewall[Firewall & WAF]
        AuthService[Identity & Access Manager]
    end

    subgraph Ingestion Layer
        API["FastAPI App (POST /api/v1/events/)"]
    end

    subgraph Asynchronous Worker Layer
        BG["FastAPI BackgroundTasks"]
        DetectEngine["Detection Rule Engine"]
        AIWorker["AI Threat Enrichment Worker"]
    end

    subgraph LLM Subsystem
        OllamaServer["Local Ollama Server (qwen3:4b)"]
    end

    subgraph Persistence Layer
        DB[("PostgreSQL / SQLite Database")]
    end

    subgraph Presentation & Case Management
        ReactSPA["React 19 Frontend Dashboard"]
    end

    HostLogs --> API
    Firewall --> API
    AuthService --> API

    API -->|1. Store Raw Event| DB
    API -->|2. Dispatch Background Task| BG
    API -->|3. Immediate HTTP 201| HostLogs

    BG --> DetectEngine
    DetectEngine -->|Evaluate Severity & Type| AlertGen{Alert Triggered?}
    AlertGen -->|No| Done[End Pipeline]
    AlertGen -->|Yes| StoreAlert[Create Alert & Incident]
    StoreAlert --> DB
    StoreAlert --> AIWorker

    AIWorker -->|Query Prompt with JSON Format| OllamaServer
    OllamaServer -->|Return Classification & Advice| AIWorker
    AIWorker -->|Persist AI Analysis| DB

    ReactSPA -->|REST API + JWT Auth| API
    API -->|Read Indexed Data| DB
```

---

## 2. Event & Threat Ingestion Pipeline

### Step 1: Ingestion
1. Telemetry logs are ingested via `POST /api/v1/events/` by authorized services or analysts (`require_analyst` role).
2. The event is validated using Pydantic (`EventCreate`) and committed to the `events` database table.
3. Rather than running slow LLM classification synchronously (which could take several seconds and introduce API lag or connection timeouts), FastAPI dispatches `process_event_pipeline(event_id)` into `BackgroundTasks` and immediately returns the created event.

### Step 2: Detection & Correlation
1. The background worker initializes an isolated database session (`SessionLocal()`).
2. The event is passed to `analyze_event()` in `backend/services/detection.py`.
3. If suspicious criteria are matched (e.g., `event_type == "failed_login"` and `severity` is `high` or `critical`), an `Alert` object is instantiated and saved.
4. An `Incident` is automatically generated for the alert, tracking investigation state (`open` $\rightarrow$ `investigating` $\rightarrow$ `resolved`).

### Step 3: LLM Threat Enrichment
1. `analyze_alert()` in `backend/services/ai_analysis.py` constructs a structured cybersecurity prompt.
2. The request is sent to the local Ollama instance with `format: "json"` to ensure machine-parsable responses.
3. The response is validated against `AIAnalysisResponse` and saved to `ai_analyses`.
4. **Resiliency Guarantee**: If the LLM is unreachable, down, or fails, the worker catches the error, logs a warning, and creates a fallback record (`Unclassified (AI Unavailable)`), ensuring that the core alert and incident records are never dropped or left in an inconsistent state.

---

## 3. Database Entity-Relationship (ER) Model

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string role "admin | analyst | viewer"
        bool is_active
        datetime created_at
    }

    EVENTS {
        int id PK
        string source
        string event_type "indexed"
        string severity "indexed"
        text message
        string source_ip "indexed"
        string destination_ip
        datetime timestamp "indexed"
    }

    ALERTS {
        int id PK
        int event_id FK "indexed"
        string title
        text description
        string severity "indexed"
        string status "indexed"
        datetime created_at "indexed"
    }

    AI_ANALYSES {
        int id PK
        int alert_id FK "indexed"
        string classification
        float confidence
        text explanation
        text recommended_action
        datetime created_at "indexed"
    }

    INCIDENTS {
        int id PK
        int alert_id FK "indexed"
        string title
        text description
        string severity "indexed"
        string status "indexed"
        datetime created_at "indexed"
        datetime resolved_at
    }

    EVENTS ||--o{ ALERTS : "triggers"
    ALERTS ||--o| AI_ANALYSES : "enriched by"
    ALERTS ||--o| INCIDENTS : "escalates to"
```

---

## 4. Role-Based Access Control (RBAC)

The platform enforces three distinct authorization tiers using FastAPI dependency injection (`backend/auth/dependencies.py`):

| Role | Permissions |
|---|---|
| **`viewer`** | Read-only access to Dashboard, Events, Alerts, Incidents, and AI Analysis results. |
| **`analyst`** | All `viewer` permissions + Ingest events (`POST /api/v1/events/`) + Update incident statuses (`PATCH /api/v1/incidents/{id}/status`). |
| **`admin`** | Full platform access + User administration and security policy management. |

---

## 5. Performance & Scalability Design

1. **Database Indexing**:
   - High-throughput columns (`timestamp`, `severity`, `event_type`, `status`, `source_ip`, `created_at`) have explicit B-tree indexes for fast filtered lookups.
2. **Pagination & Query Limits**:
   - All list endpoints enforce `limit` (max 500) and `offset` query parameters to prevent server out-of-memory errors on large log sets.
3. **Descending Index Ordering**:
   - Endpoints default to `.order_by(created_at.desc(), id.desc())` so security teams immediately see the most recent telemetry first.
