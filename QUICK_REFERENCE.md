# Quick Reference Guide

Quick commands and references for Gym Tracker development and deployment.

## Table of Contents

- [Local Development](#local-development)
- [Testing](#testing)
- [Database](#database)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Environment Variables](#environment-variables)

## Local Development

### Start Backend

```bash
cd backend
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
uvicorn main:app --reload --port 8000
```

**Access:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Start Frontend

```bash
cd frontend
npm run dev
```

**Access:**
- App: http://localhost:5173

### Install Dependencies

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

## Testing

### Backend Tests

```bash
cd backend

# All tests
pytest

# Verbose
pytest -v

# Specific file
pytest tests/test_auth_service.py

# With coverage
pytest --cov=app --cov-report=html

# Property-based tests only
pytest -v -k "property"
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Database

### Supabase SQL Editor

Access: Supabase Dashboard → SQL Editor

### Common Queries

```sql
-- View all tables
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public';

-- Check user exercises
SELECT * FROM exercises WHERE user_id = 'user-uuid';

-- Check active sessions
SELECT * FROM workout_sessions WHERE status = 'active';

-- View RLS policies
SELECT * FROM pg_policies WHERE schemaname = 'public';

-- Count records
SELECT 
  (SELECT COUNT(*) FROM exercises) as exercises,
  (SELECT COUNT(*) FROM workout_templates) as templates,
  (SELECT COUNT(*) FROM workout_sessions) as sessions;
```

### Apply Migrations

**Via Supabase Dashboard:**
1. Go to SQL Editor
2. Copy contents of `supabase/migrations/20241205000001_initial_schema.sql`
3. Paste and run

**Via CLI:**
```bash
supabase db push
```

### Verify Schema

```bash
cd backend
python migrations/verify_schema.py
```

### Reset Database

```sql
-- In Supabase SQL Editor
DROP TABLE IF EXISTS exercise_sets CASCADE;
DROP TABLE IF EXISTS session_exercises CASCADE;
DROP TABLE IF EXISTS workout_sessions CASCADE;
DROP TABLE IF EXISTS template_exercises CASCADE;
DROP TABLE IF EXISTS workout_templates CASCADE;
DROP TABLE IF EXISTS exercises CASCADE;
```

Then re-apply migrations.

## Deployment

### Backend - Railway

```bash
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Initialize
cd backend
railway init

# Set variables
railway variables set SUPABASE_URL=<url>
railway variables set SUPABASE_KEY=<key>
railway variables set SUPABASE_SERVICE_KEY=<service_key>
railway variables set CORS_ORIGINS=<frontend_url>
railway variables set ENVIRONMENT=production
railway variables set RELOAD=false

# Deploy
railway up

# Get URL
railway domain
```

### Backend - Heroku

```bash
# Create app
heroku create gym-tracker-api

# Set variables
heroku config:set SUPABASE_URL=<url>
heroku config:set SUPABASE_KEY=<key>
heroku config:set SUPABASE_SERVICE_KEY=<service_key>
heroku config:set CORS_ORIGINS=<frontend_url>
heroku config:set ENVIRONMENT=production

# Deploy
git push heroku main

# Logs
heroku logs --tail
```

### Frontend - Vercel

```bash
# Install CLI
npm install -g vercel

# Login
vercel login

# Deploy
cd frontend
vercel

# Set environment variables in dashboard
# Then deploy to production
vercel --prod
```

### Frontend - Netlify

```bash
# Install CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
cd frontend
netlify deploy --prod
```

### Docker

```bash
# Build
cd backend
docker build -t gym-tracker-api .

# Run
docker run -d -p 8000:8000 --env-file .env gym-tracker-api

# Or use docker-compose
docker-compose up -d

# Logs
docker logs gym-tracker-api

# Stop
docker-compose down
```

## Troubleshooting

### Kill Process on Port

**Mac/Linux:**
```bash
# Port 8000 (backend)
lsof -ti:8000 | xargs kill -9

# Port 5173 (frontend)
lsof -ti:5173 | xargs kill -9
```

**Windows:**
```bash
# Find process
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### Clear Caches

**Backend:**
```bash
cd backend
find . -type d -name __pycache__ -exec rm -rf {} +
rm -rf .pytest_cache
```

**Frontend:**
```bash
cd frontend
rm -rf node_modules package-lock.json dist
npm install
```

### Reinstall Dependencies

**Backend:**
```bash
cd backend
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

**Frontend:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

### Check Logs

**Backend (local):**
- Check terminal output
- Look for stack traces

**Backend (deployed):**
```bash
# Railway
railway logs

# Heroku
heroku logs --tail

# Docker
docker logs gym-tracker-api
```

**Frontend (local):**
- Check browser console (F12)
- Check Network tab for API calls

**Supabase:**
- Dashboard → Logs
- Check for database errors

## Environment Variables

### Backend (.env)

```bash
# Required
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGc...
SUPABASE_SERVICE_KEY=eyJhbGc...
CORS_ORIGINS=http://localhost:5173

# Optional
ENVIRONMENT=development
HOST=0.0.0.0
PORT=8000
RELOAD=true
API_PREFIX=/api
API_VERSION=1.0.0
ALLOWED_HOSTS=*
```

### Frontend (.env)

```bash
# Required
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://xxxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGc...
```

### Get Supabase Credentials

1. Go to Supabase Dashboard
2. Settings → API
3. Copy:
   - Project URL → `SUPABASE_URL`
   - `anon` `public` key → `SUPABASE_KEY` / `VITE_SUPABASE_ANON_KEY`
   - `service_role` `secret` key → `SUPABASE_SERVICE_KEY`

## API Endpoints

### Authentication

```
POST   /api/auth/register       - Register new user
POST   /api/auth/login          - Login user
POST   /api/auth/logout         - Logout user
```

### Exercises

```
GET    /api/exercises           - List all exercises
POST   /api/exercises           - Create exercise
GET    /api/exercises/{id}      - Get exercise
PUT    /api/exercises/{id}      - Update exercise
DELETE /api/exercises/{id}      - Delete exercise
GET    /api/exercises/search    - Search exercises
```

### Templates

```
GET    /api/templates           - List all templates
POST   /api/templates           - Create template
GET    /api/templates/{id}      - Get template
PUT    /api/templates/{id}      - Update template
DELETE /api/templates/{id}      - Delete template
```

### Sessions

```
GET    /api/sessions            - List sessions
POST   /api/sessions            - Create session
GET    /api/sessions/{id}       - Get session
PUT    /api/sessions/{id}       - Update session
DELETE /api/sessions/{id}       - Delete session
POST   /api/sessions/{id}/complete - Complete session
```

### Sets

```
POST   /api/sessions/{id}/sets           - Add set
PUT    /api/sessions/{id}/sets/{set_id}  - Update set
DELETE /api/sessions/{id}/sets/{set_id}  - Delete set
```

### Progress

```
GET    /api/progress/sessions      - Get session history
GET    /api/progress/exercise/{id} - Get exercise progress
GET    /api/progress/summary       - Get overall stats
```

### Health

```
GET    /health                     - Health check
```

## Git Commands

### Common Workflow

```bash
# Check status
git status

# Create branch
git checkout -b feature/my-feature

# Stage changes
git add .

# Commit
git commit -m "Add feature description"

# Push
git push origin feature/my-feature

# Switch branches
git checkout main

# Pull latest
git pull origin main

# Merge branch
git merge feature/my-feature
```

### Undo Changes

```bash
# Discard local changes
git checkout -- filename

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1
```

## Useful Links

### Documentation

- [Main README](README.md)
- [Local Development Guide](LOCAL_DEVELOPMENT.md)
- [Deployment Guide](DEPLOYMENT_GUIDE.md)
- [Supabase Setup](SUPABASE_SETUP.md)
- [Production Checklist](PRODUCTION_CHECKLIST.md)

### External Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [Supabase Docs](https://supabase.com/docs)
- [Pydantic Docs](https://docs.pydantic.dev/)
- [Vite Docs](https://vitejs.dev/)

### Dashboards

- Supabase: https://app.supabase.com
- Railway: https://railway.app
- Vercel: https://vercel.com/dashboard
- Netlify: https://app.netlify.com

## Keyboard Shortcuts

### VS Code

- `Ctrl/Cmd + P` - Quick file open
- `Ctrl/Cmd + Shift + P` - Command palette
- `Ctrl/Cmd + B` - Toggle sidebar
- `Ctrl/Cmd + J` - Toggle terminal
- `Ctrl/Cmd + /` - Toggle comment
- `F5` - Start debugging

### Browser DevTools

- `F12` - Open DevTools
- `Ctrl/Cmd + Shift + C` - Inspect element
- `Ctrl/Cmd + Shift + M` - Toggle device toolbar
- `Ctrl/Cmd + R` - Reload page
- `Ctrl/Cmd + Shift + R` - Hard reload

## Status Codes

### HTTP Status Codes

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict
- `422` - Validation Error
- `500` - Internal Server Error
- `503` - Service Unavailable

## Common Errors

### "ModuleNotFoundError"
→ Activate virtual environment and reinstall dependencies

### "CORS error"
→ Check `CORS_ORIGINS` in backend `.env`

### "relation does not exist"
→ Run database migrations

### "permission denied for table"
→ Check RLS policies and authentication

### "Port already in use"
→ Kill process on that port

### "Cannot find module"
→ Run `npm install` in frontend

## Tips

- Keep two terminals open (backend + frontend)
- Use Swagger UI for API testing: http://localhost:8000/docs
- Check browser console for frontend errors (F12)
- Use `pytest -v` for detailed test output
- Commit often with clear messages
- Test locally before deploying
- Keep `.env` files secure (never commit)
- Use `.env.example` as template
- Read error messages carefully
- Check logs when debugging

## Need Help?

1. Check error message
2. Search error online
3. Check relevant documentation
4. Review similar code in project
5. Check Supabase dashboard for database issues
6. Verify environment variables
7. Try clearing caches
8. Ask for help with specific details
