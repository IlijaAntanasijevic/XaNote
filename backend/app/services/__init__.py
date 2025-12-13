# Services package
from app.services.auth_service import AuthService
from app.services.exercise_service import ExerciseService
from app.services.template_service import TemplateService
from app.services.session_service import SessionService
from app.services.set_service import SetService
from app.services.progression_service import ProgressionService
from app.services.progress_service import ProgressService
from app.services.email_service import EmailService
from app.services.container import ServiceContainer, get_service_container, initialize_service_container, shutdown_service_container

__all__ = [
    "AuthService", "ExerciseService", "TemplateService", "SessionService", 
    "SetService", "ProgressionService", "ProgressService", "EmailService",
    "ServiceContainer", "get_service_container", "initialize_service_container", "shutdown_service_container"
]
