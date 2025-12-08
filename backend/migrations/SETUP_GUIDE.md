# Supabase Database Setup Guide

This guide walks you through setting up the Gym Tracker database schema, authentication, and Row Level Security policies in Supabase.

## Prerequisites

- A Supabase account (sign up at https://supabase.com)
- A Supabase project created
- Your Supabase credentials in `backend/.env`:
  - `SUPABASE_URL`
  - `SUPABASE_KEY` (anon key)
  - `SUPABASE_SERVICE_KEY` (service role key)

## Step 1: Apply Database Schema

### Using Supabase Dashboard (Recommended)

1. **Log in to Supabase Dashboard**
   - Go to https://app.supabase.com
   - Select your project

2. **Open SQL Editor**
   - Click on "SQL Editor" in the left sidebar
   - Click "New Query"

3. **Apply Initial Schema Migration**
   - Open `backend/migrations/001_initial_schema.sql`
   - Copy the entire contents
   - Paste into the SQL Editor
   - Click "Run" or press Ctrl+Enter
   - Wait for confirmation: "Success. No rows returned"

4. **Apply RLS Policies Migration**
   - Click "New Query" again
   - Open `backend/migrations/002_row_level_security.sql`
   - Copy the entire contents
   - Paste into the SQL Editor
   - Click "Run" or press Ctrl+Enter
   - Wait for confirmation

### Using Supabase CLI (Alternative)

```bash
# Install Supabase CLI (if not already installed)
npm install -g supabase

# Login to Supabase
supabase login

# Link your project
supabase link --project-ref your-project-ref

# Apply migrations
supabase db push
```

## Step 2: Verify Database Setup

### Check Tables

1. In Supabase Dashboard, go to "Table Editor"
2. Verify these tables exist:
   - ✓ exercises
   - ✓ workout_templates
   - ✓ template_exercises
   - ✓ workout_sessions
   - ✓ session_exercises
   - ✓ exercise_sets

### Check Indexes

Run this query in SQL Editor:

```sql
SELECT 
    tablename, 
    indexname,
    indexdef
FROM pg_indexes 
WHERE schemaname = 'public' 
ORDER BY tablename, indexname;
```

You should see indexes for:
- User IDs on all main tables
- Foreign keys
- Status fields
- Timestamp fields

### Check RLS Policies

1. Go to "Authentication" → "Policies" in the left sidebar
2. For each table, verify:
   - ✓ RLS is enabled (toggle should be ON)
   - ✓ Policies exist for: SELECT, INSERT, UPDATE, DELETE
   - ✓ Each policy checks `auth.uid() = user_id`

### Run Verification Script

From the backend directory:

```bash
cd backend
python migrations/verify_schema.py
```

This will check that all tables are accessible.

## Step 3: Configure Authentication

Supabase authentication is already configured by default. Verify settings:

1. **Go to Authentication → Settings**
2. **Check Email Auth is enabled**
   - Should be enabled by default
   - Confirm email can be disabled for development

3. **Configure Email Templates (Optional)**
   - Customize confirmation and password reset emails
   - Add your app branding

4. **Set Site URL**
   - Add your frontend URL (e.g., `http://localhost:5173`)
   - Add production URL when deploying

5. **Configure Redirect URLs**
   - Add allowed redirect URLs for OAuth flows
   - Include localhost for development

## Step 4: Test Authentication

### Create a Test User

1. Go to "Authentication" → "Users"
2. Click "Add user" → "Create new user"
3. Enter email and password
4. Click "Create user"

### Test with SQL

Run this query to verify the user was created:

```sql
SELECT id, email, created_at 
FROM auth.users 
LIMIT 5;
```

### Test RLS with User Context

```sql
-- This should return empty (no exercises yet)
SELECT * FROM exercises;

-- Try to insert an exercise (should fail without proper auth context)
INSERT INTO exercises (user_id, name) 
VALUES ('00000000-0000-0000-0000-000000000000', 'Test Exercise');
```

## Step 5: Verify RLS is Working

### Test Data Isolation

1. **Create two test users** in Authentication → Users
2. **Run SQL as User 1** (using their UUID):

```sql
-- Set the user context (replace with actual user UUID)
SET request.jwt.claim.sub = 'user-1-uuid-here';

-- Insert an exercise
INSERT INTO exercises (user_id, name) 
VALUES ('user-1-uuid-here', 'Bench Press');

-- Query exercises (should see only User 1's exercise)
SELECT * FROM exercises;
```

3. **Switch to User 2**:

```sql
-- Set different user context
SET request.jwt.claim.sub = 'user-2-uuid-here';

-- Query exercises (should NOT see User 1's exercise)
SELECT * FROM exercises;
```

If User 2 cannot see User 1's exercises, RLS is working correctly!

## Step 6: Configure Database Connection

### Update Backend Configuration

Your `backend/.env` should have:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
```

### Test Connection

```bash
cd backend
python -c "
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
print('✓ Connection successful!')
"
```

## Troubleshooting

### Tables Not Created

- Check SQL Editor for error messages
- Ensure UUID extension is enabled: `CREATE EXTENSION IF NOT EXISTS "uuid-ossp";`
- Verify you have admin access to the database

### RLS Policies Not Working

- Ensure RLS is enabled on each table (check the toggle)
- Verify policies reference `auth.uid()` correctly
- Check that foreign key relationships are correct in policies

### Authentication Issues

- Verify email auth is enabled in Authentication settings
- Check that Site URL is configured correctly
- Ensure CORS is configured for your frontend domain

### Connection Errors

- Verify Supabase URL and keys in `.env`
- Check that your IP is not blocked (Supabase allows all by default)
- Ensure you're using the correct keys (anon key for client, service key for admin)

## Next Steps

After completing this setup:

1. ✓ Database schema is created
2. ✓ Indexes are optimized
3. ✓ RLS policies protect user data
4. ✓ Authentication is configured
5. ✓ Connection is verified

You can now proceed to:
- **Task 3**: Implement backend data models and validation
- **Task 4**: Implement repository layer for data access
- **Task 5**: Implement authentication service and routes

## Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Row Level Security Guide](https://supabase.com/docs/guides/auth/row-level-security)
- [PostgreSQL RLS Documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Supabase Python Client](https://supabase.com/docs/reference/python/introduction)

## Database Schema Diagram

```
┌─────────────────┐
│   auth.users    │ (Managed by Supabase)
└────────┬────────┘
         │
         ├─────────────────────────────────────┐
         │                                     │
         ▼                                     ▼
┌─────────────────┐                  ┌──────────────────┐
│   exercises     │                  │ workout_templates│
│  - id           │                  │  - id            │
│  - user_id  ────┼──────────┐       │  - user_id  ─────┤
│  - name         │          │       │  - name          │
│  - created_at   │          │       │  - training_day  │
└────────┬────────┘          │       └────────┬─────────┘
         │                   │                │
         │                   │                │
         │                   ▼                ▼
         │          ┌──────────────────────────────┐
         │          │   template_exercises         │
         │          │  - id                        │
         │          │  - template_id (FK)          │
         └──────────┼─ - exercise_id (FK)          │
                    │  - order_index               │
                    └──────────────────────────────┘
                                   │
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
                    ▼                             │
         ┌────────────────────┐                   │
         │ workout_sessions   │                   │
         │  - id              │                   │
         │  - user_id  ───────┼───────────────────┘
         │  - template_id (FK)│
         │  - started_at      │
         │  - completed_at    │
         │  - status          │
         └─────────┬──────────┘
                   │
                   ▼
         ┌────────────────────┐
         │ session_exercises  │
         │  - id              │
         │  - session_id (FK) │
         │  - exercise_id (FK)├──────┐
         │  - order_index     │      │
         │  - needs_progression│     │
         └─────────┬──────────┘      │
                   │                 │
                   ▼                 │
         ┌────────────────────┐      │
         │  exercise_sets     │      │
         │  - id              │      │
         │  - session_exercise│      │
         │    _id (FK)        │      │
         │  - set_number      │      │
         │  - weight          │      │
         │  - reps            │      │
         └────────────────────┘      │
                                     │
         ┌───────────────────────────┘
         │
         ▼
    exercises table
```

## Security Notes

- **Never commit** `.env` files with real credentials
- **Use service role key** only in backend, never in frontend
- **RLS policies** ensure users can only access their own data
- **All passwords** are hashed by Supabase Auth
- **JWT tokens** expire and must be refreshed
- **HTTPS** is enforced by Supabase for all connections
