import apiClient from '../lib/api'
import { toast } from '../utils/toast'

/**
 * Exercise service for API calls
 */
const exerciseService = {
  /**
   * Get all exercises
   * @returns {Promise} List of exercises
   */
  getAll: async () => {
    const response = await apiClient.get('/api/exercises')
    return response.data
  },

  /**
   * Get exercise by ID
   * @param {string} id - Exercise ID
   * @returns {Promise} Exercise data
   */
  getById: async (id) => {
    const response = await apiClient.get(`/api/exercises/${id}`)
    return response.data
  },

  /**
   * Create new exercise
   * @param {object} exerciseData - Exercise data
   * @returns {Promise} Created exercise
   */
  create: async (exerciseData) => {
    const response = await apiClient.post('/api/exercises', exerciseData)
    toast.success('New exercise added to your routine! Time to master it!')
    return response.data
  },

  /**
   * Update exercise
   * @param {string} id - Exercise ID
   * @param {object} exerciseData - Updated exercise data
   * @returns {Promise} Updated exercise
   */
  update: async (id, exerciseData) => {
    const response = await apiClient.put(`/api/exercises/${id}`, exerciseData)
    toast.success('Exercise form perfected! Your technique is getting stronger!')
    return response.data
  },

  /**
   * Delete exercise
   * @param {string} id - Exercise ID
   * @returns {Promise} API response
   */
  delete: async (id) => {
    const response = await apiClient.delete(`/api/exercises/${id}`)
    toast.success('Exercise removed from your routine. Making room for new gains!')
    return response.data
  },

  /**
   * Search exercises
   * @param {string} query - Search query
   * @returns {Promise} List of matching exercises
   */
  search: async (query) => {
    const response = await apiClient.get('/api/exercises/search', {
      params: { q: query },
    })
    return response.data
  },
}

export default exerciseService
