# XaNote

A workout log for the gym, made to be used on a phone between sets. You start a workout from a template, log weight and reps, and see what you did last time.

**Live app:** [xa-note.vercel.app](https://xa-note.vercel.app). The free server sleeps when nobody uses it, so the first load can take up to a minute.

## Features

**During a workout**
- Weight and reps for the next set are filled in from today's sets and from the last workout with that exercise
- Correct or delete any logged set
- Add an exercise, replace one that has no sets yet, or skip it for the day
- Rest screen with a timer after every set. It can be hidden, or turned off with a switch that is saved with your account
- Notes for the workout and for each exercise. The next workout from the same template shows them once as "Last time"
- A reload or a locked phone does not lose anything: the workout continues where it was

**Around it**
- Your own exercises and reusable workout templates
- When the exercises differ from the template at the end, save them to that template or to a new one
- History of finished workouts, and a weight chart for each exercise
- Sign in with Google, or with email and password (with email confirmation and password reset)
- A dot at the top of every page shows if the server is ready, waking up or out of reach

## Tech stack

| Part | Built with |
|---|---|
| Frontend | React 18, React Router 6, Vite 5, Axios, plain CSS |
| Backend | Python, FastAPI, Pydantic 2, Uvicorn |
| Database and auth | Supabase (Postgres with row level security, Google OAuth) |
| Hosting | Vercel (frontend), Render (backend) |

## Project structure

```
frontend/src/
  components/     Pages and components, by feature (auth, exercises, templates, sessions, progress)
  context/        Signed-in user
  lib/            Axios client and Supabase client
  services/       API calls
  utils/          Helpers and their tests
backend/
  main.py         App setup, error handlers, /health
  app/routes/         HTTP endpoints
  app/services/       Business logic
  app/repositories/   Database queries
  app/models/         Request and response models
  migrations/     Full database schema, in order
  tests/          Automated tests
supabase/         Supabase CLI config and part of the migrations
```

## Running locally

You need Node.js 20+, Python 3.11 or 3.12, and a [Supabase](https://supabase.com) project.

### 1. Database

In the Supabase SQL Editor run the files `001` to `008` from `backend/migrations`, in order.

To sign in with Google, turn on the Google provider in Supabase and add your local address (for example `http://localhost:5173/**`) to the redirect URLs.

### 2. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Fill in `backend/.env` before starting:

| Variable | Value |
|---|---|
| `SUPABASE_URL` | Project URL |
| `SUPABASE_KEY` | Anon key |
| `SUPABASE_SERVICE_KEY` | Service role key. Keep it on the server |
| `CORS_ORIGINS` | Allowed frontend addresses, separated by commas |
| `FRONTEND_URL` | Frontend address for links in emails |
| `EMAIL_PASSWORD` | Gmail app password for the confirmation and password reset emails. Render's free plan blocks SMTP, so they are not sent from there |
| `ENVIRONMENT` | `development` or `production` |

The API runs on `http://localhost:8000`, with documentation on `/docs` (turned off in production).

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Fill in `frontend/.env`:

| Variable | Value |
|---|---|
| `VITE_API_URL` | Backend address, `http://localhost:8000` |
| `VITE_SUPABASE_URL` | Project URL |
| `VITE_SUPABASE_ANON_KEY` | Anon key |

The app runs on `http://localhost:5173`.

## Tests

```bash
cd frontend
npm test
npm run lint
```

The backend tests use made-up data. The variables below keep them away from the project in your `.env`:

```bash
cd backend
pip install -r requirements-dev.txt
SUPABASE_URL=http://127.0.0.1:9 SUPABASE_KEY=aaa.bbb.ccc SUPABASE_SERVICE_KEY=aaa.bbb.ccc python -m pytest
```

## API

Everything except registration, login, email confirmation, token refresh and password reset needs an `Authorization: Bearer <token>` header.

| Path | What it does |
|---|---|
| `/api/auth` | Register, log in, confirm email, reset password |
| `/api/exercises` | Exercises and search |
| `/api/templates` | Workout templates |
| `/api/sessions` | Workouts: start, active workout, exercises and sets in it, complete, cancel |
| `/api/progress` | History, workout details, progress by exercise |
| `/health` | Server and database status |

## Deployment

The production branch is `v1`. A merge into it goes live:

- **Frontend:** Vercel, with `frontend` as the root directory
- **Backend:** Render, started with `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Database:** never changes by itself. Run new migrations before merging the code that needs them

Set the same environment variables on both hosts, with `ENVIRONMENT=production` and the real addresses in `CORS_ORIGINS` and `FRONTEND_URL`.

## Contributing

1. Create a branch from `v1`
2. Make the change, with tests for new logic
3. Run the tests, lint and build
4. Open a pull request into `v1`

## License

MIT
