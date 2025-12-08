# Auto-Populate Weights from Last Workout

## Feature Description

When you start a workout from a template, the app now automatically loads the weights and reps from your last completed workout using the same template. When you click "Add Set", the weight and reps fields are pre-filled with values from the previous workout.

## How It Works

### 1. Starting a Workout
- When you start a workout from a template, the app fetches your last completed workout using that same template
- The data is loaded in the background

### 2. Adding Sets
- Click "Add Set" on any exercise
- The weight and reps fields are automatically populated with:
  - **First set**: Values from the first set of that exercise in your last workout
  - **Subsequent sets**: Values from the corresponding set number, or the last set if you're doing more sets than before

### 3. Previous Workout Display
- Above each exercise, you'll see "Previous session:" showing all sets from your last workout
- Example: `50kg × 10, 55kg × 8, 60kg × 6`

### 4. Flexibility
- The pre-filled values are just suggestions - you can edit them before saving
- Use the +/- buttons to quickly adjust weight and reps
- If no previous workout exists, fields start empty as before

## Implementation Details

### Backend Changes

**New API Endpoint**: `GET /api/progress/template/{template_id}/last-workout`
- Returns exercise data with sets from the most recent completed session
- Response format:
```json
{
  "exercise_id_1": {
    "sets": [
      {"set_number": 1, "weight": 50, "reps": 10},
      {"set_number": 2, "weight": 55, "reps": 8}
    ]
  },
  "exercise_id_2": {...}
}
```

**New Service Method**: `ProgressService.get_last_template_workout()`
- Finds the most recent completed session for a template
- Retrieves all exercises and their sets
- Returns data organized by exercise_id

### Frontend Changes

**SessionActive Component**:
- Fetches previous workout data when session starts
- Passes data to each ExerciseCard component

**ExerciseCard Component**:
- Already had support for `previousData` prop (now being used)
- Displays previous session data above exercise
- Passes previous set data to SetEntry components

**SetEntry Component**:
- Already had auto-population logic (now being triggered)
- Pre-fills weight and reps from `previousSet` prop

## Files Modified

1. `backend/app/services/progress_service.py`
   - Added `get_last_template_workout()` method

2. `backend/app/routes/progress.py`
   - Added `/template/{template_id}/last-workout` endpoint

3. `frontend/src/services/progressService.js`
   - Added `getLastTemplateWorkout()` method

4. `frontend/src/components/sessions/SessionActive.jsx`
   - Added previous workout data fetching
   - Passes data to ExerciseCard components

## Usage Example

### Scenario: Bench Press Progression

**Last Workout (Dec 1)**:
- Set 1: 50 kg × 10 reps
- Set 2: 52.5 kg × 8 reps
- Set 3: 55 kg × 6 reps

**New Workout (Dec 6)**:
1. Start workout from same template
2. Navigate to Bench Press exercise
3. See "Previous session: 50kg × 10, 52.5kg × 8, 55kg × 6"
4. Click "Add Set"
5. Fields auto-populate with: Weight: 50, Reps: 10
6. Adjust if needed (e.g., increase to 52.5 kg)
7. Save set
8. Click "Add Set" again
9. Fields auto-populate with: Weight: 52.5, Reps: 8
10. Continue...

## Benefits

- **Faster workout logging**: No need to remember or look up previous weights
- **Progressive overload tracking**: Easy to see what you did last time and aim to beat it
- **Consistency**: Helps maintain proper progression between workouts
- **Convenience**: Especially useful for templates with many exercises

## Testing

To test the feature:
1. Complete a workout from a template (if you haven't already)
2. Start a new workout from the same template
3. Click "Add Set" on any exercise
4. Verify the weight and reps are pre-filled
5. Check that the "Previous session" display shows your last workout data

## Notes

- Only works for workouts started from templates (not custom workouts)
- Only shows data from completed workouts (not cancelled ones)
- If you've never done this template before, fields start empty
- Previous data is per-template, not per-exercise (so switching templates shows different data)
