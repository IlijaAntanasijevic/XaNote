import apiClient from '../lib/api'
import { toast } from '../utils/toast'

/**
 * Session service for API calls
 */
const sessionService = {
  /**
   * Get the active session with its exercises, sets and last sets
   * @returns {Promise} Session data, or null when there is no active session
   */
  getActive: async () => {
    const response = await apiClient.get('/api/sessions/active')
    return response.data
  },

  /**
   * Create new session
   * @param {object} sessionData - Session data
   * @returns {Promise} Created session
   */
  create: async (sessionData) => {
    const response = await apiClient.post('/api/sessions', sessionData)
    return response.data
  },

  /**
   * Update session
   * @param {string} id - Session ID
   * @param {object} sessionData - Updated session data
   * @returns {Promise} Updated session
   */
  update: async (id, sessionData) => {
    const response = await apiClient.put(`/api/sessions/${id}`, sessionData)
    return response.data
  },

  /**
   * Add an exercise to the active session
   * @param {string} sessionId - Session ID
   * @param {object} exerciseData - exercise_id, and after_id of the exercise in the session it goes after
   * @returns {Promise} Session exercise with its sets and last sets
   */
  addExercise: async (sessionId, exerciseData) => {
    const response = await apiClient.post(`/api/sessions/${sessionId}/exercises`, exerciseData)
    return response.data
  },

  /**
   * Update the note of an exercise in a session, or replace it with the one in exercise_id
   * @param {string} sessionId - Session ID
   * @param {string} sessionExerciseId - ID of the exercise in that session
   * @param {object} exerciseData - Updated data
   * @returns {Promise} Updated session exercise
   */
  updateExercise: async (sessionId, sessionExerciseId, exerciseData) => {
    const response = await apiClient.put(`/api/sessions/${sessionId}/exercises/${sessionExerciseId}`, exerciseData)
    return response.data
  },

  /**
   * Delete session
   * @param {string} id - Session ID
   * @returns {Promise} API response
   */
  delete: async (id) => {
    const response = await apiClient.delete(`/api/sessions/${id}`)
    return response.data
  },

  /**
   * Complete session
   * @param {string} id - Session ID
   * @returns {Promise} Completed session
   */
  complete: async (id) => {
    const response = await apiClient.post(`/api/sessions/${id}/complete`)
    toast.success('Workout saved')
    return response.data
  },

  /**
   * Add set to session
   * @param {string} sessionId - Session ID
   * @param {object} setData - Set data
   * @returns {Promise} Created set
   */
  addSet: async (sessionId, setData) => {
    const response = await apiClient.post(`/api/sessions/${sessionId}/sets`, setData)
    return response.data
  },

  /**
   * Update set
   * @param {string} sessionId - Session ID
   * @param {string} setId - Set ID
   * @param {object} setData - Updated set data
   * @returns {Promise} Updated set
   */
  updateSet: async (sessionId, setId, setData) => {
    const response = await apiClient.put(`/api/sessions/${sessionId}/sets/${setId}`, setData)
    return response.data
  },

  /**
   * Delete set
   * @param {string} sessionId - Session ID
   * @param {string} setId - Set ID
   * @returns {Promise} API response
   */
  deleteSet: async (sessionId, setId) => {
    const response = await apiClient.delete(`/api/sessions/${sessionId}/sets/${setId}`)
    return response.data
  },

  /**
   * Cancel session
   * @param {string} id - Session ID
   * @returns {Promise} Cancelled session
   */
  cancel: async (id) => {
    const response = await apiClient.post(`/api/sessions/${id}/cancel`)
    return response.data
  },
}

export default sessionService
