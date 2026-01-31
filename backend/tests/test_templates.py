"""Tests for template and rubric endpoints."""
import pytest


def test_templates_requires_project_context(client, auth_headers):
    """Test templates endpoint requires project context."""
    if not auth_headers:
        return
    response = client.get("/templates", headers=auth_headers)
    # Should fail without X-Project-Id header
    assert response.status_code in [400, 403, 422]


def test_rubrics_requires_project_context(client, auth_headers):
    """Test rubrics endpoint requires project context."""
    if not auth_headers:
        return
    response = client.get("/rubrics", headers=auth_headers)
    # Should fail without X-Project-Id header
    assert response.status_code in [400, 403, 422]


def test_policies_requires_project_context(client, auth_headers):
    """Test policies endpoint requires project context."""
    if not auth_headers:
        return
    response = client.get("/policies", headers=auth_headers)
    # Should fail without X-Project-Id header
    assert response.status_code in [400, 403, 422]


def test_runs_requires_project_context(client, auth_headers):
    """Test runs endpoint requires project context."""
    if not auth_headers:
        return
    response = client.get("/runs", headers=auth_headers)
    # Should fail without X-Project-Id header
    assert response.status_code in [400, 403, 422]
