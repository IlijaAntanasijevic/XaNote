"""
Debug script to find orphaned session_exercises
"""
import asyncio
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

async def debug_orphaned_data():
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    client = create_client(supabase_url, supabase_key)
    
    print("=== Finding Orphaned Session Exercises ===\n")
    
    # Get all sessions (including non-completed)
    all_sessions_response = client.table("workout_sessions").select("id, status, started_at").execute()
    all_session_ids = {s['id'] for s in all_sessions_response.data}
    
    print(f"Total sessions in database: {len(all_sessions_response.data)}")
    for s in all_sessions_response.data:
        print(f"  - {s['id']}: status={s['status']}, started={s['started_at']}")
    print()
    
    # Get all session_exercises
    session_exercises_response = client.table("session_exercises").select("id, session_id, exercise_id").execute()
    
    print(f"Total session_exercises: {len(session_exercises_response.data)}")
    print()
    
    # Find orphaned ones
    orphaned = []
    for se in session_exercises_response.data:
        if se['session_id'] not in all_session_ids:
            orphaned.append(se)
    
    if orphaned:
        print(f"Found {len(orphaned)} orphaned session_exercises:")
        for se in orphaned:
            print(f"  - Session Exercise ID: {se['id']}")
            print(f"    References Session ID: {se['session_id']} (DOES NOT EXIST)")
            print(f"    Exercise ID: {se['exercise_id']}")
            
            # Check if there are sets for this
            sets_response = client.table("exercise_sets").select("*").eq("session_exercise_id", se['id']).execute()
            print(f"    Has {len(sets_response.data)} sets")
            print()
    else:
        print("No orphaned session_exercises found")
    
    # Now check completed sessions specifically
    print("\n=== Completed Sessions Analysis ===")
    completed_sessions = [s for s in all_sessions_response.data if s['status'] == 'completed']
    print(f"Completed sessions: {len(completed_sessions)}")
    
    for session in completed_sessions:
        session_id = session['id']
        se_response = client.table("session_exercises").select("id, exercise_id").eq("session_id", session_id).execute()
        print(f"\nSession {session_id}:")
        print(f"  Status: {session['status']}")
        print(f"  Has {len(se_response.data)} exercises")
        
        for se in se_response.data:
            sets_response = client.table("exercise_sets").select("*").eq("session_exercise_id", se['id']).execute()
            exercise_response = client.table("exercises").select("name").eq("id", se['exercise_id']).execute()
            exercise_name = exercise_response.data[0]['name'] if exercise_response.data else "Unknown"
            print(f"    - Exercise: {exercise_name} ({se['exercise_id']})")
            print(f"      Has {len(sets_response.data)} sets")
            if sets_response.data:
                for set_data in sets_response.data:
                    print(f"        Set {set_data['set_number']}: {set_data['weight']} kg × {set_data['reps']} reps")

if __name__ == "__main__":
    asyncio.run(debug_orphaned_data())
