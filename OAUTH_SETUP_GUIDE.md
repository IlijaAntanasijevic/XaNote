# OAuth Authentication Setup Guide

This guide walks you through setting up OAuth authentication with Google for the Gym Tracker application.

## Prerequisites

- Supabase project with authentication enabled
- Google Cloud Console account

## 1. Google OAuth Setup

### Step 1: Create Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google+ API" and enable it
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth 2.0 Client IDs"
   - Choose "Web application"
   - Add authorized redirect URIs:
     - For local development: `https://immwwtfmcmihfwxkuuci.supabase.co/auth/v1/callback`
     - For production: `https://your-production-supabase-url.supabase.co/auth/v1/callback`

### Step 2: Configure Google OAuth in Supabase

1. Go to your Supabase dashboard
2. Navigate to Authentication > Providers
3. Enable Google provider
4. Enter your Google Client ID and Client Secret
5. Set the redirect URL to match your application URLs

### Step 3: Update Environment Variables

Update your `backend/.env` file with the Google OAuth credentials:

```env
SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID=your_actual_google_client_id
SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET=your_actual_google_client_secret
```

## 2. Testing OAuth Configuration

### Local Development Testing

1. Start your Supabase local development environment:
   ```bash
   cd supabase
   supabase start
   ```

2. Verify OAuth provider is enabled in the Supabase dashboard

3. Test OAuth flow:
   - Navigate to your local frontend application
   - Try signing in with Google
   - Check that users are created in your Supabase auth users table

### Production Testing

1. Deploy your updated configuration to production
2. Update OAuth provider redirect URLs to use production URLs
3. Test OAuth flow in production environment

## 3. Troubleshooting

### Common Issues

1. **Invalid redirect URI**: Ensure redirect URIs in OAuth providers match Supabase callback URLs
2. **CORS errors**: Verify CORS settings in Supabase allow your frontend domain
3. **Invalid client credentials**: Double-check client IDs and secrets are correctly copied

### Debug Steps

1. Check Supabase logs for authentication errors
2. Verify environment variables are loaded correctly
3. Test OAuth provider individually
4. Check browser network tab for failed requests

## 4. Security Considerations

1. **Environment Variables**: Never commit OAuth secrets to version control
2. **Redirect URIs**: Only add trusted domains to OAuth provider configurations
3. **Key Rotation**: Regularly rotate OAuth secrets
4. **Monitoring**: Monitor authentication logs for suspicious activity

## Next Steps

After completing OAuth setup:

1. Test OAuth flow thoroughly
2. Add error handling for OAuth failures
3. Consider implementing account linking for existing users