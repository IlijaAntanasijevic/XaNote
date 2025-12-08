# Email Confirmation Flow Diagram

## Registration Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER REGISTRATION                         │
└─────────────────────────────────────────────────────────────────┘

1. User fills registration form
   ↓
2. Frontend: POST /api/auth/register
   ↓
3. Backend: Create user in Supabase
   ↓
4. Backend: Generate confirmation token
   ↓
5. Backend: Store token in email_confirmations table
   │
   ├─ user_id: UUID
   ├─ email: user@example.com
   ├─ token: random_32_byte_string
   ├─ confirmed: false
   ├─ expires_at: now + 24 hours
   │
   ↓
6. Backend: Send email via Gmail SMTP
   │
   ├─ To: user@example.com
   ├─ Subject: Confirm Your Email
   ├─ Body: HTML with confirmation link
   ├─ Link: http://localhost:5173/confirm-email?token=xxx
   │
   ↓
7. Backend: Return success message
   ↓
8. Frontend: Show "Check Your Email!" message
```

## Email Confirmation Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                      EMAIL CONFIRMATION                          │
└─────────────────────────────────────────────────────────────────┘

1. User receives email
   ↓
2. User clicks confirmation link
   ↓
3. Browser: Navigate to /confirm-email?token=xxx
   ↓
4. Frontend: EmailConfirmation component loads
   ↓
5. Frontend: GET /api/auth/confirm-email?token=xxx
   ↓
6. Backend: Find token in email_confirmations table
   │
   ├─ Token exists? ──NO──→ Error: "Invalid token"
   │
   ├─ Token expired? ──YES──→ Error: "Token expired"
   │
   ├─ Already confirmed? ──YES──→ Error: "Already confirmed"
   │
   └─ Valid? ──YES──→ Continue
   ↓
7. Backend: Update email_confirmations
   │
   ├─ confirmed: true
   ├─ confirmed_at: now
   │
   ↓
8. Backend: Return success message
   ↓
9. Frontend: Show success animation
   ↓
10. Frontend: Auto-redirect to /login (3 seconds)
```

## Login Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                           USER LOGIN                             │
└─────────────────────────────────────────────────────────────────┘

1. User enters credentials
   ↓
2. Frontend: POST /api/auth/login
   ↓
3. Backend: Validate credentials with Supabase
   │
   ├─ Invalid? ──YES──→ Error: "Invalid credentials"
   │
   └─ Valid? ──YES──→ Continue
   ↓
4. Backend: Check email confirmation
   │
   │  SELECT * FROM email_confirmations
   │  WHERE user_id = ? AND confirmed = true
   │
   ├─ Not confirmed? ──YES──→ Error: "Please confirm your email"
   │
   └─ Confirmed? ──YES──→ Continue
   ↓
5. Backend: Create session
   ↓
6. Backend: Return user + session
   ↓
7. Frontend: Store access_token
   ↓
8. Frontend: Redirect to home page
```

## Database Schema

```
┌─────────────────────────────────────────────────────────────────┐
│                    email_confirmations                           │
├─────────────────────────────────────────────────────────────────┤
│ id              UUID PRIMARY KEY                                 │
│ user_id         UUID → auth.users(id)                           │
│ email           TEXT                                             │
│ token           TEXT UNIQUE                                      │
│ confirmed       BOOLEAN (default: false)                         │
│ created_at      TIMESTAMPTZ (default: now)                       │
│ confirmed_at    TIMESTAMPTZ (nullable)                           │
│ expires_at      TIMESTAMPTZ                                      │
└─────────────────────────────────────────────────────────────────┘

Indexes:
- idx_email_confirmations_token (token)
- idx_email_confirmations_user_id (user_id)
- idx_email_confirmations_expires_at (expires_at)

RLS Policies:
- Users can view own confirmations
- Service role can manage all
```

## Email Template

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                  │
│              Welcome to Workout Tracker!                         │
│                                                                  │
│  Thank you for registering. Please confirm your email address   │
│  to complete your registration.                                 │
│                                                                  │
│  Click the button below to confirm your email:                  │
│                                                                  │
│              ┌──────────────────────┐                           │
│              │   Confirm Email      │                           │
│              └──────────────────────┘                           │
│                                                                  │
│  Or copy and paste this link into your browser:                 │
│  http://localhost:5173/confirm-email?token=xxx                  │
│                                                                  │
│  This link will expire in 24 hours.                             │
│                                                                  │
│  If you didn't create an account, please ignore this email.     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Error Handling

```
┌─────────────────────────────────────────────────────────────────┐
│                        ERROR SCENARIOS                           │
└─────────────────────────────────────────────────────────────────┘

Registration Errors:
├─ Email already exists → 409 Conflict
├─ Invalid email format → 400 Bad Request
├─ Weak password → 400 Bad Request
└─ Email send failed → 400 Bad Request

Confirmation Errors:
├─ Invalid token → 400 Bad Request
├─ Expired token → 410 Gone
├─ Already confirmed → 400 Bad Request
└─ Database error → 500 Internal Server Error

Login Errors:
├─ Invalid credentials → 401 Unauthorized
├─ Email not confirmed → 403 Forbidden
├─ Account locked → 403 Forbidden
└─ Session creation failed → 500 Internal Server Error
```

## State Transitions

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER ACCOUNT STATES                         │
└─────────────────────────────────────────────────────────────────┘

[Not Registered]
      ↓
   Register
      ↓
[Registered, Unconfirmed] ←──┐
      ↓                       │
   Confirm Email              │ Token Expires
      ↓                       │
[Registered, Confirmed] ──────┘
      ↓
   Login
      ↓
[Authenticated]
```

## Security Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                      SECURITY MEASURES                           │
└─────────────────────────────────────────────────────────────────┘

Token Generation:
├─ Algorithm: secrets.token_urlsafe(32)
├─ Length: 32 bytes (256 bits)
├─ Format: URL-safe base64
└─ Uniqueness: Enforced by database constraint

Token Storage:
├─ Database: Supabase PostgreSQL
├─ RLS: Enabled
├─ Policies: User can view own, Service role can manage all
└─ Indexes: For fast lookups

Token Expiry:
├─ Duration: 24 hours
├─ Check: On confirmation attempt
├─ Cleanup: Manual or scheduled function
└─ Grace Period: None

Email Security:
├─ Transport: TLS (STARTTLS)
├─ Authentication: Gmail App Password
├─ Rate Limiting: None (add if needed)
└─ Bounce Handling: None (add if needed)
```

## Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    COMPONENT STRUCTURE                           │
└─────────────────────────────────────────────────────────────────┘

Frontend:
├─ RegisterPage.jsx
│  ├─ Shows registration form
│  └─ Shows "Check Email" message on success
│
├─ EmailConfirmation.jsx
│  ├─ Handles /confirm-email route
│  ├─ Calls backend API
│  └─ Shows success/error states
│
├─ LoginPage.jsx
│  ├─ Shows login form
│  └─ Handles "email not confirmed" error
│
└─ AuthContext.jsx
   ├─ signUp() → Backend API
   ├─ signIn() → Backend API
   └─ Manages user session

Backend:
├─ email_service.py
│  ├─ send_email()
│  ├─ send_confirmation_email()
│  └─ generate_confirmation_token()
│
├─ auth_service.py
│  ├─ register() → Creates user + sends email
│  ├─ confirm_email() → Validates token
│  ├─ is_email_confirmed() → Checks status
│  └─ login() → Checks confirmation
│
└─ auth.py (routes)
   ├─ POST /api/auth/register
   ├─ GET /api/auth/confirm-email
   └─ POST /api/auth/login
```
