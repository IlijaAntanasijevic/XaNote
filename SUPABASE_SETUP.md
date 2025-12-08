# Supabase Setup Guide for Gym Tracker

This guide provides step-by-step instructions for setting up Supabase for the Gym Tracker application.

## Table of Contents

1. [Create Supabase Project](#create-supabase-project)
2. [Apply Database Migrations](#apply-database-migrations)
3. [Configure Authentication](#configure-authentication)
4. [Get API Credentials](#get-api-credentials)
5. [Verify Setup](#verify-setup)
6. [Troubleshooting](#troubleshooting)

## Create Supabase Project

### Step 1: Sign Up for Supabase

1. Go to [supabase.com](https://supabase.com)
2. Click **Start your project**
3. Sign up with GitHub, Google, or email
4. Verify your email if required

### Step 2: Create a New Project

1. Click **New Project** in your dashboard
2. Fill in project details:
   - **Name**: `gym-tracker` (or your preferred name)
   - **Database Password**: Generate a strong password (save this!)
   - **Region**: Choose closest to your users
   - **Pricing Plan**: Free tier is sufficient for development
3. Click **Create new project**
4. Wait 2-3 minutes for project initialization

## Apply Database Migrations

### Option 1: Using Supabase Dashboard (Recommended)

#### Step 1: Open SQL Editor

1. In your Supabase project dashboard
2. Click **SQL Editor** in the left sidebar
3. Click **New Query**

#### Step 2: Run Initial Schema Migration

1. Open the file: `supabase/migrations/20241205000001_initial_schema.sql`
2. Copy the entire contents
3. Paste into the SQL Editor
4. Click **Run** (or press Ctrl/Cmd + Enter)
5. Wait for success message: "Success. No rows returned"

This creates:
- All database tables (exercises, workout_templates, etc.)
- Indexes for performance
- Triggers for automatic timestamp updates
- Row Level Security (RLS) policies

#### Step 3: Verify Tables Created

1. Click **Table Editor** in the left sidebar
2. You should see these tables:
   - ✅ exercises
   - ✅ workout_templates
   - ✅ template_exercises
   - ✅ workout_sessions
   - ✅ session_exercises
   - ✅ exercise_sets

### Option 2: Using Supabase CLI

If you prefer command-line tools:

```bash
# Install Supabase CLI
npm install -g supabase

# Login to Supabase
supabase login

# Link your project (get project ref from dashboard URL)
supabase link --project-ref your-project-ref

# Apply migrations
supabase db push
```

## Configure Authentication

Supabase Auth is pre-configured, but verify these settings:

### Step 1: Check Email Auth Settings

1. Go to **Authentication** → **Providers** in the left sidebar
2. Verify **Email** provider is enabled (should be by default)
3. Optional: Disable "Confirm email" for development (re-enable for production)

### Step 2: Configure Site URL

1. Go to **Authentication** → **URL Configuration**
2. Set **Site URL**:
   - Development: `http://localhost:5173`
   - Production: Your deployed frontend URL
3. Add **Redirect URLs**:
   - `http://localhost:5173/**` (for development)
   - Your production URL (when deploying)

### Step 3: Configure Email Templates (Optional)

1. Go to **Authentication** → **Email Templates**
2. Customize templates for:
   - Confirm signup
   - Reset password
   - Magic link
3. Add your branding and styling

## Get API Credentials

### Step 1: Find Your Credentials

1. Go to **Settings** → **API** in the left sidebar
2. You'll see:
   - **Project URL**: `https://xxxxx.supabase.co`
   - **API Keys**:
     - `anon` `public` - Safe to use in frontend
     - `service_role` `secret` - NEVER expose in frontend

### Step 2: Copy Credentials

Copy these values for your environment files:

**For Backend (.env):**
```bash
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGc... (anon key)
SUPABASE_SERVICE_KEY=eyJhbGc... (service_role key)
```

**For Frontend (.env):**
```bash
VITE_SUPABASE_URL=https://xxxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGc... (anon key)
```

⚠️ **Important**: 
- The `service_role` key should ONLY be used in the backend
- Never commit `.env` files to version control
- Use `.env.example` as a template

## Verify Setup

### Step 1: Check Row Level Security (RLS)

1. Go to **Authentication** → **Policies**
2. For each table, verify:
   - ✅ RLS is **enabled** (toggle should be green/on)
   - ✅ Policies exist for SELECT, INSERT, UPDATE, DELETE
   - ✅ Each policy checks `auth.uid() = user_id`

### Step 2: Create Test User

1. Go to **Authentication** → **Users**
2. Click **Add user** → **Create new user**
3. Enter:
   - Email: `test@example.com`
   - Password: `TestPassword123!`
   - Auto Confirm User: ✅ (for testing)
4. Click **Create user**

### Step 3: Test Database Connection

From your backend directory:

```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Test connection
python -c "
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
url = os.getenv('SUPABASE_URL')
key = os.getenv('SUPABASE_KEY')

if not url or not key:
    print('❌ Missing credentials in .env')
    exit(1)

try:
    client = create_client(url, key)
    print('✅ Connection successful!')
    print(f'Connected to: {url}')
except Exception as e:
    print(f'❌ Connection failed: {e}')
"
```

### Step 4: Verify Schema

Run the verification script:

```bash
cd backend
python migrations/verify_schema.py
```

Expected output:
```
✅ All tables exist and are accessible
✅ exercises table: OK
✅ workout_templates table: OK
✅ template_exercises table: OK
✅ workout_sessions table: OK
✅ session_exercises table: OK
✅ exercise_sets table: OK
```

### Step 5: Test RLS Policies

In Supabase SQL Editor, run:

```sql
-- This should work (returns empty result)
SELECT * FROM exercises;

-- This should work (inserts with your user_id)
INSERT INTO exercises (user_id, name) 
VALUES (auth.uid(), 'Test Exercise');

-- Verify it was inserted
SELECT * FROM exercises;

-- Clean up
DELETE FROM exercises WHERE name = 'Test Exercise';
```

## Database Schema Overview

After setup, your database will have this structure:

```
┌─────────────────────────────────────────────────────────────┐
│                        auth.users                            │
│                  (Managed by Supabase)                       │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌──────────────────┐          ┌──────────────────────┐
│    exercises     │          │  workout_templates   │
│  - id (PK)       │          │  - id (PK)           │
│  - user_id (FK)  │◄─────┐   │  - user_id (FK)      │
│  - name          │      │   │  - name              │
│  - created_at    │      │   │  - training_day      │
│  - updated_at    │      │   └──────────┬───────────┘
└──────────────────┘      │              │
                          │              ▼
                          │   ┌──────────────────────┐
                          │   │ template_exercises   │
                          │   │  - id (PK)           │
                          │   │  - template_id (FK)  │
                          └───┼─ - exercise_id (FK)  │
                              │  - order_index       │
                              └──────────┬───────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │  workout_sessions    │
                              │  - id (PK)           │
                              │  - user_id (FK)      │
                              │  - template_id (FK)  │
                              │  - started_at        │
                              │  - completed_at      │
                              │  - status            │
                              └──────────┬───────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │  session_exercises   │
                              │  - id (PK)           │
                              │  - session_id (FK)   │
                              │  - exercise_id (FK)  │
                              │  - order_index       │
                              │  - needs_progression │
                              └──────────┬───────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │   exercise_sets      │
                              │  - id (PK)           │
                              │  - session_exercise  │
                              │    _id (FK)          │
                              │  - set_number        │
                              │  - weight            │
                              │  - reps              │
                              └──────────────────────┘
```

## Troubleshooting

### Issue: "relation does not exist" Error

**Cause**: Migrations haven't been applied

**Solution**:
1. Go to SQL Editor in Supabase dashboard
2. Run the migration file: `supabase/migrations/20241205000001_initial_schema.sql`
3. Verify tables exist in Table Editor

### Issue: "permission denied for table" Error

**Cause**: RLS policies not configured or user not authenticated

**Solution**:
1. Check RLS is enabled: Authentication → Policies
2. Verify policies exist for the table
3. Ensure you're authenticated (check auth token)

### Issue: Can't Connect to Supabase

**Cause**: Wrong credentials or network issue

**Solution**:
1. Verify `SUPABASE_URL` and `SUPABASE_KEY` in `.env`
2. Check project is active in Supabase dashboard
3. Try accessing the URL in browser (should show Supabase page)
4. Check firewall/network settings

### Issue: "new row violates row-level security policy"

**Cause**: Trying to insert data without proper authentication

**Solution**:
1. Ensure user is authenticated
2. Check `user_id` matches `auth.uid()`
3. Verify RLS policies allow the operation

### Issue: Tables Exist But Can't Query Them

**Cause**: RLS is enabled but no policies exist

**Solution**:
1. Run the RLS migration: `002_row_level_security.sql`
2. Or temporarily disable RLS for testing (not recommended for production)

### Issue: "JWT expired" or "Invalid JWT"

**Cause**: Authentication token expired

**Solution**:
1. Implement token refresh in your application
2. Re-authenticate the user
3. Check token expiration settings in Supabase

## Security Best Practices

### ✅ Do's

- ✅ Enable RLS on all tables
- ✅ Use `anon` key in frontend
- ✅ Use `service_role` key only in backend
- ✅ Keep credentials in `.env` files
- ✅ Add `.env` to `.gitignore`
- ✅ Use HTTPS in production
- ✅ Validate all user inputs
- ✅ Set up proper CORS origins

### ❌ Don'ts

- ❌ Never commit `.env` files
- ❌ Never expose `service_role` key in frontend
- ❌ Don't disable RLS in production
- ❌ Don't use weak passwords
- ❌ Don't allow public access to tables
- ❌ Don't skip input validation

## Next Steps

After completing Supabase setup:

1. ✅ Configure backend `.env` with Supabase credentials
2. ✅ Configure frontend `.env` with Supabase credentials
3. ✅ Start backend server: `uvicorn main:app --reload`
4. ✅ Start frontend server: `npm run dev`
5. ✅ Test registration and login
6. ✅ Create test data (exercises, templates, sessions)

## Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Supabase Auth Guide](https://supabase.com/docs/guides/auth)
- [Row Level Security](https://supabase.com/docs/guides/auth/row-level-security)
- [Supabase Python Client](https://supabase.com/docs/reference/python/introduction)
- [Supabase JavaScript Client](https://supabase.com/docs/reference/javascript/introduction)

## Support

If you encounter issues:

1. Check Supabase status: [status.supabase.com](https://status.supabase.com)
2. Review Supabase logs in dashboard
3. Check this troubleshooting section
4. Consult Supabase documentation
5. Check Supabase Discord community

## Database Maintenance

### Backups

Supabase automatically backs up your database:
- Free tier: Daily backups, 7-day retention
- Pro tier: Daily backups, 30-day retention
- Point-in-time recovery available on Pro tier

### Monitoring

Monitor your database:
1. Go to **Database** → **Monitoring**
2. Check:
   - Connection count
   - Database size
   - Query performance
   - Error rates

### Optimization

For better performance:
1. Indexes are already created by migrations
2. Monitor slow queries in Database → Query Performance
3. Consider adding indexes for custom queries
4. Use connection pooling (built into Supabase)

## Cost Estimates

**Free Tier Includes:**
- 500 MB database space
- 50,000 monthly active users
- 2 GB bandwidth
- 1 GB file storage
- Unlimited API requests

**When to Upgrade:**
- Database > 500 MB
- Need more than 7-day backups
- Require point-in-time recovery
- Need custom domains
- Want priority support

For most hobby projects, the free tier is sufficient.
