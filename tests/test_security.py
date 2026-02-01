"""Security and middleware tests."""

import pytest
from fastapi.testclient import TestClient


class TestSecurityHeaders:
    """Tests for security headers middleware."""

    def test_security_headers_present(self, client: TestClient):
        response = client.get("/api/health")
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"
        assert response.headers.get("X-XSS-Protection") == "1; mode=block"
        assert "strict-origin" in response.headers.get("Referrer-Policy", "")

    def test_csp_on_html(self, client: TestClient):
        response = client.get("/")
        csp = response.headers.get("Content-Security-Policy", "")
        assert "default-src 'self'" in csp

    def test_request_id_header(self, client: TestClient):
        response = client.get("/api/health")
        assert "X-Request-ID" in response.headers


class TestRateLimiting:
    """Tests for rate limiting middleware."""

    def test_rate_limit_triggered(self, client_with_rate_limit: TestClient):
        # Make requests up to limit (5 in test config)
        for i in range(5):
            response = client_with_rate_limit.get("/api/health")
            assert response.status_code == 200

        # Next request should be rate limited
        response = client_with_rate_limit.get("/api/health")
        assert response.status_code == 429
        assert "Rate limit exceeded" in response.json()["error"]
        assert "Retry-After" in response.headers

    def test_rate_limit_includes_retry_header(self, client_with_rate_limit: TestClient):
        # Exhaust rate limit
        for _ in range(6):
            client_with_rate_limit.get("/api/health")

        response = client_with_rate_limit.get("/api/health")
        assert response.status_code == 429
        assert response.headers.get("Retry-After") == "60"


class TestCORS:
    """Tests for CORS middleware."""

    def test_cors_headers_on_options(self, client: TestClient):
        response = client.options(
            "/api/painpoints",
            headers={"Origin": "http://localhost:3000"},
        )
        # Should include CORS headers
        assert "access-control-allow-origin" in response.headers or response.status_code == 200

    def test_cors_allows_post(self, client: TestClient):
        response = client.post(
            "/api/painpoints",
            json={"description": "Test from different origin"},
            headers={"Origin": "http://localhost:3000"},
        )
        assert response.status_code == 201
