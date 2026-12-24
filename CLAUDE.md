# CLAUDE.md

XaNote is a workout log used on a phone in the gym. React frontend, FastAPI backend, Supabase for data and auth. See `README.md` for setup and features.

**The most important rule: logged sets must never be lost.** When saving fails, the entered values stay on the screen.

## Commands

```bash
# Frontend, from frontend/
npm run dev          # http://localhost:5173
npm test             # node --test on src/utils/utils.test.js
npm run lint         # 4 known warnings make it exit with an error; there must be 0 errors and no new warnings
npm run build

# Backend, from backend/
venv/bin/uvicorn main:app --reload       # http://localhost:8000
SUPABASE_URL=http://127.0.0.1:9 SUPABASE_KEY=aaa.bbb.ccc SUPABASE_SERVICE_KEY=aaa.bbb.ccc \
  venv/bin/python -m pytest              # add tests/test_x.py::TestY::test_z for one test
```

- Always run the backend tests with those fake values. `backend/.env` points to the **production** Supabase project.
- The tests write to `backend/.hypothesis/`. Do not commit it.
- Only `backend/tests/` holds automated tests. The `backend/test_*.py` scripts are old manual checks, some of which call a running server.

## Production safety

- `v1` is the production branch and a merge into it deploys. Never merge into it or push to it; open a pull request and let the user merge.
- Ask before pushing or opening a pull request.
- Never change the production database without the user confirming the exact SQL first.
- Never change or delete the user's existing workouts, sets, exercises or templates.
- A workout started on a local server that uses `backend/.env` is a real workout in the user's history. Ask before testing that way.
- Port 8000 may be the user's own server. Use another port instead of stopping it.
- The repository is public. Never commit keys or passwords.

## Backend

A request goes through `routes` (HTTP and status codes) → `services` (rules, own exception classes) → `repositories` (Supabase queries). Request models are in `app/models/schemas.py`.

- **Row level security:** routes for user data take `get_user_context`, make a client with the user's token and create a new service with it. The shared services in `app/services/container.py` have no user token, so queries through them see no user data.
- Filter by `user_id` as well. RLS checks who owns the row being written, not the rows it points to, so check that a given `template_id` or `exercise_id` belongs to the user.
- `get_supabase_admin_client` skips RLS. It is only for email confirmation and password reset.
- Exercise and template lists are cached in memory for 5 minutes (`exercises:{user_id}:*`, `templates:{user_id}:*`). Every write must invalidate them, and a change made directly in the database shows up only after they expire.
- `order_index` is unique within a template and within a session, also in the middle of a write. See `insert_session_exercise` for moving rows in one statement.
- Requests can be repeated after a lost connection, so adding or replacing an exercise twice must be harmless.
- `GET /api/sessions/active` returns everything the workout screen needs in one response. `last_sets` come from the last completed workout with that exercise in any template, `last_note` from the last completed workout of the same template. If either fails to load, the workout must still open.
- `app/database.py` and the `app/database/` package both exist. Import from `app.database`, which exports both.

## Frontend

- Components are grouped by feature in `src/components`. The workout screen is `sessions/SessionActive.jsx`.
- Call the API through `src/services`, which use `src/lib/api.js`. That client shows a toast for every error, so do not add another one. Pass `silent: true` to turn it off. It refreshes an expired token once and otherwise never retries.
- Requests wait up to 60 seconds, because the free Render server sleeps after 15 minutes without requests. `common/ServerStatus.jsx` checks it every minute while the app is visible.
- User settings are in the Supabase account (`user.user_metadata`, now only `auto_open_rest`), saved with `supabase.auth.updateUser`.
- Plain CSS, dark theme only. Use the variables from `src/theme.css`. `App.css` loads after the component styles, so overriding it needs a more specific selector.
- Design for a phone first and check a 320 × 568 screen. `Log set` must stay above the bottom navigation.
- Texts in the app are in English, short, without exclamation marks.
- Pure logic goes to `src/utils`, with a test in `utils.test.js`.

## Database

The tables are `exercises`, `workout_templates` → `template_exercises`, and `workout_sessions` → `session_exercises` → `exercise_sets`. A session is `active`, `completed` or `cancelled`, and a user has at most one active session.

- `backend/migrations/001` to `008` is the full schema. `supabase/migrations` lacks 003, 005 and 006. Add a new migration to both.
- Deleting an exercise also deletes its sets from old workouts (`ON DELETE CASCADE`), although the dialog in the app says otherwise. The proposed fix is in `PREDLOG_BRISANJE_VEZBI.md`.
- An exercise without sets in a completed workout counts as skipped.

## Known problems

Not fixed yet. Do not fix them as a side effect of other work; ask first.

- A `ValueError` from a Pydantic validator returns 500 instead of 422 (`validation_exception_handler` in `main.py`).
- `GET /api/progress/exercise/{id}/sessions` always returns 500. The frontend does not use it.
- `GET /api/progress/template/{id}/last-workout` is unused and waits for removal.
- `ProgressionService` and `utils/analytics.js` are not used by the app.

## Working on a change

- Branch from `v1`, unless `VODIC_IMPLEMENTACIJE.md` says otherwise.
- `VODIC_IMPLEMENTACIJE.md` (Serbian) has the status of planned work and a log of the user's decisions. Read it before changing the workout screen, do not ask again what it answers, and add new decisions to it.
- If something the user would notice is unclear, ask instead of guessing. Report bugs outside the task without fixing them.
- Make the smallest complete change. No new dependencies, options or abstractions that nobody asked for.
- Commit messages are in English: what changes in the first line, why below it.
- Older Markdown files in `frontend/` and `.kiro/` describe earlier versions. Trust the code over them.
