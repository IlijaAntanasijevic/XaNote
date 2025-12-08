import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import progressService from '../../services/progressService'
import { formatDate, formatDuration, formatWeight } from '../../utils/formatters'
import './SessionDetail.css'

/**
 * SessionDetail Component
 * 
 * Displays full session details including all exercises, sets, weights, and reps.
 * Shows session metadata like date, duration, and template name.
 * 
 * Requirements: 6.2
 */
const SessionDetail = () => {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const [session, setSession] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadSessionDetail()
  }, [sessionId])

  const loadSessionDetail = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const sessionData = await progressService.getSessionDetail(sessionId)
      setSession(sessionData)
    } catch (err) {
      console.error('Failed to load session detail:', err)
      if (err.response?.status === 404) {
        setError('Session not found')
      } else {
        setError('Failed to load session details. Please try again.')
      }
      setSession(null)
    } finally {
      setLoading(false)
    }
  }

  const calculateDuration = (startedAt, completedAt) => {
    if (!startedAt || !completedAt) return 0
    const start = new Date(startedAt)
    const end = new Date(completedAt)
    return Math.floor((end - start) / 1000)
  }

  const handleBack = () => {
    navigate('/progress')
  }

  if (loading) {
    return (
      <div className="session-detail">
        <div className="loading-state">
          <p>Loading session details...</p>
        </div>
      </div>
    )
  }

  if (error || !session) {
    return (
      <div className="session-detail">
        <button onClick={handleBack} className="back-button">
          ← Back to History
        </button>
        <div className="error-state">
          <p>{error || 'Session not found'}</p>
        </div>
      </div>
    )
  }

  const duration = calculateDuration(session.started_at, session.completed_at)

  return (
    <div className="session-detail">
      <button onClick={handleBack} className="back-button">
        ← Back to History
      </button>

      <div className="session-detail-header">
        <h2 className="session-detail-title">
          {session.template_name || 'Custom Workout'}
        </h2>
        <div className="session-detail-meta">
          <div className="session-detail-meta-item">
            <span className="session-detail-meta-label">Date:</span>
            <span>{formatDate(session.started_at)}</span>
          </div>
          <div className="session-detail-meta-item">
            <span className="session-detail-meta-label">Duration:</span>
            <span>{formatDuration(duration)}</span>
          </div>
          {session.training_day && (
            <div className="session-detail-meta-item">
              <span className="session-detail-meta-label">Training Day:</span>
              <span>{session.training_day}</span>
            </div>
          )}
        </div>
      </div>

      <div className="session-exercises">
        {session.exercises && session.exercises.length > 0 ? (
          session.exercises.map((exercise, index) => (
            <div key={exercise.id || index} className="session-exercise-card">
              <h3 className="session-exercise-name">
                {exercise.exercise_name || exercise.name || 'Unknown Exercise'}
              </h3>
              
              {exercise.exercise_sets && exercise.exercise_sets.length > 0 ? (
                <table className="session-sets-table">
                  <thead>
                    <tr>
                      <th>Set</th>
                      <th>Weight</th>
                      <th>Reps</th>
                    </tr>
                  </thead>
                  <tbody>
                    {exercise.exercise_sets.map((set) => (
                      <tr key={set.id}>
                        <td className="set-number">Set {set.set_number}</td>
                        <td>{formatWeight(set.weight)}</td>
                        <td>{set.reps}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p style={{ color: '#666', fontSize: '14px' }}>No sets recorded</p>
              )}
            </div>
          ))
        ) : (
          <div className="not-found-state">
            <p>No exercises recorded for this session</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default SessionDetail
