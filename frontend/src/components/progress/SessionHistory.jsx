import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import progressService from '../../services/progressService'
import { formatDate, formatDuration } from '../../utils/formatters'
import './SessionHistory.css'

/**
 * SessionHistory Component
 * 
 * Displays list of completed workout sessions in reverse chronological order.
 * Shows session date, duration, and template name.
 * Handles empty state when no sessions exist.
 * 
 * Requirements: 6.1, 6.5
 */
const SessionHistory = () => {
  const [sessions, setSessions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    loadSessionHistory()
  }, [])

  const loadSessionHistory = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await progressService.getSessionHistory()
      setSessions(data)
    } catch (err) {
      console.error('Failed to load session history:', err)
      setError('Failed to load session history. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleSessionClick = (sessionId) => {
    navigate(`/progress/session/${sessionId}`)
  }

  const calculateDuration = (startedAt, completedAt) => {
    if (!startedAt || !completedAt) return 0
    const start = new Date(startedAt)
    const end = new Date(completedAt)
    return Math.floor((end - start) / 1000) // Duration in seconds
  }

  if (loading) {
    return (
      <div className="session-history">
        <div className="loading-state">
          <p>Loading session history...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="session-history">
        <div className="error-state">
          <p>{error}</p>
          <button onClick={loadSessionHistory} className="btn btn-secondary">
            Retry
          </button>
        </div>
      </div>
    )
  }

  if (sessions.length === 0) {
    return (
      <div className="session-history">
        <div className="empty-state">
          <div className="empty-state-icon">📊</div>
          <h3 className="empty-state-title">No Workout History Yet</h3>
          <p className="empty-state-message">
            Complete your first workout to start tracking your progress!
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="session-history">
      <div className="session-history-list">
        {sessions.map((session) => {
          const duration = calculateDuration(session.started_at, session.completed_at)
          
          return (
            <div
              key={session.id}
              className="session-history-item"
              onClick={() => handleSessionClick(session.id)}
            >
              <div className="session-header">
                <span className="session-date">
                  {formatDate(session.started_at)}
                </span>
                <span className="session-duration">
                  {formatDuration(duration)}
                </span>
              </div>
              <div className="session-template">
                {session.template_name || 'Custom Workout'}
                {session.training_day && (
                  <span className="session-training-day">
                    {session.training_day}
                  </span>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default SessionHistory
