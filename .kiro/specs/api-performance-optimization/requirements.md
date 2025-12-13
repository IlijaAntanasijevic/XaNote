# API Performance Optimization Requirements

## Introduction

The gym tracker application currently experiences 1.8-2.5 second response times for simple CRUD operations with only 10-20 rows of data. This is unacceptable for user experience. The goal is to reduce API response times to under 500ms, ideally 200-300ms for most operations.

## Glossary

- **RLS**: Row Level Security - Supabase's security feature that validates data access on every query
- **Connection Pool**: Reusable database connections to avoid connection overhead
- **N+1 Query**: Anti-pattern where one query triggers N additional queries in a loop
- **Response Payload**: The data returned by an API endpoint
- **Database Index**: Data structure that improves query performance
- **Supabase Client**: The SDK client used to interact with Supabase database

## Requirements

### Requirement 1: Optimize Authentication Flow

**User Story:** As a user, I want to log in quickly, so that I can start using the app without waiting.

#### Acceptance Criteria

1. WHEN a user logs in THEN the system SHALL complete authentication in under 500ms
2. WHEN checking email confirmation status THEN the system SHALL use a single optimized query
3. WHEN creating Supabase clients THEN the system SHALL reuse existing connections where possible
4. WHEN validating tokens THEN the system SHALL minimize database round trips

### Requirement 2: Eliminate N+1 Query Patterns

**User Story:** As a developer, I want efficient database queries, so that the API responds quickly.

#### Acceptance Criteria

1. WHEN fetching templates with exercises THEN the system SHALL use a single query with joins
2. WHEN fetching sessions with exercises and sets THEN the system SHALL batch all related data in one query
3. WHEN loading progress data THEN the system SHALL use optimized batch queries
4. WHEN fetching last workout data THEN the system SHALL avoid loops with individual queries

### Requirement 3: Add Missing Database Indexes

**User Story:** As a system, I want optimized database queries, so that data retrieval is fast.

#### Acceptance Criteria

1. WHEN querying email confirmations by user_id THEN the system SHALL use an index on (user_id, confirmed)
2. WHEN fetching session history THEN the system SHALL use a composite index on (user_id, started_at DESC, status)
3. WHEN looking up session exercises THEN the system SHALL use an index on (session_id, exercise_id)
4. WHEN counting exercises THEN the system SHALL use covering indexes to avoid table scans

### Requirement 4: Optimize Response Payloads

**User Story:** As a user, I want fast page loads, so that I don't wait for unnecessary data.

#### Acceptance Criteria

1. WHEN fetching list views THEN the system SHALL return only required fields
2. WHEN loading templates THEN the system SHALL not include full exercise details unless requested
3. WHEN fetching session history THEN the system SHALL return summary data without full exercise sets
4. WHEN returning nested data THEN the system SHALL limit nesting depth to 2 levels maximum
5. WHEN fetching session with exercises THEN the system SHALL select only required fields from nested objects
6. WHEN returning exercise sets THEN the system SHALL exclude unnecessary metadata fields (created_at, updated_at, user_id)
7. WHEN fetching active session THEN the system SHALL return minimal exercise data (id, name only)

### Requirement 5: Implement Connection Pooling

**User Story:** As a system, I want to reuse database connections, so that connection overhead is minimized.

#### Acceptance Criteria

1. WHEN initializing services THEN the system SHALL reuse Supabase client instances
2. WHEN handling concurrent requests THEN the system SHALL use a connection pool
3. WHEN a service is instantiated THEN the system SHALL not create unnecessary new clients
4. WHEN requests complete THEN the system SHALL return connections to the pool

### Requirement 6: Cache Frequently Accessed Data

**User Story:** As a user, I want instant access to my exercise library, so that I can quickly build workouts.

#### Acceptance Criteria

1. WHEN fetching user exercises THEN the system SHALL cache the list for 5 minutes
2. WHEN fetching templates THEN the system SHALL cache template metadata for 5 minutes
3. WHEN data is modified THEN the system SHALL invalidate relevant caches
4. WHEN cache expires THEN the system SHALL refresh data transparently

### Requirement 7: Optimize Supabase Queries

**User Story:** As a developer, I want efficient Supabase queries, so that RLS overhead is minimized.

#### Acceptance Criteria

1. WHEN using select queries THEN the system SHALL specify exact fields needed
2. WHEN joining tables THEN the system SHALL use Supabase's nested select syntax
3. WHEN filtering data THEN the system SHALL push filters to the database level
4. WHEN ordering results THEN the system SHALL use database-level sorting

### Requirement 8: Reduce API Timeout

**User Story:** As a developer, I want to identify slow requests quickly, so that I can fix performance issues.

#### Acceptance Criteria

1. WHEN configuring API client THEN the system SHALL set timeout to 10 seconds
2. WHEN a request times out THEN the system SHALL log the endpoint and duration
3. WHEN timeout occurs THEN the system SHALL provide clear error message to user
4. WHEN debugging THEN the system SHALL include request timing in logs

### Requirement 9: Batch Related Queries

**User Story:** As a system, I want to minimize database round trips, so that complex operations are fast.

#### Acceptance Criteria

1. WHEN fetching session with exercises THEN the system SHALL use a single query with joins
2. WHEN loading progress data THEN the system SHALL batch all session IDs in one query
3. WHEN fetching exercise sets THEN the system SHALL use IN clause for multiple session_exercise_ids
4. WHEN aggregating data THEN the system SHALL use database-level aggregation functions
5. WHEN counting sessions THEN the system SHALL use COUNT query instead of fetching all records
6. WHEN filtering sessions by exercise THEN the system SHALL use JOIN at database level instead of Python filtering

### Requirement 10: Monitor and Log Performance

**User Story:** As a developer, I want to track API performance, so that I can identify bottlenecks.

#### Acceptance Criteria

1. WHEN handling requests THEN the system SHALL log request duration
2. WHEN queries are slow (>500ms) THEN the system SHALL log query details
3. WHEN errors occur THEN the system SHALL include timing information
4. WHEN in development mode THEN the system SHALL display query execution times

### Requirement 11: Pre-warm Connection Pool

**User Story:** As a system, I want pre-warmed database connections, so that first requests are fast.

#### Acceptance Criteria

1. WHEN the application starts THEN the system SHALL pre-create 3 Supabase clients in the pool
2. WHEN the connection pool is initialized THEN the system SHALL warm up connections in the background
3. WHEN a service is first accessed THEN the system SHALL have a ready connection available
4. WHEN the application is idle THEN the system SHALL maintain minimum pool size of 2 connections

### Requirement 12: Optimize Service Initialization

**User Story:** As a developer, I want fast service creation, so that API endpoints respond quickly.

#### Acceptance Criteria

1. WHEN services are created THEN the system SHALL use pre-warmed pooled clients
2. WHEN FastAPI starts THEN the system SHALL initialize services with pooled connections
3. WHEN handling requests THEN the system SHALL reuse existing service instances
4. WHEN services need clients THEN the system SHALL avoid synchronous client creation

### Requirement 13: Implement Service Singletons

**User Story:** As a system, I want to reuse service instances, so that initialization overhead is eliminated.

#### Acceptance Criteria

1. WHEN creating services THEN the system SHALL use singleton pattern for service instances
2. WHEN handling multiple requests THEN the system SHALL reuse the same service instances
3. WHEN services are initialized THEN the system SHALL use dependency injection with pooled clients
4. WHEN the application starts THEN the system SHALL pre-initialize all core services
