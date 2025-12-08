# Database Migrations

This directory contains SQL migration scripts for the Gym Tracker database.

## Migration Files

1. **001_initial_schema.sql** - Creates all database tables, indexes, and triggers
2. **002_row_level_security.sql** - Configures Row Level Security (RLS) policies for data isolation

## How to Apply Migrations

### Option 1: Using Supabase Dashboard (Recommended)

1. Log in to your Supabase project at https://app.supabase.com
2. Navigate to the **SQL Editor** in the left sidebar
3. Click **New Query**
4. Copy and paste the contents of each migration file in order:
   - First: `001_initial_schema.sql`
   - Second: `002_row_level_security.sql`
5. Click **Run** to execute each migration

### Option 2: Using Supabase CLI

If you have the Supabase CLI installed:

```bash
# Link your project (first time only)
supabase link --project-ref your-project-ref

# Apply migrations
supabase db push
```

### Option 3: Using Python Script

Run the migration script from the backend directory:

```bash
cd backend
python migrations/run_migrations.py
```

This will apply all migrations in order using your `.env` configuration.

## Verifying Migrations

After applying migrations, verify the setup:

1. **Check Tables**: In Supabase Dashboard → Table Editor, you should see:
   - exercises
   - workout_templates
   - template_exercises
   - workout_sessions
   - session_exercises
   - exercise_sets

2. **Check RLS**: In Supabase Dashboard → Authentication → Policies, verify that each table has RLS enabled with appropriate policies

3. **Check Indexes**: Run this query in SQL Editor:
   ```sql
   SELECT tablename, indexname 
   FROM pg_indexes 
   WHERE schemaname = 'public' 
   ORDER BY tablename, indexname;
   ```

## Database Schema Overview

```
auth.users (managed by Supabase)
    ↓
exercises
    ↓
workout_templates ←→ template_exercises → exercises
    ↓
workout_sessions
    ↓
session_exercises → exercises
    ↓
exercise_sets
```

## Row Level Security (RLS)

All tables have RLS enabled with policies that ensure:
- Users can only access their own data
- Data isolation is enforced at the database level
- No user can see or modify another user's workout data

## Rollback

To rollback migrations, you can drop all tables:

```sql
-- WARNING: This will delete all data!
DROP TABLE IF EXISTS exercise_sets CASCADE;
DROP TABLE IF EXISTS session_exercises CASCADE;
DROP TABLE IF EXISTS workout_sessions CASCADE;
DROP TABLE IF EXISTS template_exercises CASCADE;
DROP TABLE IF EXISTS workout_templates CASCADE;
DROP TABLE IF EXISTS exercises CASCADE;
DROP FUNCTION IF EXISTS update_updated_at_column CASCADE;
```

## Notes

- All timestamps use `TIMESTAMP WITH TIME ZONE` for proper timezone handling
- Foreign keys use `ON DELETE CASCADE` to maintain referential integrity
- Indexes are created for all foreign keys and commonly queried columns
- Constraints ensure data validity (e.g., positive weights, valid status values)
- The `updated_at` column is automatically updated via triggers
