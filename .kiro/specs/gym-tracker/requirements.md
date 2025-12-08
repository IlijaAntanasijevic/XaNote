# Requirements Document

## Introduction

The Gym Tracker application is a client-server system designed to provide fast, minimalist workout logging and tracking. The system addresses the complexity and slow data entry of existing fitness applications by prioritizing speed of input, minimal keyboard usage, and intelligent workout templates. The application consists of a Python FastAPI backend with Supabase database and a React frontend optimized for mobile use during gym sessions.

## Glossary

- **System**: The Gym Tracker application (backend API and frontend client)
- **User**: Any person using the application to track workouts
- **Exercise**: A specific movement or activity performed during training (e.g., bench press, squat)
- **Set**: A group of consecutive repetitions of an exercise
- **Rep**: A single repetition of an exercise movement
- **Workout Template**: A predefined collection of exercises for a specific training day
- **Training Split**: A workout organization method (e.g., PPL - Push/Pull/Legs)
- **Workout Session**: A single instance of training, containing multiple exercises with sets and reps
- **Weight Progression**: The recommended increase in weight for an exercise based on previous performance
- **Exercise Library**: The collection of all available exercises in the system
- **Training Day**: A named category within a training split (e.g., "Push Day" in PPL split)

## Requirements

### Requirement 1: User Authentication

**User Story:** As a user, I want to create an account and log in securely, so that my workout data is private and accessible only to me.

#### Acceptance Criteria

1. WHEN a user provides valid email and password THEN the System SHALL create a new user account
2. WHEN a user provides valid credentials THEN the System SHALL authenticate the user and grant access to the application
3. WHEN a user provides invalid credentials THEN the System SHALL reject the authentication attempt and display an error message
4. WHEN a user is authenticated THEN the System SHALL maintain the session until explicit logout or token expiration
5. WHEN a user logs out THEN the System SHALL terminate the session and require re-authentication for access

### Requirement 2: Exercise Library Management

**User Story:** As a user, I want to manage a library of exercises, so that I can select from them when creating workout templates and logging sessions.

#### Acceptance Criteria

1. WHEN a user creates a new exercise THEN the System SHALL store the exercise name and add it to the Exercise Library
2. WHEN a user views the Exercise Library THEN the System SHALL display all available exercises sorted alphabetically
3. WHEN a user searches for an exercise by name THEN the System SHALL return matching exercises from the Exercise Library
4. WHEN a user deletes an exercise THEN the System SHALL remove it from the Exercise Library while preserving historical workout data that references it
5. WHEN a user edits an exercise name THEN the System SHALL update the exercise in the Exercise Library and reflect changes in future workout templates

### Requirement 3: Workout Template Creation

**User Story:** As a user, I want to create workout templates for different training days, so that I can quickly start a workout session without manually selecting exercises each time.

#### Acceptance Criteria

1. WHEN a user creates a workout template THEN the System SHALL store the template name and associated Training Day
2. WHEN a user adds exercises to a template THEN the System SHALL associate those exercises with the template in the specified order
3. WHEN a user views a workout template THEN the System SHALL display the template name and all associated exercises in order
4. WHEN a user edits a workout template THEN the System SHALL update the template while preserving existing workout sessions created from it
5. WHEN a user deletes a workout template THEN the System SHALL remove the template while preserving historical workout sessions created from it

### Requirement 4: Quick Workout Session Logging

**User Story:** As a user, I want to log my workout sessions quickly with minimal input, so that I can focus on training rather than data entry.

#### Acceptance Criteria

1. WHEN a user starts a new workout session from a template THEN the System SHALL create a session with all template exercises pre-populated
2. WHEN a user enters weight and reps for a set THEN the System SHALL record the set data with minimal keyboard input required
3. WHEN a user completes a set THEN the System SHALL save the set immediately and prepare for the next set entry
4. WHEN a user views the previous session data for an exercise THEN the System SHALL display the last recorded weight and reps for reference
5. WHEN a user completes a workout session THEN the System SHALL save all session data with timestamp and mark it as complete

### Requirement 5: Weight Progression Indicators

**User Story:** As a user, I want to see when I should increase weight for an exercise, so that I can progressively overload and make consistent gains.

#### Acceptance Criteria

1. WHEN a user completes all sets of an exercise with the target reps THEN the System SHALL mark that exercise for weight progression
2. WHEN a user views an exercise marked for progression THEN the System SHALL display a visual indicator suggesting weight increase
3. WHEN a user increases weight for an exercise marked for progression THEN the System SHALL clear the progression indicator
4. WHEN a user fails to complete target reps with increased weight THEN the System SHALL not mark the exercise for progression
5. WHEN a user views a workout session THEN the System SHALL display progression indicators for all applicable exercises

### Requirement 6: Basic Progress Tracking

**User Story:** As a user, I want to view my workout history in a simple table format, so that I can track my progress over time.

#### Acceptance Criteria

1. WHEN a user requests workout history THEN the System SHALL display all completed sessions in reverse chronological order
2. WHEN a user views a specific workout session THEN the System SHALL display all exercises with sets, reps, and weights recorded
3. WHEN a user filters history by exercise THEN the System SHALL display only sessions containing that exercise
4. WHEN a user views exercise history THEN the System SHALL display weight and rep progression over time in tabular format
5. WHEN no workout sessions exist THEN the System SHALL display an empty state message prompting the user to start their first workout

### Requirement 7: Data Persistence and Synchronization

**User Story:** As a user, I want my workout data to be saved reliably and accessible across devices, so that I never lose my training history.

#### Acceptance Criteria

1. WHEN a user saves workout data THEN the System SHALL persist the data to the Supabase database immediately
2. WHEN a user accesses the application from a different device THEN the System SHALL retrieve and display all workout data associated with their account
3. WHEN network connectivity is lost during data entry THEN the System SHALL queue changes locally and synchronize when connection is restored
4. WHEN data synchronization occurs THEN the System SHALL resolve conflicts by prioritizing the most recent timestamp
5. WHEN a user deletes their account THEN the System SHALL remove all associated workout data from the database

### Requirement 8: Mobile-Optimized Interface

**User Story:** As a user, I want the application interface to be optimized for mobile use, so that I can easily log workouts on my phone at the gym.

#### Acceptance Criteria

1. WHEN a user accesses the application on a mobile device THEN the System SHALL display a responsive interface optimized for touch input
2. WHEN a user taps input fields THEN the System SHALL display appropriate keyboard types (numeric for weight/reps)
3. WHEN a user performs common actions THEN the System SHALL provide single-tap buttons instead of requiring keyboard input where possible
4. WHEN a user views workout data THEN the System SHALL display information in a mobile-friendly layout without horizontal scrolling
5. WHEN a user navigates between screens THEN the System SHALL provide clear, touch-friendly navigation elements

### Requirement 9: Workout Session Management

**User Story:** As a user, I want to start, pause, and complete workout sessions, so that I can accurately track when I'm actively training.

#### Acceptance Criteria

1. WHEN a user starts a workout session THEN the System SHALL record the start timestamp and set session status to active
2. WHEN a user has an active session THEN the System SHALL prevent starting a new session until the current one is completed or cancelled
3. WHEN a user completes a workout session THEN the System SHALL record the end timestamp and calculate total session duration
4. WHEN a user cancels a workout session THEN the System SHALL discard unsaved data and return to the home screen
5. WHEN a user exits the application with an active session THEN the System SHALL preserve the session state and allow resumption upon return

### Requirement 10: Exercise Set Management

**User Story:** As a user, I want to add, edit, and remove sets during a workout, so that I can accurately record my actual training volume.

#### Acceptance Criteria

1. WHEN a user adds a set to an exercise THEN the System SHALL create a new set entry with default values from the previous set
2. WHEN a user edits a set's weight or reps THEN the System SHALL update the set data immediately
3. WHEN a user deletes a set THEN the System SHALL remove the set from the workout session
4. WHEN a user reorders sets THEN the System SHALL update the set sequence while maintaining data integrity
5. WHEN a user views sets for an exercise THEN the System SHALL display all sets in chronological order with clear visual separation
