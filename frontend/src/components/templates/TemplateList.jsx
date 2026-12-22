import { useState, useEffect } from 'react'
import templateService from '../../services/templateService'

const TemplateList = ({ onEdit, refreshKey }) => {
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
    return <p className="state">Loading…</p>
  }

  if (error) {
    return <p className="error-message">{error}</p>
  }

  if (templates.length === 0) {
    return <p className="state">A template is the list of exercises you do in one workout.</p>
  }

  return (
    <ul className="list cards">
      {templates.map((template) => (
        <li key={template.id}>
          <button className="list-row" onClick={() => onEdit(template)}>
            <span>{template.name}</span>
            <span className="muted">Edit</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

export default TemplateList
