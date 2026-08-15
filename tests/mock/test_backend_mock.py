import sys
import os
import pytest
from fastapi.testclient import TestClient

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from backend.backend import app

client = TestClient(app)

def test_api_route_with_mocked_service(mocker):
    """Test that our endpoint routes process correctly by mocking out the service loop layer."""
    
    # 1. Define a fast, clean fake generator function for the backend logic
    async def mock_generate_chunks(prompt: str):
        yield {"event": "token", "data": '{"token": "Mocked AI answer"}'}
        yield {"event": "close", "data": '{"status": "done"}'}

    # 2. Intercept the slow generator inside backend.service before route executes
    mocker.patch(
        "backend.service.LLMStreamService.generate_starlette_chunks", 
        side_effect=mock_generate_chunks
    )

    # 3. Send a live POST request to our API endpoint testing client context
    response = client.post("/api/chat-starlette", json={"prompt": "What is the capital of Canada?"})
    
    # 4. Assertions: Route connects safely with full 200 OK headers
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    
    # Verify the incoming chunk text contains the exact string inside our mock dictionary
    assert "Mocked AI answer" in response.text
