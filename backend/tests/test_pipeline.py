import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Set test environment variables before importing backend modules
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-testing-only-12345"
os.environ["OLLAMA_URL"] = "http://localhost:11434/api/generate"
os.environ["OLLAMA_MODEL"] = "qwen3:4b"

from backend.database import Base, get_db
from backend.main import app
from backend.models import Alert, Event, Incident, AIAnalysis, User
from backend.auth.security import create_access_token, hash_password
from backend.services.detection import process_event_pipeline, analyze_event
from backend.services.ai_analysis import analyze_alert


class TestSOCPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.TestingSessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=cls.engine
        )
        Base.metadata.create_all(bind=cls.engine)

        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.patcher = patch("backend.services.detection.SessionLocal", cls.TestingSessionLocal)
        cls.patcher.start()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.patcher.stop()
        Base.metadata.drop_all(bind=cls.engine)


    def setUp(self):
        # Create fresh tables for each test
        Base.metadata.drop_all(bind=self.engine)
        Base.metadata.create_all(bind=self.engine)

        # Create test users
        self.db = self.TestingSessionLocal()

        self.analyst_user = User(
            username="analyst_bob",
            email="analyst@soc.local",
            hashed_password=hash_password("password123"),
            role="analyst",
            is_active=True,
        )
        self.viewer_user = User(
            username="viewer_alice",
            email="viewer@soc.local",
            hashed_password=hash_password("password123"),
            role="viewer",
            is_active=True,
        )
        self.db.add_all([self.analyst_user, self.viewer_user])
        self.db.commit()
        self.db.refresh(self.analyst_user)
        self.db.refresh(self.viewer_user)

        self.analyst_token = create_access_token(
            user_id=self.analyst_user.id, role="analyst"
        )
        self.viewer_token = create_access_token(
            user_id=self.viewer_user.id, role="viewer"
        )

        self.analyst_headers = {"Authorization": f"Bearer {self.analyst_token}"}
        self.viewer_headers = {"Authorization": f"Bearer {self.viewer_token}"}

    def tearDown(self):
        self.db.close()

    def test_create_event_endpoint(self):
        """Test event creation returns immediate 201 response."""
        payload = {
            "source": "auth-service",
            "event_type": "failed_login",
            "severity": "high",
            "message": "Multiple failed attempts for root user",
            "source_ip": "192.168.1.100",
            "destination_ip": "10.0.0.1",
        }

        response = self.client.post(
            "/api/v1/events/",
            json=payload,
            headers=self.analyst_headers,
        )

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["event_type"], "failed_login")
        self.assertEqual(data["severity"], "high")
        self.assertIn("id", data)

    def test_detection_and_ai_fallback_pipeline(self):
        """Test detection engine triggers Alert, Incident, and graceful AI fallback when Ollama is offline."""
        event = Event(
            source="firewall",
            event_type="failed_login",
            severity="critical",
            message="Brute-force password guessing detected",
            source_ip="203.0.113.45",
            destination_ip="198.51.100.2",
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)

        # Run detection directly
        alert = analyze_event(event, self.db)

        self.assertIsNotNone(alert)
        self.assertEqual(alert.severity, "critical")
        self.assertEqual(alert.title, "Possible Brute-Force Attack")

        # Verify AIAnalysis was created even when Ollama is unreachable
        ai_record = self.db.query(AIAnalysis).filter(AIAnalysis.alert_id == alert.id).first()
        self.assertIsNotNone(ai_record)
        self.assertIn("Unclassified", ai_record.classification)

        # Verify Incident was created
        incident = self.db.query(Incident).filter(Incident.alert_id == alert.id).first()
        self.assertIsNotNone(incident)
        self.assertEqual(incident.status, "open")

    def test_events_pagination_and_filtering(self):
        """Test pagination (limit, offset) and filtering on GET /api/v1/events/."""
        # Insert 10 events
        for i in range(10):
            ev = Event(
                source=f"host-{i}",
                event_type="port_scan" if i % 2 == 0 else "login_success",
                severity="high" if i % 2 == 0 else "low",
                message=f"Log entry #{i}",
                source_ip=f"10.0.0.{i}",
            )
            self.db.add(ev)
        self.db.commit()

        # Test limit
        res_limit = self.client.get(
            "/api/v1/events/?limit=3", headers=self.viewer_headers
        )
        self.assertEqual(res_limit.status_code, 200)
        self.assertEqual(len(res_limit.json()), 3)

        # Test filter by severity
        res_filter = self.client.get(
            "/api/v1/events/?severity=high", headers=self.viewer_headers
        )
        self.assertEqual(res_filter.status_code, 200)
        events_high = res_filter.json()
        self.assertEqual(len(events_high), 5)
        for ev in events_high:
            self.assertEqual(ev["severity"], "high")

        # Test text search
        res_search = self.client.get(
            "/api/v1/events/?search=host-7", headers=self.viewer_headers
        )
        self.assertEqual(res_search.status_code, 200)
        self.assertEqual(len(res_search.json()), 1)
        self.assertEqual(res_search.json()[0]["source"], "host-7")

    def test_incidents_status_update(self):
        """Test analyst can update incident status."""
        event = Event(
            source="vpn",
            event_type="failed_login",
            severity="high",
            message="Failed VPN login",
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)

        alert = Alert(
            event_id=event.id,
            title="Suspicious VPN Login",
            severity="high",
            status="open",
        )
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)

        incident = Incident(
            alert_id=alert.id,
            title=alert.title,
            severity=alert.severity,
            status="open",
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        # Patch status to investigating
        res = self.client.patch(
            f"/api/v1/incidents/{incident.id}/status",
            json={"status": "investigating"},
            headers=self.analyst_headers,
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "investigating")

        # Patch status to resolved
        res_res = self.client.patch(
            f"/api/v1/incidents/{incident.id}/status",
            json={"status": "resolved"},
            headers=self.analyst_headers,
        )
        self.assertEqual(res_res.status_code, 200)
        self.assertEqual(res_res.json()["status"], "resolved")
        self.assertIsNotNone(res_res.json()["resolved_at"])


if __name__ == "__main__":
    unittest.main()
