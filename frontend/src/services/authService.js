import apiClient from '../lib/api'
import { toast } from '../utils/toast'

/**
 * Authentication service for API calls
 */
const authService = {
  /**
   * Register a new user
   * @param {string} email - User email
   * @param {string} password - User password
   * @returns {Promise} API response
   */
  register: async (email, password) => {
    const response = await apiClient.post('/api/auth/register', {
      email,
      password,
    })
    toast.success('Account created successfully! Please log in.')
    return response.data
  },

  /**
   * Login user
   * @param {string} email - User email
   * @param {string} password - User password
   * @returns {Promise} API response with token
   */
  login: async (email, password) => {
    const response = await apiClient.post('/api/auth/login', {
      email,
      password,
    })
    toast.success('Welcome back!')
    return response.data
  },

  /**
   * Logout user
   * @returns {Promise} API response
   */
  logout: async () => {
    const response = await apiClient.post('/api/auth/logout')
    toast.success('Logged out successfully!')
    return response.data
  },
}

export default authService
