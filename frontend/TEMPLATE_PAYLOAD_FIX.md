# Template Payload Structure Fix

## Problem
When creating or updating templates, the frontend received a 422 validation error:
```json
{
  "type": "missing",
  "loc": ["body", "template_data"],
  "msg": "Field required",
  "input": null
}
```

## Root Cause
The frontend was sending template data as a flat object:
```json
{
  "name": "test",
  "training_day": "123",
  "exercise_ids": ["uuid1", "uuid2"]
}
```

But the backend expected a nested structure:
```json
{
  "template_data": {
    "name": "test",
    "training_day": "123"
  },
  "exercise_ids": ["uuid1", "uuid2"]
}
```

This mismatch occurred because the backend route signature uses separate parameters:
```python
async def create_template(
    template_data: WorkoutTemplateCreate,
    exercise_ids: Optional[List[UUID]] = Body(None),
    ...
)
```

## Solution
Updated the `templateService.js` to restructure the payload before sending:

### Create Method
```javascript
create: async (templateData) => {
  // Separate exercise_ids from template data
  const { exercise_ids, ...template } = templateData
  const payload = {
    template_data: template,
    exercise_ids: exercise_ids || null
  }
  const response = await apiClient.post('/api/templates', payload)
  return response.data
}
```

### Update Method
```javascript
update: async (id, templateData) => {
  // Separate exercise_ids from template data
  const { exercise_ids, ...template } = templateData
  const payload = {
    template_data: template,
    exercise_ids: exercise_ids || null
  }
  const response = await apiClient.put(`/api/templates/${id}`, payload)
  return response.data
}
```

## How It Works

1. **Frontend Component** sends flat object:
   ```javascript
   templateService.create({
     name: "Push Day",
     training_day: "Monday",
     exercise_ids: ["uuid1", "uuid2"]
   })
   ```

2. **Template Service** restructures it:
   ```javascript
   {
     template_data: { name: "Push Day", training_day: "Monday" },
     exercise_ids: ["uuid1", "uuid2"]
   }
   ```

3. **Backend** receives correctly structured data and processes it

## Files Modified
- `frontend/src/services/templateService.js` - Updated create and update methods

## Testing
After this fix:
1. Creating templates works without validation errors ✅
2. Updating templates works without validation errors ✅
3. Exercise IDs are properly included in templates ✅

## Benefits
- **Transparent**: Frontend components don't need to change
- **Maintainable**: Payload restructuring happens in one place
- **Consistent**: Both create and update use the same pattern
- **Backward Compatible**: No breaking changes to component code
