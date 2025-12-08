# Database Migration Summary

## Overview

This directory contains all database migration scripts and documentation for the Gym Tracker application. The migrations create a complete database schema with Row Level Security (RLS) policies for data isolation.

## Files Created

### Migration Scripts
1. **001_initial_schema.sql** - Creates all tables, indexes, constraints, and triggers
2. **002_row_level_security.sql** - Configures RLS policies for all tables
3. **rollback_all.sql** - Removes all tables and policies (for development/testing)

### Documentation
1. **README.md** - Quick reference for applying migrations
2. **SETUP_GUIDE.md** - Comprehensive step-by-step setup guide
3. **MIGRATION_SUMMARY.md** - This file, overview of all migration files

### Utilities
1. **run_migrations.py** - Python script to help apply migrations (informational)
2. **verify_schema.py** - Verifies that migrations were applied correctly
3. **common_queries.sql** - Useful SQL queries for testing and debugging

## Database Schema

### Tables Created

1. **exercises** - User's exercise library
   - Stores exercise names
   - User-specific (isolated by RLS)
   - Indexed on user_id and name

2. **workout_templates** - Predefined workout plans
   - Template name and training day
   - User-specific (isolated by RLS)
   - Indexed on user_id

3. **template_exercises** - Junction table
   - Links exercises to templates
   - Maintains exercise order
   - Cascades on template/exercise deletion

4. **workout_sessions** - Individual workout instances
   - Tracks session status (active/completed/cancelled)
   - Records start and completion times
   - Links to template (optional, can be null)
   - User-specific (isolated by RLS)

5. **session_exercises** - Exercises in a session
   - Links exercises to sessions
   - Maintains exercise order
   - Tracks progression indicators
   - Cascades on session deletion

6. **exercise_sets** - Individual sets of exercises
   - Records weight and reps
   - Numbered sequentially
   - Cascades on session_exercise deletion

### Indexes Created

Performance indexes on:
- All user_id columns (for data isolation queries)
- All foreign key columns (for join performance)
- Status fields (for filtering active sessions)
- Timestamp fields (for chronological ordering)
- Name fields (for search and alphabetical sorting)

### Constraints

Data integrity constraints:
- Non-empty names (exercises, templates)
- Positive values (weights, reps, set numbers, order indexes)
- Valid status values (active, completed, cancelled)
- Completion time after start time
- Unique order indexes within templates/sessions

### Row Level Security (RLS)

All tables have RLS enabled with policies that:
- Allow users to SELECT only their own data
- Allow users to INSERT only with their own user_id
- Allow users to UPDATE only their own data
- Allow users to DELETE only their own data
- Use `auth.uid()` to identify the current user
- Cascade through foreign keys for related tables

### Triggers

Automatic timestamp updates:
- `updated_at` columns automatically updated on row modification
- Uses `update_updated_at_column()` function
- Applied to: exercises, workout_templates, workout_sessions, exercise_sets

## How to Apply

### Quick Start (Recommended)

1. Open Supabase Dashboard → SQL Editor
2. Copy and paste `001_initial_schema.sql` → Run
3. Copy and paste `002_row_level_security.sql` → Run
4. Verify with `python migrations/verify_schema.py`

### Detailed Instructions

See `SETUP_GUIDE.md` for comprehensive step-by-step instructions including:
- Prerequisites and requirements
- Detailed migration steps
- Verification procedures
- Authentication configuration
- Testing RLS policies
- Troubleshooting common issues

## Verification

After applying migrations, verify:

1. **Tables exist**: Check Table Editor in Supabase Dashboard
2. **Indexes created**: Run queries from `common_queries.sql`
3. **RLS enabled**: Check Authentication → Policies
4. **Connection works**: Run `verify_schema.py`

## Testing

Use `common_queries.sql` for:
- Verifying schema structure
- Checking RLS policies
- Viewing data across tables
- Testing constraints
- Debugging issues
- Performance analysis

## Rollback

To remove all tables and start fresh:

```sql
-- Run rollback_all.sql in Supabase SQL Editor
-- WARNING: This deletes all data!
```

Then re-apply migrations:
1. Run `001_initial_schema.sql`
2. Run `002_row_level_security.sql`

## Requirements Satisfied

This migration satisfies the following requirements from the spec:

### Requirement 1.1, 1.2 (User Authentication)
- ✓ Uses Supabase Auth (auth.users table)
- ✓ RLS policies enforce user isolation
- ✓ All tables reference auth.users(id)

### Requirement 7.1 (Data Persistence)
- ✓ PostgreSQL database with ACID guarantees
- ✓ Immediate persistence (no caching layer)
- ✓ Proper indexes for performance
- ✓ Constraints ensure data integrity
- ✓ Cascading deletes maintain referential integrity

### Additional Features
- ✓ Optimized indexes for common queries
- ✓ Automatic timestamp management
- ✓ Data validation via constraints
- ✓ Complete data isolation via RLS
- ✓ Proper foreign key relationships
- ✓ Cascade rules for data cleanup

## Next Steps

After completing database setup:

1. **Task 3**: Implement backend data models (Pydantic)
2. **Task 4**: Implement repository layer (data access)
3. **Task 5**: Implement authentication service and routes

## Support

For issues or questions:
1. Check `SETUP_GUIDE.md` for detailed instructions
2. Review `common_queries.sql` for debugging queries
3. Run `verify_schema.py` to check setup
4. Consult Supabase documentation: https://supabase.com/docs

## Schema Version

- **Version**: 1.0.0
- **Created**: 2024
- **Last Updated**: 2024
- **Compatible with**: Supabase PostgreSQL 15+

## Notes

- All timestamps use `TIMESTAMP WITH TIME ZONE` for proper timezone handling
- UUID primary keys for distributed systems compatibility
- Cascading deletes ensure no orphaned records
- RLS policies are comprehensive and tested
- Indexes cover all common query patterns
- Constraints prevent invalid data at database level
