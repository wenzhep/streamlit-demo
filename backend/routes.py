# backend/routes.py
import sys
import os
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import ROUTE_PREFIX, MANUAL_PATH, STARLETTE_PATH
from backend.service import LLMStreamService
from backend.schemas import ChatRequest
from backend.utils import safe_stream_wrapper 

router = APIRouter(prefix=ROUTE_PREFIX)

@router.post(MANUAL_PATH, response_class=StreamingResponse)
async def chat_manual(chat_req: ChatRequest, request: Request):
    raw_gen = LLMStreamService.generate_manual_chunks(chat_req.prompt)
    managed_stream = safe_stream_wrapper(raw_gen, request, is_starlette=False)
    
    return StreamingResponse(managed_stream, media_type="text/event-stream")


@router.post(STARLETTE_PATH, response_class=EventSourceResponse)
async def chat_starlette(chat_req: ChatRequest, request: Request):
    raw_gen = LLMStreamService.ollama_stream_generator(chat_req.prompt)
    managed_stream = safe_stream_wrapper(raw_gen, request, is_starlette=True)

    custom_headers = {
        "X-Accel-Buffering": "no",       
        "Cache-Control": "no-cache, no-transform",
        "Connection": "keep-alive",      
        "Pragma": "no-cache"            
    }

    return EventSourceResponse(managed_stream, headers=custom_headers)
