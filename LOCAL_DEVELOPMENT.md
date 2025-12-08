# Local Development Guide

This guide covers setting up and running the Gym Tracker application locally for development.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Running the Application](#running-the-application)
4. [Development Workflow](#development-workflow)
5. [Testing](#testing)
6. [Debugging](#debugging)
7. [Common Tasks](#common-tasks)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- **Python 3.11+** (tested with Python 3.13.7)
  - Check: `python --version`
  - Download: [python.org](https://www.python.org/downloads/)

- **Node.js 18+** and npm
  - Check: `node --version` and `npm --version`
  - Download: [nodejs.org](https://nodejs.org/)

- **Git**
  - Check: `git --version`
  - Download: [git-scm.com](https://git-scm.com/)

### Recommended Tools

- **VS Code** or your preferred IDE
- **Postman** or **Insomnia** for API testing
- **PostgreSQL Client** (optional, for direct database access)

### Supabase Account

- Sign up at [supabase.com](https://supabase.com)
- Create a project for development
- See [SUPABASE_SETUP.md](SUPABASE_SETUP.md) for detailed setup

## Initial Setup

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd gym-tracker
```

### 2. Set Up Supabase

Follow the complete guide: [SUPABASE_SETUP.md](SUPABASE_SETUP.md)

Quick steps:
1. Create Supabase project
2. Run migration: `supabase/migrations/20241205000001_initial_schema.sql`
3. Note your credentials (URL and keys)

### 3. Set Up Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your Supabase credentials
# Use your favorite text editor:
# - Windows: notepad .env
# - Mac: open -e .env
# - Linux: nano .env
```

**Edit `.env` file:**
```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key_here
SUPABASE_SERVICE_KEY=your_service_key_here
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
ENVIRONMENT=development
HOST=0.0.0.0
PORT=8000
RELOAD=true
```

### 4. Set Up Frontend

```bash
# Navigate to frontend (from project root)
cd frontend

# Install dependencies
npm install

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
```

**Edit `.env` file:**
```bash
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your_anon_key_here
```

### 5. Verify Setup

**Test Backend Connection:**
```bash
cd backend
python -c "
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
print('✅ Backend connection successful!')
"
```

**Test Database Schema:**
```bash
cd backend
python migrations/verify_schema.py
```

## Running the Application

### Start Backend

```bash
cd backend

# Activate virtual environment (if not already active)
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Start development server
uvicorn main:app --reload --port 8000
```

**Backend will be available at:**
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Start Frontend

In a new terminal:

```bash
cd frontend

# Start development server
npm run dev
```

**Frontend will be available at:**
- Application: http://localhost:5173

### Verify Both Running

1. Open http://localhost:5173 in your browser
2. You should see the Gym Tracker login page
3. Try registering a new account
4. If successful, both backend and frontend are working!

## Development Workflow

### Typical Development Session

1. **Start Backend** (Terminal 1)
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn main:app --reload --port 8000
   ```

2. **Start Frontend** (Terminal 2)
   ```bash
   cd frontend
   npm run dev
   ```

3. **Make Changes**
   - Backend changes auto-reload (FastAPI)
   - Frontend changes auto-reload (Vite HMR)

4. **Test Changes**
   - Use browser for frontend
   - Use http://localhost:8000/docs for API testing

### Hot Reload

Both backend and frontend support hot reload:

- **Backend**: FastAPI auto-reloads on file changes
- **Frontend**: Vite Hot Module Replacement (HMR)

Just save your files and see changes immediately!

### Code Organization

**Backend Structure:**
```
backend/app/
├── models/         # Pydantic models (data validation)
├── repositories/   # Database access layer
├── services/       # Business logic
├── routes/         # API endpoints
└── middleware/     # Authentication, CORS, etc.
```

**Frontend Structure:**
```
frontend/src/
├── components/     # React components by feature
├── services/       # API service modules
├── context/        # React Context (global state)
├── hooks/          # Custom React hooks
├── utils/          # Helper functions
└── lib/            # Third-party configurations
```

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth_service.py

# Run specific test
pytest tests/test_auth_service.py::test_register_user

# Run with coverage
pytest --cov=app --cov-report=html

# View coverage report
# Open htmlcov/index.html in browser
```

### Property-Based Tests

```bash
cd backend

# Run property-based tests (included in pytest)
pytest -v -k "property"

# Run with more iterations (default is 100)
pytest --hypothesis-seed=random
```

### Frontend Tests

```bash
cd frontend

# Run tests (when implemented)
npm test

# Run with coverage
npm test -- --coverage
```

### Manual Testing

Use the Swagger UI for API testing:
1. Go to http://localhost:8000/docs
2. Try endpoints interactively
3. See request/response examples

## Debugging

### Backend Debugging

**Print Debugging:**
```python
# Add print statements
print(f"User ID: {user_id}")
print(f"Data: {data}")
```

**Python Debugger:**
```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use built-in breakpoint()
breakpoint()
```

**VS Code Debugging:**

Create `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "main:app",
        "--reload",
        "--port",
        "8000"
      ],
      "jinja": true,
      "cwd": "${workspaceFolder}/backend"
    }
  ]
}
```

### Frontend Debugging

**Browser DevTools:**
- Press F12 to open DevTools
- Use Console tab for logs
- Use Network tab for API calls
- Use React DevTools extension

**Console Logging:**
```javascript
console.log('Data:', data);
console.error('Error:', error);
console.table(arrayData);
```

**React DevTools:**
- Install React DevTools browser extension
- Inspect component props and state
- Profile component performance

### Database Debugging

**Supabase SQL Editor:**
1. Go to Supabase Dashboard
2. Click SQL Editor
3. Run queries to inspect data

**Common Debug Queries:**
```sql
-- Check user data
SELECT * FROM auth.users;

-- Check exercises
SELECT * FROM exercises ORDER BY created_at DESC;

-- Check active sessions
SELECT * FROM workout_sessions WHERE status = 'active';

-- Check RLS policies
SELECT * FROM pg_policies WHERE schemaname = 'public';
```

## Common Tasks

### Add New API Endpoint

1. **Create route** in `backend/app/routes/`
2. **Add service logic** in `backend/app/services/`
3. **Add repository method** in `backend/app/repositories/`
4. **Write tests** in `backend/tests/`
5. **Test in Swagger UI**

### Add New Frontend Component

1. **Create component** in `frontend/src/components/`
2. **Add to route** in `frontend/src/routes/`
3. **Create service** in `frontend/src/services/` (if needed)
4. **Test in browser**

### Update Database Schema

1. **Create migration SQL** in `backend/migrations/`
2. **Run in Supabase SQL Editor**
3. **Update models** in `backend/app/models/schemas.py`
4. **Update repositories** as needed
5. **Write tests**

### Add New Dependency

**Backend:**
```bash
cd backend
pip install package-name
pip freeze > requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install package-name
```

### Reset Database

```bash
# In Supabase SQL Editor, run:
# backend/migrations/rollback_all.sql

# Then re-apply migrations:
# supabase/migrations/20241205000001_initial_schema.sql
```

### Clear Local Data

**Backend:**
```bash
# Remove __pycache__ directories
find backend -type d -name __pycache__ -exec rm -rf {} +

# Remove pytest cache
rm -rf backend/.pytest_cache
```

**Frontend:**
```bash
# Remove node_modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install

# Clear build cache
rm -rf dist
```

## Troubleshooting

### Backend Issues

**Issue: ModuleNotFoundError**

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Issue: Port 8000 already in use**

```bash
# Find process using port 8000
# Mac/Linux:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Issue: Database connection error**

- Check `.env` has correct Supabase credentials
- Verify Supabase project is active
- Test connection with verification script

**Issue: CORS error**

- Check `CORS_ORIGINS` in backend `.env`
- Ensure it includes `http://localhost:5173`
- Restart backend server

### Frontend Issues

**Issue: npm install fails**

```bash
# Clear npm cache
npm cache clean --force

# Delete and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Issue: Port 5173 already in use**

```bash
# Kill process on port 5173
# Mac/Linux:
lsof -ti:5173 | xargs kill -9

# Windows:
netstat -ano | findstr :5173
taskkill /PID <PID> /F
```

**Issue: API calls failing**

- Check backend is running on port 8000
- Verify `VITE_API_URL` in frontend `.env`
- Check browser console for errors
- Check Network tab in DevTools

**Issue: Build fails**

```bash
# Clear cache and rebuild
rm -rf dist node_modules
npm install
npm run build
```

### Database Issues

**Issue: Tables not found**

- Run migrations in Supabase SQL Editor
- Verify in Table Editor that tables exist

**Issue: Permission denied**

- Check RLS policies are configured
- Verify user is authenticated
- Check `user_id` matches `auth.uid()`

**Issue: Data not showing**

- Check RLS policies allow SELECT
- Verify user is authenticated
- Check data exists in Supabase Table Editor

## Development Tips

### Productivity Tips

1. **Use two terminals**: One for backend, one for frontend
2. **Keep Swagger UI open**: Quick API testing
3. **Use browser DevTools**: Monitor network requests
4. **Enable auto-save**: Changes reload automatically
5. **Use Git branches**: One feature per branch

### Code Quality

1. **Follow existing patterns**: Check similar code first
2. **Write tests**: Test as you develop
3. **Use type hints**: Python type hints help catch errors
4. **Validate inputs**: Use Pydantic models
5. **Handle errors**: Add try-catch blocks

### Performance

1. **Use indexes**: Already created in migrations
2. **Limit queries**: Use pagination for large datasets
3. **Cache when possible**: Reduce API calls
4. **Optimize images**: Compress before using
5. **Profile slow code**: Use Python profiler

## Next Steps

After local setup:

1. **Explore the codebase**: Read through existing code
2. **Try all features**: Register, create exercises, log workouts
3. **Run tests**: Ensure everything passes
4. **Make a small change**: Test the development workflow
5. **Read the design doc**: `.kiro/specs/gym-tracker/design.md`

## Additional Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **React Docs**: https://react.dev/
- **Supabase Docs**: https://supabase.com/docs
- **Pydantic Docs**: https://docs.pydantic.dev/
- **Vite Docs**: https://vitejs.dev/

## Getting Help

If you're stuck:

1. Check this guide
2. Check error messages carefully
3. Search the error message online
4. Check Supabase dashboard for database issues
5. Review the code for similar patterns
6. Ask for help with specific error details

## Happy Coding! 🚀
