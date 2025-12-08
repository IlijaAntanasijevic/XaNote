# Email Confirmation Setup

This document explains how to set up and use the custom email confirmation system.

## Overview

The application now requires users to confirm their email address before they can log in. This is implemented using:
- Custom email service with Gmail SMTP
- Email confirmation tokens stored in the database
- Frontend confirmation page

## Setup Instructions

### 1. Run Database Migration

Run the migration in your Supabase SQL Editor:

```sql
-- Copy and paste the contents of:
backend/migrations/run_email_confirmation_migration.sql
```

This creates:
- `email_confirmations` table
- Indexes for performance
- Row Level Security policies
- Cleanup function for expired tokens

### 2. Disable Supabase Email Confirmation

In your Supabase dashboard:
1. Go to Authentication → Settings
2. Under "Email Auth", disable "Confirm email"
3. Save changes

This prevents Supabase from sending its own confirmation emails.

### 3. Configure Email Settings (Optional)

The email service is currently configured with:
- **Email**: ilija.webdev@gmail.com
- **App Password**: zphp jgsv ptgu bvbu

To change these settings, edit `backend/app/services/email_service.py`:

```python
self.sender_email = "your-email@gmail.com"
self.sender_password = "your-app-password"
```

**Note**: Use Gmail App Passwords, not your regular password. Generate one at:
https://myaccount.google.com/apppasswords

### 4. Update Base URL for Production

In `backend/app/routes/auth.py`, update the base URL:

```python
# Change this line in the register endpoint:
base_url = "https://your-production-domain.com"  # Update for production
```

Or better yet, add it to your `.env` file:

```env
FRONTEND_URL=https://your-production-domain.com
```

And update the code to use it:

```python
import os
base_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
```

## How It Works

### Registration Flow

1. User registers with email and password
2. Backend creates user account in Supabase
3. Backend generates a unique confirmation token
4. Token is stored in `email_confirmations` table with 24-hour expiry
5. Confirmation email is sent to user
6. User sees success message: "Check Your Email!"

### Email Confirmation Flow

1. User clicks link in email: `/confirm-email?token=xxx`
2. Frontend loads `EmailConfirmation` component
3. Component calls backend: `GET /api/auth/confirm-email?token=xxx`
4. Backend validates token and marks as confirmed
5. User is redirected to login page

### Login Flow

1. User enters credentials
2. Backend validates credentials with Supabase
3. Backend checks if email is confirmed in `email_confirmations` table
4. If not confirmed: Login fails with "Please confirm your email"
5. If confirmed: Login succeeds and session is created

## Email Template

The confirmation email includes:
- Welcome message
- Confirmation button
- Plain text link (for email clients that don't support HTML)
- 24-hour expiry notice
- Note about spam folder

## Testing

### Test Registration

1. Start backend: `cd backend && uvicorn main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Register with a real email address
4. Check your inbox for confirmation email
5. Click the confirmation link
6. Try to log in

### Test Email Not Confirmed

1. Register a new account
2. Try to log in WITHOUT clicking confirmation link
3. Should see error: "Please confirm your email before logging in"

### Test Expired Token

1. Register a new account
2. Wait 24 hours (or manually update `expires_at` in database)
3. Try to use confirmation link
4. Should see error: "Confirmation link has expired"

## Troubleshooting

### Email Not Sending

1. Check Gmail credentials in `email_service.py`
2. Verify App Password is correct (not regular password)
3. Check backend logs for email errors
4. Ensure "Less secure app access" is NOT enabled (use App Passwords instead)

### Confirmation Link Not Working

1. Check that migration was run successfully
2. Verify `email_confirmations` table exists
3. Check backend logs for errors
4. Ensure frontend route `/confirm-email` is configured

### Login Still Fails After Confirmation

1. Check `email_confirmations` table:
   ```sql
   SELECT * FROM email_confirmations WHERE email = 'user@example.com';
   ```
2. Verify `confirmed = true` and `confirmed_at` is set
3. Check backend logs during login attempt

## Database Maintenance

### Clean Up Expired Tokens

Run periodically (e.g., daily cron job):

```sql
SELECT cleanup_expired_confirmations();
```

Or manually:

```sql
DELETE FROM email_confirmations
WHERE expires_at < NOW() AND confirmed = FALSE;
```

### View All Confirmations

```sql
SELECT 
  ec.email,
  ec.confirmed,
  ec.created_at,
  ec.confirmed_at,
  ec.expires_at,
  CASE 
    WHEN ec.confirmed THEN 'Confirmed'
    WHEN ec.expires_at < NOW() THEN 'Expired'
    ELSE 'Pending'
  END as status
FROM email_confirmations ec
ORDER BY ec.created_at DESC;
```

## Security Considerations

1. **Token Security**: Tokens are 32-byte URL-safe random strings
2. **Expiry**: Tokens expire after 24 hours
3. **One-Time Use**: Tokens are marked as used after confirmation
4. **RLS**: Row Level Security ensures users can only see their own confirmations
5. **HTTPS**: Always use HTTPS in production for secure token transmission

## Future Enhancements

Potential improvements:
- Resend confirmation email functionality
- Email change confirmation
- Password reset via email
- Customizable email templates
- Email service configuration via environment variables
- Support for other email providers (SendGrid, AWS SES, etc.)
