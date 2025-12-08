import apiClient from '../lib/api'

/**
 * Progress service for API calls
 */
const progressService = {
  /**
   * Get session history
   * @returns {Promise} List of completed sessions
   */
  getSessionHistory: async () => {
    const response = await apiClient.get('/api/progress/sessions')
    return response.data
  },

  /**
   * Get session detail
   * @param {string} sessionId - Session ID
   * @returns {Promise} Session detail with exercises and sets
   */
  getSessionDetail: async (sessionId) => {
    const response = await apiClient.get(`/api/progress/sessions/${sessionId}`)
    return response.data
  },

  /**
   * Get exercise progress
   * @param {string} exerciseId - Exercise ID
   * @returns {Promise} Exercise progress data
   */
  getExerciseProgress: async (exerciseId) => {
    const response = await apiClient.get(`/api/progress/exercise/${exerciseId}`)
    return response.data
  },

  /**
   * Get progress summary
   * @returns {Promise} Overall progress statistics
   */
  getSummary: async () => {
    const response = await apiClient.get('/api/progress/summary')
    return response.data
  },

  /**
   * Get last workout data for a template
   * @param {string} templateId - Template ID
   * @returns {Promise} Last workout data with exercise sets
   */
  getLastTemplateWorkout: async (templateId) => {
    const response = await apiClient.get(`/api/progress/template/${templateId}/last-workout`)
    return response.data
  },
}

export default progressService
