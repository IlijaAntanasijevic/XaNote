"""
Tests for Pydantic models validation.
"""
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models import (
    Exercise,
    ExerciseCreate,
    ExerciseSet,
    ExerciseSetCreate,
    ExerciseSetUpdate,
    SessionExercise,
    SessionExerciseCreate,
    SessionStatus,
    TemplateExercise,
    TemplateExerciseCreate,
    UserCreate,
    WorkoutSession,
    WorkoutSessionCreate,
    WorkoutTemplate,
    WorkoutTemplateCreate,
)


class TestUserModels:
    """Test user model validation."""

    def test_user_create_valid(self):
        """Test creating a valid user."""
        user = UserCreate(email="test@example.com", password="password123")
        assert user.email == "test@example.com"
        assert user.password == "password123"

    def test_user_create_invalid_email(self):
        """Test user creation with invalid email."""
        with pytest.raises(ValidationError):
            UserCreate(email="invalid-email", password="password123")

    def test_user_create_short_password(self):
        """Test user creation with short password."""
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="short")


class TestExerciseModels:
    """Test exercise model validation."""

    def test_exercise_create_valid(self):
        """Test creating a valid exercise."""
        exercise = ExerciseCreate(name="Bench Press")
        assert exercise.name == "Bench Press"

    def test_exercise_create_empty_name(self):
        """Test exercise creation with empty name."""
        with pytest.raises(ValidationError):
            ExerciseCreate(name="")

    def test_exercise_create_whitespace_name(self):
        """Test exercise creation with whitespace-only name."""
        with pytest.raises(ValidationError):
            ExerciseCreate(name="   ")

    def test_exercise_create_strips_whitespace(self):
        """Test exercise creation strips leading/trailing whitespace."""
        exercise = ExerciseCreate(name="  Bench Press  ")
        assert exercise.name == "Bench Press"


class TestWorkoutTemplateModels:
    """Test workout template model validation."""

    def test_template_create_valid(self):
        """Test creating a valid workout template."""
        template = WorkoutTemplateCreate(name="Push Day", training_day="Monday")
        assert template.name == "Push Day"
        assert template.training_day == "Monday"

    def test_template_create_empty_name(self):
        """Test template creation with empty name."""
        with pytest.raises(ValidationError):
            WorkoutTemplateCreate(name="", training_day="Monday")

    def test_template_create_empty_training_day(self):
        """Test template creation with empty training day."""
        with pytest.raises(ValidationError):
            WorkoutTemplateCreate(name="Push Day", training_day="")

    def test_template_create_strips_whitespace(self):
        """Test template creation strips whitespace."""
        template = WorkoutTemplateCreate(name="  Push Day  ", training_day="  Monday  ")
        assert template.name == "Push Day"
        assert template.training_day == "Monday"


class TestTemplateExerciseModels:
    """Test template exercise model validation."""

    def test_template_exercise_create_valid(self):
        """Test creating a valid template exercise."""
        template_id = uuid4()
        exercise_id = uuid4()
        te = TemplateExerciseCreate(
            template_id=template_id,
            exercise_id=exercise_id,
            order_index=0
        )
        assert te.template_id == template_id
        assert te.exercise_id == exercise_id
        assert te.order_index == 0

    def test_template_exercise_negative_order(self):
        """Test template exercise with negative order."""
        with pytest.raises(ValidationError):
            TemplateExerciseCreate(
                template_id=uuid4(),
                exercise_id=uuid4(),
                order_index=-1
            )


class TestWorkoutSessionModels:
    """Test workout session model validation."""

    def test_session_create_valid(self):
        """Test creating a valid workout session."""
        template_id = uuid4()
        session = WorkoutSessionCreate(template_id=template_id)
        assert session.template_id == template_id

    def test_session_status_enum(self):
        """Test session status enum values."""
        assert SessionStatus.ACTIVE == "active"
        assert SessionStatus.COMPLETED == "completed"
        assert SessionStatus.CANCELLED == "cancelled"


class TestSessionExerciseModels:
    """Test session exercise model validation."""

    def test_session_exercise_create_valid(self):
        """Test creating a valid session exercise."""
        session_id = uuid4()
        exercise_id = uuid4()
        se = SessionExerciseCreate(
            session_id=session_id,
            exercise_id=exercise_id,
            order_index=0,
            needs_progression=False
        )
        assert se.session_id == session_id
        assert se.exercise_id == exercise_id
        assert se.order_index == 0
        assert se.needs_progression is False

    def test_session_exercise_negative_order(self):
        """Test session exercise with negative order."""
        with pytest.raises(ValidationError):
            SessionExerciseCreate(
                session_id=uuid4(),
                exercise_id=uuid4(),
                order_index=-1
            )


class TestExerciseSetModels:
    """Test exercise set model validation."""

    def test_exercise_set_create_valid(self):
        """Test creating a valid exercise set."""
        session_exercise_id = uuid4()
        exercise_set = ExerciseSetCreate(
            session_exercise_id=session_exercise_id,
            set_number=1,
            weight=Decimal("100.50"),
            reps=10
        )
        assert exercise_set.session_exercise_id == session_exercise_id
        assert exercise_set.set_number == 1
        assert exercise_set.weight == Decimal("100.50")
        assert exercise_set.reps == 10

    def test_exercise_set_negative_weight(self):
        """Test exercise set with negative weight."""
        with pytest.raises(ValidationError):
            ExerciseSetCreate(
                session_exercise_id=uuid4(),
                set_number=1,
                weight=Decimal("-10.0"),
                reps=10
            )

    def test_exercise_set_negative_reps(self):
        """Test exercise set with negative reps."""
        with pytest.raises(ValidationError):
            ExerciseSetCreate(
                session_exercise_id=uuid4(),
                set_number=1,
                weight=Decimal("100.0"),
                reps=-5
            )

    def test_exercise_set_zero_set_number(self):
        """Test exercise set with zero set number."""
        with pytest.raises(ValidationError):
            ExerciseSetCreate(
                session_exercise_id=uuid4(),
                set_number=0,
                weight=Decimal("100.0"),
                reps=10
            )

    def test_exercise_set_too_many_decimals(self):
        """Test exercise set with too many decimal places."""
        with pytest.raises(ValidationError):
            ExerciseSetCreate(
                session_exercise_id=uuid4(),
                set_number=1,
                weight=Decimal("100.123"),
                reps=10
            )

    def test_exercise_set_update_valid(self):
        """Test updating exercise set with valid data."""
        update = ExerciseSetUpdate(weight=Decimal("105.50"), reps=12)
        assert update.weight == Decimal("105.50")
        assert update.reps == 12

    def test_exercise_set_update_partial(self):
        """Test partial update of exercise set."""
        update = ExerciseSetUpdate(weight=Decimal("105.50"))
        assert update.weight == Decimal("105.50")
        assert update.reps is None

    def test_exercise_set_update_negative_weight(self):
        """Test exercise set update with negative weight."""
        with pytest.raises(ValidationError):
            ExerciseSetUpdate(weight=Decimal("-10.0"))
