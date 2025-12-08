"""
Quick test to verify RLS fix works
Run this after starting the backend server
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword123"

def test_rls_fix():
    """Test that exercise creation works with RLS"""
    
    print("1. Registering/logging in user...")
    # Try to login first, if fails then register
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
    )
    
    if login_response.status_code != 200:
        print("   User doesn't exist, registering...")
        register_response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
        )
        if register_response.status_code != 201:
            print(f"   ❌ Registration failed: {register_response.text}")
            return False
        auth_data = register_response.json()
    else:
        auth_data = login_response.json()
    
    access_token = auth_data["session"]["access_token"]
    print(f"   ✓ Authenticated successfully")
    
    # Test creating an exercise
    print("\n2. Creating an exercise...")
    headers = {"Authorization": f"Bearer {access_token}"}
    exercise_response = requests.post(
        f"{BASE_URL}/api/exercises",
        json={"name": "Test Exercise RLS Fix"},
        headers=headers
    )
    
    if exercise_response.status_code == 201:
        print(f"   ✓ Exercise created successfully!")
        print(f"   Response: {json.dumps(exercise_response.json(), indent=2)}")
        return True
    else:
        print(f"   ❌ Exercise creation failed!")
        print(f"   Status: {exercise_response.status_code}")
        print(f"   Response: {exercise_response.text}")
        return False

if __name__ == "__main__":
    print("Testing RLS Fix\n" + "="*50)
    try:
        success = test_rls_fix()
        print("\n" + "="*50)
        if success:
            print("✓ All tests passed!")
        else:
            print("❌ Tests failed!")
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        import traceback
        traceback.print_exc()
