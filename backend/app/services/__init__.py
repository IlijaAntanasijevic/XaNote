# Services package
from app.services.auth_service import AuthService
from app.services.exercise_service import ExerciseService
from app.services.template_service import TemplateService
from app.services.session_service import SessionService
from app.services.set_service import SetService
from app.services.progression_service import ProgressionService

__all__ = ["AuthService", "ExerciseService", "TemplateService", "SessionService", "SetService", "ProgressionService"]
