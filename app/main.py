# Application entry point: creates FastAPI app, mounts UI, and registers routes.
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api.routes import router
from app.core.config import get_settings
from app.core.exceptions import AgentEngineError, agent_engine_exception_handler, unhandled_exception_handler
from app.db.database import init_db


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Multi-agent HR task routing and memory engine for ZeloraTech assessment.",
    )

    init_db()
    static_dir = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", include_in_schema=False)
    def dashboard() -> FileResponse:
        """Serve the upgraded web dashboard."""
        return FileResponse(static_dir / "index.html")

    app.include_router(router)
    app.add_exception_handler(AgentEngineError, agent_engine_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    return app


app = create_app()
