"""Auth flow and RBAC tests."""


def test_login_success(client, seeded):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@example.com", "password": "Password123!"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["role"] == "analyst"
    assert body["access_token"]


def test_login_invalid_password(client, seeded):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@example.com", "password": "WrongPassword!"},
    )
    assert resp.status_code == 401


def test_login_bad_payload(client):
    resp = client.post("/api/v1/auth/login", json={"email": "not-an-email", "password": "x"})
    assert resp.status_code == 422


def test_protected_endpoint_requires_token(client):
    resp = client.get("/api/v1/analytics/kpis")
    assert resp.status_code == 401


def test_extract_rbac_blocks_viewer(client, seeded, auth_token):
    token = auth_token("viewer@example.com")
    resp = client.get(
        "/api/v1/extracts/encounters.csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


def test_extract_allows_analyst(client, seeded, auth_token):
    token = auth_token("analyst@example.com")
    resp = client.get(
        "/api/v1/extracts/encounters.csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]


def test_me_endpoint(client, seeded, auth_token):
    token = auth_token("admin@example.com")
    resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["role"] == "admin"

