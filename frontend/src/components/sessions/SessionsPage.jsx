import { useState, useEffect } from 'react'
import SEO from '../common/SEO'
import SessionStart from './SessionStart'
import SessionActive from './SessionActive'
import sessionService from '../../services/sessionService'

const SessionsPage = () => {
  const [activeSession, setActiveSession] = useState(null)
  const [loading, setLoading] = useState(true)
  const [loadFailed, setLoadFailed] = useState(false)

  useEffect(() => {
    checkForActiveSession()
  }, [])

  const checkForActiveSession = async () => {
    try {
      setLoading(true)
      setLoadFailed(false)

      const sessions = await sessionService.getAll()
      const active = sessions.find(s => s.status === 'active')

      if (active) {
        // The list has no exercises, so load the full session
        setActiveSession(await sessionService.getById(active.id))
      }
    } catch (err) {
      console.error('Failed to check for active session:', err)
      setLoadFailed(true)
    } finally {
      setLoading(false)
    }
  }

  let content
  if (loading) {
    content = <p className="state">Loading…</p>
  } else if (loadFailed) {
    content = (
      <div className="state">
        <p>Couldn&apos;t check for an active workout. Any sets you saved are safe.</p>
        <button onClick={checkForActiveSession} className="btn">Try again</button>
      </div>
    )
  } else if (activeSession) {
    content = (
      <SessionActive
        session={activeSession}
        onSessionEnded={() => setActiveSession(null)}
      />
    )
  } else {
    content = (
      <SessionStart
        onSessionStarted={setActiveSession}
        onActiveSessionExists={checkForActiveSession}
      />
    )
  }

  return (
    <>
      <SEO url="/" />
      {content}
    </>
  )
}

export default SessionsPage
