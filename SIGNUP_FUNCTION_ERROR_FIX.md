# "signUp is not a function" Error Fix

## Problem
Getting error: "signUp is not a function" when trying to register.

## Root Cause
This is likely a browser caching issue where the old version of AuthContext is still loaded.

## Solutions Applied

### 1. Added Defensive Code
Updated `RegisterPage.jsx` to handle missing signUp function gracefully:

```javascript
const auth = useAuth()
const { signUp } = auth || {}

// In handleSubmit:
if (!signUp) {
  throw new Error('Authentication service not available. Please refresh the page.')
}
```

### 2. Added Debug Logging
Added console logging in `AuthContext.jsx` to verify functions are defined:

```javascript
console.log('AuthContext value:', { 
  hasSignUp: typeof signUp === 'function',
  hasSignIn: typeof signIn === 'function',
  hasSignOut: typeof signOut === 'function'
})
```

## How to Fix

### Option 1: Hard Refresh Browser (Recommended)
1. Open the app in browser
2. Press `Ctrl + Shift + R` (Windows/Linux) or `Cmd + Shift + R` (Mac)
3. This clears the cache and reloads

### Option 2: Clear Browser Cache
1. Open DevTools (F12)
2. Right-click the refresh button
3. Select "Empty Cache and Hard Reload"

### Option 3: Restart Dev Server
```bash
# Stop frontend (Ctrl+C)
# Then restart:
cd frontend
npm run dev
```

### Option 4: Clear Node Modules Cache
```bash
cd frontend
rm -rf node_modules/.vite
npm run dev
```

## Verification

After refreshing, check the browser console. You should see:
```
AuthContext value: { hasSignUp: true, hasSignIn: true, hasSignOut: true }
```

If you see `hasSignUp: false`, then there's a code issue. If you see `hasSignUp: true`, the cache was the problem.

## Testing

1. Open browser DevTools (F12)
2. Go to Console tab
3. Navigate to registration page
4. Check for the debug log
5. Try registering with:
   - Email: `test@example.com`
   - Password: `test123456` (8+ characters)

## If Still Not Working

### Check AuthProvider is Wrapping Routes
In `App.jsx`, verify this structure:
```jsx
<Router>
  <AuthProvider>
    <AppRoutes />
  </AuthProvider>
</Router>
```

### Check Import Paths
In `RegisterPage.jsx`:
```javascript
import { useAuth } from '../../context/AuthContext'
```

Make sure the path is correct relative to the file location.

### Check for Multiple AuthContext Files
Search for duplicate AuthContext files:
```bash
find frontend/src -name "*AuthContext*"
```

Should only find one file.

## Expected Behavior After Fix

1. Navigate to `/register`
2. Fill in form with valid data
3. Click "Register"
4. Should see "Check Your Email!" message
5. No "signUp is not a function" error

## Additional Notes

- The error typically happens after code changes when the browser has cached the old version
- Hot Module Replacement (HMR) sometimes doesn't update context providers properly
- A hard refresh usually fixes it immediately

---

**Quick Fix**: Press `Ctrl + Shift + R` to hard refresh the browser! 🔄
