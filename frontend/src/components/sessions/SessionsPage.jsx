import { useState, useEffect } from 'react'
import SessionStart from './SessionStart'
import SessionActive from './SessionActive'
import SessionRecovery from './SessionRecovery'
import sessionService from '../../services/sessionService'
import { getActiveSession, setActiveSession as saveActiveSession, removeActiveSession } from '../../utils/storage'

const SessionsPage = () => {
  const [activeSession, setActiveSession] = useState(null)
  const [loading, setLoading] = useState(true)
  const [loadFailed, setLoadFailed] = useState(false)
  const [showRecovery, setShowRecovery] = useState(false)
  const [recoverySession, setRecoverySession] = useState(null)

  useEffect(() => {
    checkForActiveSession()
  }, [])

  const checkForActiveSession = async () => {
    try {
      setLoading(true)
      setLoadFailed(false)
      
      // First, check local storage for saved session
      const savedSession = getActiveSession()
      
      // Then check server for active session
      const sessions = await sessionService.getAll()
      const active = sessions.find(s => s.status === 'active')
      
      if (active) {
        // Load full session details with exercises
        const fullSession = await sessionService.getById(active.id)
        
        // If we have a saved session in local storage, show recovery prompt
        if (savedSession && savedSession.id === fullSession.id) {
          setRecoverySession(fullSession)
          setShowRecovery(true)
        } else {
          // No saved session or different session, just load it
          setActiveSession(fullSession)
          saveActiveSession(fullSession)
        }
      } else if (savedSession) {
        // Server has no active session but local storage does
        // This means the session was completed/cancelled elsewhere
        // Clear local storage
        removeActiveSession()
      }
    } catch (err) {
      console.error('Failed to check for active session:', err)
      setLoadFailed(true)
    } finally {
      setLoading(false)
    }
  }

  const handleSessionStarted = (session) => {
    setActiveSession(session)
    // Save to local storage
    saveActiveSession(session)
  }

  const handleSessionEnded = () => {
    setActiveSession(null)
    // Remove from local storage
    removeActiveSession()
  }

  const handleResumeSession = async () => {
    setActiveSession(recoverySession)
    setShowRecovery(false)
    setRecoverySession(null)
  }

  const handleDiscardSession = async () => {
    if (recoverySession) {
      await sessionService.cancel(recoverySession.id)
      removeActiveSession()
      setShowRecovery(false)
      setRecoverySession(null)
    }
  }

  if (loading) {
    return (
      <div className="page-container">
        <div style={{ textAlign: 'center', padding: '40px' }}>
          Loading...
        </div>
      </div>
    )
  }

  if (loadFailed) {
    return (
      <div className="page-container">
        <div className="session-start">
          <div className="error-message">
            Couldn't check for an active workout. Any sets you saved are safe.
          </div>
          <button onClick={checkForActiveSession} className="btn-retry">
            Try Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="page-container">
      {showRecovery && recoverySession && (
        <SessionRecovery
          session={recoverySession}
          onResume={handleResumeSession}
          onDiscard={handleDiscardSession}
        />
      )}
      
      {activeSession ? (
        <SessionActive 
          session={activeSession} 
          onSessionEnded={handleSessionEnded}
        />
      ) : (
        <SessionStart
          onSessionStarted={handleSessionStarted}
          onActiveSessionExists={checkForActiveSession}
        />
      )}
    </div>
  )
}

export default SessionsPage
