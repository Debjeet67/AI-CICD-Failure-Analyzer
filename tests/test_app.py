from fastapi.testclient import TestClient
from app.main import app
from app.analyzer import extract_errors, analyze_log

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_project_info():
    response = client.get("/api/info")
    assert response.status_code == 200
    assert response.json()["ai_provider"] == "Google Gemini"


def test_extract_errors():
    logs = """
    Starting Jenkins pipeline...
    Installing dependencies...
    ERROR: Package installation failed
    Build stopped.
    """

    errors = extract_errors(logs)

    assert len(errors) == 1
    assert "ERROR" in errors[0]


def test_analyze_log_failure():
    logs = "ERROR: Docker image build failed"

    result = analyze_log(logs)

    assert result["status"] == "failure"
    assert len(result["errors"]) == 1


def test_analyze_log_success():
    logs = """
    Starting pipeline...
    Tests passed.
    Docker image built successfully.
    """

    result = analyze_log(logs)

    assert result["status"] == "success"
    assert result["errors"] == []
