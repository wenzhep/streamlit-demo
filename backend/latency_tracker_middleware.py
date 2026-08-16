import time
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware

class LatencyTrackerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. Stamp performance timer at entry point
        start_time = time.perf_counter()

        print(f"LatencyTrackerMiddleware: Intercepted request to {request.url.path} at {start_time:.6f} seconds")

        # 2. Await downstream endpoint response generation
        response = await call_next(request)
        
        # 3. Compute structural lifecycle time difference
        process_time = time.perf_counter() - start_time
        
        # 4. Batch update response telemetry parameters
        telemetry_headers = {
            "X-Process-Time-Seconds": f"{process_time:.4f}",
            # Allows frontends running on separate ports to safely parse the value
            "Access-Control-Expose-Headers": "X-Process-Time-Seconds"
        }
        response.headers.update(telemetry_headers)

        print(f"LatencyTrackerMiddleware: Process time for {request.url.path}: {process_time:.4f} seconds") 
        return response