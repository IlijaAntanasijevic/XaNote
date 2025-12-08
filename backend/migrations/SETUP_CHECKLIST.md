# Database Setup Checklist

Use this checklist to ensure you've completed all steps for database configuration.

## Prerequisites

- [ ] Supabase account created at https://supabase.com
- [ ] Supabase project created
- [ ] Backend `.env` file configured with:
  - [ ] SUPABASE_URL
  - [ ] SUPABASE_KEY (anon key)
  - [ ] SUPABASE_SERVICE_KEY (service role key)

## Step 1: Apply Database Schema

- [ ] Open Supabase Dashboard (https://app.supabase.com)
- [ ] Navigate to SQL Editor
- [ ] Create new query
- [ ] Copy contents of `001_initial_schema.sql`
- [ ] Paste into SQL Editor
- [ ] Click "Run" (or Ctrl+Enter)
- [ ] Verify success message: "Success. No rows returned"

## Step 2: Apply Row Level Security

- [ ] Create new query in SQL Editor
- [ ] Copy contents of `002_row_level_security.sql`
- [ ] Paste into SQL Editor
- [ ] Click "Run" (or Ctrl+Enter)
- [ ] Verify success message

## Step 3: Verify Tables

- [ ] Go to Table Editor in Supabase Dashboard
- [ ] Verify these tables exist:
  - [ ] exercises
  - [ ] workout_templates
  - [ ] template_exercises
  - [ ] workout_sessions
  - [ ] session_exercises
  - [ ] exercise_sets

## Step 4: Verify RLS Policies

- [ ] Go to Authentication → Policies
- [ ] For each table, verify:
  - [ ] RLS toggle is ON (enabled)
  - [ ] Policies exist for: SELECT, INSERT, UPDATE, DELETE
  - [ ] Each policy references `auth.uid()`

### Tables to Check:
- [ ] exercises (4 policies)
- [ ] workout_templates (4 policies)
- [ ] template_exercises (4 policies)
- [ ] workout_sessions (4 policies)
- [ ] session_exercises (4 policies)
- [ ] exercise_sets (4 policies)

## Step 5: Verify Indexes

- [ ] Open SQL Editor
- [ ] Run this query:
  ```sql
  SELECT tablename, indexname 
  FROM pg_indexes 
  WHERE schemaname = 'public' 
  ORDER BY tablename, indexname;
  ```
- [ ] Verify indexes exist for:
  - [ ] User IDs on all main tables
  - [ ] Foreign keys
  - [ ] Status fields
  - [ ] Timestamp fields

## Step 6: Configure Authentication

- [ ] Go to Authentication → Settings
- [ ] Verify Email Auth is enabled
- [ ] Set Site URL to your frontend URL (e.g., http://localhost:5173)
- [ ] Add redirect URLs for development and production

## Step 7: Test Connection

- [ ] Open terminal in `backend` directory
- [ ] Activate virtual environment
- [ ] Run: `python migrations/verify_schema.py`
- [ ] Verify all checks pass

## Step 8: Create Test User (Optional)

- [ ] Go to Authentication → Users
- [ ] Click "Add user" → "Create new user"
- [ ] Enter test email and password
- [ ] Click "Create user"
- [ ] Note the user UUID for testing

## Step 9: Test RLS (Optional)

- [ ] Open SQL Editor
- [ ] Run queries from `common_queries.sql` to test:
  - [ ] Table access
  - [ ] RLS policies
  - [ ] Constraints
  - [ ] Indexes

## Step 10: Final Verification

- [ ] All tables created ✓
- [ ] All indexes created ✓
- [ ] RLS enabled on all tables ✓
- [ ] RLS policies configured ✓
- [ ] Authentication configured ✓
- [ ] Connection verified ✓
- [ ] Test user created (optional) ✓

## Troubleshooting

If any step fails, see:
- `SETUP_GUIDE.md` - Detailed instructions
- `common_queries.sql` - Debugging queries
- `README.md` - Quick reference

## Next Steps

After completing this checklist:

✅ **Database is ready!**

You can now proceed to:
- **Task 3**: Implement backend data models (Pydantic)
- **Task 4**: Implement repository layer
- **Task 5**: Implement authentication service

## Quick Reference

### Useful Commands

```bash
# Verify schema
cd backend
python migrations/verify_schema.py

# Run backend server
uvicorn main:app --reload --port 8000

# Run tests (after implementation)
pytest
```

### Useful Queries

```sql
-- Check all tables
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' ORDER BY table_name;

-- Check RLS status
SELECT tablename, rowsecurity FROM pg_tables 
WHERE schemaname = 'public' ORDER BY tablename;

-- List all users
SELECT id, email, created_at FROM auth.users;
```

## Notes

- Keep this checklist for reference
- Mark items as you complete them
- If you need to start over, use `rollback_all.sql`
- All migration files are in `backend/migrations/`
- Documentation is comprehensive - read it!

---

**Status**: ⬜ Not Started | ⏳ In Progress | ✅ Complete

**Last Updated**: [Date you complete setup]
