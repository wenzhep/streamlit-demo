import sys
import os
import pytest

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from fastapi.testclient import TestClient
from backend.backend import app

client = TestClient(app)

def test_api_empty_prompt_validation():
    """Test that our global Pydantic/FastAPI layer blocks empty prompts before streaming."""
    # 🌟 FIX: No async loop boilerplate needed. The test runs instantly and safely!
    response = client.post("/api/chat-starlette", json={"prompt": "   "})
    
    # Assert that our global validator middleware triggers a 400 Bad Request
    assert response.status_code == 400
    assert response.json()["success"] is False
    assert "Prompt must not be empty" in response.json()["detail"]

def test_api_valid_payload_status():
    """Test that a valid payload initializes an SSE stream response correctly."""
    response = client.post("/api/chat-starlette", json={"prompt": "Hello AI"})
    
    # Verify it acknowledges connection with a 200 OK and correct headers
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
