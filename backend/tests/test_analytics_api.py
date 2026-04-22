"""Integration tests for the analytics HTTP endpoints."""


def test_kpis_endpoint(client, seeded, auth_token):
    token = auth_token("viewer@example.com")
    resp = client.get("/api/v1/analytics/kpis", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_visits"] == 1
    assert body["denied_claims_pct"] == 50.0


def test_payer_mix_endpoint(client, seeded, auth_token):
    token = auth_token("viewer@example.com")
    resp = client.get("/api/v1/analytics/payer-mix", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert any(r["payer_name"] == "Medicare" for r in data)


def test_kpis_with_invalid_date(client, seeded, auth_token):
    token = auth_token("viewer@example.com")
    resp = client.get(
        "/api/v1/analytics/kpis?start_date=not-a-date",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


def test_extract_masking_for_viewer_denied(client, seeded, auth_token):
    # Viewers can't even download the extract
    token = auth_token("viewer@example.com")
    resp = client.get(
        "/api/v1/extracts/encounters.csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


def test_extract_csv_contents_for_analyst(client, seeded, auth_token):
    token = auth_token("analyst@example.com")
    resp = client.get(
        "/api/v1/extracts/encounters.csv?limit=10",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    body = resp.text
    assert "encounter_id" in body
    assert "Jane Doe" in body

