# Gym Tracker

A fast, minimalist workout logging and tracking application built with FastAPI and React.

## Overview

Gym Tracker is a full-stack web application designed for quick and efficient workout logging. It prioritizes speed of data entry, mobile optimization, and intelligent workout templates to help users track their fitness progress without the complexity of traditional fitness apps.

### Key Features

- **Fast Workout Logging**: Minimal keyboard input with smart defaults
- **Workout Templates**: Pre-configured exercise lists for different training days
- **Weight Progression**: Automatic indicators when you're ready to increase weight
- **Progress Tracking**: View workout history and exercise progression over time
- **Mobile Optimized**: Touch-friendly interface designed for gym use
- **Secure & Private**: User data isolation with Row Level Security (RLS)

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Supabase** - PostgreSQL database with authentication
- **Pydantic** - Data validation and serialization
- **Hypothesis** - Property-based testing
- **Pytest** - Unit testing framework

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **Supabase JS** - Real-time database client

## Project Structure

```
gym-tracker/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── models/            # Pydantic data models
│   │   ├── services/          # Business logic layer
│   │   ├── repositories/      # Data access layer
│   │   ├── routes/            # API endpoints
│   │   ├── middleware/        # Authentication middleware
│   │   ├── config.py          # Configuration management
│   │   └── database.py        # Database connection
│   ├── tests/                 # Backend tests (unit + property-based)
│   ├── migrations/            # Database migration scripts
│   ├── main.py               # Application entry point
│   ├── requirements.txt      # Python dependencies
│   └── DEPLOYMENT.md         # Backend deployment guide
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/       # React components by feature
│   │   │   ├── auth/        # Authentication pages
│   │   │   ├── exercises/   # Exercise management
│   │   │   ├── templates/   # Template management
│   │   │   ├── sessions/    # Workout session tracking
│   │   │   ├── progress/    # Progress tracking
│   │   │   └── common/      # Shared components
│   │   ├── context/         # React Context providers
│   │   ├── services/        # API service modules
│   │   ├── lib/             # API client configuration
│   │   ├── utils/           # Helper functions
│   │   ├── hooks/           # Custom React hooks
│   │   └── routes/          # Route configuration
│   ├── package.json         # Node dependencies
│   └── README.md            # Frontend documentation
├── supabase/                 # Supabase configuration
│   └── migrations/          # Supabase migration files
├── DEPLOYMENT_GUIDE.md      # Complete deployment guide
└── README.md                # This file
```

## Quick Start

### Prerequisites

- **Python 3.11+** (tested with Python 3.13.7)
- **Node.js 18+** and npm
- **Supabase Account** (free tier available at [supabase.com](https://supabase.com))

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd gym-tracker
```

### 2. Set Up Supabase

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to **SQL Editor** in your Supabase dashboard
3. Run the migration file: `supabase/migrations/20241205000001_initial_schema.sql`
4. Verify tables are created in **Table Editor**
5. Note your project URL and API keys from **Settings** → **API**

For detailed instructions, see `backend/migrations/SETUP_GUIDE.md`

### 3. Set Up Backend

```bash
# Navigate to backend directory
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

# Edit .env and add your Supabase credentials:
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your_anon_key
# SUPABASE_SERVICE_KEY=your_service_key
# CORS_ORIGINS=http://localhost:5173

# Run the development server
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### 4. Set Up Frontend

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies
npm install

# Copy environment template
cp .env.example .env

# Edit .env and add your configuration:
# VITE_API_URL=http://localhost:8000
# VITE_SUPABASE_URL=https://your-project.supabase.co
# VITE_SUPABASE_ANON_KEY=your_anon_key

# Run the development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 5. Verify Setup

1. Open `http://localhost:5173` in your browser
2. Register a new account
3. Create an exercise (e.g., "Bench Press")
4. Create a workout template
5. Start a workout session

## Development

### Running Tests

**Backend Tests:**
```bash
cd backend
pytest                    # Run all tests
pytest -v                # Verbose output
pytest -k "test_name"    # Run specific test
pytest --cov             # With coverage report
```

**Frontend Tests:**
```bash
cd frontend
npm test                 # Run tests (when implemented)
```

### API Documentation

When the backend is running, interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Database Management

**View Database:**
- Supabase Dashboard → Table Editor

**Run Queries:**
- Supabase Dashboard → SQL Editor

**Common Queries:**
See `backend/migrations/common_queries.sql` for helpful queries

## Environment Variables

### Backend (.env)

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key

# CORS Configuration
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Environment
ENVIRONMENT=development

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true

# API Configuration
API_PREFIX=/api
API_VERSION=1.0.0
```

### Frontend (.env)

```bash
# API Configuration
VITE_API_URL=http://localhost:8000

# Supabase Configuration
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your_anon_key
```

## Deployment

For production deployment instructions, see:
- **Complete Guide**: `DEPLOYMENT_GUIDE.md`
- **Backend Specific**: `backend/DEPLOYMENT.md`

### Quick Deployment Options

**Backend:**
- Railway (recommended)
- Heroku
- Docker
- VPS (DigitalOcean, AWS EC2)

**Frontend:**
- Vercel (recommended)
- Netlify
- Static hosting (S3, GitHub Pages)

## Architecture

### System Overview

```
┌─────────────────┐
│  React Frontend │
│   (Port 5173)   │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐
│  FastAPI Backend│
│   (Port 8000)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Supabase     │
│   PostgreSQL    │
│   + Auth        │
└─────────────────┘
```

### Database Schema

```
auth.users (Supabase managed)
    ↓
exercises ←──────────┐
    ↓                │
workout_templates    │
    ↓                │
template_exercises ──┘
    ↓
workout_sessions
    ↓
session_exercises
    ↓
exercise_sets
```

For detailed schema, see `backend/migrations/SETUP_GUIDE.md`

## Features

### User Authentication
- Secure registration and login via Supabase Auth
- JWT-based session management
- Automatic token refresh
- Protected routes

### Exercise Library
- Create and manage custom exercises
- Search and filter exercises
- Alphabetical sorting
- Soft delete (preserves history)

### Workout Templates
- Create templates for different training days (e.g., Push, Pull, Legs)
- Add exercises in specific order
- Reuse templates for quick session starts

### Workout Sessions
- Start sessions from templates
- Log sets with weight and reps
- View previous session data for reference
- Session state persistence (resume after app close)
- Complete or cancel sessions

### Weight Progression
- Automatic progression indicators
- Suggests weight increase when target reps achieved
- Clears indicator after weight increase

### Progress Tracking
- View workout history
- Filter by exercise
- Track weight and rep progression over time
- Session details with all exercises and sets

## Testing

The application includes comprehensive testing:

### Unit Tests
- Service layer business logic
- Repository CRUD operations
- Data validation
- API endpoints

### Property-Based Tests
- Uses Hypothesis for property-based testing
- Tests universal properties across random inputs
- Validates correctness properties from design document
- Minimum 100 iterations per property test

### Test Coverage
Run tests with coverage:
```bash
cd backend
pytest --cov=app --cov-report=html
```

## Security

- **Authentication**: Supabase Auth with JWT tokens
- **Authorization**: Row Level Security (RLS) policies
- **Data Isolation**: Users can only access their own data
- **HTTPS**: Enforced in production
- **Input Validation**: Pydantic models validate all inputs
- **SQL Injection**: Protected via parameterized queries
- **XSS**: React's built-in escaping

## Troubleshooting

### Backend Issues

**Import Errors:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Database Connection Errors:**
- Verify Supabase credentials in `.env`
- Check Supabase project is active
- Ensure migrations have been run

**CORS Errors:**
- Add frontend URL to `CORS_ORIGINS` in backend `.env`
- Restart backend server after changes

### Frontend Issues

**API Connection Failed:**
- Verify backend is running on port 8000
- Check `VITE_API_URL` in frontend `.env`
- Verify CORS is configured in backend

**Build Errors:**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

**Tables Not Found:**
- Run migrations in Supabase SQL Editor
- Verify in Table Editor that tables exist

**RLS Policy Errors:**
- Ensure RLS is enabled on all tables
- Verify policies exist in Authentication → Policies
- Check user is authenticated

## Contributing

This is a private project. For development:

1. Create a feature branch
2. Make changes
3. Run tests: `pytest` (backend) and `npm test` (frontend)
4. Submit pull request

## Documentation

> **📚 [Complete Documentation Index](DOCUMENTATION_INDEX.md)** - Full guide to all documentation

### Quick Access

**Getting Started:**
- [Quick Reference](QUICK_REFERENCE.md) - Common commands and quick tips
- [Local Development Guide](LOCAL_DEVELOPMENT.md) - Complete local setup guide
- [Supabase Setup](SUPABASE_SETUP.md) - Database configuration guide

**Deployment:**
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Complete deployment guide
- [Backend Deployment](backend/DEPLOYMENT.md) - Backend-specific deployment
- [Production Checklist](PRODUCTION_CHECKLIST.md) - Pre-deployment verification

**Component Documentation:**
- [Frontend README](frontend/README.md) - Frontend architecture and features
- [Database Setup](backend/migrations/SETUP_GUIDE.md) - Detailed database setup
- [Migration README](backend/migrations/README.md) - Database migrations

**API Documentation:**
- Swagger UI: http://localhost:8000/docs (when running)
- ReDoc: http://localhost:8000/redoc (when running)

**Specifications:**
- [Requirements](/.kiro/specs/gym-tracker/requirements.md) - Feature requirements
- [Design Document](/.kiro/specs/gym-tracker/design.md) - System design
- [Task List](/.kiro/specs/gym-tracker/tasks.md) - Implementation tasks

## Support

For issues:
1. Check this README
2. Review setup guides in `backend/migrations/`
3. Check deployment documentation
4. Verify environment variables
5. Check application logs

## License

Private project - All rights reserved

## Acknowledgments

- Built with FastAPI and React
- Database and auth by Supabase
- Property-based testing with Hypothesis
