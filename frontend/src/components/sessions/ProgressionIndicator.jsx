import { useState } from 'react'
import './ProgressionIndicator.css'

const ProgressionIndicator = ({ show, onDismiss }) => {
  const [dismissed, setDismissed] = useState(false)

  if (!show || dismissed) {
    return null
  }

  const handleDismiss = () => {
    setDismissed(true)
    if (onDismiss) {
      onDismiss()
    }
  }

  return (
    <div className="progression-indicator">
      <div className="progression-text">
        <strong>Ready to Increase</strong>
        <span>Weight increase suggested for this exercise</span>
      </div>
      <button 
        className="progression-dismiss"
        onClick={handleDismiss}
        title="Dismiss"
        aria-label="Dismiss progression indicator"
      >
        ✕
      </button>
    </div>
  )
}

export default ProgressionIndicator
