# Remove Training Day Field

## Summary
Removed the "Training Day" field from workout templates as it was redundant - templates are already identified by their name.

## Changes Made

### Database
- **Migration**: `backend/migrations/003_remove_training_day.sql`
  - Removes `training_day` column from `workout_templates` table
- **Supabase Schema**: Updated `supabase/migrations/20241205000001_initial_schema.sql`
  - Removed `training_day VARCHAR(100)` from table definition

### Backend
- **Models** (`backend/app/models/schemas.py`):
  - Removed `training_day` field from `WorkoutTemplateBase`
  - Updated validator to only validate `name` field
  
- **Repository** (`backend/app/repositories/template_repository.py`):
  - `create_template()`: Removed `training_day` parameter
  - `update_template()`: Removed `training_day` parameter
  
- **Service** (`backend/app/services/template_service.py`):
  - Updated `create_template()` to not pass `training_day`
  - Updated `update_template()` to not pass `training_day`
  - Updated docstrings
  
- **Routes** (`backend/app/routes/templates.py`):
  - Updated API documentation to reflect removal

### Frontend
- **Components**:
  - `TemplateForm.jsx`: Removed training day input field and state
  - `TemplateList.jsx`: Removed training day display
  - `SessionStart.jsx`: Removed training day display from template cards
  - `SessionRecovery.jsx`: Removed training day display
  - `SessionActive.jsx`: Removed training day display
  
- **Services** (`templateService.js`):
  - Updated JSDoc comments to reflect removal

- **Historical Data**: 
  - `SessionHistory.jsx` and `SessionDetail.jsx` still reference `training_day` for displaying historical session data (sessions created before this change)

## Migration Instructions

### For Existing Databases

1. **Backup your database** before running migrations

2. **Run the migration**:
   ```sql
   -- In your Supabase SQL editor or via migration tool
   ALTER TABLE workout_templates DROP COLUMN IF EXISTS training_day;
   ```

3. **Restart backend server** to load updated models

4. **Clear frontend cache** and rebuild:
   ```bash
   cd frontend
   npm run build
   ```

### For New Deployments

The updated schema in `supabase/migrations/20241205000001_initial_schema.sql` will create tables without the `training_day` column.

## Impact

### What Still Works
- ✅ Creating templates (now simpler - just name + exercises)
- ✅ Updating templates
- ✅ Viewing templates
- ✅ Starting workouts from templates
- ✅ Historical session data (training_day preserved in old sessions)

### What Changed
- ❌ No more "Training Day" input field in template form
- ❌ No more training day display in template lists
- ❌ No more training day display in active sessions

### Benefits
- Simpler template creation flow
- Less redundant data (template name is sufficient)
- Cleaner UI
- Reduced database storage

## Rollback

If you need to rollback this change:

1. **Add column back**:
   ```sql
   ALTER TABLE workout_templates ADD COLUMN training_day VARCHAR(100);
   ```

2. **Revert code changes** using git:
   ```bash
   git revert <commit-hash>
   ```

## Testing

After applying changes:
1. Create a new template → Should work without training day field
2. Edit existing template → Should work without training day field
3. View template list → Should show only template names
4. Start workout from template → Should work normally
5. View historical sessions → Should still show training_day if it existed

## Notes

- Historical workout sessions that had `training_day` data will still display it in progress views
- This is intentional to preserve historical accuracy
- New sessions will not have training_day data
