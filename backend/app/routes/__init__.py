# Routes package
from app.routes.auth import router as auth_router
from app.routes.exercises import router as exercises_router
from app.routes.templates import router as templates_router
from app.routes.sessions import router as sessions_router
from app.routes.progress import router as progress_router

__all__ = ["auth_router", "exercises_router", "templates_router", "sessions_router", "progress_router"]
