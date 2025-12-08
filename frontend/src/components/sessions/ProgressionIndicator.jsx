import './ProgressionIndicator.css'

const ProgressionIndicator = ({ show }) => {
  if (!show) {
    return null
  }

  return (
    <div className="progression-indicator">
      <div className="progression-icon">⬆️</div>
      <div className="progression-text">
        <strong>Ready to progress!</strong>
        <span>Consider increasing weight next session</span>
      </div>
    </div>
  )
}

export default ProgressionIndicator
