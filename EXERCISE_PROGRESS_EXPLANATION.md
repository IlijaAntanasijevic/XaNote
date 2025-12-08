# Exercise Progress Feature Explanation

## What Exercise Progress Shows

The Exercise Progress tab displays a detailed history of your performance for each exercise over time. This helps you track your strength gains and workout consistency.

### Display Components

1. **Exercise Selector**
   - Dropdown menu to select any exercise from your exercise library
   - Auto-selects the first exercise by default

2. **Progress Table**
   Shows a chronological view of all workouts containing the selected exercise:
   
   | Date | Sets | Volume |
   |------|------|--------|
   | Jan 15, 2024 | 50 kg × 10, 55 kg × 8, 60 kg × 6 | 1,340 kg |
   | Jan 18, 2024 | 55 kg × 10, 60 kg × 8, 65 kg × 6 | 1,520 kg |
   
   - **Date**: When the workout was completed
   - **Sets**: Each set shown as "Weight × Reps" (heaviest weight is highlighted)
   - **Volume**: Total volume = sum of (weight × reps) for all sets

3. **Sorting**
   - Click the Date column header to toggle between:
     - Chronological order (oldest first) ↑
     - Reverse chronological (newest first) ↓

## Why It Might Be Empty

The Exercise Progress will be empty if:

1. **No Completed Workouts**
   - You haven't completed any workouts yet
   - Complete a workout session to start seeing data

2. **Exercise Not Used in Workouts**
   - The selected exercise hasn't been used in any completed workout
   - Try selecting a different exercise from the dropdown

3. **Workouts Not Completed**
   - Only completed workouts (not active or abandoned) appear in progress
   - Make sure to complete your workouts by clicking "Complete Workout"

## How to Populate Exercise Progress

1. **Create a Workout Template** (or use an existing one)
   - Go to Templates tab
   - Create a template with exercises

2. **Start a Workout**
   - Go to Workout tab
   - Start a workout from your template

3. **Log Your Sets**
   - Enter weight and reps for each set
   - Complete all exercises

4. **Complete the Workout**
   - Click "Complete Workout" button
   - This saves the workout to your history

5. **View Progress**
   - Go to Progress tab
   - Click "Exercise Progress"
   - Select an exercise to see your progression

## Recent Fixes

- Changed weight unit display from lbs to kg throughout the app
- Fixed volume calculation to show kg instead of lbs
- Fixed template name display in workout history
- Fixed exercise name display in workout history

## Data Structure

The backend returns progression data in this format:
```json
{
  "exercise": {
    "id": "uuid",
    "name": "Bench Press",
    "muscle_group": "Chest"
  },
  "progression": [
    {
      "session_id": "uuid",
      "session_date": "2024-01-15T10:00:00Z",
      "sets": [
        {"set_number": 1, "weight": 50, "reps": 10},
        {"set_number": 2, "weight": 55, "reps": 8},
        {"set_number": 3, "weight": 60, "reps": 6}
      ]
    }
  ]
}
```
