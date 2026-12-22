import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import templateService from '../../services/templateService'
import sessionService from '../../services/sessionService'

const SessionStart = ({ onSessionStarted, onActiveSessionExists }) => {
  const [templates, setTemplates] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [startingTemplateId, setStartingTemplateId] = useState(null)

  useEffect(() => {
    loadTemplates()
  }, [])

  const loadTemplates = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await templateService.getAll()
      setTemplates(data)
    } catch (err) {
      console.error('Failed to load templates:', err)
      setError('Couldn\'t load your templates.')
    } finally {
      setLoading(false)
    }
  }

  const handleStartSession = async (templateId) => {
    try {
      setStartingTemplateId(templateId)
      setError(null)
      
      // Create session from template
      const session = await sessionService.create({ template_id: templateId })
      
      // Notify parent component
      if (onSessionStarted) {
        onSessionStarted(session)
      }
    } catch (err) {
      console.error('Failed to start session:', err)
      
      // Check for active session error (409 Conflict)
      if (err.response?.status === 409) {
        onActiveSessionExists()
      } else {
        setError(err.response?.data?.detail || 'Couldn\'t start the workout.')
      }
      setStartingTemplateId(null)
    }
  }

  if (loading) {
    return <p className="state">Loading…</p>
  }

  if (error) {
    return (
      <div className="state">
        <p>{error}</p>
        <button onClick={loadTemplates} className="btn">Try again</button>
      </div>
    )
  }

  return (
    <>
      <div className="page-header">
        <h1>Start workout</h1>
      </div>

      {templates.length === 0 ? (
        <div className="state">
          <p>A workout starts from a template. Create your first one.</p>
          <Link to="/templates" className="btn btn-primary">Go to templates</Link>
        </div>
      ) : (
        <ul className="list cards">
          {templates.map((template) => (
            <li key={template.id}>
              <button
                onClick={() => handleStartSession(template.id)}
                disabled={startingTemplateId !== null}
                className="list-row large"
              >
                <span>{template.name}</span>
                <span className="btn btn-primary">
                  {startingTemplateId === template.id ? 'Starting…' : 'Start'}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

export default SessionStart
