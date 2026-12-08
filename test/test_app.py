
import sys
from pathlib import Path

# Add the main project folder to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200


def test_tasks_endpoint():
    response = client.get("/tasks")
    assert response.status_code == 200


def test_notes_endpoint():
    response = client.get("/notes")
    assert response.status_code == 200


def test_history_endpoint():
    response = client.get("/history")
    assert response.status_code == 200
