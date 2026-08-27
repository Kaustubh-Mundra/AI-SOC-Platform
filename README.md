# 🛡️ AI SOC Platform (Security Operations Center)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.141+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19.2+-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Ollama](https://img.shields.io/badge/Ollama-qwen3:4b-FF6F00.svg?logo=ollama&logoColor=white)](https://ollama.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An intelligent, full-stack **Security Operations Center (SOC)** platform engineered for high-throughput event ingestion, automated threat detection, incident lifecycle triage, and local **LLM-driven AI threat classification & recommendation**.

---

## 📑 Table of Contents
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#1-backend-setup)
  - [Ollama Setup](#2-ollama-ai-setup)
  - [Frontend Setup](#3-frontend-setup)
- [REST API Endpoints](#-rest-api-endpoints)
- [Directory Structure](#-directory-structure)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Documentation](#-documentation)
- [License](#-license)

---

## 🚀 Key Features

* ⚡ **Non-Blocking Asynchronous Pipeline**: Event ingestion returns an instant `201 Created` while background workers run threat detection and AI analysis asynchronously without client latency.
* 🤖 **Local AI Threat Enrichment**: Integrates with local **Ollama** (`qwen3:4b`) to generate structured JSON threat classifications, confidence scoring, technical explanations, and actionable SOC analyst recommendations.
* 🛡️ **Fault-Tolerant AI Engine**: Resilient fallback handling ensures alert creation and incident lifecycles remain 100% operational even if the AI subsystem or Ollama is offline.
* 🚨 **Automated Incident Response**: Triggers alerts for suspicious patterns (e.g. brute-force authentication floods) and automatically creates actionable incident records.
* 🔍 **Paginated & Indexed Data Queries**: High-speed filtering by severity, status, event type, source IP, and full-text search with descending timestamp sorting.
* 🔐 **Role-Based Access Control (RBAC)**: Secure authentication supporting `admin`, `analyst`, and `viewer` roles with JWT bearer tokens and password hashing.
* 📊 **Modern Cyber Defense Dashboard**: Dark-mode React 19 single-page application with real-time SOC metrics, alert investigation views, and incident status management.

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Ingestion Layer
        Logs[Security Logs / Firewalls / Auth] -->|POST /api/v1/events/| API[FastAPI Ingestion Router]
    end

    subgraph Background Processing
        API -.->|Async Background Task| Worker[Detection & AI Worker]
        Worker --> Rules{Detection Engine}
        Rules -->|Brute-Force / Threat Detected| AlertGen[Create Alert & Incident]
        AlertGen --> OllamaReq{Query Ollama LLM}
        OllamaReq -->|Success| AIClass[Structured AI Analysis JSON]
        OllamaReq -->|Offline / Timeout| Fallback[Graceful Fallback Record]
    end

    subgraph Persistence Layer
        API -->|Insert Event| DB[(PostgreSQL / SQLite Database)]
        AlertGen -->|Store Alert & Incident| DB
        AIClass -->|Store AI Analysis| DB
        Fallback -->|Store Status| DB
    end

    subgraph Analyst Presentation Layer
        DB -->|REST API + JWT Auth| Frontend[React 19 + TypeScript SPA]
        Frontend --> Dash[Security Dashboard]
        Frontend --> Inv[Alert Investigation View]
        Frontend --> Inc[Incident Response & Status Update]
    end
```

---

## 💻 Tech Stack

### Backend
* **Language & Framework**: Python 3.11+, FastAPI, Uvicorn
* **Database & ORM**: SQLAlchemy 2.0, PostgreSQL (`psycopg3`) / SQLite
* **Authentication**: JWT (`PyJWT` / `python-jose`), `bcrypt` & standard PBKDF2-HMAC-SHA256
* **AI / LLM Integration**: Ollama REST API (`qwen3:4b` in JSON mode)

### Frontend
* **UI Framework**: React 19, TypeScript, Vite
* **Routing & HTTP**: React Router v7, Axios with Bearer Interceptors
* **Design**: Modern Cybersecurity Theme (Dark Mode, Glassmorphism, Status Badges)

---

## 🏁 Getting Started

### Prerequisites
* **Python 3.11+** installed
* **Node.js 18+** & **npm** installed
* **Ollama** installed ([https://ollama.ai](https://ollama.ai))
* **PostgreSQL** (or use local SQLite for development)

---

### 1. Backend Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/TUSHAR91316/AI-SOC-Platform.git
   cd AI-SOC-Platform
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   *Edit `.env` as needed:*
   ```env
   # Database (PostgreSQL or SQLite)
   DATABASE_URL=postgresql://user:password@localhost:5432/ai_soc_platform
   # For local SQLite dev: DATABASE_URL=sqlite:///./soc.db

   # JWT Secret Key
   JWT_SECRET_KEY=your-super-secret-key-change-in-production

   # Ollama AI Configuration
   OLLAMA_URL=http://localhost:11434/api/generate
   OLLAMA_MODEL=qwen3:4b
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database tables & start backend:**
   ```bash
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```
   *The Swagger API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).*

---

### 2. Ollama AI Setup

1. **Start Ollama service:**
   ```bash
   ollama serve
   ```
2. **Pull the recommended model:**
   ```bash
   ollama pull qwen3:4b
   ```

---

### 3. Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```
2. **Install dependencies:**
   ```bash
   npm install
   ```
3. **Start Vite development server:**
   ```bash
   npm run dev
   ```
   *The frontend dashboard will run at [http://localhost:5173](http://localhost:5173).*

---

## 📡 REST API Endpoints

| Method | Endpoint | Description | Role Required |
|---|---|---|---|
| `POST` | `/auth/register` | Register a new user | Public |
| `POST` | `/auth/login` | Login and obtain JWT access token | Public |
| `POST` | `/api/v1/events/` | Ingest new security log (async analysis) | `analyst`, `admin` |
| `GET` | `/api/v1/events/` | List events (with pagination & search) | `viewer`, `analyst`, `admin` |
| `GET` | `/api/v1/events/{id}` | Get event details | `viewer`, `analyst`, `admin` |
| `GET` | `/api/v1/alerts/` | List security alerts (paginated & filtered) | `viewer`, `analyst`, `admin` |
| `GET` | `/api/v1/alerts/{id}` | Get alert details | `viewer`, `analyst`, `admin` |
| `GET` | `/api/v1/incidents/` | List security incidents | `viewer`, `analyst`, `admin` |
| `GET` | `/api/v1/incidents/{id}` | Get incident details | `viewer`, `analyst`, `admin` |
| `PATCH`| `/api/v1/incidents/{id}/status`| Update status (`open`, `investigating`, `resolved`)| `analyst`, `admin` |
| `GET` | `/api/v1/ai-analysis/` | List AI threat analyses | `viewer`, `analyst`, `admin` |
| `GET` | `/health` | API health check | Public |

*For complete endpoint parameters and response schemas, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md).*

---

## 📂 Directory Structure

```text
AI-SOC-Platform/
├── .github/
│   └── pull_request_template.md  # Standardized GitHub PR template
├── backend/
│   ├── auth/                     # Authentication, JWT, and RBAC dependencies
│   ├── models/                   # SQLAlchemy 2.0 ORM database models
│   ├── routers/                  # FastAPI route controllers (events, alerts, incidents, AI)
│   ├── schemas/                  # Pydantic validation schemas
│   ├── services/                 # Detection engine & Ollama AI analysis service
│   ├── tests/                    # Automated unit & integration test suite
│   ├── database.py               # Database engine & session initialization
│   └── main.py                   # FastAPI application root & middleware
├── frontend/
│   ├── src/
│   │   ├── components/           # UI Components (Layout, ProtectedRoute)
│   │   ├── context/              # Authentication & User state context
│   │   ├── pages/                # Dashboard, Events, Alerts, Incidents, AI pages
│   │   ├── services/             # Axios API service integrations
│   │   └── types/                # TypeScript interface definitions
│   ├── package.json
│   └── vite.config.ts
├── ARCHITECTURE.md               # Deep-dive system & data flow architecture
├── API_DOCUMENTATION.md          # Exhaustive API reference & payload examples
├── CONTRIBUTING.md               # Contributing guidelines & workflow
└── requirements.txt              # Backend dependencies
```

---

## 🧪 Testing & Quality Assurance

Run the automated backend test suite with:
```bash
python -m unittest backend/tests/test_pipeline.py
```

Build and validate frontend TypeScript & bundle:
```bash
cd frontend
npm run build
```

---

## 📖 Documentation
* [Architecture Guide](ARCHITECTURE.md)
* [REST API Reference](API_DOCUMENTATION.md)
* [Detection Rules & Engine](docs/DETECTION_RULES.md)
* [Contributing Guidelines](CONTRIBUTING.md)

---

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
