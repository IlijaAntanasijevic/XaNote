"""
Progress service for managing workout history and progress tracking.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from supabase import Client

from app.repositories.session_repository import SessionRepository
from app.database import get_supabase_client
from app.repositories.exercise_repository import ExerciseRepository


class ProgressService:
    """
    Service for handling progress tracking and workout history.
    
    Provides:
    - Session history retrieval with reverse chronological ordering
    - Session detail retrieval
    - Exercise filtering
    - Exercise progression data aggregation
    """
    
    def __init__(self, client: Optional[Client] = None, access_token: Optional[str] = None):
        """
        Initialize ProgressService.
        
        Args:
            client: Optional Supabase client. If not provided, repositories create one.
            access_token: Optional JWT access token for RLS-enabled operations.
        """
        if client is None and access_token:
            client = get_supabase_client(access_token)
        self.session_repository = SessionRepository(client)
        self.exercise_repository = ExerciseRepository(client)
        self.client = client or self.session_repository.client
    
    async def get_session_history(
        self, 
        user_id: UUID,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve workout session history in reverse chronological order.
        
        Returns all completed sessions ordered by most recent first.
        
        Args:
            user_id: UUID of the user
            limit: Optional limit on number of sessions to return
            
        Returns:
            List of dictionaries containing completed sessions ordered by date (most recent first)
            
        Validates: Requirements 6.1
        """
        # Get completed sessions in reverse chronological order
        # Template info is now fetched in a single query (no N+1 problem)
        sessions = self.session_repository.get_completed_sessions(
            user_id, 
            order_by_recent=True
        )
        
        # Apply limit if specified
        if limit is not None and limit > 0:
            sessions = sessions[:limit]
        
        return sessions
    
    async def get_session_detail(
        self, 
        session_id: UUID, 
        user_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve detailed information for a specific workout session.
        
        Returns the session with all exercises, sets, weights, and reps.
        
        Args:
            session_id: UUID of the session
            user_id: UUID of the user (for data isolation)
            
        Returns:
            Dict containing complete session details with exercises and sets, or None if not found
            
        Validates: Requirements 6.2
        """
        # Get session with exercises and sets
        session = self.session_repository.get_session_with_exercises(session_id, user_id)
        
        if not session:
            return None
        
        # Enrich exercises with full exercise details
        if session.get("exercises"):
            for session_exercise in session["exercises"]:
                # The exercise data is already included via the join
                # Just ensure sets are ordered by set_number
                if session_exercise.get("exercise_sets"):
                    session_exercise["exercise_sets"] = sorted(
                        session_exercise["exercise_sets"],
                        key=lambda s: s.get("set_number", 0)
                    )
        
        return session
    
    async def get_sessions_by_exercise(
        self, 
        user_id: UUID, 
        exercise_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all completed sessions containing a specific exercise.
        
        Filters workout history to show only sessions that include the specified exercise.
        
        Args:
            user_id: UUID of the user
            exercise_id: UUID of the exercise to filter by
            
        Returns:
            List of dictionaries containing sessions that include the exercise
            
        Validates: Requirements 6.3
        """
        # Use a single query with JOIN to get sessions containing this exercise
        # This is much faster than the N+1 approach
        query = (
            self.client.table("workout_sessions")
            .select("*, workout_templates(name, training_day)")
            .eq("user_id", str(user_id))
            .eq("status", "completed")
            .order("started_at", desc=True)
        )
        response = query.execute()
        
        if not response.data:
            return []
        
        # Get all session IDs that contain this exercise in a single query
        session_ids = [s["id"] for s in response.data]
        sessions_with_exercise_query = (
            self.client.table("session_exercises")
            .select("session_id")
            .eq("exercise_id", str(exercise_id))
            .in_("session_id", session_ids)
        )
        sessions_with_exercise_response = sessions_with_exercise_query.execute()
        
        # Create a set of session IDs that contain this exercise
        matching_session_ids = {
            item["session_id"] 
            for item in sessions_with_exercise_response.data
        } if sessions_with_exercise_response.data else set()
        
        # Filter and flatten the results
        filtered_sessions = []
        for session in response.data:
            if session["id"] in matching_session_ids:
                # Flatten template data
                if session.get("workout_templates"):
                    session["template_name"] = session["workout_templates"].get("name")
                    session["training_day"] = session["workout_templates"].get("training_day")
                    del session["workout_templates"]
                filtered_sessions.append(session)
        
        return filtered_sessions
    
    async def get_exercise_progression_data(
        self, 
        user_id: UUID, 
        exercise_id: UUID
    ) -> Dict[str, Any]:
        """
        Retrieve progression data for a specific exercise.
        
        Returns all sessions containing the exercise with weight and rep data,
        ordered chronologically to show progression over time.
        
        Args:
            user_id: UUID of the user
            exercise_id: UUID of the exercise
            
        Returns:
            Dict containing exercise info and progression data:
            {
                "exercise": {...},
                "progression": [
                    {
                        "session_id": UUID,
                        "session_date": datetime,
                        "sets": [{"set_number": int, "weight": Decimal, "reps": int}, ...]
                    },
                    ...
                ]
            }
            
        Validates: Requirements 6.4
        """
        # Get exercise details
        exercise = self.exercise_repository.get_exercise_by_id(exercise_id, user_id)
        
        if not exercise:
            return {
                "exercise": None,
                "progression": []
            }
        
        # Get all completed sessions in chronological order (oldest first for progression view)
        all_sessions = self.session_repository.get_completed_sessions(
            user_id, 
            order_by_recent=False
        )
        
        # Build progression data - optimize with fewer queries
        progression = []
        
        if not all_sessions:
            return {
                "exercise": exercise,
                "progression": progression
            }
        
        # Get all session IDs
        session_ids = [s["id"] for s in all_sessions]
        
        # Get all session_exercises for this exercise across all sessions in one query
        session_exercises_query = (
            self.client.table("session_exercises")
            .select("id, session_id")
            .eq("exercise_id", str(exercise_id))
            .in_("session_id", session_ids)
        )
        session_exercises_response = session_exercises_query.execute()
        
        if not session_exercises_response.data:
            return {
                "exercise": exercise,
                "progression": progression
            }
        
        # Create a mapping of session_id to session_exercise_id
        session_to_exercise = {
            item["session_id"]: item["id"]
            for item in session_exercises_response.data
        }
        
        # Get all sets for these session_exercises in one query
        session_exercise_ids = [item["id"] for item in session_exercises_response.data]
        sets_query = (
            self.client.table("exercise_sets")
            .select("*")
            .in_("session_exercise_id", session_exercise_ids)
            .order("set_number")
        )
        sets_response = sets_query.execute()
        
        # Group sets by session_exercise_id
        sets_by_session_exercise = {}
        if sets_response.data:
            for set_data in sets_response.data:
                se_id = set_data["session_exercise_id"]
                if se_id not in sets_by_session_exercise:
                    sets_by_session_exercise[se_id] = []
                sets_by_session_exercise[se_id].append({
                    "set_number": set_data["set_number"],
                    "weight": set_data["weight"],
                    "reps": set_data["reps"]
                })
        
        # Build progression entries
        for session in all_sessions:
            session_id = session["id"]
            if session_id in session_to_exercise:
                session_exercise_id = session_to_exercise[session_id]
                sets = sets_by_session_exercise.get(session_exercise_id, [])
                
                if sets:
                    progression_entry = {
                        "session_id": str(session_id),
                        "session_date": session["started_at"],
                        "completed_at": session.get("completed_at"),
                        "sets": sets
                    }
                    progression.append(progression_entry)
        
        return {
            "exercise": exercise,
            "progression": progression
        }
    
    async def get_last_template_workout(
        self, 
        user_id: UUID, 
        template_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Get the last completed workout for a specific template.
        
        Returns exercise data with sets from the most recent completed session
        using this template, useful for auto-populating weights/reps.
        
        Args:
            user_id: UUID of the user
            template_id: UUID of the template
            
        Returns:
            Dict mapping exercise_id to list of sets from last workout:
            {
                "exercise_id_1": {
                    "sets": [
                        {"set_number": 1, "weight": 50, "reps": 10},
                        {"set_number": 2, "weight": 55, "reps": 8}
                    ]
                },
                "exercise_id_2": {...}
            }
            Returns None if no previous workout found
        """
        # Get the most recent completed session for this template
        all_sessions = self.session_repository.get_completed_sessions(
            user_id, 
            order_by_recent=True
        )
        
        # Filter for this template
        template_sessions = [
            s for s in all_sessions 
            if s.get("template_id") == str(template_id)
        ]
        
        if not template_sessions:
            return None
        
        # Get the most recent one
        last_session = template_sessions[0]
        session_id = UUID(last_session["id"])
        
        # Get all exercises and their sets from this session
        query = (
            self.client.table("session_exercises")
            .select("id, exercise_id")
            .eq("session_id", str(session_id))
            .order("order_index")
        )
        response = query.execute()
        
        if not response.data:
            return None
        
        result = {}
        
        for session_exercise in response.data:
            exercise_id = session_exercise["exercise_id"]
            session_exercise_id = session_exercise["id"]
            
            # Get sets for this exercise
            sets_query = (
                self.client.table("exercise_sets")
                .select("*")
                .eq("session_exercise_id", str(session_exercise_id))
                .order("set_number")
            )
            sets_response = sets_query.execute()
            
            if sets_response.data:
                result[exercise_id] = {
                    "sets": [
                        {
                            "set_number": set_data["set_number"],
                            "weight": float(set_data["weight"]),
                            "reps": int(set_data["reps"])
                        }
                        for set_data in sets_response.data
                    ]
                }
        
        return result
    
    async def get_progress_summary(self, user_id: UUID) -> Dict[str, Any]:
        """
        Get an overall progress summary for the user.
        
        Provides high-level statistics about workout history.
        
        Args:
            user_id: UUID of the user
            
        Returns:
            Dict containing summary statistics:
            {
                "total_sessions": int,
                "total_exercises": int,
                "recent_sessions": List[Dict],
                "most_frequent_exercises": List[Dict]
            }
        """
        # Get total completed sessions count
        total_sessions = self.session_repository.count_sessions(user_id, status="completed")
        
        # Get total exercises count
        all_exercises = self.exercise_repository.get_all_exercises(user_id)
        total_exercises = len(all_exercises)
        
        # Get recent sessions (last 5)
        recent_sessions = await self.get_session_history(user_id, limit=5)
        
        # Get most frequent exercises (exercises used in most sessions)
        # Query to count exercise usage across sessions
        query = (
            self.client.table("session_exercises")
            .select("exercise_id, exercises(name)")
            .in_(
                "session_id",
                [
                    str(s["id"]) 
                    for s in self.session_repository.get_completed_sessions(user_id)
                ]
            )
        )
        response = query.execute()
        
        # Count exercise frequency
        exercise_counts = {}
        if response.data:
            for item in response.data:
                exercise_id = item["exercise_id"]
                exercise_name = item.get("exercises", {}).get("name", "Unknown")
                
                if exercise_id not in exercise_counts:
                    exercise_counts[exercise_id] = {
                        "exercise_id": exercise_id,
                        "exercise_name": exercise_name,
                        "count": 0
                    }
                exercise_counts[exercise_id]["count"] += 1
        
        # Sort by count and get top 5
        most_frequent = sorted(
            exercise_counts.values(),
            key=lambda x: x["count"],
            reverse=True
        )[:5]
        
        return {
            "total_sessions": total_sessions,
            "total_exercises": total_exercises,
            "recent_sessions": recent_sessions,
            "most_frequent_exercises": most_frequent
        }
