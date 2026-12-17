from fastapi.testclient import TestClient

VALID = {"name": "Ada", "email": "ada@example.com", "message": "I would like a website."}


def test_contact_created(client: TestClient) -> None:
    response = client.post("/api/contact", json=VALID)
    assert response.status_code == 201
    assert response.json()["status"] == "received"


def test_contact_validation_error(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "email": "not-an-email"})
    assert response.status_code == 422


def test_contact_blank_name_rejected(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "name": "   "})
    assert response.status_code == 422


def test_honeypot_rejected(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "website": "spam.example"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "rejected"


def test_healthz_and_security_headers(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.json()["status"] == "ok"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
