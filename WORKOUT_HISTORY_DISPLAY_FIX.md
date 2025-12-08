# Workout History Display Fix

## Issues Fixed

### 1. "Custom Workout" Display Issue
**Problem**: When opening a workout from Progress/Workout History, it showed "Custom Workout" instead of the actual template name.

**Root Cause**: The backend `get_session_with_exercises` method wasn't fetching the template name from the `workout_templates` table.

**Solution**: Updated `backend/app/repositories/session_repository.py` to:
- Join with `workout_templates` table when a `template_id` exists
- Populate `template_name` and `training_day` fields in the session data

### 2. "Unknown Exercise" Display Issue
**Problem**: Exercise names showed as "Unknown Exercise" in the workout history detail view.

**Root Cause**: The exercise name was nested in the response as `exercise.exercises.name` but the frontend was looking for `exercise.exercise_name`.

**Solution**: Updated `backend/app/repositories/session_repository.py` to:
- Flatten the exercise data structure
- Add `exercise_name` field at the top level for easier frontend access

### 3. Weight Display in lbs Instead of kg
**Problem**: Weights were displayed in lbs instead of kg.

**Root Cause**: The `formatWeight` function in `frontend/src/utils/formatters.js` defaulted to 'lbs'.

**Solution**: Changed the default unit from 'lbs' to 'kg' in the `formatWeight` function.

## Files Modified

1. `backend/app/repositories/session_repository.py`
   - Enhanced `get_session_with_exercises` method to fetch template info
   - Added exercise name flattening for frontend compatibility

2. `frontend/src/utils/formatters.js`
   - Changed default weight unit from 'lbs' to 'kg'

## Testing

To verify the fixes:
1. Complete a workout session using a template
2. Navigate to Progress > Workout History
3. Click on a completed workout
4. Verify:
   - Template name is displayed correctly (not "Custom Workout")
   - Exercise names are displayed correctly (not "Unknown Exercise")
   - Weights are shown in kg (not lbs)
