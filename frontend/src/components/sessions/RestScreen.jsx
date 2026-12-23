import { useState } from 'react'
import ElapsedTime from './ElapsedTime'

// Covers the workout between two sets, until the next one starts or it is hidden
const RestScreen = ({ since, exerciseName, setNumber, weight, reps, autoOpen, onAutoOpenChange, onStart, onHide }) => {
  const [saving, setSaving] = useState(false)

  const handleAutoOpenChange = async (e) => {
    setSaving(true)
    await onAutoOpenChange(e.target.checked)
    setSaving(false)
  }

  return (
    <div className="rest-screen" role="dialog" aria-modal="true" aria-labelledby="rest-title">
      <div className="rest-time">
        <h2 id="rest-title" className="muted">Rest</h2>
        <ElapsedTime since={since} />
      </div>
      <div className="rest-next">
        <p className="muted">Next: {exerciseName}, set {setNumber}</p>
        {reps && <p className="rest-next-set">{Number(weight)} kg × {reps}</p>}
      </div>
      <div className="set-actions">
        {/* Focused, so Enter does not log another set in the form behind */}
        <button type="button" className="btn btn-primary" onClick={onStart} autoFocus>
          Start {setNumber === 1 ? exerciseName : `set ${setNumber}`}
        </button>
        <button type="button" className="btn" onClick={onHide}>Hide</button>
        <label className="switch-row">
          Open after every set
          <input type="checkbox" role="switch" checked={autoOpen} onChange={handleAutoOpenChange} disabled={saving} />
        </label>
      </div>
    </div>
  )
}

export default RestScreen
