import axios from 'axios'
import { toast } from '../utils/toast'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
})

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Helper function to get user-friendly error message
const getErrorMessage = (error) => {
  // Network errors
  if (error.code === 'ECONNABORTED') {
    return 'Request timed out. Please check your connection and try again.';
  }
  
  if (error.code === 'ERR_NETWORK' || !error.response) {
    return 'Network error. Please check your internet connection.';
  }

  // Server errors with custom messages
  if (error.response?.data?.error?.message) {
    return error.response.data.error.message;
  }

  // Handle detail field - could be string, array, or object
  if (error.response?.data?.detail) {
    const detail = error.response.data.detail;
    
    // If detail is a string, return it directly
    if (typeof detail === 'string') {
      return detail;
    }
    
    // If detail is an array (FastAPI validation errors)
    if (Array.isArray(detail)) {
      // Extract the first error message
      if (detail.length > 0 && detail[0].msg) {
        return detail[0].msg;
      }
      return 'Validation error. Please check your input.';
    }
    
    // If detail is an object, try to extract a message
    if (typeof detail === 'object') {
      if (detail.msg) return detail.msg;
      if (detail.message) return detail.message;
      return 'An error occurred. Please try again.';
    }
  }

  // HTTP status code errors
  const status = error.response?.status;
  switch (status) {
    case 400:
      return 'Invalid request. Please check your input.';
    case 401:
      return 'Session expired. Please log in again.';
    case 403:
      return 'You do not have permission to perform this action.';
    case 404:
      return 'The requested resource was not found.';
    case 409:
      return 'This action conflicts with existing data.';
    case 500:
      return 'Server error. Please try again later.';
    case 503:
      return 'Service temporarily unavailable. Please try again later.';
    default:
      return 'An unexpected error occurred. Please try again.';
  }
};

// No automatic retries - let the user decide if they want to retry
// This prevents duplicate requests and error messages

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const originalRequest = error.config;

    // Handle authentication errors
    if (error.response?.status === 401) {
      // Don't show toast for login/register endpoints
      const isAuthEndpoint = originalRequest.url?.includes('/auth/');
      
      if (!isAuthEndpoint && !originalRequest.__errorShown) {
        originalRequest.__errorShown = true;
        toast.error('Session expired. Please log in again.');
        localStorage.removeItem('access_token');
        
        // Redirect to login after a short delay
        setTimeout(() => {
          window.location.href = '/login';
        }, 1000);
      }
      
      return Promise.reject(error);
    }

    // Show error message for all other errors
    const errorMessage = getErrorMessage(error);
    
    // Don't show toast for silent requests (can be configured per request)
    if (!originalRequest.silent && !originalRequest.__errorShown) {
      originalRequest.__errorShown = true;
      toast.error(errorMessage);
    }
    
    return Promise.reject(error);
  }
)

export default apiClient
