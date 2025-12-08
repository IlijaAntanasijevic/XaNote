import { useState, useEffect } from 'react'
import templateService from '../../services/templateService'
import './TemplateList.css'

const TemplateList = ({ onEdit, onDelete, refreshKey }) => {
  const [templates, setTemplates] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadTemplates()
  }, [refreshKey])

  const loadTemplates = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const data = await templateService.getAll()
      
      // Sort alphabetically by name
      const sortedTemplates = data.sort((a, b) => 
        a.name.localeCompare(b.name, undefined, { sensitivity: 'base' })
      )
      
      setTemplates(sortedTemplates)
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Failed to load templates')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading-container">Loading templates...</div>
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  if (templates.length === 0) {
    return (
      <div className="empty-state">
        <p>No workout templates yet. Create your first template to get started!</p>
      </div>
    )
  }

  return (
    <div className="template-list">
      {templates.map((template) => (
        <div key={template.id} className="template-item">
          <div className="template-info">
            <h3>{template.name}</h3>
          </div>
          <div className="template-actions">
            <button 
              className="btn-edit" 
              onClick={() => onEdit(template)}
              aria-label={`Edit ${template.name}`}
            >
              Edit
            </button>
            <button 
              className="btn-delete" 
              onClick={() => onDelete(template)}
              aria-label={`Delete ${template.name}`}
            >
              Delete
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}

export default TemplateList
