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
  NETWORK_ERROR: 'Network error. Please check your connection.',
  UNAUTHORIZED: 'You are not authorized. Please login again.',
  SERVER_ERROR: 'Server error. Please try again later.',
  VALIDATION_ERROR: 'Please check your input and try again.',
}

// Success messages
export const SUCCESS_MESSAGES = {
  EXERCISE_CREATED: 'Exercise created successfully',
  EXERCISE_UPDATED: 'Exercise updated successfully',
  EXERCISE_DELETED: 'Exercise deleted successfully',
  TEMPLATE_CREATED: 'Template created successfully',
  TEMPLATE_UPDATED: 'Template updated successfully',
  TEMPLATE_DELETED: 'Template deleted successfully',
  SESSION_STARTED: 'Workout session started',
  SESSION_COMPLETED: 'Workout session completed',
  SET_SAVED: 'Set saved successfully',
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
