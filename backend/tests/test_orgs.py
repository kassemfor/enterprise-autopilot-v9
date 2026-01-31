"""Tests for organization and project endpoints."""

def test_list_orgs_authenticated(client, auth_headers):
    """Test listing organizations with auth."""
    if not auth_headers:
        return
    response = client.get("/orgs", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_orgs_unauthenticated(client):
    """Test listing organizations without auth."""
    response = client.get("/orgs")
    assert response.status_code == 401


def test_list_projects_authenticated(client, auth_headers):
    """Test listing projects with auth."""
    if not auth_headers:
        return
    response = client.get("/projects", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_projects_unauthenticated(client):
    """Test listing projects without auth."""
    response = client.get("/projects")
    assert response.status_code == 401


def test_create_org_as_admin(client, auth_headers):
    """Test creating an organization as admin."""
    if not auth_headers:
        return
    import uuid
    org_name = f"Test Org {uuid.uuid4().hex[:8]}"
    response = client.post(
        "/orgs/create",
        data={"name": org_name},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "org_id" in data
    assert data["name"] == org_name
