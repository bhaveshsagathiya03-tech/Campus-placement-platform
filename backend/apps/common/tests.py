import pytest


@pytest.mark.django_db
def test_health_endpoint_reports_ok(client):
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


@pytest.mark.django_db
def test_api_routes_work_without_trailing_slash_and_never_redirect(client):
    for path in ("/api/v1/health", "/api/v1/health/"):
        response = client.get(path)
        assert response.status_code == 200
    assert client.get("/api/v1/me").status_code == 401
