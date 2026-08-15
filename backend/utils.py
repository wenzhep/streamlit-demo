# backend/utils.py
import asyncio
import json
from fastapi import Request

async def safe_stream_wrapper(raw_generator, request: Request, is_starlette: bool = False):
    """
    A unified async generator that handles disconnections and mid-stream crashes.
    Safely integrates with FastAPI's dependency injection architecture.
    """
    try:
        async for item in raw_generator:
            # Check if user closed the tab mid-stream
            if await request.is_disconnected():
                print(" Client disconnected early. Stopping generator.")
                break

            if isinstance(item, dict):
                event_type = item.get("event", "token")
                actual_data = item.get("data", "")
            elif isinstance(item, (tuple, list)) and len(item) == 2:
                event_type, actual_data = item
            else:
                event_type = "token"
                actual_data = str(item)

            if not isinstance(actual_data, str):
                try:
                    actual_data = json.dumps(actual_data)
                except Exception:
                    actual_data = str(actual_data)

            yield {
                "event": event_type,
                "data": actual_data    
            }
            
    except asyncio.CancelledError:
        print("🧹 Cleaned up generator allocations safely.")
        
    except Exception as loop_err:
        print(f"💥 Mid-stream loop crash intercepted: {str(loop_err)}")
        error_payload = {"status": "error", "message": "A critical error occurred mid-stream."}
        
        if is_starlette:
            yield {"event": "error", "data": json.dumps(error_payload)}
        else:
            yield f"event: error\ndata: {json.dumps(error_payload)}\n\n"
