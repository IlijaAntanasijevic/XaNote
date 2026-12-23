"""
Pydantic models for data validation and serialization.
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from pydantic_core import PydanticCustomError


class SessionStatus(str, Enum):
    """Workout session status enumeration."""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# User Models
class UserBase(BaseModel):
    """Base user model."""
    email: EmailStr


class UserCreate(UserBase):
    """User creation model."""
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserLogin(BaseModel):
    """User login model."""
    email: EmailStr
    password: str


class User(UserBase):
    """User model with all fields."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Exercise Models
class ExerciseBase(BaseModel):
    """Base exercise model."""
    name: str = Field(..., min_length=1, max_length=255, description="Exercise name")

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        """Validate that name is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Exercise name cannot be empty or whitespace only")
        return v.strip()


class ExerciseCreate(ExerciseBase):
    """Exercise creation model."""
    pass


class ExerciseUpdate(ExerciseBase):
    """Exercise update model."""
    pass


class Exercise(ExerciseBase):
    """Exercise model with all fields."""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Workout Template Models
class WorkoutTemplateBase(BaseModel):
    """Base workout template model."""
    name: str = Field(..., min_length=1, max_length=255, description="Template name")

    @field_validator('name')
    @classmethod
    def field_not_empty(cls, v: str) -> str:
        """Validate that field is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace only")
        return v.strip()


class WorkoutTemplateCreate(WorkoutTemplateBase):
    """Workout template creation model."""
    pass


class WorkoutTemplateUpdate(WorkoutTemplateBase):
    """Workout template update model."""
    pass


class WorkoutTemplate(WorkoutTemplateBase):
    """Workout template model with all fields."""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Template Exercise Models
class TemplateExerciseBase(BaseModel):
    """Base template exercise model."""
    template_id: UUID
    exercise_id: UUID
    order_index: int = Field(..., ge=0, description="Exercise order in template (0-indexed)")


class TemplateExerciseCreate(TemplateExerciseBase):
    """Template exercise creation model."""
    pass


class TemplateExercise(TemplateExerciseBase):
    """Template exercise model with all fields."""
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Workout Session Models
class WorkoutSessionBase(BaseModel):
    """Base workout session model."""
    template_id: Optional[UUID] = None
    status: SessionStatus = SessionStatus.ACTIVE


class WorkoutSessionCreate(BaseModel):
    """Workout session creation model."""
    template_id: UUID


class WorkoutSessionUpdate(BaseModel):
    """Workout session update model."""
    status: Optional[SessionStatus] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=1000, description="Empty text removes the note")
    template_id: Optional[UUID] = Field(None, description="Template the session is shown under")


class WorkoutSession(WorkoutSessionBase):
    """Workout session model with all fields."""
    id: UUID
    user_id: UUID
    started_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Session Exercise Models
class SessionExerciseBase(BaseModel):
    """Base session exercise model."""
    session_id: UUID
    exercise_id: UUID
    order_index: int = Field(..., ge=0, description="Exercise order in session (0-indexed)")
    needs_progression: bool = False
    suggested_weight: Optional[Decimal] = Field(None, ge=0, decimal_places=2, description="Suggested weight for next session")
    progression_reason: Optional[str] = Field(None, max_length=500, description="Reason for progression suggestion")

    @field_validator('suggested_weight')
    @classmethod
    def validate_suggested_weight(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate suggested weight if provided."""
        if v is not None:
            if v < 0:
                raise ValueError("Suggested weight must be non-negative")
            if v.as_tuple().exponent < -2:
                raise ValueError("Suggested weight can have at most 2 decimal places")
        return v


class SessionExerciseCreate(SessionExerciseBase):
    """Session exercise creation model."""
    pass


class SessionExerciseUpdate(BaseModel):
    """Session exercise update model."""
    needs_progression: Optional[bool] = None
    suggested_weight: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    progression_reason: Optional[str] = Field(None, max_length=500)

    @field_validator('suggested_weight')
    @classmethod
    def validate_suggested_weight(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate suggested weight if provided."""
        if v is not None:
            if v < 0:
                raise ValueError("Suggested weight must be non-negative")
            if v.as_tuple().exponent < -2:
                raise ValueError("Suggested weight can have at most 2 decimal places")
        return v


class SessionExerciseEdit(BaseModel):
    """What the user can change on an exercise in a session."""
    notes: Optional[str] = Field(None, max_length=1000, description="Empty text removes the note")
    exercise_id: Optional[UUID] = Field(None, description="Exercise to replace this one with")

    @model_validator(mode='after')
    def validate_not_empty(self) -> 'SessionExerciseEdit':
        """Validate that there is something to change."""
        if self.notes is None and self.exercise_id is None:
            raise PydanticCustomError("nothing_to_change", "Send a note or an exercise")
        return self


class SessionExerciseAdd(BaseModel):
    """Exercise to add to a session that is under way."""
    exercise_id: UUID
    after_id: Optional[UUID] = Field(None, description="Session exercise it goes after, the last one when missing")


class SessionExercise(SessionExerciseBase):
    """Session exercise model with all fields."""
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Exercise Set Models
class ExerciseSetBase(BaseModel):
    """Base exercise set model."""
    session_exercise_id: UUID
    set_number: int = Field(..., ge=1, description="Set number (1-indexed)")
    weight: Decimal = Field(..., ge=0, decimal_places=2, description="Weight in kg or lbs")
    reps: int = Field(..., ge=0, description="Number of repetitions")

    @field_validator('weight')
    @classmethod
    def validate_weight(cls, v: Decimal) -> Decimal:
        """Validate weight is non-negative and has max 2 decimal places."""
        if v < 0:
            raise ValueError("Weight must be non-negative")
        # Ensure max 2 decimal places
        if v.as_tuple().exponent < -2:
            raise ValueError("Weight can have at most 2 decimal places")
        return v

    @field_validator('reps')
    @classmethod
    def validate_reps(cls, v: int) -> int:
        """Validate reps is non-negative."""
        if v < 0:
            raise ValueError("Reps must be non-negative")
        return v


class ExerciseSetCreate(ExerciseSetBase):
    """Exercise set creation model."""
    pass


class ExerciseSetUpdate(BaseModel):
    """Exercise set update model."""
    weight: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    reps: Optional[int] = Field(None, ge=0)

    @field_validator('weight')
    @classmethod
    def validate_weight(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate weight if provided."""
        if v is not None:
            if v < 0:
                raise ValueError("Weight must be non-negative")
            if v.as_tuple().exponent < -2:
                raise ValueError("Weight can have at most 2 decimal places")
        return v

    @field_validator('reps')
    @classmethod
    def validate_reps(cls, v: Optional[int]) -> Optional[int]:
        """Validate reps if provided."""
        if v is not None and v < 0:
            raise ValueError("Reps must be non-negative")
        return v


class ExerciseSet(ExerciseSetBase):
    """Exercise set model with all fields."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
