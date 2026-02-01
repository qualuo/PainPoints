"""API endpoint tests."""

import pytest
from fastapi.testclient import TestClient


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_returns_ok(self, client: TestClient):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestCreatePainPoint:
    """Tests for pain point creation."""

    def test_create_valid_painpoint(self, client: TestClient):
        payload = {
            "description": "This is a valid description with enough characters",
            "severity": 4,
            "area": "product",
        }
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["message"] == "Pain point captured."

    def test_create_painpoint_with_all_fields(self, client: TestClient):
        payload = {
            "name": "Test User",
            "email": "test@example.com",
            "role": "Engineering",
            "area": "performance",
            "severity": 5,
            "description": "Application is slow when processing large datasets",
        }
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 201

    def test_create_painpoint_description_too_short(self, client: TestClient):
        payload = {"description": "short", "severity": 3}
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_painpoint_missing_description(self, client: TestClient):
        payload = {"severity": 3}
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 422

    def test_create_painpoint_invalid_severity_too_high(self, client: TestClient):
        payload = {"description": "Valid description here", "severity": 10}
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 422

    def test_create_painpoint_invalid_severity_too_low(self, client: TestClient):
        payload = {"description": "Valid description here", "severity": 0}
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 422

    def test_create_painpoint_invalid_email(self, client: TestClient):
        payload = {
            "description": "Valid description here",
            "email": "not-an-email",
        }
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 422

    def test_create_painpoint_valid_email(self, client: TestClient):
        payload = {
            "description": "Valid description here",
            "email": "user@example.com",
        }
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 201

    def test_create_painpoint_empty_email_allowed(self, client: TestClient):
        payload = {
            "description": "Valid description here",
            "email": "",
        }
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 201

    def test_create_painpoint_defaults(self, client: TestClient):
        payload = {"description": "Minimum required description"}
        response = client.post("/api/painpoints", json=payload)
        assert response.status_code == 201


class TestListPainPoints:
    """Tests for listing pain points."""

    def test_list_empty(self, client: TestClient):
        response = client.get("/api/painpoints")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "count" in data
        assert data["count"] == 0

    def test_list_after_create(self, client: TestClient):
        # Create a painpoint
        client.post("/api/painpoints", json={
            "description": "Test description for listing",
            "severity": 3,
        })

        response = client.get("/api/painpoints")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["description"] == "Test description for listing"


class TestInsights:
    """Tests for insights endpoint."""

    def test_insights_empty(self, client: TestClient):
        response = client.get("/api/insights")
        assert response.status_code == 200
        data = response.json()
        assert "by_area" in data
        assert "top_keywords" in data
        assert "total_reports" in data
        assert data["total_reports"] == 0

    def test_insights_with_data(self, client: TestClient):
        # Create some painpoints
        for area in ["product", "product", "billing"]:
            client.post("/api/painpoints", json={
                "description": f"Description for {area} area with keywords",
                "area": area,
                "severity": 3,
            })

        response = client.get("/api/insights")
        assert response.status_code == 200
        data = response.json()
        assert data["total_reports"] == 3
        assert len(data["by_area"]) >= 1
        # Product should be first (2 entries)
        assert data["by_area"][0]["area"] == "product"
        assert data["by_area"][0]["count"] == 2


class TestStaticFiles:
    """Tests for static file serving."""

    def test_index_html_served(self, client: TestClient):
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        assert "PainPoints" in response.text
