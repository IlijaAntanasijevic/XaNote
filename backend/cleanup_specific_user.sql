-- ============================================
-- Cleanup Script: Delete Specific User
-- ============================================
-- Run this in Supabase SQL Editor to delete a specific user
-- Replace 'user@example.com' with the actual email

-- Step 1: Find the user ID
SELECT id, email, created_at 
FROM auth.users 
WHERE email = 'user@example.com';

-- Step 2: Delete user's data (replace USER_ID with actual ID from step 1)
-- Or use email directly in subquery

-- Delete email confirmations
DELETE FROM email_confirmations 
WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com');

-- Delete exercise sets (through session exercises)
DELETE FROM exercise_sets 
WHERE session_exercise_id IN (
  SELECT se.id FROM session_exercises se
  JOIN workout_sessions ws ON se.session_id = ws.id
  WHERE ws.user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com')
);

-- Delete session exercises
DELETE FROM session_exercises 
WHERE session_id IN (
  SELECT id FROM workout_sessions 
  WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com')
);

-- Delete workout sessions
DELETE FROM workout_sessions 
WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com');

-- Delete template exercises
DELETE FROM template_exercises 
WHERE template_id IN (
  SELECT id FROM workout_templates 
  WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com')
);

-- Delete workout templates
DELETE FROM workout_templates 
WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com');

-- Delete exercises
DELETE FROM exercises 
WHERE user_id = (SELECT id FROM auth.users WHERE email = 'user@example.com');

-- Step 3: Delete the user
DELETE FROM auth.users 
WHERE email = 'user@example.com';

-- Step 4: Verify deletion
SELECT id, email FROM auth.users WHERE email = 'user@example.com';
-- Should return no rows
