# Duplicate API Requests in Development

## Observation
When opening pages or triggering actions, API requests appear to be duplicated:
- 2x `/api/templates`
- 2x `/api/progress/sessions`
- 2x `/api/exercises`

## Root Cause
This is **expected behavior** in React development mode due to **React StrictMode**.

### What is React StrictMode?
React StrictMode is a development-only tool that helps identify potential problems in your application by:
- Intentionally double-invoking component renders
- Intentionally double-invoking effects (useEffect)
- Detecting unexpected side effects

This is documented in the [React documentation](https://react.dev/reference/react/StrictMode).

### Why Does This Happen?
In `frontend/src/main.jsx`, the app is wrapped in StrictMode:
```jsx
<React.StrictMode>
  <App />
</React.StrictMode>
```

When a component with `useEffect` mounts:
```jsx
useEffect(() => {
  loadTemplates()  // Called twice in development
}, [])
```

React will:
1. Mount the component → Call effect → Make API request
2. Unmount the component (simulated)
3. Mount the component again → Call effect → Make API request again

This helps catch bugs where effects don't properly clean up.

## Impact

### Development Mode
- ✅ Duplicate requests are **normal and expected**
- ✅ Helps identify side effects and bugs
- ✅ No impact on functionality
- ⚠️ May see duplicate entries in network tab
- ⚠️ May see duplicate console logs

### Production Mode
- ✅ StrictMode is **automatically disabled**
- ✅ No duplicate requests
- ✅ Components render once
- ✅ Effects run once

## Solutions

### Option 1: Keep StrictMode (Recommended)
**Pros:**
- Helps catch bugs early
- Standard React best practice
- No code changes needed
- Automatically disabled in production

**Cons:**
- Duplicate requests in development
- May be confusing during debugging

**Action:** No changes needed. This is the recommended approach.

### Option 2: Disable StrictMode (Not Recommended)
**Pros:**
- No duplicate requests in development
- Cleaner network tab

**Cons:**
- May miss bugs that StrictMode would catch
- Goes against React best practices
- Still need to test production build

**Action:** Remove StrictMode wrapper in `main.jsx`:
```jsx
// Before
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)

// After
ReactDOM.createRoot(document.getElementById('root')).render(
  <App />
)
```

### Option 3: Add Request Deduplication (Advanced)
Implement request caching/deduplication in the API client to prevent duplicate requests within a short time window.

**Pros:**
- Works with StrictMode
- Reduces unnecessary requests
- Better performance

**Cons:**
- More complex implementation
- May cache stale data if not careful

## Recommendation

**Keep React StrictMode enabled** for the following reasons:

1. **It's a Development Tool**: The duplicate requests only happen in development, not in production
2. **Catches Bugs**: It helps identify issues with effects, state updates, and side effects
3. **Standard Practice**: Most React applications use StrictMode
4. **No Real Impact**: The duplicate requests don't affect functionality or user experience

## Quick Toggle

A toggle has been added to `frontend/src/main.jsx` for easy control:

```jsx
// Set to false to disable StrictMode during development
const USE_STRICT_MODE = false  // Currently disabled
```

**Current Status**: StrictMode is **disabled** to prevent duplicate requests during development.

To re-enable StrictMode (recommended for catching bugs):
1. Open `frontend/src/main.jsx`
2. Change `const USE_STRICT_MODE = false` to `const USE_STRICT_MODE = true`
3. Save and reload the app

Note: Consider re-enabling before committing code to catch potential issues!

## Verification

To verify this is only a development issue:

1. Build for production:
   ```bash
   npm run build
   ```

2. Serve the production build:
   ```bash
   npm run preview
   ```

3. Check the network tab - you should see single requests, not duplicates

## Related Resources
- [React StrictMode Documentation](https://react.dev/reference/react/StrictMode)
- [Why Effects Run Twice in Development](https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development)
