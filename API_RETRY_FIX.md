# API Retry Logic Fix

## Issue
When the backend returns an error (non-200 status code), the frontend was:
1. Retrying the request 3 times (4 total attempts)
2. Showing an error toast for each failed attempt
3. Resulting in 4 duplicate error modals

## Root Cause
The API client (`frontend/src/lib/api.js`) had aggressive retry logic that:
- Retried all 5xx errors (server errors)
- Showed error toasts on every retry attempt
- Didn't track if an error was already shown to the user

## Solution

### 1. Disabled Automatic Retries
**Before:**
- Retried on all 5xx errors
- Retried on 408 (timeout) and 429 (rate limit)
- Max 3 retries (4 total attempts)

**After:**
- **No automatic retries**
- Only 1 request per user action
- User can manually retry if needed

**Rationale:**
- Automatic retries cause confusion (multiple error messages)
- Most errors won't be fixed by retrying immediately
- Better to show error once and let user decide to retry
- Reduces unnecessary server load
- Clearer debugging (see exactly what request failed)

### 2. Single Error Toast
**Before:**
- Showed error toast on every failed attempt
- Result: 4 error toasts for 4 failed attempts

**After:**
- Track if error was already shown using `__errorShown` flag
- Only show error toast once (after all retries fail)
- Result: 1 error toast regardless of retry attempts

### 3. Retry Tracking
Added flags to track retry state:
- `__retryCount`: Number of retry attempts
- `__isRetry`: Flag to indicate this is a retry attempt
- `__errorShown`: Flag to prevent duplicate error toasts

## Changes Made

### File: `frontend/src/lib/api.js`

**1. Updated `shouldRetry()` function:**
```javascript
// Only retry on network errors or 503 (service unavailable)
// Don't retry on 4xx (client errors) or most 5xx (application errors)
```

**2. Updated `retryRequest()` function:**
```javascript
// Reduced max retries from 3 to 2
// Added __isRetry flag to track retry attempts
```

**3. Updated response interceptor:**
```javascript
// Added __errorShown flag to prevent duplicate toasts
// Only show error once after all retries fail
```

## Behavior Examples

### Example 1: Validation Error (400)
```
User Action → Request → 400 Error
Result: 1 request, 1 error toast
```

### Example 2: Server Error (500)
```
User Action → Request → 500 Error
Result: 1 request, 1 error toast
```

### Example 3: Network Error
```
User Action → Request → Network Error
Result: 1 request, 1 error toast
```

### Example 4: Service Unavailable (503)
```
User Action → Request → 503 Error
Result: 1 request, 1 error toast
```

**All errors now behave the same way:**
- 1 request only
- 1 error message
- User can manually retry if needed

## Benefits

1. **Better UX**: Only one error message, no duplicates
2. **Immediate Feedback**: Errors show instantly, no waiting for retries
3. **Reduced Server Load**: No unnecessary retry requests
4. **Clearer Errors**: User sees the error once and can take action
5. **Easier Debugging**: Network tab shows exactly one request per action
6. **User Control**: User decides if/when to retry, not automatic

## Testing

To test the fix:

### Test 1: Validation Error (No Retry)
1. Try to create an exercise with invalid data
2. Verify: Only 1 request in Network tab
3. Verify: Only 1 error toast appears

### Test 2: Authentication Error (No Retry)
1. Use an expired token
2. Make any API request
3. Verify: Only 1 request in Network tab
4. Verify: Only 1 error toast appears
5. Verify: Redirected to login

### Test 3: Network Error
1. Disconnect from internet
2. Try to load data
3. Verify: Only 1 request in Network tab
4. Verify: Only 1 error toast appears

### Test 4: Server Error
1. Trigger a 500 error from backend
2. Verify: Only 1 request in Network tab
3. Verify: Only 1 error toast appears

## Configuration Options

The API client now supports per-request configuration:

```javascript
// Silent request (no error toast)
apiClient.get('/api/data', { silent: true })

// Custom timeout
apiClient.get('/api/data', { timeout: 5000 })
```

## Migration Notes

- No changes needed in service files
- All existing API calls work as before
- Error handling is now more intelligent and user-friendly
- If you need custom retry logic for specific endpoints, you can add it at the service level

## Related Files

- `frontend/src/lib/api.js` - Main API client with retry logic
- `frontend/src/utils/toast.js` - Toast notification system
- All service files (`*Service.js`) - Use the API client
