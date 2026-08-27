# 📡 AI SOC Platform REST API Reference

Base URL: `http://localhost:8000`

---

## 🔐 Authentication

All secured endpoints require a JWT Bearer token in the `Authorization` header:
```http
Authorization: Bearer <access_token>
```

### 1. Register User
`POST /auth/register`
* **Access**: Public
* **Request Body**:
```json
{
  "username": "analyst_sarah",
  "email": "sarah@company.com",
  "password": "SecurePassword123!"
}
```
* **Response `201 Created`**:
```json
{
  "id": 1,
  "username": "analyst_sarah",
  "email": "sarah@company.com",
  "role": "viewer",
  "is_active": true,
  "created_at": "2026-08-27T10:00:00Z"
}
```

### 2. Login
`POST /auth/login`
* **Access**: Public
* **Content-Type**: `application/x-www-form-urlencoded`
* **Request Body**:
```text
username=analyst_sarah&password=SecurePassword123!
```
* **Response `200 OK`**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
  "token_type": "bearer"
}
```

---

## 🔔 Events API

### 1. Ingest Security Event
`POST /api/v1/events/`
* **Access**: `analyst`, `admin`
* **Request Body**:
```json
{
  "source": "auth_service",
  "event_type": "failed_login",
  "severity": "high",
  "message": "Repeated authentication failures for user root from suspicious IP",
  "source_ip": "198.51.100.25",
  "destination_ip": "10.0.0.1"
}
```
* **Response `201 Created`**:
```json
{
  "id": 142,
  "source": "auth_service",
  "event_type": "failed_login",
  "severity": "high",
  "message": "Repeated authentication failures for user root from suspicious IP",
  "source_ip": "198.51.100.25",
  "destination_ip": "10.0.0.1",
  "timestamp": "2026-08-27T10:05:12.123456Z"
}
```

### 2. List Security Events
`GET /api/v1/events/`
* **Access**: `viewer`, `analyst`, `admin`
* **Query Parameters**:
  * `limit` *(integer, default: 50, max: 500)*: Max records to return.
  * `offset` *(integer, default: 0)*: Number of records to skip.
  * `severity` *(string, optional)*: Filter by severity (`low`, `medium`, `high`, `critical`).
  * `event_type` *(string, optional)*: Filter by event type (`failed_login`, `port_scan`, etc.).
  * `source_ip` *(string, optional)*: Filter by source IP.
  * `search` *(string, optional)*: Case-insensitive search across message, source, and event type.
* **Response `200 OK`**:
```json
[
  {
    "id": 142,
    "source": "auth_service",
    "event_type": "failed_login",
    "severity": "high",
    "message": "Repeated authentication failures for user root from suspicious IP",
    "source_ip": "198.51.100.25",
    "destination_ip": "10.0.0.1",
    "timestamp": "2026-08-27T10:05:12.123456Z"
  }
]
```

### 3. Get Single Event
`GET /api/v1/events/{event_id}`
* **Access**: `viewer`, `analyst`, `admin`
* **Response `200 OK`** or `404 Not Found`.

---

## ⚠️ Alerts API

### 1. List Alerts
`GET /api/v1/alerts/`
* **Access**: `viewer`, `analyst`, `admin`
* **Query Parameters**:
  * `limit` *(integer, default: 50, max: 500)*
  * `offset` *(integer, default: 0)*
  * `severity` *(string, optional)*: `low`, `medium`, `high`, `critical`
  * `status` *(string, optional)*: `open`, `investigating`, `resolved`
* **Response `200 OK`**:
```json
[
  {
    "id": 12,
    "event_id": 142,
    "title": "Possible Brute-Force Attack",
    "description": "Multiple or suspicious authentication failures detected from 198.51.100.25.",
    "severity": "high",
    "status": "open",
    "created_at": "2026-08-27T10:05:13.456789Z"
  }
]
```

### 2. Get Single Alert
`GET /api/v1/alerts/{alert_id}`
* **Access**: `viewer`, `analyst`, `admin`

---

## 🚨 Incidents API

### 1. List Incidents
`GET /api/v1/incidents/`
* **Access**: `viewer`, `analyst`, `admin`
* **Query Parameters**:
  * `limit` *(integer, default: 50, max: 500)*
  * `offset` *(integer, default: 0)*
  * `severity` *(string, optional)*
  * `status` *(string, optional)*: `open`, `investigating`, `resolved`

### 2. Update Incident Status
`PATCH /api/v1/incidents/{incident_id}/status`
* **Access**: `analyst`, `admin`
* **Request Body**:
```json
{
  "status": "investigating"
}
```
*Allowed statuses: `open`, `investigating`, `resolved` (resolving stamps `resolved_at`).*
* **Response `200 OK`**:
```json
{
  "id": 8,
  "alert_id": 12,
  "title": "Possible Brute-Force Attack",
  "description": "Multiple or suspicious authentication failures detected from 198.51.100.25.",
  "severity": "high",
  "status": "investigating",
  "created_at": "2026-08-27T10:05:13.456789Z",
  "resolved_at": null
}
```

---

## 🤖 AI Analysis API

### 1. List AI Threat Analyses
`GET /api/v1/ai-analysis/`
* **Access**: `viewer`, `analyst`, `admin`
* **Query Parameters**:
  * `limit` *(integer, default: 50, max: 500)*
  * `offset` *(integer, default: 0)*
  * `alert_id` *(integer, optional)*: Filter by associated Alert ID.
* **Response `200 OK`**:
```json
[
  {
    "id": 12,
    "alert_id": 12,
    "classification": "Credential Access (Brute Force)",
    "confidence": 0.94,
    "explanation": "High-frequency authentication failures targeting administrative credentials from an external IP indicates automated password spraying.",
    "recommended_action": "Block source IP 198.51.100.25 on edge firewall, verify compromised account status, and enforce MFA.",
    "created_at": "2026-08-27T10:05:16.789012Z"
  }
]
```
