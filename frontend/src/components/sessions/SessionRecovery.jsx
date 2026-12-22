import { useState } from 'react'
import './SessionRecovery.css'

const SessionRecovery = ({ session, onResume, onDiscard }) => {
  const [processing, setProcessing] = useState(false)
  const [showDiscardConfirm, setShowDiscardConfirm] = useState(false)

  const handleResume = async () => {
    setProcessing(true)
    try {
      await onResume()
    } catch (err) {
      console.error('Failed to resume session:', err)
      setProcessing(false)
    }
  }

  const handleDiscardClick = () => {
    setShowDiscardConfirm(true)
  }

  const handleDiscardConfirm = async () => {
    setProcessing(true)
    setShowDiscardConfirm(false)
    try {
      await onDiscard()
    } catch (err) {
      console.error('Failed to discard session:', err)
      setProcessing(false)
    }
  }

  const handleDiscardCancel = () => {
    setShowDiscardConfirm(false)
  }

  const formatDuration = () => {
    if (!session.started_at) return '0 minutes'
    
    const start = new Date(session.started_at)
    const now = new Date()
    const diffMs = now - start
    const diffMins = Math.floor(diffMs / 60000)
    const hours = Math.floor(diffMins / 60)
    const mins = diffMins % 60
    
    if (hours > 0) {
      return `${hours} hour${hours !== 1 ? 's' : ''} ${mins} minute${mins !== 1 ? 's' : ''}`
    }
    return `${mins} minute${mins !== 1 ? 's' : ''}`
  }

  return (
    <>
      <div className="session-recovery-overlay">
        <div className="session-recovery-modal">
          <h2>Active Workout Found</h2>
          <p>You have an active workout session. Would you like to resume it or start fresh?</p>
          
          <div className="session-recovery-info">
            <h3>{session.template?.name || 'Workout Session'}</h3>
            <div className="session-meta">
              <span>Started: {formatDuration()} ago</span>
            </div>
          </div>

          <div className="session-recovery-actions">
            <button
              onClick={handleDiscardClick}
              disabled={processing}
              className="btn-discard"
            >
              Cancel Session
            </button>
            <button
              onClick={handleResume}
              disabled={processing}
              className="btn-resume"
            >
              {processing ? 'Loading...' : 'Resume Workout'}
            </button>
          </div>
        </div>
      </div>

      {/* Discard Confirmation Modal */}
      {showDiscardConfirm && (
        <div className="modal-overlay" onClick={handleDiscardCancel}>
          <div className="modal-content discard-confirm-modal" onClick={(e) => e.stopPropagation()}>
            <h3>Cancel Workout Session?</h3>
            <p>Are you sure you want to cancel this workout session?</p>
            <p className="modal-note">Cancelled workouts don't appear in your history, so you won't be able to see the sets you logged. To keep them, resume the workout and complete it.</p>
            <div className="modal-actions">
              <button
                onClick={handleDiscardConfirm}
                disabled={processing}
                className="btn-confirm btn-danger"
              >
                {processing ? 'Cancelling...' : 'Yes, Cancel Session'}
              </button>
              <button
                onClick={handleDiscardCancel}
                disabled={processing}
                className="btn-cancel"
              >
                No, Keep Session
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

export default SessionRecovery
