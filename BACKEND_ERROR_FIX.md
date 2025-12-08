# Backend Error Fix

## Problem

When starting the backend, you got this error:

```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
frontend_url
  Extra inputs are not permitted [type=extra_forbidden, input_value='http://localhost:5173', input_type=str]
```

## Root Cause

The `FRONTEND_URL` environment variable was added to `.env`, but the `Settings` class in `backend/app/config.py` didn't have the `frontend_url` field defined. Pydantic Settings was rejecting the extra field.

## Solution

### 1. Added `frontend_url` field to Settings class

**File**: `backend/app/config.py`

```python
# Frontend
frontend_url: str = "http://localhost:5173"
```

### 2. Updated auth routes to use settings

**File**: `backend/app/routes/auth.py`

Changed from:
```python
import os
base_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
```

To:
```python
from app.config import get_settings
settings = get_settings()
# ...
result = await auth_service.register(user_data, base_url=settings.frontend_url)
```

## Result

✅ Backend now starts successfully  
✅ Settings properly configured  
✅ Frontend URL accessible throughout the application  
✅ Server running on http://127.0.0.1:8000  

## Testing

The backend is now running. You can test it:

```bash
# Check health
curl http://localhost:8000/

# Test registration endpoint
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!@#"}'
```

## Next Steps

1. ✅ Backend is running
2. Start frontend: `cd frontend && npm run dev`
3. Test registration flow
4. Don't forget to disable Supabase email confirmation in dashboard!
