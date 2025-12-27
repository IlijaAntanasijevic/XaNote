/**
 * Application constants
 */

// Session status
export const SESSION_STATUS = {
  ACTIVE: 'active',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled',
}

// API endpoints
export const API_ENDPOINTS = {
  AUTH: {
    REGISTER: '/api/auth/register',
    LOGIN: '/api/auth/login',
    LOGOUT: '/api/auth/logout',
  },
  EXERCISES: '/api/exercises',
  TEMPLATES: '/api/templates',
  SESSIONS: '/api/sessions',
  PROGRESS: '/api/progress',
}

// Local storage keys
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'access_token',
  ACTIVE_SESSION: 'active_session',
  USER_PREFERENCES: 'user_preferences',
}

// Error messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'Connection dropped the barbell! Check your network and try again!',
  UNAUTHORIZED: 'Hold up! You need to check in at the front desk before hitting the weights!',
  SERVER_ERROR: 'Our server is taking a protein break. Give it a moment to recover!',
  VALIDATION_ERROR: 'That form needs work! Check your technique and try again.',
}

// Success messages
export const SUCCESS_MESSAGES = {
  EXERCISE_CREATED: 'New exercise added to your routine! Time to master it!',
  EXERCISE_UPDATED: 'Exercise form perfected! Your technique is getting stronger!',
  EXERCISE_DELETED: 'Exercise removed from your routine. Making room for new gains!',
  TEMPLATE_CREATED: 'New workout template locked and loaded! Ready to dominate!',
  TEMPLATE_UPDATED: 'Template upgraded! Your routine just got more intense!',
  TEMPLATE_DELETED: 'Template cleared from your program. Time for a fresh approach!',
  SESSION_STARTED: 'Session activated! Time to show those weights who\'s boss!',
  SESSION_COMPLETED: 'Beast mode: COMPLETE! You absolutely crushed that workout!',
  SET_SAVED: 'Rep logged! That set is officially in the books!',
}

// Weight units
export const WEIGHT_UNITS = {
  LBS: 'lbs',
  KG: 'kg',
}

// Default values
export const DEFAULTS = {
  WEIGHT_UNIT: WEIGHT_UNITS.LBS,
  TARGET_REPS: 10,
  REST_TIME: 90, // seconds
}
