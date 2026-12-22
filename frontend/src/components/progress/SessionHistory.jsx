import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import progressService from '../../services/progressService'
import { formatDate, formatDuration } from '../../utils/formatters'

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
      setError('Couldn\'t load your workouts.')
    } finally {
      setLoading(false)
    }
  }

  const calculateDuration = (startedAt, completedAt) => {
    if (!startedAt || !completedAt) return 0
    const start = new Date(startedAt)
    const end = new Date(completedAt)
    return Math.floor((end - start) / 1000) // Duration in seconds
  }

  if (loading) {
    return <p className="state">Loading…</p>
  }

  if (error) {
    return (
      <div className="state">
        <p>{error}</p>
        <button onClick={loadSessionHistory} className="btn">Try again</button>
      </div>
    )
  }

  if (sessions.length === 0) {
    return <p className="state">Finished workouts show up here.</p>
  }

  return (
    <ul className="list cards">
      {sessions.map((session) => (
        <li key={session.id}>
          <Link to={`/progress/session/${session.id}`} className="list-row">
            <span>
              {session.template_name || 'Custom workout'}
              <br />
              <span className="muted">{formatDate(session.started_at)}</span>
            </span>
            <span className="muted">
              {formatDuration(calculateDuration(session.started_at, session.completed_at))}
            </span>
          </Link>
        </li>
      ))}
    </ul>
  )
}

export default SessionHistory
