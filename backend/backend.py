# backend/backend.py
import sys
import os
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError  
import uvicorn

from backend.latency_tracker_middleware import LatencyTrackerMiddleware
from backend.custom_header_middleware import CustomHeaderMiddleware

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import BACKEND_HOST, BACKEND_PORT
from backend.routes import router as sse_router

app = FastAPI(title="Unified SSE Architecture Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    CustomHeaderMiddleware,
)

app.add_middleware(
    LatencyTrackerMiddleware,
)

# 🌟 NEW GLOBAL HANDLER: Catches the 422 validation and rewrites it to 400
@app.exception_handler(RequestValidationError)
async def global_request_validation_handler(request: Request, exc: RequestValidationError):
    """
    Interceptions for Pydantic structural errors.
    Converts default 422 errors into standard 400 Bad Request outputs.
    """
    # Extract the custom inner string text from Pydantic errors if present
    errors = exc.errors()
    error_detail = errors[0].get("msg", "Invalid request parameter parameters.") if errors else str(exc)
    
    # We clean up Pydantic's default "Value error, " prefix text if it exists
    error_detail = error_detail.replace("Value error, ", "")

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,  # 👈 Changes response code to 400!
        content={"success": False, "error_type": "ValidationError", "detail": error_detail}
    )

# Fallback safety net handler
@app.exception_handler(ValueError)
async def global_value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"success": False, "error_type": "ValidationError", "detail": str(exc)}
    )

app.include_router(sse_router)

if __name__ == "__main__":
    uvicorn.run("backend.backend:app", host=BACKEND_HOST, port=BACKEND_PORT, reload=True)
