"""Tests for health and basic endpoints."""

def test_health(client):
    """Test health endpoint returns ok."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True


def test_health_method_not_allowed(client):
    """Test health endpoint rejects POST."""
    response = client.post("/health")
    assert response.status_code == 405
