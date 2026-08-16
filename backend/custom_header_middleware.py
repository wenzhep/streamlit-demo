import sys
import os
import json
from fastapi import Request
from fastapi.responses import Response
from starlette.middleware.base import BaseHTTPMiddleware

class CustomHeaderMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        print(f"CustomHeaderMiddleware: Intercepted request to {request.url.path}")

        response = await call_next(request)
        custom_headers = {
                "X-Accel-Buffering": "no",       
                "Cache-Control": "no-cache, no-transform",
                "Connection": "keep-alive",      
                "Pragma": "no-cache"            
            }
        response.headers.update(custom_headers)

        print(f"CustomHeaderMiddleware: response header {response.headers}")
        return response
