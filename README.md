# AI SOC Platform

A Security Operations Center (SOC) platform for real-time security event ingestion, automated threat detection, incident management, and local LLM-assisted triage.

---

## Overview

AI SOC Platform provides a centralized interface for monitoring and responding to security telemetry. Incoming logs are ingested via a REST API, evaluated against detection rules, and escalated into actionable alerts and incidents. When an alert is triggered, an asynchronous background task queries a local Ollama instance (`qwen3:4b`) to provide threat classification, confidence scoring, and recommended remediation steps.

## Architecture

```
                       +------------------------+
                       |  Security Log Sources  |
                       +-----------+------------+
                                   | POST /api/v1/events/
                                   v
                       +------------------------+
                       |   FastAPI Application  |
                       +-----+------------+-----+
                             |            |
           (Persist Event)   |            | (Dispatch Background Task)
                             v            v
                   +-----------+   +-------------------+
                   | Database  |   | Detection Engine  |
                   | (Postgres |   +---------+---------+
                   | / SQLite) |             |
                   +-----+-----+             | (Rule Match: Brute Force)
                         ^                   v
                         |         +-------------------+
                         +---------+ Alert & Incident  |
                         |         +---------+---------+
                         |                   |
                         |                   v
                         |         +-------------------+
                         |         |   AI Analysis     |
                         |         | (Ollama: qwen3:4b)|
                         |         +---------+---------+
                         |                   |
                         +-------------------+
```

### Core Components

1. **API & Ingestion Service (`backend/`)**: FastAPI application exposing authenticated REST endpoints for log ingestion, alert tracking, and case management.
2. **Detection Engine (`backend/services/detection.py`)**: Evaluates incoming events against predefined detection criteria (e.g., failed authentication thresholds).
3. **AI Analysis Worker (`backend/services/ai_analysis.py`)**: Asynchronously queries a local Ollama model to generate structured JSON threat assessments without blocking the ingestion pipeline.
4. **Analyst Dashboard (`frontend/`)**: React and TypeScript single-page application for monitoring metrics, reviewing events, and updating incident lifecycle statuses.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI (Python 3.11+) |
| Database / ORM | PostgreSQL (production) / SQLite (development), SQLAlchemy 2.0 |
| Authentication | JWT Bearer Tokens (HMAC-SHA256), PBKDF2 / bcrypt password hashing |
| AI / LLM | Ollama (`qwen3:4b` default model) |
| Frontend | React 19, TypeScript, Vite, React Router v7, Axios |

---

## Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher with npm
- Ollama runtime ([ollama.com](https://ollama.com))
- PostgreSQL (optional; SQLite can be used for local development)

---

## Installation & Setup

### 1. Backend Configuration

Clone the repository and install the Python dependencies:

```bash
git clone https://github.com/TUSHAR91316/AI-SOC-Platform.git
cd AI-SOC-Platform
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
# Database connection string
DATABASE_URL=postgresql://user:password@localhost:5432/ai_soc_platform
# For local SQLite development:
# DATABASE_URL=sqlite:///./soc.db

# JWT Secret Key
JWT_SECRET_KEY=change-this-to-a-secure-random-secret

# Ollama Endpoint Configuration
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=qwen3:4b
```

Start the backend server:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive OpenAPI documentation is available at `http://localhost:8000/docs`.

### 2. Ollama AI Setup

Start the Ollama daemon and pull the target model:

```bash
ollama serve
ollama pull qwen3:4b
```

*Note: If Ollama is unavailable, the backend automatically generates fallback analysis records without interrupting event ingestion or incident generation.*

### 3. Frontend Setup

In a separate terminal, navigate to the `frontend/` directory and start the Vite development server:

```bash
cd frontend
npm install
npm run dev
```

Access the dashboard at `http://localhost:5173`.

---

## API Summary

All endpoints (except authentication and health checks) require a valid JWT token passed in the `Authorization: Bearer <token>` header.

### Authentication

- `POST /auth/register` - Create a new user account.
- `POST /auth/login` - Authenticate with username/password and obtain a JWT access token.

### Security Operations

- `POST /api/v1/events/` - Ingest a new security event (triggers asynchronous detection pipeline).
- `GET /api/v1/events/` - Retrieve security events with pagination (`limit`, `offset`) and filters (`severity`, `event_type`, `source_ip`, `search`).
- `GET /api/v1/events/{id}` - Retrieve a single event by ID.
- `GET /api/v1/alerts/` - List generated security alerts.
- `GET /api/v1/alerts/{id}` - Retrieve alert details and linked event data.
- `GET /api/v1/incidents/` - List open and historical incidents.
- `GET /api/v1/incidents/{id}` - Retrieve incident details.
- `PATCH /api/v1/incidents/{id}/status` - Update incident status (`open`, `investigating`, `resolved`).
- `GET /api/v1/ai-analysis/` - List AI threat analysis results.
- `GET /health` - Service health check.

For full parameter specifications and payload schemas, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

---

## Project Structure

```
AI-SOC-Platform/
├── backend/
│   ├── auth/              # Authentication routes, security utilities, RBAC dependencies
│   ├── models/            # SQLAlchemy database models
│   ├── routers/           # API route handlers (events, alerts, incidents, AI)
│   ├── schemas/           # Pydantic request/response models
│   ├── services/          # Detection engine and Ollama AI integration
│   ├── tests/             # Backend test suite
│   ├── database.py        # Database session and engine configuration
│   └── main.py            # FastAPI entry point and middleware configuration
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable React components (Layout, ProtectedRoute)
│   │   ├── context/       # AuthContext for state management
│   │   ├── pages/         # Dashboard, Events, Alerts, Incidents, AI Analysis
│   │   ├── services/      # Axios API clients
│   │   └── types/         # TypeScript interface declarations
│   ├── package.json
│   └── vite.config.ts
├── .github/
│   └── pull_request_template.md
├── ARCHITECTURE.md        # Technical design and data flow documentation
├── API_DOCUMENTATION.md   # Endpoint contracts and payload reference
├── CONTRIBUTING.md        # Contribution workflow and coding standards
├── requirements.txt
└── README.md
```

---

## Testing

Run the backend unit and integration test suite:

```bash
python -m unittest backend/tests/test_pipeline.py
```

Validate frontend TypeScript types and build assets:

```bash
cd frontend
npm run build
```

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
