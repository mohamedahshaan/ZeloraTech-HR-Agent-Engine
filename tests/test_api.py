from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_leave_request_pipeline():
    response = client.post("/request", json={"user_id": "u001", "message": "I need leave tomorrow"})
    assert response.status_code == 200
    data = response.json()
    assert data["intent"] == "leave"
    assert data["agent"] == "leave_agent"


def test_clarification_fallback():
    response = client.post("/request", json={"user_id": "u001", "message": "help"})
    assert response.status_code == 200
    data = response.json()
    assert data["intent"] == "clarification"
    assert data["status"] == "needs_clarification"


def test_memory_endpoint():
    response = client.get("/memory/u001")
    assert response.status_code == 200
    assert "stm" in response.json()
    assert "ltm" in response.json()


def test_audit_endpoint():
    response = client.get("/audit")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_compliance_policy_routing():
    response = client.post("/request", json={"user_id": "u010", "message": "What is the company leave policy?"})
    assert response.status_code == 200
    data = response.json()
    assert data["intent"] == "compliance"
    assert data["agent"] == "compliance_agent"
