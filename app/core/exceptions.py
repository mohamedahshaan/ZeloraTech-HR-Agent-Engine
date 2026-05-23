# Error handling layer: returns safe user-facing error responses.
from fastapi import Request
from fastapi.responses import JSONResponse


class AgentEngineError(Exception):
    """Base exception for controlled application errors."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


async def agent_engine_exception_handler(request: Request, exc: AgentEngineError) -> JSONResponse:
    """Return safe application error responses."""
    return JSONResponse(status_code=exc.status_code, content={"error": exc.message})


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a safe response without exposing Python stack traces."""
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong while processing your request. Please try again."},
    )
