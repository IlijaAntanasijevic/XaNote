# Design Document

## Overview

This design enhances the gym tracker application with modern authentication methods (OAuth), password recovery functionality, intelligent workout progression tracking, and comprehensive message cataloging. The solution integrates with the existing Supabase authentication system while maintaining backward compatibility and adding new user experience improvements.

## Architecture

### OAuth Integration Architecture
- **Frontend**: OAuth provider buttons trigger redirects to Supabase Auth
- **Supabase Auth**: Handles OAuth flows for Google and Apple
- **Backend**: Validates OAuth sessions and creates/links user accounts
- **Database**: Stores OAuth provider information in existing user profiles

### Password Reset Architecture
- **Frontend**: Password reset form and confirmation pages
- **Backend**: Secure token generation and email sending via existing EmailService
- **Database**: Reuse existing email_confirmations table with new token types
- **Email**: Leverage existing SMTP configuration for reset emails

### Progression Flag Architecture
- **Frontend**: UI controls in SetEntry component for flagging exercises
- **Backend**: New progression tracking fields in session_exercises table
- **Database**: Store progression flags and suggested weights
- **Service Layer**: Enhanced ProgressionService for intelligent weight suggestions

### Message Catalog Architecture
- **Analysis Tool**: Automated scanning of codebase for existing messages
- **Catalog File**: Structured JSON/YAML file containing all identified messages
- **Organization**: Messages grouped by component, type, and context

## Components and Interfaces

### OAuth Authentication Components

#### Frontend Components
```typescript
// New OAuth login buttons in LoginPage
interface OAuthButtonProps {
  provider: 'google' | 'apple'
  onSuccess: (user: User) => void
  onError: (error: string) => void
}

// Enhanced AuthContext with OAuth methods
interface AuthContextType {
  signInWithGoogle: () => Promise<AuthResponse>
  signInWithApple: () => Promise<AuthResponse>
  // ... existing methods
}
```

#### Backend Services
```python
# Enhanced AuthService with OAuth support
class AuthService:
    async def handle_oauth_callback(self, provider: str, code: str) -> Dict
    async def link_oauth_account(self, user_id: UUID, provider: str, provider_id: str) -> Dict
```

### Password Reset Components

#### Frontend Components
```typescript
// New password reset components
interface ForgotPasswordFormProps {
  onSubmit: (email: string) => Promise<void>
}

interface ResetPasswordFormProps {
  token: string
  onSubmit: (password: string) => Promise<void>
}
```

#### Backend Services
```python
# Enhanced AuthService with password reset
class AuthService:
    async def request_password_reset(self, email: str) -> Dict
    async def reset_password(self, token: str, new_password: str) -> Dict
    async def validate_reset_token(self, token: str) -> Dict
```

### Progression Flag Components

#### Frontend Components
```typescript
// Enhanced SetEntry with progression controls
interface SetEntryProps {
  // ... existing props
  onProgressionFlagToggle: (flagged: boolean) => void
  progressionSuggestion?: WeightSuggestion
}

interface WeightSuggestion {
  suggestedWeight: number
  reason: string
  previousWeight: number
}
```

#### Backend Services
```python
# Enhanced ProgressionService
class ProgressionService:
    async def flag_exercise_for_progression(self, session_exercise_id: UUID) -> None
    async def get_weight_suggestion(self, exercise_id: UUID, user_id: UUID) -> WeightSuggestion
    async def apply_progression_flags(self, session_id: UUID) -> Dict
```

### Message Catalog Components

#### Analysis Tool
```python
# Message extraction and cataloging tool
class MessageCatalogGenerator:
    def scan_frontend_messages(self) -> List[MessageEntry]
    def scan_backend_messages(self) -> List[MessageEntry]
    def generate_catalog(self) -> MessageCatalog
```

## Data Models

### OAuth Provider Data
```sql
-- Extend existing auth.users table with provider info (handled by Supabase)
-- No additional tables needed - Supabase manages OAuth provider data
```

### Password Reset Data
```sql
-- Reuse existing email_confirmations table with new token types
ALTER TABLE email_confirmations 
ADD COLUMN token_type VARCHAR(50) DEFAULT 'email_confirmation';

-- Types: 'email_confirmation', 'password_reset'
```

### Progression Flag Data
```sql
-- Enhance existing session_exercises table
ALTER TABLE session_exercises 
ADD COLUMN needs_progression BOOLEAN DEFAULT FALSE,
ADD COLUMN suggested_weight DECIMAL(5,2),
ADD COLUMN progression_reason TEXT;
```

### Message Catalog Data
```typescript
interface MessageEntry {
  id: string
  text: string
  type: 'error' | 'success' | 'warning' | 'info'
  component: string
  file: string
  line: number
  context: string
}

interface MessageCatalog {
  frontend: {
    [component: string]: MessageEntry[]
  }
  backend: {
    [service: string]: MessageEntry[]
  }
  summary: {
    totalMessages: number
    byType: Record<string, number>
    byComponent: Record<string, number>
  }
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Property 1: OAuth authentication flow completion
*For any* OAuth provider (Google or Apple), when authentication succeeds, the system should create or link a user account and establish an authenticated session
**Validates: Requirements 1.1, 1.2, 1.3**

Property 2: OAuth error handling consistency
*For any* OAuth authentication failure, the system should display an appropriate error message and return to the login screen
**Validates: Requirements 1.4**

Property 3: OAuth data privacy compliance
*For any* OAuth user account, the system should store only minimal required user information while respecting privacy preferences
**Validates: Requirements 1.5**

Property 4: Password reset email delivery
*For any* valid email address submitted for password reset, the system should send a secure reset link to that email address
**Validates: Requirements 2.2**

Property 5: Reset token validation and form display
*For any* valid reset token, clicking the reset link should display a new password creation form
**Validates: Requirements 2.3**

Property 6: Password update confirmation
*For any* valid new password submitted through reset form, the system should update the account and confirm the password change
**Validates: Requirements 2.4**

Property 7: Invalid token error handling
*For any* expired or invalid reset token, the system should display an error message and offer to send a new reset link
**Validates: Requirements 2.5**

Property 8: Progression flag availability
*For any* completed set during an active workout, the system should display an option to flag that exercise for weight increase
**Validates: Requirements 3.1**

Property 9: Progression flag persistence and indication
*For any* exercise flagged for weight increase, the system should store this preference and display a visual indicator
**Validates: Requirements 3.2**

Property 10: Weight suggestion generation
*For any* flagged exercise in a new workout session, the system should suggest increased weight based on the previous session
**Validates: Requirements 3.3**

Property 11: Progression flag visibility in history
*For any* exercise history view, the system should show which exercises were flagged for progression
**Validates: Requirements 3.4**

Property 12: Flag toggling during active sessions
*For any* active workout session, the system should allow users to toggle progression flags on any completed set
**Validates: Requirements 3.5**

Property 13: Frontend message identification completeness
*For any* frontend codebase analysis, the system should identify all hardcoded error messages, success messages, and user notifications
**Validates: Requirements 4.1**

Property 14: Backend message identification completeness
*For any* backend codebase analysis, the system should identify all API error responses, validation messages, and system notifications
**Validates: Requirements 4.2**

Property 15: Message catalog organization consistency
*For any* set of identified messages, the system should organize them by component, feature area, and message type
**Validates: Requirements 4.3**

Property 16: Message documentation completeness
*For any* documented message, the system should include source location, context of use, and current message text
**Validates: Requirements 4.4**

Property 17: Catalog file generation completeness
*For any* completed analysis, the system should provide a structured file containing all identified messages for review
**Validates: Requirements 4.5**

## Error Handling

### OAuth Authentication Errors
- **Network Failures**: Retry mechanism with exponential backoff
- **Provider Unavailable**: Fallback to email/password authentication
- **Invalid Credentials**: Clear error messages with retry options
- **Account Linking Conflicts**: Merge account resolution flow

### Password Reset Errors
- **Invalid Email**: User-friendly validation messages
- **Email Delivery Failures**: Retry mechanism and alternative contact methods
- **Token Expiration**: Automatic cleanup and new token generation
- **Rate Limiting**: Prevent abuse with reasonable limits and clear messaging

### Progression Flag Errors
- **Database Failures**: Graceful degradation without losing workout data
- **Calculation Errors**: Fallback to previous weight suggestions
- **Sync Issues**: Local storage backup for offline capability

### Message Catalog Errors
- **File Access Errors**: Proper permissions and error reporting
- **Parsing Failures**: Robust regex patterns with fallback handling
- **Output Generation**: Validation of catalog structure before writing

## Testing Strategy

### Dual Testing Approach
The implementation will use both unit testing and property-based testing to ensure comprehensive coverage:

- **Unit tests** verify specific examples, edge cases, and error conditions
- **Property tests** verify universal properties that should hold across all inputs
- Together they provide comprehensive coverage: unit tests catch concrete bugs, property tests verify general correctness

### Property-Based Testing
- **Framework**: Hypothesis for Python backend, fast-check for JavaScript frontend
- **Configuration**: Minimum 100 iterations per property test
- **Tagging**: Each property-based test tagged with format: '**Feature: auth-and-ux-enhancements, Property {number}: {property_text}**'
- **Implementation**: Each correctness property implemented by a single property-based test

### Unit Testing Coverage
- OAuth flow integration points
- Password reset token generation and validation
- Progression flag UI interactions
- Message catalog parsing accuracy
- Error boundary behavior
- Form validation logic

### Integration Testing
- End-to-end OAuth flows with mock providers
- Complete password reset workflows
- Progression flag persistence across sessions
- Message catalog generation with sample codebases

### Test Data Generation
- **OAuth Responses**: Generate valid/invalid provider responses
- **Email Addresses**: Valid/invalid email format variations
- **Reset Tokens**: Valid/expired/malformed token scenarios
- **Workout Data**: Various exercise and set combinations
- **Code Samples**: Representative message patterns for catalog testing