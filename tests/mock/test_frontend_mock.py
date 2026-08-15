import sys
import os
from unittest.mock import MagicMock
import pytest
import json
from streamlit.testing.v1 import AppTest

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.append(root_dir)

FRONTEND_PATH = os.path.join(root_dir, "frontend")
MAIN_FILE = os.path.join(FRONTEND_PATH, "main.py")

class MockSSEEvent:
    def __init__(self, event: str, data: str):
        self.event = event
        self.data = data

def test_chat_streaming_with_network_mock(mocker):
    """Test the chat input flow by completely mocking out the HTTP streaming connection."""
    
    # 1. Create a dummy asynchronous generator to act as a fake SSE event stream
    #async def mock_aiter_sse(*args, **kwargs):
    #    yield MockSSEEvent("token", json.dumps({"token": "Hello "}))
    #    yield MockSSEEvent("token", json.dumps({"token": "World!"}))
    #    yield MockSSEEvent("close", json.dumps({"status": "done"}))

    mock_raw_sse_frames = [
        "event: token\ndata: {\"token\": \"Hello \"}\n\n",
        "event: token\ndata: {\"token\": \"World! \"}\n\n",
        "event: close\ndata: {\"status\": \"done\"}\n\n"
    ]
    # Encode packets into binary chunks, matching response.iter_bytes() requirements
    mock_bytes_chunks = [frame.encode('utf-8') for frame in mock_raw_sse_frames]

    mock_response = MagicMock()
    mock_response.iter_bytes.return_value = iter(mock_bytes_chunks)

    mock_client = MagicMock()
    mock_client.stream.return_value.__enter__.return_value = mock_response

    mock_patched_client = mocker.patch("httpx.Client")
    mock_patched_client.return_value.__enter__.return_value = mock_client
    
    # 3. Boot up Streamlit AppTest tracking frame on main.py
    at = AppTest.from_file(MAIN_FILE).run()
    
    # 4. Trigger the view switch to land on our Starlette page file
    at.switch_page("2_starlette_sse.py").run()

    # 5. Type a message into the chat widget and press enter to process layout rules
    at.chat_input[0].set_value("Explain quantum physics simply").run()
    
    # 6. Verify outputs: Assert the mock strings were received and updated on screen!
    # It stitches "Hello " and "World!" together inside st.chat_message text containers
    all_chat_text = " ".join([msg.markdown[0].value for msg in at.chat_message if msg.avatar == "assistant"])
    
    assert "Hello World!" in all_chat_text
