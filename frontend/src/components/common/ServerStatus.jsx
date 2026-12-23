import { useEffect, useState } from 'react'
import apiClient from '../../lib/api'

const LABELS = {
  checking: 'Checking server…',
  ready: 'Server is ready',
  waking: 'Server is waking up…',
  offline: 'Can\'t reach the server',
}

/**
 * Dot at the top of every page. The free server sleeps after 15 minutes without requests, and asking
 * whether it sleeps wakes it, so a slow answer means it is waking up. Checking also keeps it awake
 */
const ServerStatus = () => {
  const [status, setStatus] = useState('checking')

  useEffect(() => {
    let timer
    let checking = false
    let stopped = false

    const check = async () => {
      if (checking || document.hidden) return
      checking = true
      clearTimeout(timer)
      const slow = setTimeout(() => setStatus('waking'), 3000)
      let result = 'ready'
      try {
        await apiClient.get('/', { silent: true })
      } catch {
        result = 'offline'
      }
      clearTimeout(slow)
      checking = false
      if (stopped) return
      setStatus(result)
      timer = setTimeout(check, result === 'ready' ? 60000 : 5000)
    }

    check()
    document.addEventListener('visibilitychange', check)
    return () => {
      stopped = true
      clearTimeout(timer)
      document.removeEventListener('visibilitychange', check)
    }
  }, [])

  return (
    <div className={`server-status ${status}`} role="img" aria-label={LABELS[status]}>
      {(status === 'waking' || status === 'offline') && LABELS[status]}
    </div>
  )
}

export default ServerStatus
