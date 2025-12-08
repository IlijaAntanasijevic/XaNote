# Design Document

## Overview

The Gym Tracker application is a full-stack web application consisting of a FastAPI backend service and a React frontend client. The system uses Supabase as the database and authentication provider, enabling real-time data synchronization and secure user management. The architecture prioritizes fast data entry, mobile responsiveness, and offline-first capabilities with eventual consistency.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend (SPA)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │   Auth UI    │  │  Workout UI  │  │   Progress UI    │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│         │                  │                    │            │
│         └──────────────────┴────────────────────┘            │
│                            │                                 │
│                   ┌────────▼────────┐                        │
│                   │  API Client     │                        │
│                   │  (Axios/Fetch)  │                        │
│                   └────────┬────────┘                        │
└────────────────────────────┼──────────────────────────────────┘
                             │ HTTPS/REST
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Auth       │  │   Workout    │  │   Progress       │   │
│  │   Routes     │  │   Routes     │  │   Routes         │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────────┘   │
│         │                  │                  │               │
│  ┌──────▼──────────────────▼──────────────────▼───────────┐  │
│  │              Business Logic Layer                       │  │
│  │  (Services: Auth, Exercise, Template, Session, Stats)  │  │
│  └──────┬──────────────────┬──────────────────┬───────────┘  │
│         │                  │                  │               │
│  ┌──────▼──────────────────▼──────────────────▼───────────┐  │
│  │           Data Access Layer (Repositories)              │  │
│  └──────┬──────────────────────────────────────────────────┘  │
└─────────┼───────────────────────────────────────────────────┘
          │
┌─────────▼─────────────────────────────────────────────────┐
│                    Supabase                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │  PostgreSQL  │  │     Auth     │  │   Real-time      │ │
│  │   Database   │  │   Service    │  │   Subscriptions  │ │
│  └──────────────┘  └──────────────┘  └──────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- FastAPI (Python 3.9+) - REST API framework
- Supabase Python Client - Database and auth integration
- Pydantic - Data validation and serialization
- Uvicorn - ASGI server

**Frontend:**
- React 18+ - UI framework
- React Router - Client-side routing
- Supabase JS Client - Direct database access for real-time features
- Axios - HTTP client for API calls
- CSS Modules / Tailwind CSS - Styling

**Database:**
- Supabase (PostgreSQL) - Primary data store
- Row Level Security (RLS) - Data access control

## Components and Interfaces

### Backend Components

#### 1. API Routes Layer
- **AuthRoutes**: `/api/auth/*` - User registration, login, logout
- **ExerciseRoutes**: `/api/exercises/*` - CRUD operations for exercises
- **TemplateRoutes**: `/api/templates/*` - CRUD operations for workout templates
- **SessionRoutes**: `/api/sessions/*` - Workout session management
- **ProgressRoutes**: `/api/progress/*` - Historical data and statistics

#### 2. Service Layer
- **AuthService**: User authentication and authorization logic
- **ExerciseService**: Exercise library management
- **TemplateService**: Workout template creation and management
- **SessionService**: Active workout session handling
- **ProgressService**: Historical data aggregation and analysis

#### 3. Repository Layer
- **UserRepository**: User data access
- **ExerciseRepository**: Exercise CRUD operations
- **TemplateRepository**: Template CRUD operations
- **SessionRepository**: Session CRUD operations
- **SetRepository**: Set data management

### Frontend Components

#### 1. Authentication Module
- **LoginPage**: User login form
- **RegisterPage**: User registration form
- **AuthContext**: Global authentication state management

#### 2. Exercise Management Module
- **ExerciseList**: Display all exercises
- **ExerciseForm**: Create/edit exercise
- **ExerciseSearch**: Search and filter exercises

#### 3. Template Management Module
- **TemplateList**: Display all workout templates
- **TemplateForm**: Create/edit templates
- **TemplateExerciseSelector**: Add exercises to template

#### 4. Workout Session Module
- **SessionStart**: Select template and start workout
- **SessionActive**: Log sets during active workout
- **SetEntry**: Quick input for weight and reps
- **ExerciseCard**: Display exercise with previous data
- **ProgressionIndicator**: Visual cue for weight increase

#### 5. Progress Tracking Module
- **SessionHistory**: List of completed workouts
- **SessionDetail**: Detailed view of a single session
- **ExerciseProgress**: Historical data for specific exercise
- **ProgressTable**: Tabular view of workout data

### API Endpoints

```
POST   /api/auth/register          - Create new user account
POST   /api/auth/login             - Authenticate user
POST   /api/auth/logout            - End user session

GET    /api/exercises              - List all exercises
POST   /api/exercises              - Create new exercise
GET    /api/exercises/{id}         - Get exercise details
PUT    /api/exercises/{id}         - Update exercise
DELETE /api/exercises/{id}         - Delete exercise
GET    /api/exercises/search?q=    - Search exercises

GET    /api/templates              - List all templates
POST   /api/templates              - Create new template
GET    /api/templates/{id}         - Get template details
PUT    /api/templates/{id}         - Update template
DELETE /api/templates/{id}         - Delete template

GET    /api/sessions               - List workout sessions
POST   /api/sessions               - Create new session
GET    /api/sessions/{id}          - Get session details
PUT    /api/sessions/{id}          - Update session
DELETE /api/sessions/{id}          - Delete session
POST   /api/sessions/{id}/complete - Mark session complete

POST   /api/sessions/{id}/sets     - Add set to session
PUT    /api/sessions/{id}/sets/{set_id} - Update set
DELETE /api/sessions/{id}/sets/{set_id} - Delete set

GET    /api/progress/sessions      - Get session history
GET    /api/progress/exercise/{id} - Get exercise progress
GET    /api/progress/summary       - Get overall statistics
```

## Data Models

### User
```python
{
  "id": "uuid",
  "email": "string",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### Exercise
```python
{
  "id": "uuid",
  "user_id": "uuid",
  "name": "string",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### WorkoutTemplate
```python
{
  "id": "uuid",
  "user_id": "uuid",
  "name": "string",
  "training_day": "string",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### TemplateExercise
```python
{
  "id": "uuid",
  "template_id": "uuid",
  "exercise_id": "uuid",
  "order": "integer",
  "created_at": "timestamp"
}
```

### WorkoutSession
```python
{
  "id": "uuid",
  "user_id": "uuid",
  "template_id": "uuid",
  "started_at": "timestamp",
  "completed_at": "timestamp",
  "status": "enum(active, completed, cancelled)",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### SessionExercise
```python
{
  "id": "uuid",
  "session_id": "uuid",
  "exercise_id": "uuid",
  "order": "integer",
  "needs_progression": "boolean",
  "created_at": "timestamp"
}
```

### ExerciseSet
```python
{
  "id": "uuid",
  "session_exercise_id": "uuid",
  "set_number": "integer",
  "weight": "decimal",
  "reps": "integer",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### Database Schema

```sql
-- Users table (managed by Supabase Auth)
-- auth.users

-- Exercises table
CREATE TABLE exercises (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Workout templates table
CREATE TABLE workout_templates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  training_day VARCHAR(100),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Template exercises junction table
CREATE TABLE template_exercises (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  template_id UUID REFERENCES workout_templates(id) ON DELETE CASCADE,
  exercise_id UUID REFERENCES exercises(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Workout sessions table
CREATE TABLE workout_sessions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  template_id UUID REFERENCES workout_templates(id) ON DELETE SET NULL,
  started_at TIMESTAMP NOT NULL,
  completed_at TIMESTAMP,
  status VARCHAR(20) CHECK (status IN ('active', 'completed', 'cancelled')),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Session exercises table
CREATE TABLE session_exercises (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  session_id UUID REFERENCES workout_sessions(id) ON DELETE CASCADE,
  exercise_id UUID REFERENCES exercises(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  needs_progression BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Exercise sets table
CREATE TABLE exercise_sets (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  session_exercise_id UUID REFERENCES session_exercises(id) ON DELETE CASCADE,
  set_number INTEGER NOT NULL,
  weight DECIMAL(6,2) NOT NULL,
  reps INTEGER NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_exercises_user_id ON exercises(user_id);
CREATE INDEX idx_workout_templates_user_id ON workout_templates(user_id);
CREATE INDEX idx_workout_sessions_user_id ON workout_sessions(user_id);
CREATE INDEX idx_workout_sessions_status ON workout_sessions(status);
CREATE INDEX idx_session_exercises_session_id ON session_exercises(session_id);
CREATE INDEX idx_exercise_sets_session_exercise_id ON exercise_sets(session_exercise_id);
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Authentication Properties

**Property 1: Valid registration creates account**
*For any* valid email and password combination, creating a new user account should result in that user being stored in the database and retrievable by their credentials.
**Validates: Requirements 1.1**

**Property 2: Valid credentials grant access**
*For any* registered user with valid credentials, authentication should succeed and return a valid access token.
**Validates: Requirements 1.2**

**Property 3: Invalid credentials are rejected**
*For any* invalid credential combination (wrong password, non-existent email), authentication should fail and return an error.
**Validates: Requirements 1.3**

**Property 4: Logout invalidates session**
*For any* authenticated user, logging out should invalidate their session token such that subsequent requests with that token are rejected.
**Validates: Requirements 1.5**

### Exercise Library Properties

**Property 5: Exercise creation persistence**
*For any* valid exercise name, creating an exercise should result in it being stored and retrievable from the exercise library.
**Validates: Requirements 2.1**

**Property 6: Exercise library alphabetical ordering**
*For any* set of exercises in a user's library, retrieving the library should return exercises sorted alphabetically by name.
**Validates: Requirements 2.2**

**Property 7: Exercise search accuracy**
*For any* search query, all returned exercises should contain the search term in their name, and no matching exercises should be omitted.
**Validates: Requirements 2.3**

**Property 8: Exercise deletion preserves history**
*For any* exercise that has been used in workout sessions, deleting the exercise should remove it from the library but preserve all historical session data that references it.
**Validates: Requirements 2.4**

**Property 9: Exercise name update propagation**
*For any* exercise, updating its name should reflect the change in the exercise library and all future references, while historical data retains the original name at the time of recording.
**Validates: Requirements 2.5**

### Workout Template Properties

**Property 10: Template creation persistence**
*For any* valid template name and training day, creating a template should result in it being stored and retrievable.
**Validates: Requirements 3.1**

**Property 11: Template exercise ordering**
*For any* sequence of exercises added to a template, retrieving the template should return exercises in the exact order they were added.
**Validates: Requirements 3.2, 3.3**

**Property 12: Template modification preserves sessions**
*For any* template that has been used to create workout sessions, modifying or deleting the template should not affect the data in those historical sessions.
**Validates: Requirements 3.4, 3.5**

### Workout Session Properties

**Property 13: Session initialization from template**
*For any* workout template, starting a new session from that template should create a session containing all exercises from the template in the same order.
**Validates: Requirements 4.1**

**Property 14: Set data persistence**
*For any* set with weight and reps entered, saving the set should immediately persist it to the database such that it's retrievable in subsequent queries.
**Validates: Requirements 4.3**

**Property 15: Previous session data retrieval**
*For any* exercise in a new workout session, the system should return the most recent weight and reps from the last completed session containing that exercise.
**Validates: Requirements 4.4**

**Property 16: Session completion state**
*For any* workout session, marking it as complete should set the status to "completed", record the completion timestamp, and make it appear in workout history.
**Validates: Requirements 4.5**

### Weight Progression Properties

**Property 17: Progression trigger on target completion**
*For any* exercise where all sets meet or exceed the target rep count, the system should mark that exercise with a progression indicator.
**Validates: Requirements 5.1**

**Property 18: Progression indicator presence**
*For any* exercise marked for progression, retrieving that exercise's data should include the progression flag set to true.
**Validates: Requirements 5.2, 5.5**

**Property 19: Progression clear on weight increase**
*For any* exercise marked for progression, if the weight is increased in the next session, the progression indicator should be cleared.
**Validates: Requirements 5.3**

**Property 20: No progression on incomplete sets**
*For any* exercise where any set fails to meet the target rep count, the system should not mark that exercise for progression.
**Validates: Requirements 5.4**

### Progress Tracking Properties

**Property 21: Session history chronological ordering**
*For any* user's workout sessions, retrieving the history should return sessions in reverse chronological order (most recent first).
**Validates: Requirements 6.1**

**Property 22: Session detail completeness**
*For any* completed workout session, retrieving its details should return all exercises, sets, weights, and reps recorded during that session.
**Validates: Requirements 6.2**

**Property 23: Exercise filter accuracy**
*For any* exercise filter applied to workout history, all returned sessions should contain that exercise, and no sessions containing that exercise should be omitted.
**Validates: Requirements 6.3**

**Property 24: Exercise progression data ordering**
*For any* exercise, retrieving its history should return all sessions containing that exercise in chronological order with weight and rep data.
**Validates: Requirements 6.4**

### Data Persistence Properties

**Property 25: Immediate data persistence**
*For any* workout data saved, querying the database immediately after should return the saved data.
**Validates: Requirements 7.1**

**Property 26: Cross-device data consistency**
*For any* user account, all workout data saved from one device should be retrievable when accessing the account from a different device.
**Validates: Requirements 7.2**

**Property 27: Conflict resolution by timestamp**
*For any* data conflict during synchronization, the system should retain the version with the most recent timestamp.
**Validates: Requirements 7.4**

**Property 28: Account deletion cascade**
*For any* user account, deleting the account should remove all associated exercises, templates, sessions, and sets from the database.
**Validates: Requirements 7.5**

### Session Management Properties

**Property 29: Session start state initialization**
*For any* new workout session, starting it should set the status to "active" and record the current timestamp as the start time.
**Validates: Requirements 9.1**

**Property 30: Single active session constraint**
*For any* user with an active workout session, attempting to start a new session should fail until the current session is completed or cancelled.
**Validates: Requirements 9.2**

**Property 31: Session completion timestamp**
*For any* active workout session, completing it should record the completion timestamp and calculate the duration as the difference between start and end times.
**Validates: Requirements 9.3**

**Property 32: Session cancellation state**
*For any* active workout session, cancelling it should set the status to "cancelled" and not affect any saved set data.
**Validates: Requirements 9.4**

**Property 33: Session state persistence**
*For any* active workout session, the session should remain in "active" status and retain all data if the application is closed and reopened.
**Validates: Requirements 9.5**

### Set Management Properties

**Property 34: Set creation with defaults**
*For any* exercise with at least one existing set, adding a new set should initialize it with the weight and reps from the most recent set.
**Validates: Requirements 10.1**

**Property 35: Set update persistence**
*For any* set, updating its weight or reps should immediately persist the changes such that subsequent retrievals return the updated values.
**Validates: Requirements 10.2**

**Property 36: Set deletion removal**
*For any* set, deleting it should remove it from the database such that it no longer appears when querying the exercise's sets.
**Validates: Requirements 10.3**

**Property 37: Set reordering integrity**
*For any* sequence of sets, reordering them should change their sequence numbers but preserve all weight and rep data.
**Validates: Requirements 10.4**

**Property 38: Set chronological ordering**
*For any* exercise in a session, retrieving its sets should return them ordered by set number in ascending order.
**Validates: Requirements 10.5**

## Error Handling

### API Error Responses

All API endpoints will return standardized error responses:

```python
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}  # Optional additional context
  }
}
```

### Error Categories

**Authentication Errors (401)**
- `INVALID_CREDENTIALS`: Login failed due to incorrect email/password
- `TOKEN_EXPIRED`: Access token has expired
- `TOKEN_INVALID`: Access token is malformed or invalid
- `UNAUTHORIZED`: User not authenticated

**Authorization Errors (403)**
- `FORBIDDEN`: User lacks permission to access resource
- `RESOURCE_NOT_OWNED`: User attempting to access another user's data

**Validation Errors (400)**
- `INVALID_INPUT`: Request data fails validation
- `MISSING_REQUIRED_FIELD`: Required field not provided
- `INVALID_FORMAT`: Data format is incorrect

**Resource Errors (404)**
- `RESOURCE_NOT_FOUND`: Requested resource doesn't exist
- `EXERCISE_NOT_FOUND`: Exercise ID not found
- `TEMPLATE_NOT_FOUND`: Template ID not found
- `SESSION_NOT_FOUND`: Session ID not found

**Business Logic Errors (409)**
- `ACTIVE_SESSION_EXISTS`: Cannot start new session while one is active
- `SESSION_NOT_ACTIVE`: Cannot perform action on non-active session
- `DUPLICATE_RESOURCE`: Resource with same identifier already exists

**Server Errors (500)**
- `INTERNAL_ERROR`: Unexpected server error
- `DATABASE_ERROR`: Database operation failed
- `EXTERNAL_SERVICE_ERROR`: Supabase or external service error

### Error Handling Strategy

**Backend:**
- All exceptions caught at route level
- Logged with full stack trace for debugging
- Sanitized error messages returned to client
- Database transactions rolled back on error
- Retry logic for transient database errors

**Frontend:**
- Global error boundary for React component errors
- API error interceptor for HTTP errors
- User-friendly error messages displayed
- Automatic retry for network errors
- Offline queue for failed requests

## Testing Strategy

### Unit Testing

**Backend Unit Tests (pytest):**
- Service layer business logic
- Data validation and serialization
- Repository CRUD operations
- Error handling and edge cases
- Authentication and authorization logic

**Frontend Unit Tests (Jest + React Testing Library):**
- Component rendering and behavior
- Form validation
- State management
- API client functions
- Utility functions

### Property-Based Testing

**Testing Framework:** Hypothesis (Python backend)

**Configuration:**
- Minimum 100 iterations per property test
- Each property test tagged with format: `# Feature: gym-tracker, Property {number}: {property_text}`
- Each correctness property implemented as a single property-based test

**Property Test Coverage:**
- Authentication flow properties (Properties 1-4)
- Exercise library operations (Properties 5-9)
- Template management (Properties 10-12)
- Session lifecycle (Properties 13-16, 29-33)
- Weight progression logic (Properties 17-20)
- Progress tracking queries (Properties 21-24)
- Data persistence and sync (Properties 25-28)
- Set management (Properties 34-38)

**Test Data Generators:**
- Random valid emails and passwords
- Random exercise names (valid strings)
- Random workout templates with varying exercise counts
- Random session data with multiple sets
- Random weight and rep values within realistic ranges
- Edge cases: empty strings, boundary values, null references

### Integration Testing

**API Integration Tests:**
- End-to-end API workflows
- Database transaction integrity
- Supabase authentication integration
- Multi-step user journeys (create template → start session → log sets → complete)

**Frontend Integration Tests:**
- Component integration
- Routing and navigation
- API communication
- State management across components

### End-to-End Testing

**User Journey Tests:**
- Complete workout logging flow
- Template creation and usage
- Progress tracking and history viewing
- Authentication and session management

## Performance Considerations

### Backend Optimization
- Database query optimization with proper indexes
- Connection pooling for Supabase client
- Caching for frequently accessed data (exercise library)
- Pagination for large result sets (session history)
- Async/await for I/O operations

### Frontend Optimization
- Lazy loading for routes
- Debouncing for search inputs
- Optimistic UI updates for better perceived performance
- Local state caching to reduce API calls
- Service worker for offline functionality

### Database Optimization
- Indexes on foreign keys and frequently queried columns
- Composite indexes for common query patterns
- Row Level Security (RLS) policies for data isolation
- Materialized views for complex aggregations (if needed)

## Security Considerations

### Authentication & Authorization
- Supabase Auth for secure user management
- JWT tokens for API authentication
- Row Level Security (RLS) policies to enforce data isolation
- Password hashing handled by Supabase
- Token refresh mechanism for long-lived sessions

### Data Protection
- HTTPS for all API communication
- Input validation on both client and server
- SQL injection prevention via parameterized queries
- XSS prevention via React's built-in escaping
- CSRF protection via token-based auth

### Privacy
- User data isolated by user_id
- No sharing of data between users (MVP)
- Account deletion removes all user data
- No third-party analytics or tracking (MVP)

## Deployment Architecture

### Backend Deployment
- FastAPI application deployed on cloud platform (Heroku, Railway, or similar)
- Environment variables for Supabase credentials
- CORS configuration for frontend domain
- Health check endpoint for monitoring

### Frontend Deployment
- Static site hosting (Vercel, Netlify, or similar)
- Environment variables for API URL and Supabase config
- CDN for asset delivery
- Progressive Web App (PWA) configuration for mobile

### Database
- Supabase managed PostgreSQL
- Automatic backups
- Row Level Security enabled
- Connection pooling configured

## Future Enhancements (Post-MVP)

### Phase 2 Features
- Multiple UI complexity levels
- Calendar view with training frequency visualization
- Max weight tracking per exercise
- Stopwatch/timer during workouts
- Exercise notes and RPE (Rate of Perceived Exertion)
- Rest timer between sets

### Phase 3 Features
- Social features (sharing workouts, following friends)
- Exercise video demonstrations
- Custom exercise categories and muscle groups
- Workout analytics and insights
- Export data (CSV, PDF)
- Dark mode

### Technical Improvements
- Real-time collaboration (multiple devices)
- Advanced offline support with conflict resolution
- Push notifications for workout reminders
- Mobile native apps (React Native)
- Advanced caching strategies
- GraphQL API option
