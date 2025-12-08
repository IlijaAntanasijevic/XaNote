import apiClient from '../lib/api'
import { toast } from '../utils/toast'

/**
 * Template service for API calls
 */
const templateService = {
  /**
   * Get all templates
   * @returns {Promise} List of templates
   */
  getAll: async () => {
    const response = await apiClient.get('/api/templates')
    return response.data
  },

  /**
   * Get template by ID
   * @param {string} id - Template ID
   * @returns {Promise} Template data
   */
  getById: async (id) => {
    const response = await apiClient.get(`/api/templates/${id}`)
    return response.data
  },

  /**
   * Create new template
   * @param {object} templateData - Template data (should include name and optionally exercise_ids)
   * @returns {Promise} Created template
   */
  create: async (templateData) => {
    // Separate exercise_ids from template data to match backend structure
    const { exercise_ids, ...template } = templateData
    const payload = {
      template_data: template,
      exercise_ids: exercise_ids || null
    }
    const response = await apiClient.post('/api/templates', payload)
    toast.success('Template created successfully!')
    return response.data
  },

  /**
   * Update template
   * @param {string} id - Template ID
   * @param {object} templateData - Updated template data (should include name and optionally exercise_ids)
   * @returns {Promise} Updated template
   */
  update: async (id, templateData) => {
    // Separate exercise_ids from template data to match backend structure
    const { exercise_ids, ...template } = templateData
    const payload = {
      template_data: template,
      exercise_ids: exercise_ids || null
    }
    const response = await apiClient.put(`/api/templates/${id}`, payload)
    toast.success('Template updated successfully!')
    return response.data
  },

  /**
   * Delete template
   * @param {string} id - Template ID
   * @returns {Promise} API response
   */
  delete: async (id) => {
    const response = await apiClient.delete(`/api/templates/${id}`)
    toast.success('Template deleted successfully!')
    return response.data
  },
}

export default templateService
