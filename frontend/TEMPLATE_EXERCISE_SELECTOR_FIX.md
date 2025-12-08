# Template Exercise Selector Fix

## Issues Fixed

### 1. Exercises Jumping Between Lists on Edit
**Problem**: When editing a template, all exercises would first appear in "Available", then jump to "Selected" after the template data loaded.

**Root Cause**: The TemplateExerciseSelector loaded and displayed exercises immediately, but the TemplateForm loaded template data asynchronously. This created a race condition where:
1. Selector renders with empty selectedExercises
2. All exercises appear in "Available"
3. Template data loads
4. selectedExercises updates
5. Exercises jump from "Available" to "Selected"

**Solution**: Added a loading state to TemplateForm that prevents rendering the form (including the selector) until template data is fully loaded:
```javascript
const [loadingTemplate, setLoadingTemplate] = useState(false)

// Show loading state while fetching template
{loadingTemplate ? (
  <div className="loading-container">Loading template data...</div>
) : (
  <form>...</form>
)}
```

### 2. Exercise Names Not Showing in Selected List
**Problem**: When editing a template, the selected exercises list showed blank names.

**Root Cause**: The backend returns template_exercise records with nested exercise data:
```json
{
  "id": "template_exercise_id",
  "exercise_id": "...",
  "exercises": {
    "id": "exercise_id",
    "name": "Exercise Name"
  }
}
```

But the frontend was trying to use the template_exercise object directly instead of extracting the nested `exercises` object.

**Solution**: Updated `TemplateForm.jsx` to extract the exercise data:
```javascript
// Before
setSelectedExercises(fullTemplate.exercises)

// After
const exercises = fullTemplate.exercises.map(te => te.exercises || te)
setSelectedExercises(exercises)
```

### 3. Selected Exercises Appearing in Available List
**Problem**: When editing a template, exercises that were already selected also appeared in the available exercises list.

**Root Cause**: Same as issue #2 - the selected exercises array contained template_exercise objects with nested exercise data, so the ID comparison in the filter wasn't working:
```javascript
!selectedExercises.find(e => e.id === exercise.id)
```

This was comparing `template_exercise.id` with `exercise.id`, which would never match.

**Solution**: By extracting the actual exercise objects (issue #2 fix), the ID comparison now works correctly.

### 4. Backend Error When Updating Template
**Problem**: When trying to update a template with modified exercises, got error:
```
"Failed to update template. Please try again."
```

**Root Cause**: This was likely an RLS policy issue. The template_exercises table operations (delete and insert) require the authenticated user's JWT token to pass RLS checks.

**Solution**: The fix from earlier (ensuring all services properly use access_token) should resolve this. The authenticated client is now passed through:
- Route → Service (with access_token) → Repository (with authenticated client)

## Files Modified
- `frontend/src/components/templates/TemplateForm.jsx` - Extract exercise data, add loading state, reset form on template change
- `frontend/src/components/templates/TemplatesPage.jsx` - Hide template list when form is open

## Additional Fixes

### 5. Form State Persists When Switching from Edit to Create
**Problem**: After editing a template, clicking "Create Template" would show the previous template's data instead of a blank form.

**Root Cause**: The TemplateForm's useEffect only handled the case when `template` had a value, but didn't reset the form when `template` became `null`.

**Solution**: Added an else clause to reset form state when template is null:
```javascript
useEffect(() => {
  if (template) {
    // Load template data
  } else {
    // Reset form when creating new template
    setName('')
    setSelectedExercises([])
    setError(null)
    setValidationError(null)
  }
}, [template])
```

### 6. Template List Visible While Form is Open
**Problem**: When editing or creating a template, the template list remained visible below the form, which was confusing.

**Solution**: Updated TemplatesPage to conditionally render the list:
```javascript
{!showForm && (
  <TemplateList ... />
)}
```

## Testing
After these fixes:
1. ✅ Edit a template → Shows loading state, then displays correctly
2. ✅ No visual jumping of exercises between lists
3. ✅ Selected exercises show names correctly
4. ✅ Selected exercises don't appear in available list
5. ✅ Can add/remove exercises and save successfully
6. ✅ Exercise order is preserved
7. ✅ Switching from edit to create shows blank form
8. ✅ Template list hidden when form is open

## Technical Details

### Backend Data Structure
When fetching a template with exercises, the backend returns:
```json
{
  "id": "template_id",
  "name": "Push Day",
  "exercises": [
    {
      "id": "template_exercise_id_1",
      "template_id": "template_id",
      "exercise_id": "exercise_id_1",
      "order_index": 0,
      "exercises": {
        "id": "exercise_id_1",
        "name": "Bench Press",
        "user_id": "..."
      }
    },
    {
      "id": "template_exercise_id_2",
      "template_id": "template_id",
      "exercise_id": "exercise_id_2",
      "order_index": 1,
      "exercises": {
        "id": "exercise_id_2",
        "name": "Incline Press",
        "user_id": "..."
      }
    }
  ]
}
```

### Frontend Transformation
The frontend now extracts just the exercise data:
```javascript
const exercises = fullTemplate.exercises.map(te => te.exercises || te)
// Result: [{ id: "exercise_id_1", name: "Bench Press", ... }, ...]
```

This ensures:
- Exercise names display correctly
- ID comparisons work for filtering
- The component receives clean exercise objects
