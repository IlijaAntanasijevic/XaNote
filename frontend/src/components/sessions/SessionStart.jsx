import { useState, useEffect } from 'react'
import templateService from '../../services/templateService'
import sessionService from '../../services/sessionService'
import './SessionStart.css'

const SessionStart = ({ onSessionStarted }) => {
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
      setError('Failed to load workout templates')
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
        setError('You already have an active workout session. Please complete or cancel it before starting a new one.')
      } else {
        setError(err.response?.data?.detail || 'Failed to start workout session')
      }
      setStartingTemplateId(null)
    }
  }

  if (loading) {
    return (
      <div className="session-start">
        <div className="loading">Loading templates...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="session-start">
        <div className="error-message">{error}</div>
        <button onClick={loadTemplates} className="btn-retry">
          Try Again
        </button>
      </div>
    )
  }

  if (templates.length === 0) {
    return (
      <div className="session-start">
        <div className="empty-state">
          <p>No workout templates found.</p>
          <p>Create a template first to start a workout session.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="session-start">
      <h2>Start Workout</h2>
      <p className="subtitle">Select a template to begin your workout</p>
      
      <div className="template-list">
        {templates.map((template) => (
          <div key={template.id} className="template-card">
            <div className="template-info">
              <h3>{template.name}</h3>
              {template.exercises && template.exercises.length > 0 && (
                <p className="exercise-count">
                  {template.exercises.length} exercise{template.exercises.length !== 1 ? 's' : ''}
                </p>
              )}
            </div>
            <button
              onClick={() => handleStartSession(template.id)}
              disabled={startingTemplateId !== null}
              className="btn-start"
            >
              {startingTemplateId === template.id ? 'Starting...' : 'Start'}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default SessionStart
