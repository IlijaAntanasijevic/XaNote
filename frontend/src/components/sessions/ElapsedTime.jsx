import { useState, useEffect } from 'react'
import { formatElapsed } from '../../utils/formatters'

// Separate so the ticking clock does not re-render the inputs
const ElapsedTime = ({ since, className = '' }) => {
  const [, tick] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => tick(n => n + 1), 1000)
    return () => clearInterval(timer)
  }, [])

  const time = formatElapsed(since)
  return <span className={time.length > 5 ? `${className} long` : className}>{time}</span>
}

export default ElapsedTime
