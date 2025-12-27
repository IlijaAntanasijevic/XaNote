import apiClient from '../lib/api'
import { toast } from '../utils/toast'

/**
 * Session service for API calls
 */
const sessionService = {
  /**
   * Get all sessions
   * @returns {Promise} List of sessions
   */
  getAll: async () => {
    const response = await apiClient.get('/api/sessions')
    return response.data
  },

  /**
   * Get session by ID
   * @param {string} id - Session ID
   * @returns {Promise} Session data
   */
  getById: async (id) => {
    const response = await apiClient.get(`/api/sessions/${id}`)
    return response.data
  },

  /**
   * Create new session
   * @param {object} sessionData - Session data
   * @returns {Promise} Created session
   */
  create: async (sessionData) => {
    const response = await apiClient.post('/api/sessions', sessionData)
    toast.success('Session activated! Time to show those weights who\'s boss!')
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
    toast.success('Beast mode: COMPLETE! You absolutely crushed that workout!')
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
    toast.success('Rep logged! That set is officially in the books!')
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
    toast.success('Set removed! Sometimes you gotta drop the weight and try again!')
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
