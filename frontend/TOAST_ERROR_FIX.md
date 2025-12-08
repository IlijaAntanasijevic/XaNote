# Toast Error Rendering Fix

## Problem
When creating a workout or performing other actions, users encountered a React error:
```
Error: Objects are not valid as a React child (found: object with keys {type, loc, msg, input})
```

## Root Cause
When FastAPI returns validation errors, it sends them as an array of objects with the structure:
```json
{
  "detail": [
    {
      "type": "...",
      "loc": ["...", "..."],
      "msg": "Error message",
      "input": "..."
    }
  ]
}
```

The frontend's error handling code was trying to display this object directly in the Toast component, which caused React to throw an error because objects cannot be rendered as React children.

## Solution

### 1. Enhanced Error Message Extraction (`src/lib/api.js`)
Updated the `getErrorMessage()` function to properly handle different types of error responses:

- **String detail**: Returns the string directly
- **Array detail** (validation errors): Extracts the first error's `msg` field
- **Object detail**: Tries to extract `msg`, `message`, or provides a fallback
- **Fallback**: Returns user-friendly generic messages

### 2. Added Safety Guard in Toast Component (`src/components/common/Toast.jsx`)
Added a `renderMessage()` helper function that:
- Checks if the message is a string (safe to render)
- If it's an object, extracts meaningful text from common fields
- Converts any other type to a string
- Provides a fallback message if extraction fails

## Example Error Handling

### Before
```javascript
// This would crash React
toast.error({ type: "...", loc: [...], msg: "...", input: "..." })
```

### After
```javascript
// Safely extracts and displays: "Error message"
toast.error({ type: "...", loc: [...], msg: "Error message", input: "..." })
```

## Files Modified
- `frontend/src/lib/api.js` - Enhanced error message extraction
- `frontend/src/components/common/Toast.jsx` - Added safety guard for rendering

## Testing
After these changes:
1. Validation errors from the backend are displayed as readable messages
2. The Toast component never crashes when receiving non-string messages
3. Users see helpful error messages instead of React errors

## Benefits
- **Robust**: Handles any type of error response from the backend
- **User-friendly**: Always displays readable error messages
- **Fail-safe**: Multiple layers of protection prevent React crashes
- **Maintainable**: Clear error handling logic that's easy to extend
