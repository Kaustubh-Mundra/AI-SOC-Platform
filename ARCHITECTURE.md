# Architecture & Technical Specifications

This document describes the design principles, data flow, entity relationships, and operational resiliency of the AI SOC Platform.

---

## 1. System Topology

The platform operates as an event-driven telemetry analysis and incident response system:

```mermaid
flowchart TD
    subgraph Ingestion
        Sources["Log Sources (Firewalls, Auth Services, Hosts)"] -->|"POST /api/v1/events/"| API["FastAPI Ingestion Endpoint"]
    end

    subgraph Asynchronous Processing
        API -->|"FastAPI BackgroundTasks"| Pipeline["process_event_pipeline()"]
        Pipeline --> Detect["Rule Engine (detection.py)"]
        Detect -->|"Threshold Match"| CreateAlert["Create Alert & Incident"]
        CreateAlert --> AI["AI Service (ai_analysis.py)"]
        AI -->|"HTTP POST (JSON mode)"| Ollama["Ollama Daemon (qwen3:4b)"]
    end

    subgraph Storage
        API -->|"Save Event"| DB[("SQLAlchemy / DB")]
        CreateAlert -->|"Save Alert / Incident"| DB
        AI -->|"Save Analysis"| DB
    end

    subgraph Client Application
        React["React 19 SPA"] -->|"JWT Authenticated Requests"| API
    end
```

---

## 2. Ingestion & Detection Lifecycle

1. **Event Receipt (`POST /api/v1/events/`)**:
   - The ingestion endpoint validates the payload against `EventCreate`.
   - The event is persisted to the database and assigned a sequential ID.
   - The endpoint registers a background task (`process_event_pipeline`) with FastAPI's `BackgroundTasks` and immediately returns HTTP `201 Created`.
   - This decouples client response time from detection and AI processing latency.

2. **Detection & Correlation (`backend/services/detection.py`)**:
   - The background worker creates an isolated database session (`SessionLocal()`).
   - The event is evaluated against rule conditions.
   - If an alert condition is satisfied (e.g., failed authentication attempts with severity `high` or `critical`), an `Alert` entity is committed.
   - An associated `Incident` record is simultaneously initialized in the `open` state.

3. **AI Threat Enrichment (`backend/services/ai_analysis.py`)**:
   - The alert metadata is formatted into an analysis prompt.
   - The worker sends a request to the Ollama endpoint (`/api/generate`) with `format: "json"`.
   - The response is validated against the `AIAnalysisResponse` schema (classification, confidence score between 0.0 and 1.0, technical explanation, recommended actions).
   - An `AIAnalysis` record is linked to the alert and persisted.

4. **Resiliency Strategy**:
   - If the Ollama service is unreachable, times out, or returns non-conforming output, the exception is caught and logged.
   - A fallback record with classification `Unclassified (AI Unavailable)` is recorded.
   - The alert and incident lifecycle remains uninterrupted.

---

## 3. Data Model & Database Schema

The database schema is managed via SQLAlchemy 2.0 ORM models defined in `backend/models/`.

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string role "admin | analyst | viewer"
        boolean is_active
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
    ALERTS ||--o| AI_ANALYSES : "analyzed_by"
    ALERTS ||--o| INCIDENTS : "escalates_to"
```

### Key Indices & Performance Notes

- `events.timestamp`, `events.severity`, `events.event_type`, and `events.source_ip` are indexed to support fast filtering on the Events explorer.
- `alerts.status`, `alerts.severity`, and `alerts.created_at` are indexed to optimize dashboard aggregation queries.
- `incidents.status` and `incidents.created_at` are indexed for operational queue management.

---

## 4. Security & Role-Based Access Control (RBAC)

Authentication is implemented via signed JWT tokens (HMAC-SHA256). User permissions are enforced at the router layer via dependency injection (`backend/auth/dependencies.py`):

| Role | Access Level |
|---|---|
| `viewer` | Read-only access to events, alerts, incidents, and AI analyses. |
| `analyst` | Read access + event ingestion (`POST /api/v1/events/`) + incident status management (`PATCH /api/v1/incidents/{id}/status`). |
| `admin` | Full administrative access across all endpoints. |

---

## 5. Deployment Considerations

- **Production Database**: PostgreSQL with connection pooling (`pool_pre_ping=True`).
- **Development Database**: SQLite (`sqlite:///./soc.db`) with `check_same_thread: False`.
- **Worker Scalability**: The background execution pattern can be scaled from FastAPI's built-in `BackgroundTasks` to distributed workers (e.g., Celery or Redis Queue) without modifying router contracts.
