# Gym Tracker Frontend

React-based frontend for the Gym Tracker application.

## Project Structure

```
src/
├── components/          # React components organized by feature
│   ├── auth/           # Authentication components
│   │   ├── LoginPage.jsx
│   │   ├── RegisterPage.jsx
│   │   └── ProtectedRoute.jsx
│   ├── common/         # Shared components
│   │   ├── Navigation.jsx
│   │   └── HomePage.jsx
│   ├── exercises/      # Exercise management components
│   │   └── ExercisesPage.jsx
│   ├── templates/      # Template management components
│   │   └── TemplatesPage.jsx
│   ├── sessions/       # Workout session components
│   │   └── SessionsPage.jsx
│   └── progress/       # Progress tracking components
│       └── ProgressPage.jsx
├── context/            # React Context providers
│   └── AuthContext.jsx # Authentication state management
├── hooks/              # Custom React hooks
│   ├── useApi.js       # API call hook with loading/error states
│   ├── useLocalStorage.js # localStorage hook
│   └── index.js
├── lib/                # Third-party library configurations
│   ├── api.js          # Axios client with interceptors
│   └── supabase.js     # Supabase client configuration
├── routes/             # Route configuration
│   └── index.jsx       # Main route definitions
├── services/           # API service modules
│   ├── authService.js
│   ├── exerciseService.js
│   ├── templateService.js
│   ├── sessionService.js
│   ├── progressService.js
│   └── index.js
├── utils/              # Utility functions
│   ├── formatters.js   # Date, time, weight formatters
│   ├── validators.js   # Input validation functions
│   └── storage.js      # localStorage utilities
├── constants/          # Application constants
│   └── index.js
├── App.jsx             # Main App component
├── App.css             # Global styles
├── main.jsx            # Application entry point
└── index.css           # Base CSS styles
```

## Key Features

### Authentication
- **AuthContext**: Global authentication state using Supabase Auth
- **ProtectedRoute**: Route wrapper for authenticated pages
- **Login/Register**: User authentication pages

### API Integration
- **Axios Client**: Configured with request/response interceptors
- **Token Management**: Automatic token injection and refresh
- **Error Handling**: Global error handling with user-friendly messages

### State Management
- **Context API**: Used for global authentication state
- **Custom Hooks**: useApi for API calls, useLocalStorage for persistence

### Routing
- **React Router v6**: Client-side routing
- **Protected Routes**: Authentication-based route protection
- **Lazy Loading**: Ready for code splitting (future enhancement)

### Services
Each feature has a dedicated service module:
- `authService`: User authentication
- `exerciseService`: Exercise CRUD operations
- `templateService`: Template management
- `sessionService`: Workout session handling
- `progressService`: Progress tracking and history

### Utilities
- **Formatters**: Date, time, duration, weight formatting
- **Validators**: Input validation for forms
- **Storage**: localStorage wrapper functions

## Environment Variables

Create a `.env` file with:

```
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

## Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Mobile Optimization

The application is designed with mobile-first principles:
- Responsive layouts
- Touch-friendly UI elements
- Appropriate input types for mobile keyboards
- Minimal data entry requirements

## Next Steps

Future tasks will implement:
1. Exercise management UI
2. Template creation and editing
3. Active workout session tracking
4. Progress visualization
5. Offline support with service workers
