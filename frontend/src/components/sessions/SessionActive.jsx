import { useState, useEffect } from 'react'
import ExerciseCard from './ExerciseCard'
import sessionService from '../../services/sessionService'
import progressService from '../../services/progressService'
import { setActiveSession as saveActiveSession } from '../../utils/storage'
import './SessionActive.css'

const SessionActive = ({ session: initialSession, onSessionEnded }) => {
  const [session, setSession] = useState(initialSession)
  const [completing, setCompleting] = useState(false)
  const [cancelling, setCancelling] = useState(false)
  const [showCompleteModal, setShowCompleteModal] = useState(false)
  const [showCancelModal, setShowCancelModal] = useState(false)
  const [currentTime, setCurrentTime] = useState(new Date())
  const [previousWorkoutData, setPreviousWorkoutData] = useState(null)

  // Update time every second for duration display
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date())
    }, 1000)
    
    return () => clearInterval(timer)
  }, [])

  // Load previous workout data when session starts
  useEffect(() => {
    const loadPreviousWorkout = async () => {
      if (session?.template_id) {
        try {
          console.log('Loading previous workout data for template:', session.template_id)
          const data = await progressService.getLastTemplateWorkout(session.template_id)
          console.log('Previous workout data:', data)
          setPreviousWorkoutData(data)
        } catch (err) {
          console.error('Failed to load previous workout data:', err)
          // Don't show error to user, just continue without previous data
        }
      }
    }
    
    loadPreviousWorkout()
  }, [session?.template_id])

  // Save session to local storage whenever it changes
  useEffect(() => {
    if (session) {
      saveActiveSession(session)
    }
  }, [session])

  const refreshSession = async () => {
    try {
      const updatedSession = await sessionService.getById(session.id)
      setSession(updatedSession)
    } catch (err) {
      console.error('Failed to refresh session:', err)
    }
  }

  const handleCompleteClick = () => {
    setShowCompleteModal(true)
  }

  const handleCancelClick = () => {
    setShowCancelModal(true)
  }

  const handleCompleteConfirm = async () => {
    try {
      setCompleting(true)
      setShowCompleteModal(false)
      await sessionService.complete(session.id)
      
      if (onSessionEnded) {
        onSessionEnded()
      }
    } catch (err) {
      console.error('Failed to complete session:', err)
      alert('Session completion stalled! The finish line is right there — try again!')
    } finally {
      setCompleting(false)
    }
  }

  const handleCancelConfirm = async () => {
    try {
      setCancelling(true)
      setShowCancelModal(false)
      await sessionService.cancel(session.id)
      
      if (onSessionEnded) {
        onSessionEnded()
      }
    } catch (err) {
      console.error('Failed to cancel session:', err)
      alert('Session cancel failed! Even quitting needs proper form — retry!')
    } finally {
      setCancelling(false)
    }
  }

  const formatDuration = () => {
    if (!session.started_at) return '00:00:00'
    
    const start = new Date(session.started_at)
    const diffMs = currentTime - start
    const totalSeconds = Math.floor(diffMs / 1000)
    
    const hours = Math.floor(totalSeconds / 3600)
    const minutes = Math.floor((totalSeconds % 3600) / 60)
    const seconds = totalSeconds % 60
    
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
  }

  if (!session) {
    return (
      <div className="session-active">
        <div className="loading">Loading session...</div>
      </div>
    )
  }

  const exercises = session.exercises || []

  return (
    <div className="session-active">
      <div className="session-header">
        <div className="session-info">
          <h2>{session.template?.name || 'Workout Session'}</h2>
          <div className="session-meta">
            <span className="session-duration">Duration: {formatDuration()}</span>
          </div>
        </div>
        
        <div className="session-actions">
          <button
            onClick={handleCompleteClick}
            disabled={completing || cancelling}
            className="btn-complete"
          >
            {completing ? 'Completing...' : 'Complete Workout'}
          </button>
          <button
            onClick={handleCancelClick}
            disabled={completing || cancelling}
            className="btn-cancel-session"
          >
            {cancelling ? 'Cancelling...' : 'Cancel'}
          </button>
        </div>
      </div>

      <div className="exercises-list">
        {exercises.length === 0 ? (
          <div className="empty-state">
            <p>No exercises in this workout.</p>
          </div>
        ) : (
          exercises.map((exercise) => {
            // Get previous data for this exercise
            const exerciseId = exercise.exercise_id || exercise.exercises?.id
            const previousData = previousWorkoutData?.[exerciseId] || null
            
            return (
              <ExerciseCard
                key={exercise.id}
                sessionExercise={exercise}
                sessionId={session.id}
                previousData={previousData}
                onSetsUpdated={refreshSession}
              />
            )
          })
        )}
      </div>

      {/* Complete Confirmation Modal */}
      {showCompleteModal && (
        <div className="modal-overlay" onClick={() => setShowCompleteModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>Complete Workout?</h3>
            <p>Are you sure you want to complete this workout session?</p>
            <div className="modal-actions">
              <button
                onClick={handleCompleteConfirm}
                className="btn-confirm"
                disabled={completing}
              >
                Yes, Complete
              </button>
              <button
                onClick={() => setShowCompleteModal(false)}
                className="btn-cancel"
                disabled={completing}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Cancel Confirmation Modal */}
      {showCancelModal && (
        <div className="modal-overlay" onClick={() => setShowCancelModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>Cancel Workout?</h3>
            <p>Are you sure you want to cancel this workout session? All saved sets will be preserved.</p>
            <div className="modal-actions">
              <button
                onClick={handleCancelConfirm}
                className="btn-confirm"
                disabled={cancelling}
              >
                Yes, Cancel Workout
              </button>
              <button
                onClick={() => setShowCancelModal(false)}
                className="btn-cancel"
                disabled={cancelling}
              >
                No, Keep Working Out
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default SessionActive
