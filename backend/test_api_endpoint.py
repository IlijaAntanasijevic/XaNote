"""
Test the exercise progress API endpoint directly
"""
import asyncio
import os
from dotenv import load_dotenv
from uuid import UUID
from app.services.progress_service import ProgressService
from app.database import get_supabase_client

load_dotenv()

async def test_exercise_progress():
    # Get a user's access token - you'll need to get this from your browser
    # For now, let's use service key to bypass RLS
    from supabase import create_client
    
    supabase_url = os.getenv("SUPABASE_URL")
    service_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    client = create_client(supabase_url, service_key)
    
    print("=== Testing Exercise Progress API ===\n")
    
    # Get a user ID from the database
    # First check if there are any sessions
    sessions_response = client.table("workout_sessions").select("user_id").limit(1).execute()
    if not sessions_response.data:
        print("No workout sessions found in database")
        # Try to get from exercises table
        exercises_check = client.table("exercises").select("user_id").limit(1).execute()
        if not exercises_check.data:
            print("No exercises found either")
            return
        user_id = UUID(exercises_check.data[0]['user_id'])
    else:
        user_id = UUID(sessions_response.data[0]['user_id'])
    print(f"Testing with user_id: {user_id}\n")
    
    # Get exercises for this user
    exercises_response = client.table("exercises").select("*").eq("user_id", str(user_id)).execute()
    print(f"Found {len(exercises_response.data)} exercises for this user:")
    for ex in exercises_response.data:
        print(f"  - {ex['name']} (ID: {ex['id']})")
    print()
    
    if not exercises_response.data:
        print("No exercises found for this user")
        return
    
    # Test the progress service for each exercise
    progress_service = ProgressService(client=client)
    
    for exercise in exercises_response.data:
        exercise_id = UUID(exercise['id'])
        print(f"\n=== Testing progression for: {exercise['name']} ===")
        
        try:
            result = await progress_service.get_exercise_progression_data(user_id, exercise_id)
            
            print(f"Exercise found: {result['exercise'] is not None}")
            print(f"Progression entries: {len(result['progression'])}")
            
            if result['progression']:
                print("\nProgression data:")
                for entry in result['progression']:
                    print(f"  Session: {entry['session_id']}")
                    print(f"  Date: {entry['session_date']}")
                    print(f"  Sets: {len(entry['sets'])}")
                    for set_data in entry['sets']:
                        print(f"    Set {set_data['set_number']}: {set_data['weight']} kg × {set_data['reps']} reps")
            else:
                print("  No progression data found")
                
                # Debug: Check if there are session_exercises for this exercise
                se_response = client.table("session_exercises").select("*").eq("exercise_id", str(exercise_id)).execute()
                print(f"  Debug: Found {len(se_response.data)} session_exercises for this exercise")
                
                if se_response.data:
                    for se in se_response.data:
                        print(f"    Session Exercise ID: {se['id']}")
                        print(f"    Session ID: {se['session_id']}")
                        
                        # Check if session is completed
                        session_response = client.table("workout_sessions").select("status").eq("id", se['session_id']).execute()
                        if session_response.data:
                            print(f"    Session status: {session_response.data[0]['status']}")
                        
                        # Check if there are sets
                        sets_response = client.table("exercise_sets").select("*").eq("session_exercise_id", se['id']).execute()
                        print(f"    Sets: {len(sets_response.data)}")
                
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_exercise_progress())
