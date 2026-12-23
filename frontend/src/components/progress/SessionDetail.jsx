import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import progressService from '../../services/progressService'
import { formatDate, formatDuration, formatSets, noSetsLabel } from '../../utils/formatters'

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
        setError('Workout not found')
      } else {
        setError('Couldn\'t load the workout. Try again.')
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

  if (loading) {
    return <p className="state">Loading…</p>
  }

  const backLink = <Link to="/progress" className="btn btn-text">Back to history</Link>

  if (error || !session) {
    return (
      <>
        {backLink}
        <p className="error-message">{error || 'Workout not found'}</p>
      </>
    )
  }

  const duration = calculateDuration(session.started_at, session.completed_at)

  return (
    <>
      {backLink}
      <h1>{session.template_name || 'Custom workout'}</h1>
      <p className="muted">
        {formatDate(session.started_at)}, {formatDuration(duration)}
      </p>
      {session.notes && <p className="note">{session.notes}</p>}

      {session.exercises?.length > 0 ? (
        <ul className="list section-title">
          {session.exercises.map((exercise, index) => (
            <li key={exercise.id || index} className="list-row">
              <span>
                <strong>{exercise.exercise_name || exercise.name || exercise.exercises?.name || 'Unknown exercise'}</strong>
                <br />
                {exercise.exercise_sets?.length > 0
                  ? formatSets(exercise.exercise_sets)
                  : <span className="muted">{noSetsLabel(session.started_at)}</span>}
                {exercise.notes && <span className="note">{exercise.notes}</span>}
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="state">No exercises in this workout.</p>
      )}
    </>
  )
}

export default SessionDetail
