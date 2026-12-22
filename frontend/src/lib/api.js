import axios from 'axios'
import { toast } from '../utils/toast'
import { supabase } from './supabase'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // A sleeping free-tier server can take this long; giving up earlier makes users re-save sets that did go through
})

// Request interceptor to add auth token and track timing
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // Track request start time for performance logging
    config.metadata = { startTime: Date.now() }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Helper function to get user-friendly error message
const getErrorMessage = (error) => {
  // Calculate request duration if available
  const duration = error.config?.metadata?.startTime 
    ? Date.now() - error.config.metadata.startTime 
    : null;
  
  // Network errors
  if (error.code === 'ECONNABORTED') {
    const timeoutMsg = duration 
      ? `That request took too long — even our server needs to breathe between sets!`
      : 'That request took too long — even our server needs to breathe between sets!';
    
    // Log slow request details for debugging
    if (duration) {
      console.warn(`[API Timeout] ${error.config.method?.toUpperCase()} ${error.config.url} - ${duration}ms`);
    }
    
    return timeoutMsg;
  }
  
  if (error.code === 'ERR_NETWORK' || !error.response) {
    return 'Connection dropped the barbell! Check your network and try again!';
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
      return 'Validation error. Check your form and try again.';
    }
    
    // If detail is an object, try to extract a message
    if (typeof detail === 'object') {
      if (detail.msg) return detail.msg;
      if (detail.message) return detail.message;
      return 'Something went wrong. Give it another shot.';
    }
  }

  // HTTP status code errors
  const status = error.response?.status;
  switch (status) {
    case 400:
      return 'That form needs work! Check your technique and try again.';
    case 401:
      return 'Your gym pass expired! Time to swipe back in and continue lifting!';
    case 403:
      return 'Hold up! You need to check in at the front desk before hitting the weights!';
    case 404:
      return 'That exercise isn\'t in our routine! Check the program and try again!';
    case 409:
      return 'Workout conflict! Someone else is using that equipment.';
    case 500:
      return 'Our server is taking a protein break. Give it a moment to recover!';
    case 503:
      return 'Gym temporarily closed for maintenance. Check back in a bit!';
    default:
      return 'Something unexpected happened. Time to try a different approach!';
  }
};

// No automatic retries - let the user decide if they want to retry
// This prevents duplicate requests and error messages

// Response interceptor for error handling and performance logging
apiClient.interceptors.response.use(
  (response) => {
    // Log slow requests (>500ms)
    const duration = response.config?.metadata?.startTime 
      ? Date.now() - response.config.metadata.startTime 
      : null;
    
    if (duration && duration > 500) {
      console.warn(
        `[Slow Request] ${response.config.method?.toUpperCase()} ${response.config.url} - ${duration}ms`,
        { status: response.status, endpoint: response.config.url }
      );
    }
    
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    
    // Log request duration for errors
    const duration = originalRequest?.metadata?.startTime 
      ? Date.now() - originalRequest.metadata.startTime 
      : null;
    
    if (duration) {
      console.error(
        `[API Error] ${originalRequest.method?.toUpperCase()} ${originalRequest.url} - ${duration}ms`,
        { status: error.response?.status, error: error.message }
      );
    }

    // Handle authentication errors
    if (error.response?.status === 401) {
      // Don't show toast for login/register endpoints
      const isAuthEndpoint = originalRequest.url?.includes('/auth/');
      
      // The token can expire while the phone is locked; the API rejects it before doing any work, so a retry is safe
      if (!isAuthEndpoint && !originalRequest.__retried) {
        originalRequest.__retried = true;
        const { data } = await supabase.auth.refreshSession();
        if (data.session) {
          localStorage.setItem('access_token', data.session.access_token);
          return apiClient(originalRequest);
        }
      }
      
      if (!isAuthEndpoint && !originalRequest.__errorShown) {
        originalRequest.__errorShown = true;
        toast.error('Your gym pass expired! Time to swipe back in and continue lifting!');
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
