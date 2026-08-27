# API Reference Manual

Base URL: `http://localhost:8000`

---

## Authentication

All protected endpoints require a valid JSON Web Token passed in the `Authorization` header:

```http
Authorization: Bearer <access_token>
```

### User Registration

```http
POST /auth/register
```

**Request Headers:** `Content-Type: application/json`

**Request Body:**
```json
{
  "username": "analyst_sarah",
  "email": "sarah@example.com",
  "password": "Password123!"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "username": "analyst_sarah",
  "email": "sarah@example.com",
  "role": "viewer",
  "is_active": true,
  "created_at": "2026-08-27T10:00:00Z"
}
```

### User Login

```http
POST /auth/login
```

**Request Headers:** `Content-Type: application/x-www-form-urlencoded`

**Request Body:**
```text
username=analyst_sarah&password=Password123!
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
  "token_type": "bearer"
}
```

---

## Events API

### Ingest Event

```http
POST /api/v1/events/
```

**Authorization:** `analyst`, `admin`

**Request Body:**
```json
{
  "source": "auth_service",
  "event_type": "failed_login",
  "severity": "high",
  "message": "Multiple authentication failures detected for user root",
  "source_ip": "198.51.100.25",
  "destination_ip": "10.0.0.1"
}
```

**Response (201 Created):**
```json
{
  "id": 101,
  "source": "auth_service",
  "event_type": "failed_login",
  "severity": "high",
  "message": "Multiple authentication failures detected for user root",
  "source_ip": "198.51.100.25",
  "destination_ip": "10.0.0.1",
  "timestamp": "2026-08-27T10:05:12.123456Z"
}
```

### List Events

```http
GET /api/v1/events/
```

**Authorization:** `viewer`, `analyst`, `admin`

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | `50` | Maximum number of records to return (1-500). |
| `offset` | integer | `0` | Number of records to skip. |
| `severity` | string | `null` | Filter by severity (`low`, `medium`, `high`, `critical`). |
| `event_type` | string | `null` | Filter by event type (`failed_login`, `port_scan`, etc.). |
| `source_ip` | string | `null` | Filter by originating IP address. |
| `search` | string | `null` | Case-insensitive substring search across message, source, or event type. |

**Response (200 OK):**
```json
[
  {
    "id": 101,
    "source": "auth_service",
    "event_type": "failed_login",
    "severity": "high",
    "message": "Multiple authentication failures detected for user root",
    "source_ip": "198.51.100.25",
    "destination_ip": "10.0.0.1",
    "timestamp": "2026-08-27T10:05:12.123456Z"
  }
]
```

### Get Event by ID

```http
GET /api/v1/events/{event_id}
```

**Authorization:** `viewer`, `analyst`, `admin`

**Response (200 OK):** Returns single event object.

---

## Alerts API

### List Alerts

```http
GET /api/v1/alerts/
```

**Authorization:** `viewer`, `analyst`, `admin`

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | `50` | Maximum number of records to return (1-500). |
| `offset` | integer | `0` | Number of records to skip. |
| `severity` | string | `null` | Filter by severity level. |
| `status` | string | `null` | Filter by status (`open`, `investigating`, `resolved`). |

**Response (200 OK):**
```json
[
  {
    "id": 15,
    "event_id": 101,
    "title": "Possible Brute-Force Attack",
    "description": "Multiple or suspicious authentication failures detected from 198.51.100.25.",
    "severity": "high",
    "status": "open",
    "created_at": "2026-08-27T10:05:13.456789Z"
  }
]
```

### Get Alert by ID

```http
GET /api/v1/alerts/{alert_id}
```

**Authorization:** `viewer`, `analyst`, `admin`

---

## Incidents API

### List Incidents

```http
GET /api/v1/incidents/
```

**Authorization:** `viewer`, `analyst`, `admin`

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | `50` | Maximum number of records to return (1-500). |
| `offset` | integer | `0` | Number of records to skip. |
| `severity` | string | `null` | Filter by incident severity. |
| `status` | string | `null` | Filter by incident status. |

### Update Incident Status

```http
PATCH /api/v1/incidents/{incident_id}/status
```

**Authorization:** `analyst`, `admin`

**Request Body:**
```json
{
  "status": "investigating"
}
```
*Valid statuses: `open`, `investigating`, `resolved`.*

**Response (200 OK):**
```json
{
  "id": 10,
  "alert_id": 15,
  "title": "Possible Brute-Force Attack",
  "description": "Multiple or suspicious authentication failures detected from 198.51.100.25.",
  "severity": "high",
  "status": "investigating",
  "created_at": "2026-08-27T10:05:13.456789Z",
  "resolved_at": null
}
```

---

## AI Analysis API

### List AI Analyses

```http
GET /api/v1/ai-analysis/
```

**Authorization:** `viewer`, `analyst`, `admin`

**Query Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | integer | `50` | Maximum number of records to return (1-500). |
| `offset` | integer | `0` | Number of records to skip. |
| `alert_id` | integer | `null` | Filter analyses by parent Alert ID. |

**Response (200 OK):**
```json
[
  {
    "id": 15,
    "alert_id": 15,
    "classification": "Credential Access (Brute Force)",
    "confidence": 0.92,
    "explanation": "Rapid consecutive authentication failures against administrative accounts from an external IP indicates dictionary password guessing.",
    "recommended_action": "Apply firewall drop rule to source IP 198.51.100.25, inspect target account status, and enforce multi-factor authentication.",
    "created_at": "2026-08-27T10:05:17.123456Z"
  }
]
```

---

## Health Check

```http
GET /health
```

**Authorization:** None

**Response (200 OK):**
```json
{
  "status": "healthy"
}
```
