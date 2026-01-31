"""Tests for authentication endpoints."""

def test_login_success(client):
    """Test successful login with default admin credentials."""
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data


def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_login_nonexistent_user(client):
    """Test login with non-existent user."""
    response = client.post(
        "/auth/login",
        data={"username": "nonexistent", "password": "password"}
    )
    assert response.status_code == 401


def test_me_authenticated(client, auth_headers):
    """Test /auth/me endpoint with valid token."""
    if not auth_headers:
        return  # Skip if no auth
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "username" in data


def test_me_unauthenticated(client):
    """Test /auth/me endpoint without token."""
    response = client.get("/auth/me")
    assert response.status_code == 401
