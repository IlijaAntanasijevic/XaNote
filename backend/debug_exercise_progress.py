"""
Debug script to check exercise progress data
"""
import asyncio
import os
from dotenv import load_dotenv
from supabase import create_client
from uuid import UUID

load_dotenv()

async def debug_exercise_progress():
    # Get Supabase credentials
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not supabase_url or not supabase_key:
        print("Error: SUPABASE_URL or SUPABASE_SERVICE_KEY not found in .env")
        return
    
    client = create_client(supabase_url, supabase_key)
    
    print("=== Checking Database for Exercise Progress Data ===\n")
    
    # 1. Check completed sessions
    print("1. Checking completed sessions...")
    sessions_response = client.table("workout_sessions").select("*").eq("status", "completed").execute()
    print(f"   Found {len(sessions_response.data)} completed sessions")
    if sessions_response.data:
        for session in sessions_response.data[:3]:  # Show first 3
            print(f"   - Session ID: {session['id']}, Started: {session['started_at']}")
    print()
    
    # 2. Check exercises
    print("2. Checking exercises...")
    exercises_response = client.table("exercises").select("*").execute()
    print(f"   Found {len(exercises_response.data)} exercises")
    if exercises_response.data:
        for exercise in exercises_response.data[:5]:  # Show first 5
            print(f"   - Exercise ID: {exercise['id']}, Name: {exercise['name']}")
    print()
    
    # 3. Check session_exercises
    print("3. Checking session_exercises...")
    session_exercises_response = client.table("session_exercises").select("*").execute()
    print(f"   Found {len(session_exercises_response.data)} session_exercises")
    if session_exercises_response.data:
        for se in session_exercises_response.data[:5]:  # Show first 5
            print(f"   - Session Exercise ID: {se['id']}")
            print(f"     Session ID: {se['session_id']}")
            print(f"     Exercise ID: {se['exercise_id']}")
    print()
    
    # 4. Check exercise_sets
    print("4. Checking exercise_sets...")
    sets_response = client.table("exercise_sets").select("*").execute()
    print(f"   Found {len(sets_response.data)} exercise_sets")
    if sets_response.data:
        for set_data in sets_response.data[:5]:  # Show first 5
            print(f"   - Set ID: {set_data['id']}")
            print(f"     Session Exercise ID: {set_data['session_exercise_id']}")
            print(f"     Set {set_data['set_number']}: {set_data['weight']} kg × {set_data['reps']} reps")
    print()
    
    # 5. Try to match data
    if exercises_response.data and session_exercises_response.data:
        print("5. Checking if exercises match session_exercises...")
        exercise_ids = {ex['id'] for ex in exercises_response.data}
        session_exercise_ids = {se['exercise_id'] for se in session_exercises_response.data}
        
        matching = exercise_ids & session_exercise_ids
        print(f"   Exercises in library: {len(exercise_ids)}")
        print(f"   Exercises used in sessions: {len(session_exercise_ids)}")
        print(f"   Matching exercises: {len(matching)}")
        
        if matching:
            print(f"   ✓ Found {len(matching)} exercises that have workout data")
            # Show one example
            example_id = list(matching)[0]
            example_ex = next(ex for ex in exercises_response.data if ex['id'] == example_id)
            print(f"   Example: {example_ex['name']} (ID: {example_id})")
            
            # Count sessions for this exercise
            sessions_with_ex = [se for se in session_exercises_response.data if se['exercise_id'] == example_id]
            print(f"   This exercise appears in {len(sessions_with_ex)} sessions")
        else:
            print(f"   ✗ No matching exercises found!")
            print(f"   This means exercises in your library don't match exercises used in workouts")
    print()
    
    # 6. Check for orphaned data
    print("6. Checking for data consistency issues...")
    if session_exercises_response.data:
        # Check if session_exercises reference valid sessions
        session_ids = {s['id'] for s in sessions_response.data}
        se_session_ids = {se['session_id'] for se in session_exercises_response.data}
        orphaned_sessions = se_session_ids - session_ids
        if orphaned_sessions:
            print(f"   ⚠ Found {len(orphaned_sessions)} session_exercises referencing non-existent sessions")
        else:
            print(f"   ✓ All session_exercises reference valid sessions")
    
    if sets_response.data and session_exercises_response.data:
        # Check if exercise_sets reference valid session_exercises
        se_ids = {se['id'] for se in session_exercises_response.data}
        set_se_ids = {s['session_exercise_id'] for s in sets_response.data}
        orphaned_sets = set_se_ids - se_ids
        if orphaned_sets:
            print(f"   ⚠ Found {len(orphaned_sets)} exercise_sets referencing non-existent session_exercises")
        else:
            print(f"   ✓ All exercise_sets reference valid session_exercises")

if __name__ == "__main__":
    asyncio.run(debug_exercise_progress())
