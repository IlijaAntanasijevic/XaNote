# RLS and Error Handling Fix

## Problem
1. **RLS Policy Violation**: When creating exercises, users encountered error: `new row violates row-level security policy for table "exercises"`
2. **Exposed Internal Errors**: Error messages exposed internal database details to users

## Root Cause
The backend was using Supabase client with only the anon key, without setting the user's JWT token. This meant that RLS policies checking `auth.uid()` couldn't identify the authenticated user.

## Solution

### 1. Updated Database Client (`app/database.py`)
- Modified `get_supabase_client()` to accept an optional `access_token` parameter
- When provided, the token is set on the client using `client.postgrest.auth(access_token)`
- This allows RLS policies to properly identify the authenticated user via `auth.uid()`

### 2. Updated Authentication Middleware (`app/middleware/auth.py`)
- Added new dependency `get_user_context()` that returns both user_id and access_token
- This provides routes with the JWT token needed for RLS-enabled operations

### 3. Updated All Services
Modified all service classes to accept and use access tokens:
- `ExerciseService`
- `SessionService`
- `TemplateService`
- `SetService`
- `ProgressService`
- `ProgressionService`

Each service now:
- Accepts optional `access_token` parameter in `__init__`
- Creates a Supabase client with the token if provided
- Passes the authenticated client to repositories

### 4. Updated All Routes
Modified all route handlers to:
- Use `get_user_context()` dependency instead of `get_current_user_id()`
- Extract `user_id` and `access_token` from the context
- Pass `access_token` to service constructors
- Use user-friendly error messages instead of exposing internal details

### 5. Improved Error Handling
All routes now:
- Log detailed errors server-side using Python's logging module
- Return generic, user-friendly messages to clients
- Use appropriate HTTP status codes (500 for server errors, 404 for not found, etc.)

## Example Error Messages

### Before
```
"Failed to create exercise: {'code': '42501', 'details': None, 'hint': None, 'message': 'new row violates row-level security policy for table \"exercises\"'}"
```

### After
```
"Failed to create exercise. Please try again."
```

(Detailed error is logged server-side for debugging)

## Files Modified

### Core Infrastructure
- `app/database.py` - Added access_token support
- `app/middleware/auth.py` - Added get_user_context dependency

### Services
- `app/services/exercise_service.py`
- `app/services/session_service.py`
- `app/services/template_service.py`
- `app/services/set_service.py`
- `app/services/progress_service.py`
- `app/services/progression_service.py`

### Routes
- `app/routes/exercises.py`
- `app/routes/sessions.py`
- `app/routes/templates.py`
- `app/routes/progress.py`

## Testing
After deploying these changes:
1. Users should be able to create exercises without RLS errors
2. Error messages should be user-friendly
3. Detailed errors should appear in server logs for debugging

## Security Notes
- The access token is validated by the auth middleware before reaching route handlers
- RLS policies still enforce data isolation at the database level
- No changes were made to RLS policies themselves - they work correctly now that the token is provided
