# Test configuration
import sys
import os

# Add the parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)

@pytest.fixture
def admin_token(client):
    """Get an admin auth token."""
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    if response.status_code == 200:
        return response.json()["access_token"]
    return None

@pytest.fixture
def auth_headers(admin_token):
    """Get authorization headers with admin token."""
    if admin_token:
        return {"Authorization": f"Bearer {admin_token}"}
    return {}
