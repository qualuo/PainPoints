"""Pytest configuration and fixtures."""

import asyncio
import importlib
import sys
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


def reload_app_modules():
    """Reload all app modules to get fresh state."""
    # Remove cached modules
    modules_to_remove = [key for key in sys.modules if key.startswith('app')]
    for mod in modules_to_remove:
        del sys.modules[mod]


@pytest.fixture(scope="function")
def test_db_path(tmp_path: Path) -> Path:
    """Create a temporary database path."""
    return tmp_path / "test_painpoints.db"


@pytest.fixture(scope="function")
def client(test_db_path: Path, monkeypatch) -> Generator[TestClient, None, None]:
    """Create test client with isolated database."""
    # Reload modules to get fresh state
    reload_app_modules()

    # Override settings
    monkeypatch.setenv("DB_PATH", str(test_db_path))
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    monkeypatch.setenv("LOG_JSON", "false")

    # Import fresh app
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    reload_app_modules()


@pytest.fixture(scope="function")
def client_with_rate_limit(test_db_path: Path, monkeypatch) -> Generator[TestClient, None, None]:
    """Create test client with rate limiting enabled."""
    reload_app_modules()

    monkeypatch.setenv("DB_PATH", str(test_db_path))
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("RATE_LIMIT_REQUESTS", "5")
    monkeypatch.setenv("RATE_LIMIT_WINDOW", "60")
    monkeypatch.setenv("LOG_JSON", "false")

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    reload_app_modules()
