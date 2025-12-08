# Quick Setup Guide - Email Confirmation

Follow these steps to enable email confirmation:

## Step 1: Run Database Migration

1. Open Supabase Dashboard: https://supabase.com/dashboard
2. Go to your project
3. Click "SQL Editor" in the left sidebar
4. Click "New Query"
5. Copy and paste the contents of `backend/migrations/run_email_confirmation_migration.sql`
6. Click "Run" or press Ctrl+Enter
7. You should see "Success. No rows returned"

## Step 2: Disable Supabase Email Confirmation

1. In Supabase Dashboard, go to "Authentication" → "Settings"
2. Scroll to "Email Auth" section
3. Find "Confirm email" toggle
4. Turn it OFF (disable it)
5. Click "Save"

## Step 3: Verify Email Credentials

The system is configured to use:
- Email: ilija.webdev@gmail.com
- Password: zphp jgsv ptgu bvbu (Gmail App Password)

These are already set in `backend/app/services/email_service.py`

## Step 4: Test the System

### Start Backend
```bash
cd backend
uvicorn main:app --reload
```

### Start Frontend (in another terminal)
```bash
cd frontend
npm run dev
```

### Test Registration
1. Go to http://localhost:5173/register
2. Register with a real email address
3. Check your email inbox
4. Click the confirmation link
5. You should be redirected to login
6. Log in with your credentials

## Troubleshooting

### If email doesn't arrive:
- Check spam folder
- Check backend terminal for errors
- Verify Gmail credentials are correct

### If confirmation link doesn't work:
- Check that migration ran successfully
- Check browser console for errors
- Check backend terminal for errors

### If login fails after confirmation:
- Check that you clicked the confirmation link
- Try registering again with a different email
- Check backend logs

## What Changed

### Backend Changes:
- ✅ Created `email_service.py` for sending emails
- ✅ Updated `auth_service.py` to handle email confirmation
- ✅ Added `/api/auth/confirm-email` endpoint
- ✅ Updated login to check email confirmation status
- ✅ Added database migration for `email_confirmations` table

### Frontend Changes:
- ✅ Created `EmailConfirmation` component
- ✅ Added `/confirm-email` route
- ✅ Updated `RegisterPage` to show email confirmation message
- ✅ Updated `AuthContext` to use backend API
- ✅ Added CSS styles for confirmation pages

## Next Steps

For production deployment:
1. Update `FRONTEND_URL` in `backend/.env` to your production domain
2. Consider using a dedicated email service (SendGrid, AWS SES)
3. Set up automated cleanup of expired tokens
4. Add "Resend confirmation email" feature if needed
